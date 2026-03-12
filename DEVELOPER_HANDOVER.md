# ATMK Developer & Engineering Handover

## System Architecture

### Backend: Rust (Actix-web)
The backend is designed for speed and safety.
- **`models.rs`**: Defines the shared schema for telemetry, traces, and strategies.
- **`handlers.rs`**: High-performance endpoints for telemetry ingestion and data retrieval.
- **`auth_middleware.rs`**: Intercepts requests for API key verification.

### Database: SQLite (SQLx)
We use SQLx for compile-time verified queries.
- Schema located in `src/db.rs`.
- Key tables: `runs`, `strategies`, `trace_steps`, `api_keys`.

### Frontend: Next.js + React Query
A modern, glassmorphic dashboard focused on observability.
- **State Management**: React Query handles all server-side synchronization and caching.
- **Design System**: Vanilla CSS with a core design system in `layout.css`.

### SDK: Python
A professional-grade instrumentation library.
- `ATMKClient`: Handles retries and background trace buffering.
- `patch_openai()`: Provides zero-code auto-instrumentation.
- `EvalSuite`: Implements a flexible assertion DSL for quality testing.

## Deployment Guide

### Local Development
1. **Backend**: `cd control-hub/api && cargo run`
2. **Frontend**: `cd control-hub && npm run dev`

### Production Considerations
- **Storage**: The SQLite database file (`atmk.db`) should be mounted on persistent storage.
- **Authentication**: Ensure `atmk_sk_test` is removed or rotated in production environments.
- **Scaling**: For high-volume telemetry (>10k agents), consider migrating the `sqlx` driver to PostgreSQL (minimal code changes required due to SQLx abstraction).

## Future Roadmap
1. **Multi-tenancy**: Adding `org_id` to the schema for SaaS partitioning.
2. **Dashboard Polish**: Real-time WebSocket updates for the live agent trace view.
3. **Advanced Evals**: Integration with LLM-as-a-judge for complex reasoning assertions.
