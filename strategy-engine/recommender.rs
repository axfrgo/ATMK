use crate::models::{Strategy, RecommendationRequest, RecommendationResponse};
use sqlx::SqlitePool;

pub struct Recommender;

impl Recommender {
    /// Recommends the best strategy for a given task type and context.
    /// Targeted latency: <10ms p99.
    pub async fn recommend(
        pool: &SqlitePool,
        req: &RecommendationRequest,
    ) -> Result<Option<RecommendationResponse>, sqlx::Error> {
        tracing::info!("RECOMMENDER: Scouting strategy for task_type='{}'", req.task_type);
        
        // Count total for context
        let total: (i64,) = sqlx::query_as("SELECT COUNT(*) FROM strategies").fetch_one(pool).await?;
        tracing::info!("RECOMMENDER: Strategies table has {} rows total", total.0);

        let strategy: Option<Strategy> = sqlx::query_as::<_, Strategy>(
            "SELECT * FROM strategies 
             WHERE task_type = ? 
             ORDER BY success_rate DESC, usage_count DESC 
             LIMIT 1"
        )
        .bind(&req.task_type)
        .fetch_optional(pool)
        .await?;

        if let Some(s) = strategy {
            tracing::info!("RECOMMENDER: Found best strategy: id={} name='{}'", s.id, s.name);
            let tool_chain: Vec<String> = serde_json::from_str(&s.tool_chain).unwrap_or_default();
            
            let confidence = (s.success_rate as f64 / 100.0) * (1.0 - (1.0 / (s.usage_count as f64 + 1.0)));

            Ok(Some(RecommendationResponse {
                strategy_id: s.id,
                confidence_score: (confidence * 100.0).round() / 100.0,
                tool_chain,
                rationale: format!(
                    "Based on {} successful executions with {}% success rate.",
                    s.usage_count, s.success_rate
                ),
            }))
        } else {
            tracing::info!("RECOMMENDER: No strategy found matching task_type='{}'", req.task_type);
            Ok(None)
        }
    }
}
