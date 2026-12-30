# Loomi API Documentation

This directory documents the HTTP API implemented by the Loomi FastAPI backend.

## Base URL

- Direct backend: `http://localhost:8000` in the default Docker setup.
- Frontend proxy: `/api` through Vite. Vite strips `/api` before forwarding to FastAPI.
- Interactive API schema and UI: `/openapi.json` and `/docs`.

The endpoint paths in this guide are backend paths; they do not include `/api`.

## Guides

- [Endpoint index](./ENDPOINTS.md)
- [Authentication](./api/AUTHENTICATION.md)
- [Projects](./api/PROJECTS.md)
- [Datasets](./api/DATASETS.md)
- [Training](./api/TRAINING.md)
- [Models and predictions](./api/MODELS.md)
- [Architecture overview](./overview.md)

## Common conventions

- Protected endpoints require `Authorization: Bearer <access_token>`. Tokens are validated through Supabase Auth.
- JSON request bodies use `Content-Type: application/json`; CSV upload uses `multipart/form-data`.
- FastAPI request validation errors normally return HTTP `422` with a `detail` array.
- Custom `AppExceptions` return `{"success": false, "message": "..."}`.
- Most endpoints have an IP-based limit of 5 requests per minute; `GET /auth/logout` is limited to 2 per minute. `POST /auth/update-password` and `GET /health` do not declare a route-specific limit.
- Details not established by the implementation are marked **Not confirmed from implementation**.
