# System Endpoints

The backend origin is `http://localhost:8000` in the repository's Docker Compose port mapping. `GET /` is IP rate-limited; `/health` and FastAPI's generated documentation routes have no route-specific limiter.

## Root

### `GET /`

Returns a simple root status object. No authentication is required. The endpoint is limited to 5 requests per minute per client IP.

```bash
curl http://localhost:8000/
```

**Success (`200 OK`):**

```json
{"status": true}
```

No request parameters or body are used. A rate-limit violation is handled by SlowAPI; the exact error body is **Not confirmed from implementation**.

## Health

### `GET /health`

Returns an application health marker. No authentication is required, and no explicit rate limit is attached.

```bash
curl http://localhost:8000/health
```

**Success (`200 OK`):**

```json
{"status": "OK"}
```

This handler only returns a constant. It does not check database, Redis, Supabase, or worker connectivity; do not treat it as a dependency readiness check.

## Interactive API documentation

FastAPI automatically exposes four unauthenticated GET routes because the app uses the default documentation configuration:

| Method and path | Purpose | Response |
|---|---|---|
| `GET /docs` | Swagger UI | HTML page that loads `/openapi.json` |
| `GET /docs/oauth2-redirect` | OAuth redirect helper for Swagger UI | HTML page |
| `GET /openapi.json` | Generated OpenAPI schema | JSON document describing the registered API |
| `GET /redoc` | ReDoc UI | HTML page that loads `/openapi.json` |

These are framework-generated routes rather than handlers declared in application modules. No authentication dependency or route-specific rate limit is applied. The schema contains the routes registered by FastAPI, but it does not document external Supabase/Celery behavior beyond what can be inferred from request and response schemas.
