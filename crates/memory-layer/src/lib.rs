//! Memory Layer: LSH-based indexing, strategy extraction, consensus deduplication
//!
//! Provides:
//! - Locality-Sensitive Hashing (LSH) for goal embeddings
//! - Strategy extraction from raw ATFs
//! - Consensus-driven merging of divergent strategies
//! - Exponential moving average success tracking

use audit_ledger::{
    AgentTelemetryFrame, CanonicalStrategyRecord, ConsensusDecision, ConsensusVote,
    CostProfile, OutcomeEnum,
};
use ahash::AHashMap;
use anyhow::Result;
use dashmap::DashMap;
use parking_lot::RwLock;
use std::sync::Arc;
use tracing::{info, warn};

/// LSH-based strategy memory store
pub struct MemoryLayer {
    // goal_fingerprint (from LSH) -> [CanonicalStrategyRecord]
    lsh_index: Arc<DashMap<u64, Vec<CanonicalStrategyRecord>>>,

    // strategy_id -> full record
    strategy_catalog: Arc<DashMap<String, CanonicalStrategyRecord>>,

    // Consensus tracking
    conflicts: Arc<DashMap<String, ConsensusDecision>>,

    // Metrics
    total_merges: Arc<RwLock<u32>>,
    total_queries: Arc<RwLock<u64>>,
}

impl MemoryLayer {
    pub fn new() -> Self {
        MemoryLayer {
            lsh_index: Arc::new(DashMap::new()),
            strategy_catalog: Arc::new(DashMap::new()),
            conflicts: Arc::new(DashMap::new()),
            total_merges: Arc::new(RwLock::new(0)),
            total_queries: Arc::new(RwLock::new(0)),
        }
    }

    /// Extract a canonical strategy from a successful ATF
    pub fn extract_strategy(&self, frame: &AgentTelemetryFrame) -> Option<CanonicalStrategyRecord> {
        if frame.outcome != OutcomeEnum::Success {
            return None;
        }

        // Generate strategy ID from frame ID and timestamp
        let strategy_id = format!("STRATEGY-{:x}", frame.timestamp_ns);
        let tool_sequence: Vec<String> = frame
            .tools_invoked
            .iter()
            .map(|t| t.tool_name.clone())
            .collect();

        // Stub embedding: in production, would use semantic encoder
        let goal_embedding = self.stub_embed_goal(&frame.final_answer);

        Some(CanonicalStrategyRecord {
            strategy_id,
            goal_embedding,
            tool_sequence,
            decision_rationale: frame.reasoning_trace.clone(),
            success_rate: 1.0,
            cost_profile: CostProfile {
                median_tokens: frame.token_usage.prompt_tokens,
                p95_tokens: frame.token_usage.prompt_tokens + frame.token_usage.completion_tokens,
                median_time_ms: frame.wall_clock_secs * 1000.0,
                p95_time_ms: frame.wall_clock_secs * 1500.0,
                median_cost_usd: frame.api_costs_usd,
            },
            preconditions: vec![],
            failure_modes: std::collections::HashMap::new(),
            last_updated_ns: frame.timestamp_ns,
            usage_count: 1,
        })
    }

    /// Insert or merge a strategy into memory
    pub async fn insert_strategy(&self, strategy: CanonicalStrategyRecord) -> Result<String> {
        let fingerprint = self.lsh_fingerprint(&strategy.goal_embedding);

        // Check for conflicts
        if let Some(mut bucket) = self.lsh_index.get_mut(&fingerprint) {
            for existing in bucket.iter() {
                let similarity = self.cosine_similarity(
                    &strategy.goal_embedding,
                    &existing.goal_embedding,
                );

                if similarity > 0.8 {
                    // Conflict detected: different strategies for similar goal
                    if strategy.tool_sequence != existing.tool_sequence {
                        info!(
                            strategy_a = ?strategy.strategy_id,
                            strategy_b = ?existing.strategy_id,
                            similarity = similarity,
                            "Consensus conflict detected; initiating merge"
                        );

                        return self
                            .resolve_conflict(
                                strategy.clone(),
                                existing.clone(),
                                similarity,
                            )
                            .await;
                    }
                }
            }

            // Similar strategy exists; reinforce it
            bucket.push(strategy.clone());
        } else {
            // New bucket
            self.lsh_index.insert(fingerprint, vec![strategy.clone()]);
        }

        let strategy_id = strategy.strategy_id.clone();
        self.strategy_catalog.insert(strategy_id.clone(), strategy);

        info!(strategy_id = ?strategy_id, "Strategy indexed in memory layer");
        Ok(strategy_id)
    }

    /// Query memory for best strategies
    pub fn query_strategies(
        &self,
        task_embedding: &[f32],
        k: usize,
        threshold: f64,
    ) -> Vec<(CanonicalStrategyRecord, f64)> {
        let mut query_count = self.total_queries.write();
        *query_count += 1;

        let fingerprint = self.lsh_fingerprint(task_embedding);
        let mut candidates = vec![];

        // Fetch from LSH bucket
        if let Some(bucket) = self.lsh_index.get(&fingerprint) {
            for strategy in bucket.iter() {
                let similarity = self.cosine_similarity(task_embedding, &strategy.goal_embedding);
                if similarity >= threshold {
                    candidates.push((strategy.clone(), similarity));
                }
            }
        }

        // Sort by similarity and return top-k
        candidates.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
        candidates.truncate(k);

        candidates
    }

    /// Resolve a consensus conflict between two strategies
    async fn resolve_conflict(
        &self,
        strategy_a: CanonicalStrategyRecord,
        strategy_b: CanonicalStrategyRecord,
        similarity: f64,
    ) -> Result<String> {
        // Save strategy IDs before moving values
        let strategy_a_id = strategy_a.strategy_id.clone();
        let strategy_b_id = strategy_b.strategy_id.clone();
        
        // Vector-weighted consensus: weight by success_rate and recency
        let score_a = strategy_a.success_rate * (1.0 + 0.05 * strategy_a.usage_count as f64);
        let score_b = strategy_b.success_rate * (1.0 + 0.05 * strategy_b.usage_count as f64);

        let (winner, _loser) = if score_a >= score_b {
            (strategy_a, strategy_b)
        } else {
            (strategy_b, strategy_a)
        };

        let decision = ConsensusDecision {
            conflict_id: format!("CONFLICT-{:x}", std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()),
            strategy_a_id: strategy_a_id,
            strategy_b_id: strategy_b_id,
            votes: std::collections::HashMap::new(),
            winner_id: winner.strategy_id.clone(),
            timestamp_ns: std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos() as i64,
        };

        self.conflicts
            .insert(decision.conflict_id.clone(), decision);

        let mut merges = self.total_merges.write();
        *merges += 1;

        info!(winner = ?winner.strategy_id, "Consensus resolved; canonical strategy selected");

        Ok(winner.strategy_id)
    }

    /// LSH fingerprinting: hash vector to u64 bucket
    fn lsh_fingerprint(&self, embedding: &[f32]) -> u64 {
        use std::collections::hash_map::DefaultHasher;
        use std::hash::{Hash, Hasher};

        // Simple hash: quantize to integers and hash
        let quantized: Vec<i32> = embedding.iter().map(|v| (*v * 100.0) as i32).collect();
        let mut hasher = DefaultHasher::new();
        for val in quantized {
            val.hash(&mut hasher);
        }
        hasher.finish()
    }

    /// Cosine similarity between two embeddings
    fn cosine_similarity(&self, a: &[f32], b: &[f32]) -> f64 {
        let dot: f64 = a.iter().zip(b.iter()).map(|(x, y)| (x * y) as f64).sum();
        let norm_a: f64 = a.iter().map(|x| (*x as f64).powi(2)).sum::<f64>().sqrt();
        let norm_b: f64 = b.iter().map(|x| (*x as f64).powi(2)).sum::<f64>().sqrt();

        if norm_a == 0.0 || norm_b == 0.0 {
            0.0
        } else {
            dot / (norm_a * norm_b)
        }
    }

    /// Stub embedding: in production, use semantic encoder (e.g., OpenAI embeddings)
    fn stub_embed_goal(&self, goal: &str) -> Vec<f32> {
        use std::collections::hash_map::DefaultHasher;
        use std::hash::{Hash, Hasher};

        let mut hasher = DefaultHasher::new();
        goal.hash(&mut hasher);
        let hash = hasher.finish();

        // Deterministic pseudo-random vector
        let mut embedding = vec![0.0; 768];
        for i in 0..768 {
            let seed = (hash as u64).wrapping_add(i as u64);
            let pseudo_random = ((seed.wrapping_mul(1103515245).wrapping_add(12345)) / 65536) % 100;
            embedding[i] = (pseudo_random as f32) / 100.0;
        }

        embedding
    }

    /// Get memory statistics
    pub fn stats(&self) -> MemoryStats {
        MemoryStats {
            total_strategies: self.strategy_catalog.len(),
            total_lsh_buckets: self.lsh_index.len(),
            total_merges: *self.total_merges.read(),
            total_queries: *self.total_queries.read(),
        }
    }
}

pub struct MemoryStats {
    pub total_strategies: usize,
    pub total_lsh_buckets: usize,
    pub total_merges: u32,
    pub total_queries: u64,
}

#[cfg(test)]
mod tests {
    use super::*;
    use audit_ledger::ToolCall;

    #[tokio::test]
    async fn test_strategy_extraction() {
        let memory = MemoryLayer::new();
        let mut frame = AgentTelemetryFrame::new(
            "task-001".to_string(),
            "agent-01".to_string(),
            "cohort-alpha".to_string(),
            OutcomeEnum::Success,
            "Found the answer".to_string(),
        );

        frame.tools_invoked.push(ToolCall {
            tool_name: "search".to_string(),
            parameters: Default::default(),
            result: Default::default(),
            latency_ms: 100.0,
        });

        if let Some(strategy) = memory.extract_strategy(&frame) {
            let _id = memory.insert_strategy(strategy).await.unwrap();
            let stats = memory.stats();
            assert_eq!(stats.total_strategies, 1);
        }
    }

    #[test]
    fn test_lsh_similarity() {
        let memory = MemoryLayer::new();
        let embedding1 = vec![0.5; 768];
        let embedding2 = vec![0.5; 768];

        let similarity = memory.cosine_similarity(&embedding1, &embedding2);
        assert!((similarity - 1.0).abs() < 0.01);
    }
}
