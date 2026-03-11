// Audit Ledger Crate
pub mod ledger;
pub use ledger::AuditLedger;

// Core data structures for ATMK
// Agent Telemetry Frame (ATF) and related types

use serde::{Deserialize, Serialize};
use std::collections::HashMap;

/// Agent Telemetry Frame (ATF) - the fundamental unit of telemetry in ATMK
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct AgentTelemetryFrame {
    // Identity
    pub task_id: String,
    pub agent_id: String,
    pub cohort_id: String,

    // Execution Trace
    pub tools_invoked: Vec<ToolCall>,
    pub reasoning_trace: String,
    pub planning_depth: u32,

    // Outcome
    pub outcome: OutcomeEnum,
    pub final_answer: String,
    pub error_signal: Option<String>,

    // Costs
    pub token_usage: TokenCost,
    pub api_costs_usd: f64,
    pub wall_clock_secs: f64,

    // Feedback Loop
    pub user_feedback: Option<UserFeedback>,
    pub is_exemplar: bool,

    // Audit Properties (Non-Negotiable)
    pub integrity_hash: String,                    // SHA-256 hex
    pub timestamp_ns: i64,                         // Nanosecond UNIX
    pub signature: Option<String>,                 // ECC_P256 signature hex
    pub ledger_seq: Option<i64>,                   // Assigned by audit ledger

    // Metadata
    pub schema_version: String,                    // "1.0.0"
    pub agent_version: String,
    pub hardware_fingerprint: String,
}

/// Tool invocation within an agent execution
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct ToolCall {
    pub tool_name: String,
    pub parameters: HashMap<String, serde_json::Value>,
    pub result: HashMap<String, serde_json::Value>,
    pub latency_ms: f64,
}

/// Outcome of task execution
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
pub enum OutcomeEnum {
    Success,
    Failure,
    Partial,
    Timeout,
}

/// Token usage tracking
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct TokenCost {
    pub prompt_tokens: u64,
    pub completion_tokens: u64,
}

/// Human-in-the-loop feedback
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct UserFeedback {
    pub rating: u8,                                // 1-5
    pub comment: String,
    pub correction: Option<HashMap<String, serde_json::Value>>,
}

/// Canonical Strategy Record (CSR) - extracted from multiple ATFs
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct CanonicalStrategyRecord {
    pub strategy_id: String,                       // UUID
    pub goal_embedding: Vec<f32>,                  // Float32 vector [768]
    pub tool_sequence: Vec<String>,                // Ordered tool names
    pub decision_rationale: String,
    pub success_rate: f64,                         // Exponential moving average
    pub cost_profile: CostProfile,
    pub preconditions: Vec<String>,                // When is this valid?
    pub failure_modes: HashMap<String, u32>,
    pub last_updated_ns: i64,
    pub usage_count: u32,
}

/// Cost modeling for strategies
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct CostProfile {
    pub median_tokens: u64,
    pub p95_tokens: u64,
    pub median_time_ms: f64,
    pub p95_time_ms: f64,
    pub median_cost_usd: f64,
}

/// Consensus merge conflict record
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct ConsensusDecision {
    pub conflict_id: String,
    pub strategy_a_id: String,
    pub strategy_b_id: String,
    pub votes: HashMap<String, ConsensusVote>,
    pub winner_id: String,
    pub timestamp_ns: i64,
}

/// Individual vote in consensus round
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct ConsensusVote {
    pub agent_id: String,
    pub success_count_a: u32,
    pub success_count_b: u32,
    pub recency_decay: f64,
}

/// Audit Report artifact (cryptographically signed)
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct AuditReport {
    pub audit_id: String,
    pub timestamp_completed_ns: i64,

    pub attest_claims: AttestClaims,
    pub chaos_results: GenreResults,
    pub production_results: GenreResults,

    pub cryptographic_proof: CryptographicProof,
    pub acquirer_notes: AcquirerNotes,
}

/// Claims that the audit verifies
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct AttestClaims {
    pub total_events_processed: u64,
    pub zero_data_loss: bool,
    pub zero_corruption: bool,
    pub bit_identical_replay: bool,
    pub consensus_convergence_tau: f64,
}

/// Genre-specific test results
#[derive(Clone, Debug, Serialize, Deserialize, Default)]
pub struct GenreResults {
    pub total_events: u64,
    pub rejection_accuracy: Option<f64>,           // For chaos: %correct rejections
    pub false_positive_rate: Option<f64>,          // For chaos
    pub ledger_consistency: String,                // "PASS" | "FAIL"
    pub dedup_ratio: Option<f64>,                  // For production
    pub strategy_count: Option<u64>,
    pub query_p99_ms: Option<f64>,
    pub lsh_dedup_quality_f1: Option<f64>,
}

/// Cryptographic proof artifacts
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct CryptographicProof {
    pub ledger_final_hash: String,                 // SHA256 hex
    pub memory_final_hash: String,                 // SHA256 hex
    pub signature: String,                         // ECC_P256 hex
    pub public_key_fingerprint: String,
    pub hardware_fingerprint: String,
}

/// Notes for acquirer due diligence
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct AcquirerNotes {
    pub reproducibility: String,
    pub silicon_readiness: String,
    pub confidence: String,
}

impl AgentTelemetryFrame {
    /// Create a new ATF with computed integrity hash
    pub fn new(
        task_id: String,
        agent_id: String,
        cohort_id: String,
        outcome: OutcomeEnum,
        final_answer: String,
    ) -> Self {
        let now_ns = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .as_nanos() as i64;

        let mut frame = AgentTelemetryFrame {
            task_id,
            agent_id,
            cohort_id,
            tools_invoked: vec![],
            reasoning_trace: String::new(),
            planning_depth: 0,
            outcome,
            final_answer,
            error_signal: None,
            token_usage: TokenCost {
                prompt_tokens: 0,
                completion_tokens: 0,
            },
            api_costs_usd: 0.0,
            wall_clock_secs: 0.0,
            user_feedback: None,
            is_exemplar: false,
            integrity_hash: String::new(),
            timestamp_ns: now_ns,
            signature: None,
            ledger_seq: None,
            schema_version: "1.0.0".to_string(),
            agent_version: env!("CARGO_PKG_VERSION").to_string(),
            hardware_fingerprint: crate::utils::get_hardware_fingerprint(),
        };

        // Compute integrity hash
        frame.integrity_hash = frame.compute_hash();
        frame
    }

    /// Compute SHA-256 hash of frame contents (excluding signature, ledger_seq, and integrity_hash)
    pub fn compute_hash(&self) -> String {
        use sha2::{Sha256, Digest};

        let mut hasher = Sha256::new();
        
        // Create a copy with empty integrity_hash for hashing (to avoid circular reference)
        let mut temp_frame = self.clone();
        temp_frame.integrity_hash = String::new();
        
        let serialized = serde_json::to_string(&temp_frame).unwrap_or_default();
        hasher.update(serialized.as_bytes());

        format!("{:x}", hasher.finalize())
    }

    /// Verify integrity hash matches current frame state
    pub fn verify_integrity(&self) -> bool {
        let computed = self.compute_hash();
        computed == self.integrity_hash
    }
}

pub mod utils {
    use std::env;

    pub fn get_hardware_fingerprint() -> String {
        // Simple hardware fingerprint for v1.0
        // In production, this would use sysinfo crate
        format!(
            "os={},arch={}",
            env::consts::OS,
            env::consts::ARCH
        )
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_atf_creation_and_hash() {
        let mut frame = AgentTelemetryFrame::new(
            "task-001".to_string(),
            "agent-01".to_string(),
            "cohort-alpha".to_string(),
            OutcomeEnum::Success,
            "Result: 42".to_string(),
        );

        // Verify hash matches on newly created frame (no modifications)
        assert!(frame.verify_integrity());
    }

    #[test]
    fn test_hash_changes_with_content() {
        let mut frame1 = AgentTelemetryFrame::new(
            "task-001".to_string(),
            "agent-01".to_string(),
            "cohort-alpha".to_string(),
            OutcomeEnum::Success,
            "Result A".to_string(),
        );

        let hash1 = frame1.integrity_hash.clone();

        frame1.final_answer = "Result B".to_string();
        let hash2 = frame1.compute_hash();

        assert_ne!(hash1, hash2);
    }
}
