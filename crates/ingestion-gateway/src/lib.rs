//! Ingestion Gateway: Async telemetry reception, validation, rate-limiting
//!
//! Provides HTTP endpoint for agents to submit telemetry frames

use anyhow::Result;
use serde_json::json;
use std::sync::Arc;
use tokio::sync::Semaphore;
use tracing::{info, warn};

/// Configuration for the gateway
#[derive(Clone)]
pub struct GatewayConfig {
    pub listen_addr: String,
    pub max_concurrent_requests: usize,
    pub max_frame_size_bytes: usize,
}

impl Default for GatewayConfig {
    fn default() -> Self {
        GatewayConfig {
            listen_addr: "127.0.0.1:9090".to_string(),
            max_concurrent_requests: 1000,
            max_frame_size_bytes: 1_000_000,
        }
    }
}

/// Async ingestion gateway
pub struct IngestionGateway {
    config: GatewayConfig,
    semaphore: Arc<Semaphore>,
}

impl IngestionGateway {
    pub fn new(config: GatewayConfig) -> Self {
        let sem = Arc::new(Semaphore::new(config.max_concurrent_requests));
        IngestionGateway {
            config,
            semaphore: sem,
        }
    }

    /// Validate incoming telemetry frame
    pub async fn validate_frame(&self, payload: &[u8]) -> Result<serde_json::Value> {
        // Rate limiting
        let _permit = self.semaphore.acquire().await?;

        // Size check
        if payload.len() > self.config.max_frame_size_bytes {
            warn!(
                size = payload.len(),
                max = self.config.max_frame_size_bytes,
                "Frame exceeds max size"
            );
            return Err(anyhow::anyhow!("Frame too large"));
        }

        // Schema validation
        let frame: serde_json::Value = serde_json::from_slice(payload)?;

        // Ensure required fields
        let required_fields = ["task_id", "agent_id", "cohort_id", "outcome"];
        for field in &required_fields {
            if frame.get(field).is_none() {
                warn!(field = field, "Missing required field");
                return Err(anyhow::anyhow!("Missing field: {}", field));
            }
        }

        info!(task_id = frame.get("task_id").and_then(|v| v.as_str()).unwrap_or("unknown"), "Frame validated by gateway");
        Ok(frame)
    }

    /// Get gateway endpoint URL
    pub fn endpoint(&self) -> String {
        format!("http://{}/telemetry/accept", self.config.listen_addr)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[tokio::test]
    async fn test_gateway_validation() {
        let gateway = IngestionGateway::new(GatewayConfig::default());

        let valid_frame = json!({
            "task_id": "task-001",
            "agent_id": "agent-01",
            "cohort_id": "cohort-alpha",
            "outcome": "Success",
            "final_answer": "Result",
            "tools_invoked": [],
            "reasoning_trace": "",
            "token_usage": {"prompt_tokens": 0, "completion_tokens": 0},
            "api_costs_usd": 0.0,
            "wall_clock_secs": 0.1
        });

        let payload = serde_json::to_vec(&valid_frame).unwrap();
        let result = gateway.validate_frame(&payload).await;
        assert!(result.is_ok());
    }

    #[tokio::test]
    async fn test_gateway_rejects_incomplete() {
        let gateway = IngestionGateway::new(GatewayConfig::default());

        let invalid_frame = json!({
            "task_id": "task-001",
            // Missing required fields
        });

        let payload = serde_json::to_vec(&invalid_frame).unwrap();
        let result = gateway.validate_frame(&payload).await;
        assert!(result.is_err());
    }
}
