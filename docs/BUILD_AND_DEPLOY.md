# ATMK Project Build & Deployment Guide

## Prerequisites

### Rust Environment
- Rust 1.85+ (for UUID dependencies)
- Cargo 1.85+
- Tokio v1.35+

**Note**: Current setup requires Rust 1.85+. If you have Rust 1.84 or earlier:
```bash
rustup update stable
```

## Building ATMK

### Full Workspace Build
```bash
cd /workspace/atmk
cargo build --workspace --release
```

**Expected Output**:
```
Compiling audit-ledger...
Compiling ingestion-gateway...
Compiling memory-layer...
Compiling core-engine...
Compiling observability-daemon...
Compiling hw-accelerator-interface...
    Finished `release` profile [optimized] target(s) in ~30s
```

### Individual Crate Builds
```bash
# Build just one crate
cargo build --package audit-ledger --release

# Test a specific crate
cargo test --package memory-layer

# Bench a specific crate
cargo bench --package audit-ledger
```

## Running Tests

### Unit Tests
```bash
cargo test --workspace -- --test-threads=1
```

### Integration Tests
```bash
# Run tests with logging
RUST_LOG=debug cargo test --workspace
```

### Python SDK Tests
```bash
cd sdks/python-core
python -m pytest atmk/ -v

cd ../langchain-integration
python -c "from atmk_langchain import ATMKCallback; print('LangChain SDK OK')"
```

## Running the Million-Event Audit

**Note**: Currently excluded from workspace members due to dependency issues. Build as standalone:

```bash
cd audits/million-event-validator
cargo build --release 2>&1 | grep -i error
cargo run --release -- 2>&1
```

**Output**: Generates `audit-report-{timestamp}.json` with cryptographically signed audit claims.

## Deployment Models

### Option 1: On-Premiseself-Hosted
```bash
# Start ingestion gateway on localhost:9090
cargo run --package ingestion-gateway -- --listen 127.0.0.1:9090

# In another terminal, agents connect and stream telemetry
python sdks/python-core/atmk.py \
    --gateway http://localhost:9090 \
    --agent-id my-agent-001 \
    --cohort-id my-fleet
```

### Option 2: Docker Container
```bash
# (future) Build container image
docker build -t atmk:1.0.0 .
docker run -p 9090:9090 atmk:1.0.0
```

### Option 3: Kubernetes Deployment
```yaml
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: atmk-gateway
spec:
  replicas: 3  # Horizontally scalable
  selector:
    matchLabels:
      app: atmk
  template:
    metadata:
      labels:
        app: atmk
    spec:
      containers:
      - name: gateway
        image: atmk:1.0.0
        ports:
        - containerPort: 9090
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "2"
        env:
        - name: RUST_LOG
          value: "info"
        livenessProbe:
          httpGet:
            path: /health
            port: 9090
          initialDelaySeconds: 10
          periodSeconds: 30
---
apiVersion: v1
kind:Service
metadata:
  name: atmk-svc
spec:
  selector:
    app: atmk
  ports:
  - protocol: TCP
    port: 9090
    targetPort: 9090
  type: LoadBalancer
```

## Observability & Monitoring

### Prometheus Metrics Endpoint
```
GET http://localhost:9090/metrics
```

**Key Metrics**:
- `atmk_frames_ingested_total` - Cumulative frames received
- `atmk_consensus_merges_total` - Consensus conflict resolutions
- `atmk_queue_size` - Current frame queue depth
- `atmk_memory_strategies_count` - Indexed strategies in memory
- `atmk_query_latency_ms` - Memory query response time

### Example Grafana Query
```promql
rate(atmk_frames_ingested_total[1m])  # Ingest rate (events/sec)
atmk_queue_size                       # Queue depth
histogram_quantile(0.99, atmk_query_latency_ms) # p99 query latency
```

## Troubleshooting

### Issue: Build fails with "edition2024 is required"
**Solution**: Upgrade Rust to 1.85+
```bash
rustup update stable
```

### Issue: Memory layer panics with "LSH index corruption"
**Solution**: Ensure all frames pass integrity checks before insertion
```rust
if !frame.verify_integrity() {
    return Err("Frame integrity check failed");
}
```

### Issue: Audit report signature doesn't verify
**Solution**: Commit public key to repository; verify ledger_seq is monotonic
```bash
cat audit-report-*.json | jq '.cryptographic_proof.public_key_fingerprint'
```

## Performance Tuning

### For High Throughput (≥50K events/sec)
```rust
// In core-engine/src/lib.rs
const BATCH_SIZE: usize = 1000;  // Increase batch size
const FLUSH_INTERVAL_MS: u64 = 100;  // More aggressive flushing
```

### For Low Latency (<5ms p99)
```rust
// In memory-layer/src/lib.rs
const LSH_BUCKET_COUNT: usize = 65536;  // More LSH buckets
const CONSENSUS_TIMEOUT_MS: u64 = 10;   // Faster consensus
```

## Release Process

### Version Bump
```bash
# Update Cargo.toml version
sed -i 's/version = "1.0.0"/version = "1.0.1"/g' Cargo.toml

# Commit
git add Cargo.toml
git commit -m "chore: bump version to 1.0.1"

# Tag
git tag -a v1.0.1 -m "Release ATMK v1.0.1"
git push origin v1.0.1
```

### GitHub Actions CI/CD (Future)
```yaml
name: ATMK CI/CD
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions-rs/toolchain@v1
        with:
          toolchain: stable
      - run: cargo build --workspace --release
      - run: cargo test --workspace
      - run: cargo audit  # Security scan
```

## Support & Contact

For acquisition inquiries: See [ACQUISITION.md](../acquisition/ACQUISITION.md)  
For technical issues: See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)  
For API reference: See [API.md](./API.md)
