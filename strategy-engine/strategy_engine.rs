use sha2::{Sha256, Digest};
use crate::models::{TelemetryFrame, TraceStepInput};
use serde_json::Value;

pub struct StrategyEngine;

impl StrategyEngine {
    /// Extracts a unique signature for the reasoning pattern.
    /// This is based on the sequence of step types and the specific tools called.
    pub fn compute_reasoning_hash(steps: &[TraceStepInput]) -> String {
        let mut hasher = Sha256::new();
        for step in steps {
            hasher.update(step.step_type.as_bytes());
            if step.step_type == "tool_call" {
                if let Some(tool_name) = step.content.get("tool_name").and_then(|t| t.as_str()) {
                    hasher.update(tool_name.as_bytes());
                }
            }
        }
        format!("{:x}", hasher.finalize())
    }

    /// Extracts a signature for the prompt/instructions.
    pub fn compute_prompt_signature(reasoning_trace: &str) -> String {
        let mut hasher = Sha256::new();
        // In a real system, we'd sanitize the trace to get just the 'system' part
        // For now, we hash the first 500 characters of the reasoning trace
        let signature_base = if reasoning_trace.len() > 500 {
            &reasoning_trace[..500]
        } else {
            reasoning_trace
        };
        hasher.update(signature_base.as_bytes());
        format!("{:x}", hasher.finalize())
    }

    /// Determines the task type from the telemetry data.
    pub fn extract_task_type(frame: &TelemetryFrame) -> String {
        println!("EXTRACTING TASK TYPE: frame.task_type='{}', frame.task_id='{}'", frame.task_type, frame.task_id);
        if !frame.task_type.is_empty() {
            return frame.task_type.clone();
        }
        // Fallback heuristic: look for keywords in the task description
        let task = frame.task_id.to_lowercase();
        if task.contains("market") || task.contains("research") {
            "market_research".to_string()
        } else if task.contains("sql") || task.contains("query") || task.contains("database") {
            "sql_query".to_string()
        } else if task.contains("code") || task.contains("fix") || task.contains("write") {
            "coding".to_string()
        } else {
            "general".to_string()
        }
    }

    /// Extracts the tool chain as a JSON array string.
    pub fn extract_tool_chain(frame: &TelemetryFrame) -> String {
        let tools: Vec<String> = frame.tools_invoked.iter()
            .filter_map(|t| t.get("tool_name").and_then(|n| n.as_str()).map(String::from))
            .collect();
        serde_json::to_string(&tools).unwrap_or_else(|_| "[]".to_string())
    }
}
