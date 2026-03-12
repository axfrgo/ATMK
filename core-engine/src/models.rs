use serde::{Deserialize, Serialize};

#[derive(Clone, Debug, Serialize, Deserialize, sqlx::FromRow)]
pub struct AgentRun {
    pub id: i64,
    pub task: String,
    pub outcome: String,
    pub cost: f64,
    pub tokens: i64,
    pub tools_count: i32,
    pub tools: String,
    pub duration_ms: i32,
    pub strategies_created: i32,
    pub strategies_used: i32,
    pub strategy_id: Option<i64>,
    pub agent_id: String,
}

/// Incoming telemetry frame from the Python SDK
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct TelemetryFrame {
    pub task_id: String,
    #[serde(default)]
    pub task_type: String,
    pub agent_id: String,
    pub cohort_id: String,
    pub outcome: String,
    #[serde(default)]
    pub final_answer: String,
    #[serde(default)]
    pub tools_invoked: Vec<serde_json::Value>,
    #[serde(default)]
    pub reasoning_trace: String,
    #[serde(default)]
    pub token_usage: Option<TokenUsage>,
    #[serde(default)]
    pub api_costs_usd: f64,
    #[serde(default)]
    pub wall_clock_secs: f64,
    #[serde(default)]
    pub trace_steps: Vec<TraceStepInput>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct TraceStepInput {
    pub step_index: i32,
    pub step_type: String,
    pub content: serde_json::Value,
    #[serde(default)]
    pub tokens: i64,
    #[serde(default)]
    pub duration_ms: i32,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct TokenUsage {
    #[serde(default)]
    pub prompt_tokens: u64,
    #[serde(default)]
    pub completion_tokens: u64,
}

#[derive(Clone, Debug, Serialize, Deserialize, sqlx::FromRow)]
pub struct Strategy {
    pub id: i64,
    pub name: String,
    pub parent_strategy_id: Option<i64>,
    pub task_type: String,
    pub tool_chain: String, // JSON array
    pub prompt_signature: String, // Hash
    pub reasoning_pattern_hash: String, // Hash of trace structure
    pub success_rate: i32,
    pub failure_rate: i32,
    pub usage_count: i32,
    pub avg_cost: f64,
    pub avg_latency_ms: f64,
    pub environment_context: Option<String>, // JSON
    pub category: String,
    pub tool_count: i32,
    pub trending: bool,
    pub first_seen_at: String,
    pub last_seen_at: String,
    pub created_at: String,
}

#[derive(Clone, Debug, Serialize, Deserialize, sqlx::FromRow)]
pub struct StrategyLineage {
    pub id: i64,
    pub parent_id: i64,
    pub child_id: i64,
    pub delta_type: String, // 'prompt', 'tool', 'param'
    pub success_delta: f64,
    pub cost_delta: f64,
    pub created_at: String,
}

#[derive(Debug, Deserialize)]
pub struct RecommendationRequest {
    pub task_type: String,
    pub environment_context: Option<serde_json::Value>,
    pub tool_availability: Option<Vec<String>>,
}

#[derive(Debug, Serialize)]
pub struct RecommendationResponse {
    pub strategy_id: i64,
    pub confidence_score: f64,
    pub tool_chain: Vec<String>,
    pub rationale: String,
}

#[derive(Clone, Debug, Serialize, Deserialize, sqlx::FromRow)]
pub struct TraceStep {
    pub id: i64,
    pub run_id: i64,
    pub step_index: i32,
    pub step_type: String, // 'llm_call' | 'tool_call' | 'tool_result' | 'reasoning'
    pub content: String,
    pub tokens: i64,
    pub duration_ms: i32,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Stats {
    pub total_runs: u64,
    pub success_rate: f64,
    pub total_strategies: u64,
    pub avg_cost_saved: f64,
    pub memory_items: u64,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct AuditReport {
    pub total_events: u64,
    pub dedup_ratio: f64,
    pub consensus_tau: f64,
    pub zero_data_loss: bool,
    pub zero_corruption: bool,
    pub replay_verified: bool,
}

#[derive(Clone, Debug, Serialize, Deserialize, sqlx::FromRow)]
pub struct ApiKey {
    pub id: i64,
    pub key_hash: String,
    pub key_prefix: String,
    pub name: String,
    pub project_id: String,
    pub created_at: String,
    pub last_used_at: Option<String>,
    pub is_active: bool,
}

#[derive(Serialize)]
pub struct ApiKeyDisplay {
    pub id: i64,
    pub key_prefix: String,
    pub name: String,
    pub created_at: String,
    pub last_used_at: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ApiResponse<T> {
    pub success: bool,
    pub data: Option<T>,
    pub error: Option<String>,
}

impl<T> ApiResponse<T> {
    pub fn ok(data: T) -> Self {
        Self {
            success: true,
            data: Some(data),
            error: None,
        }
    }

    pub fn error(msg: &str) -> Self {
        Self {
            success: false,
            data: None,
            error: Some(msg.to_string()),
        }
    }
}
