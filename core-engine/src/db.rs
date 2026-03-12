use sqlx::{sqlite::SqlitePoolOptions, SqlitePool};
use std::sync::Arc;

pub async fn init_db() -> Result<SqlitePool, sqlx::Error> {
    let database_url = "sqlite:atmk.db";
    
    // Create database file if it doesn't exist
    if !std::path::Path::new("atmk.db").exists() {
        std::fs::File::create("atmk.db").unwrap();
    }

    let pool = SqlitePoolOptions::new()
        .max_connections(5)
        .connect(database_url)
        .await?;

    // Create tables
    sqlx::query(
        "CREATE TABLE IF NOT EXISTS strategies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            parent_strategy_id INTEGER,
            task_type TEXT NOT NULL,
            tool_chain TEXT NOT NULL,
            prompt_signature TEXT NOT NULL,
            reasoning_pattern_hash TEXT NOT NULL,
            success_rate INTEGER DEFAULT 100,
            failure_rate INTEGER DEFAULT 0,
            usage_count INTEGER DEFAULT 0,
            avg_cost REAL DEFAULT 0,
            avg_latency_ms REAL DEFAULT 0,
            environment_context TEXT,
            category TEXT DEFAULT 'general',
            tool_count INTEGER DEFAULT 0,
            trending INTEGER DEFAULT 0,
            first_seen_at TEXT DEFAULT (datetime('now')),
            last_seen_at TEXT DEFAULT (datetime('now')),
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (parent_strategy_id) REFERENCES strategies(id)
        );"
    )
    .execute(&pool)
    .await?;

    sqlx::query("CREATE INDEX IF NOT EXISTS idx_strat_task_type ON strategies(task_type);").execute(&pool).await?;
    sqlx::query("CREATE INDEX IF NOT EXISTS idx_strat_reasoning_hash ON strategies(reasoning_pattern_hash);").execute(&pool).await?;

    sqlx::query(
        "CREATE TABLE IF NOT EXISTS strategy_lineage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_id INTEGER NOT NULL,
            child_id INTEGER NOT NULL,
            delta_type TEXT NOT NULL,
            success_delta REAL DEFAULT 0,
            cost_delta REAL DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (parent_id) REFERENCES strategies(id),
            FOREIGN KEY (child_id) REFERENCES strategies(id)
        );"
    )
    .execute(&pool)
    .await?;

    sqlx::query(
        "CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            outcome TEXT NOT NULL,
            cost REAL DEFAULT 0,
            tokens INTEGER DEFAULT 0,
            tools_count INTEGER DEFAULT 0,
            tools TEXT DEFAULT '',
            duration_ms INTEGER DEFAULT 0,
            strategies_created INTEGER DEFAULT 0,
            strategies_used INTEGER DEFAULT 0,
            strategy_id INTEGER,
            agent_id TEXT NOT NULL,
            project_id TEXT DEFAULT 'default',
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (strategy_id) REFERENCES strategies(id)
        );"
    )
    .execute(&pool)
    .await?;

    sqlx::query(
        "CREATE TABLE IF NOT EXISTS api_keys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key_hash TEXT UNIQUE NOT NULL,
            key_prefix TEXT NOT NULL,
            name TEXT NOT NULL,
            project_id TEXT DEFAULT 'default',
            created_at TEXT DEFAULT (datetime('now')),
            last_used_at TEXT,
            is_active INTEGER DEFAULT 1
        );"
    )
    .execute(&pool)
    .await?;

    sqlx::query(
        "CREATE TABLE IF NOT EXISTS trace_steps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id INTEGER NOT NULL,
            step_index INTEGER NOT NULL,
            step_type TEXT NOT NULL,
            content TEXT NOT NULL,
            tokens INTEGER DEFAULT 0,
            duration_ms INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (run_id) REFERENCES runs(id)
        );"
    )
    .execute(&pool)
    .await?;

    Ok(pool)
}
