# API Endpoints Reference

> A centralized reference for all API endpoints, including HTTP methods, routes, descriptions, authentication requirements, and links to detailed documentation.

## Base URL

```http
/api
```

## Authentication

Most protected endpoints require a Bearer access token.

For details, see [Authentication Documentation](./api/AUTHENTICATION.md).

## Endpoint Summary

### Dataset Endpoints

| Method | Endpoint | Description | Auth | Details |
|---|---|---|---|---|
| POST | `/projects/{project_id}/datasets` | Upload a dataset to a project | Yes | [Details](./api/DATASETS.md) |
| GET | `/datasets/{dataset_id}` | Retrieve dataset information | Yes | [Details](./api/DATASETS.md) |
| GET | `/datasets/{project_id}/preview` | Preview dataset associated with a project | Yes | [Details](./api/DATASETS.md) |
| GET | `/project/{project_id}/datasets` | Retrieve project datasets | Yes | [Details](./api/DATASETS.md) |
| GET | `/datasets/{dataset_id}/columns` | Retrieve dataset columns | Yes | [Details](./api/DATASETS.md) |
| DELETE | `/datasets/{dataset_id}` | Delete a dataset | Yes | [Details](./api/DATASETS.md) |
| POST | `/datasets/{dataset_id}/target` | Set the target column | Yes | [Details](./api/DATASETS.md) |


## Common API Conventions

| Convention | Description |
|---|---|
| Authentication | Bearer token, where required |
| Content Type | `application/json` or endpoint-specific format |
| Rate Limiting | Endpoint-specific limits |
| Error Handling | HTTP status codes and structured error responses |
| API Versioning | [Specify versioning strategy] |

## HTTP Status Codes

| Status | Description |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Successful request with no response body |
| 400 | Bad request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Resource not found |
| 422 | Validation error |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

## Detailed Documentation

- [Authentication](./api/AUTHENTICATION.md)
- [Datasets](./api/DATASETS.md)
- [Projects](./api/PROJECTS.md)

---

**Last Updated:** 04-10-2026 
**Documentation Version:** 1.0