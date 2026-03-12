use actix_web::{web, App, HttpServer, HttpResponse, HttpRequest, middleware, get, post};
use serde::{Deserialize, Serialize};
use parking_lot::RwLock;
use std::collections::HashMap;

mod models;
mod handlers;
mod db;
mod auth_middleware;
mod strategy_engine;
mod recommender;

use models::*;
use handlers::*;
use auth_middleware::Auth;

pub struct AppState {
    pub db: sqlx::SqlitePool,
}

#[actix_web::main]
async fn main() -> std::io::Result<()> {
    tracing_subscriber::fmt()
        .with_max_level(tracing::Level::INFO)
        .init();

    // Initialize database
    let pool = db::init_db().await.expect("Failed to initialize database");
    let state = web::Data::new(AppState {
        db: pool,
    });

    // Demo data disabled for live run
    // No mock data initialization for production mode
    initialize_state(&state);

    println!("Starting ATMK Control API on http://localhost:8080");

    HttpServer::new(move || {
        App::new()
            .app_data(state.clone())
            .wrap(middleware::Logger::default())
            .wrap(
                actix_web::middleware::DefaultHeaders::new()
                    .add(("Access-Control-Allow-Origin", "*"))
                    .add(("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS"))
                    .add(("Access-Control-Allow-Headers", "Content-Type, Authorization"))
            )
            .wrap(Auth)
            // API Routes
            .route("/api/stats", web::get().to(get_stats))
            .route("/api/runs", web::get().to(get_runs))
            .route("/api/strategies", web::get().to(get_strategies))
            .route("/api/strategies/{id}", web::get().to(get_strategy_detail))
            .route("/api/strategies/recommend", web::post().to(recommend_strategy))
            .route("/api/audit", web::get().to(get_audit))
            .route("/api/runs/{id}", web::get().to(get_run_detail))
            // Key management
            .route("/api/keys", web::get().to(list_keys))
            .route("/api/keys", web::post().to(create_key))
            .route("/api/keys/{id}", web::delete().to(revoke_key))
            // Telemetry ingestion
            .route("/api/telemetry/accept", web::post().to(accept_telemetry))
    })
    .bind("0.0.0.0:8080")?
    .run()
    .await
}
fn initialize_state(_state: &web::Data<AppState>) {
    // Potentially load from DB in future
}
