# ATMK Development Guidelines

## Project Overview
ATMK (Agent Telemetry Memory Kernel) is a production-grade Rust system with Python SDKs, designed for rapid acquisition by major AI companies. The codebase follows a modular kernel architecture with 6 independent crates, forensic-grade audit infrastructure, and acquisition-ready documentation.

## Architecture Principles

### Modular Kernel Design
- Each crate has a single, well-defined responsibility
- Clean interface boundaries between modules
- Independent testing and auditing
- No cross-dependencies that violate layered architecture

### Forensic Verifiability
- All system claims backed by reproducible Million-Event audit
- Cryptographic signing (SHA-256 frames, ECC-P256 ledger signatures)
- Bit-identical replay capability for all 1M test events
- Audit reports are self-contained JSON artifacts with cryptographic proof

### Acquisition-Ready Packaging
- Code structured for M&A due diligence from day 1
- Clean commit history, no experimental branches in main
- Formal documentation (whitepaper, acquisition deck, target profiles)
- Hardware-software co-design hooks (FPGA/ASIC stubs, no locks)

## Code Organization

```
atmk/
├── crates/                          # Rust kernel (6 modules)
│   ├── ingestion-gateway/           # Async telemetry ingestion
│   ├── core-engine/                 # Frame orchestration
│   ├── memory-layer/                # LSH indexing, consensus
│   ├── audit-ledger/                # Immutable log, signatures
│   ├── observability-daemon/        # Metrics, alerting
│   └── hw-accelerator-interface/    # FPGA/ASIC hooks
├── sdks/                            # Python framework integrations
│   ├── python-core/                 # Core ATMK SDK
│   ├── langchain-integration/       # LangChain callback
│   ├── crewai-integration/          # CrewAI telemetry proxy
│   └── autogen-integration/         # AutoGen message interceptor
├── audits/                          # Million-Event validation harness
│   └── million-event-validator/     # Dual-genre test suite
└── docs/                            # Acquisition artifacts
    ├── acquisition/                 # Deal memos, target profiles
    ├── WHITEPAPER.md                # Full technical specification
    ├── API.md                       # Module interfaces
    └── AUDIT_PROTOCOL.md            # Test methodology
```

## Development Workflow

### Before Writing Code
1. Check this file for architectural constraints
2. Read the relevant module's README (if exists)
3. Verify the feature doesn't violate forensic audit guarantees
4. Plan for cryptographic integrity checks (hashing, signing)

### While Coding
- **Concurrency**: Use tokio async; avoid blocking. Use parking_lot for sync.
- **Cryptography**: All telemetry frames must be hashable and signable. No plaintext secrets in logs.
- **Testing**: Every public API must have unit tests and contribute to Million-Event test suite.
- **Tracing**: Use `tracing` crate for all instrumentation. All operations must be observable.
- **Error Handling**: Use `anyhow` + `thiserror`. Errors must be recoverable or audit-logged.

### Iteration Cycle (Typical Feature)
1. Write test first (TDD for acquisition code)
2. Implement feature with cryptographic auditing
3. Add to Million-Event test suite
4. Run full audit: `cargo run --release -p million-event-validator`
5. Commit with message: "feat: [crate] add X, audit pass ≥20:1 dedup"

## Module Boundaries (Non-Negotiable)

### ingestion-gateway
- **Responsibility**: Accept raw telemetry, validate schema, rate-limit
- **Inputs**: Raw JSON/Protobuf frames from agents
- **Outputs**: Validated frames to core-engine
- **No Logic**: Consensus, indexing, or signing happens downstream

### core-engine
- **Responsibility**: Marshal frames, orchestrate modules, enforce sequencing
- **Role**: Conductor between gateway, memory, and audit layers
- **No State**: All state lives in memory-layer or audit-ledger

### memory-layer
- **Responsibility**: Strategy extraction, LSH indexing, consensus deduplication
- **Algorithms**: Vector-weighted BFT for merge conflicts, exponential moving average for success tracking
- **Interface**: Query(goal_embedding) → [strategies], Merge(strategy_A, strategy_B) → canonical

### audit-ledger
- **Responsibility**: Immutable log, Merkle tree proofs, cryptographic signing
- **Guarantees**: Append-only, bit-identical replay, zero data loss
- **Output**: Signed JSON audit report with hardware fingerprint

### observability-daemon
- **Responsibility**: Collect metrics, stream telemetry, alerting
- **Prometheus**: Expose ingestion rate, memory size, consensus conflicts, dedup ratio
- **No State Management**: Reads from other layers; doesn't modify shared state

### hw-accelerator-interface
- **Responsibility**: Stubs for FPGA/ASIC integration (no actual acceleration in v1.0)
- **Role**: Define interfaces that hardware team will implement in v2.0
- **Fallback**: All stubs have software implementations; system runs at full performance without hardware

## Acquisition Artifacts (Mandatory for v1.0)

### Before Tagging v1.0.0
- [ ] Million-Event audit report generated, signed, committed
- [ ] Whitepaper finalized (technical spec, patents, blockchain-free design)
- [ ] Acquisition deck (1-page per buyer: NVIDIA, OpenAI, Anthropic, Google, Apple, Microsoft)
- [ ] API reference complete with example usage
- [ ] All tests passing; audit reproducible on CI/CD
- [ ] No secrets, keys, or credentials in repository

## Testing Requirements

### Unit Tests
Every public function must have at least one test. Tests must:
- Be deterministic (no random seeds without fixed seeding)
- Complete in < 5 seconds
- Not depend on external services
- Contribute metrics to Million-Event suite

### Integration Tests
- LangChain integration: at least one end-to-end flow
- CrewAI integration: at least one end-to-end flow
- AutoGen integration: at least one end-to-end flow

### Audit Tests (Million-Event)
- **Chaos Pass**: 500K malformed/adversarial events
  - Acceptance: ≥99.9% rejection accuracy, zero ledger corruption
- **Production Pass**: 500K clean, realistic agent traces
  - Acceptance: ≥20:1 dedup ratio, consensus τ ≥ 0.92, replay hash match

## Coding Standards

### Naming
- Crates: `kebab-case`
- Modules: `snake_case`
- Types: `PascalCase`
- Constants: `SCREAMING_SNAKE_CASE`
- Feature flags: descriptive, e.g., `fpga-acceleration`, `hardware-mock`

### Cryptography
- **Hashing**: SHA-256 only (no MD5, SHA-1)
- **Signatures**: ECDSA with P-256 curve (ECC_P256_Sig)
- **Key Management**: All keys must support serialization/deserialization for audit trail

### Performance
- **Ingestion**: ≥10K events/sec (single CPU core)
- **Memory Queries**: <10 ms p99 on 10K strategies
- **Compression**: ≤200 bytes median post-codec for a typical ATF
- **Audit Run**: 1M events → report in < 2 minutes

## Debugging Tips

### Run a Single Crate
```bash
cargo test --package core-engine
cargo build --package memory-layer --release
```

### Run with Tracing
```bash
RUST_LOG=debug cargo run --package core-engine
```

### Generate Audit Report
```bash
cargo run --release --package million-event-validator -- --output audit-v1-0.json
```

## Acquisition Checklist

Before filing patent applications or reaching out to acquirers:

- [ ] All 6 crates implemented and integrated
- [ ] Million-Event audit passes both Chaos and Production genres
- [ ] Audit report is cryptographically signed and reproducible
- [ ] Python SDKs all working (LangChain, CrewAI, AutoGen)
- [ ] FPGA/ASIC hooks defined and documented (no actual hardware required for v1.0)
- [ ] Whitepaper and acquisition memo finalized
- [ ] No security vulnerabilities (audit with `cargo-audit`)
- [ ] Repository is clean, no experimental features in main

## Common Tasks

### Add a New Protobuf Message
1. Edit `crate_name/proto/messages.proto`
2. Run `cargo build` (prost-build handles compilation)
3. Update corresponding Rust types

### Add a Consensus Rule
1. Edit `memory-layer/src/consensus.rs`
2. Add logic to `VectorWeightedBFT::merge()`
3. Write test covering edge case
4. Run Million-Event audit to ensure no regressions

### Tune Compression Ratio
1. Edit `audit-ledger/src/compression.rs`
2. Run Million-Event audit with `--measure-compression`
3. Target: ≤200 bytes median, ≤500 bytes p99

## Questions?

This file is the source of truth for development. If something is ambiguous, this file doesn't cover it, or there's a conflict between a crate's README and this file, **this file wins** until updated.

---

**Last Updated**: 2026-03-11  
**Maintainer**: ATMK Contributors
