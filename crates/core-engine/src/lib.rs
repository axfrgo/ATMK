//! Core Engine: Frame orchestration, module coordination, atomic sequencing
//!
//! Single responsibility: Conduct between ingestion, memory, audit, and observability

use audit_ledger::AgentTelemetryFrame;
use audit_ledger::OutcomeEnum;
use anyhow::Result;
use dashmap::DashMap;
use parking_lot::RwLock;
use std::sync::Arc;
use tracing::{info, warn};

/// Central orchestrator for ATMK
pub struct CoreEngine {
    frame_queue: Arc<DashMap<String, AgentTelemetryFrame>>,
    processing_state: Arc<RwLock<ProcessingState>>,
}

#[derive(Debug, Clone)]
pub enum ProcessingState {
    Idle,
    Processing { count: u64 },
    Complete,
}

impl CoreEngine {
    pub fn new() -> Self {
        CoreEngine {
            frame_queue: Arc::new(DashMap::new()),
            processing_state: Arc::new(RwLock::new(ProcessingState::Idle)),
        }
    }

    /// Receive a validated frame and orchestrate processing
    pub async fn process_frame(&self, frame: AgentTelemetryFrame) -> Result<()> {
        let task_id = frame.task_id.clone();

        // Verify integrity
        if !frame.verify_integrity() {
            warn!(task_id = ?task_id, "Frame integrity check failed");
            return Err(anyhow::anyhow!("Integrity check failed"));
        }

        // Store in queue
        self.frame_queue.insert(task_id.clone(), frame.clone());

        // Update state
        let mut state = self.processing_state.write();
        *state = match state.clone() {
            ProcessingState::Idle => ProcessingState::Processing { count: 1 },
            ProcessingState::Processing { count } => ProcessingState::Processing { count: count + 1 },
            other => other,
        };

        drop(state);

        info!(task_id = ?task_id, outcome = ?frame.outcome, "Frame processed by core engine");

        Ok(())
    }

    /// Retrieve a processed frame
    pub fn get_frame(&self, task_id: &str) -> Option<AgentTelemetryFrame> {
        self.frame_queue.get(task_id).map(|entry| entry.clone())
    }

    /// Get current state
    pub fn state(&self) -> ProcessingState {
        self.processing_state.read().clone()
    }

    /// Flush queue (e.g., before audit)
    pub fn flush(&self) -> Vec<AgentTelemetryFrame> {
        let frames: Vec<_> = self
            .frame_queue
            .iter()
            .map(|entry| entry.value().clone())
            .collect();
        self.frame_queue.clear();
        frames
    }

    /// Get queue size
    pub fn queue_size(&self) -> usize {
        self.frame_queue.len()
    }
}

impl Default for CoreEngine {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[tokio::test]
    async fn test_core_engine_process() {
        let engine = CoreEngine::new();
        let frame = AgentTelemetryFrame::new(
            "task-001".to_string(),
            "agent-01".to_string(),
            "cohort-alpha".to_string(),
            OutcomeEnum::Success,
            "Result".to_string(),
        );

        engine.process_frame(frame.clone()).await.unwrap();
        
        let retrieved = engine.get_frame("task-001").unwrap();
        assert_eq!(retrieved.task_id, "task-001");
    }
}
