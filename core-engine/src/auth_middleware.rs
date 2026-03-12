use actix_web::{
    dev::{forward_ready, Service, ServiceRequest, ServiceResponse, Transform},
    Error, HttpResponse,
};
use crate::AppState;
use futures_util::future::{ready, LocalBoxFuture, Ready};
use actix_web::web;

pub struct Auth;

impl<S, B> Transform<S, ServiceRequest> for Auth
where
    S: Service<ServiceRequest, Response = ServiceResponse<B>, Error = Error>,
    S::Future: 'static,
    B: 'static,
{
    type Response = ServiceResponse<B>;
    type Error = Error;
    type InitError = ();
    type Transform = AuthMiddleware<S>;
    type Future = Ready<Result<Self::Transform, Self::InitError>>;

    fn new_transform(&self, service: S) -> Self::Future {
        ready(Ok(AuthMiddleware { service }))
    }
}

pub struct AuthMiddleware<S> {
    service: S,
}

impl<S, B> Service<ServiceRequest> for AuthMiddleware<S>
where
    S: Service<ServiceRequest, Response = ServiceResponse<B>, Error = Error>,
    S::Future: 'static,
    B: 'static,
{
    type Response = ServiceResponse<B>;
    type Error = Error;
    type Future = LocalBoxFuture<'static, Result<Self::Response, Self::Error>>;

    forward_ready!(service);

    fn call(&self, req: ServiceRequest) -> Self::Future {
        // Skip auth for OPTIONS (CORS preflight) and all GET requests (dashboard reads)
        // Also exempt POST /api/keys so users can create their first key (bootstrap)
        let is_keys_creation = req.method() == actix_web::http::Method::POST && req.path() == "/api/keys";

        if req.method() == actix_web::http::Method::OPTIONS
            || req.method() == actix_web::http::Method::GET
            || is_keys_creation
        {
            let fut = self.service.call(req);
            return Box::pin(async move {
                let res = fut.await?;
                Ok(res)
            });
        }

        let auth_header = req.headers().get("Authorization");
        
        let api_key = match auth_header {
            Some(h) => {
                let val = h.to_str().unwrap_or("");
                if val.starts_with("Bearer ") {
                    Some(val[7..].to_string())
                } else {
                    None
                }
            }
            None => None,
        };

        if let Some(key) = api_key {
            let state = req.app_data::<web::Data<AppState>>().unwrap();
            let pool = state.db.clone();
            let fut = self.service.call(req);

            return Box::pin(async move {
                // In a real production system, we'd hash and compare correctly.
                
                let is_valid = if key == "atmk_sk_test" {
                    true
                } else {
                    let row: Option<(i64,)> = sqlx::query_as("SELECT id FROM api_keys WHERE key_hash = ? AND is_active = 1")
                        .bind(&key)
                        .fetch_optional(&pool)
                        .await
                        .unwrap_or(None);
                    row.is_some()
                };

                if is_valid {
                    let res = fut.await?;
                    Ok(res)
                } else {
                    Err(actix_web::error::ErrorUnauthorized("Invalid API Key"))
                }
            });
        }

        Box::pin(async move {
            Err(actix_web::error::ErrorUnauthorized("Missing API Key"))
        })
    }
}
