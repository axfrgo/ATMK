//! Observability Daemon: Metrics, alerting, telemetry streaming
//!
//! Exposes Prometheus metrics and logs real-time system health

use parking_lot::RwLock;
use prometheus::{Counter, Gauge, Histogram, HistogramOpts, Registry, Encoder};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
use tracing::info;

/// Observability metrics collector
pub struct ObservabilityDaemon {
    registry: Registry,
    
    // Counters
    frames_ingested: Counter,
    frames_processed: Counter,
    consensus_merges: Counter,
    
    // Gauges
    queue_size: Gauge,
    memory_strategies: Gauge,
    
    // Histograms
    query_latency_ms: Histogram,
}

impl ObservabilityDaemon {
    pub fn new() -> Self {
        let registry = Registry::new();

        let frames_ingested = Counter::new("atmk_frames_ingested_total", "Total frames received").unwrap();
        let frames_processed = Counter::new("atmk_frames_processed_total", "Total frames processed").unwrap();
        let consensus_merges = Counter::new("atmk_consensus_merges_total", "Total consensus merges").unwrap();

        let queue_size = Gauge::new("atmk_queue_size", "Current frame queue size").unwrap();
        let memory_strategies = Gauge::new("atmk_memory_strategies_count", "Total indexed strategies").unwrap();

        let histogram_opts = HistogramOpts::new("atmk_query_latency_ms", "Memory query latency");
        let query_latency_ms = Histogram::with_opts(histogram_opts).unwrap();

        registry.register(Box::new(frames_ingested.clone())).ok();
        registry.register(Box::new(frames_processed.clone())).ok();
        registry.register(Box::new(consensus_merges.clone())).ok();
        registry.register(Box::new(queue_size.clone())).ok();
        registry.register(Box::new(memory_strategies.clone())).ok();
        registry.register(Box::new(query_latency_ms.clone())).ok();

        info!("ObservabilityDaemon initialized");

        ObservabilityDaemon {
            registry,
            frames_ingested,
            frames_processed,
            consensus_merges,
            queue_size,
            memory_strategies,
            query_latency_ms,
        }
    }

    pub fn inc_frames_ingested(&self) {
        self.frames_ingested.inc();
    }

    pub fn inc_frames_processed(&self) {
        self.frames_processed.inc();
    }

    pub fn inc_consensus_merges(&self) {
        self.consensus_merges.inc();
    }

    pub fn set_queue_size(&self, size: f64) {
        self.queue_size.set(size);
    }

    pub fn set_memory_strategies(&self, count: f64) {
        self.memory_strategies.set(count);
    }

    pub fn observe_query_latency(&self, latency_ms: f64) {
        self.query_latency_ms.observe(latency_ms);
    }

    pub fn gather_metrics(&self) -> String {
        let encoder = prometheus::TextEncoder::new();
        let mut buffer = Vec::new();
        match encoder.encode(&self.registry.gather(), &mut buffer) {
            Ok(_) => String::from_utf8_lossy(&buffer).to_string(),
            Err(_) => String::new(),
        }
    }
}

impl Default for ObservabilityDaemon {
    fn default() -> Self {
        Self::new()
    }
}

/// Health report snapshot
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct HealthReport {
    pub timestamp_ns: i64,
    pub frames_ingested: u64,
    pub frames_processed: u64,
    pub queue_size: f64,
    pub memory_strategies: f64,
    pub status: String, // "HEALTHY" | "DEGRADED" | "CRITICAL"
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_observability_metrics() {
        let obs = ObservabilityDaemon::new();
        
        obs.inc_frames_ingested();
        obs.inc_frames_ingested();
        obs.inc_frames_processed();
        
        obs.set_queue_size(10.0);
        obs.set_memory_strategies(42.0);
        
        let metrics = obs.gather_metrics();
        assert!(metrics.contains("atmk_frames_ingested_total"));
    }
}
