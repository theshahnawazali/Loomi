# Projects API

All project routes require a valid Supabase access token in `Authorization: Bearer <access_token>`. No application roles are defined. Project handlers derive a user id from the authenticated Supabase user and use SQLAlchemy to read or write `projects` rows.

The direct backend origin is `http://localhost:8000`. Endpoint paths do not include the frontend proxy's optional `/api` prefix.

## Create project

### `POST /projects`

Creates a project for the authenticated user. Rate limit: 5/minute.

**Headers:** `Authorization: Bearer <access_token>`, `Content-Type: application/json`.

**Body (`ProjectDeatils`):**

| Field | Type | Required | Notes |
|---|---|---:|---|
| `projectName` | string | Yes | Trimmed before save; whitespace-only names are rejected |
| `description` | string or null | No | Defaults to `null` in the schema, but handler calls `.strip()` on it. Send a string (including `""`) to avoid a `500` |

```bash
curl -X POST http://localhost:8000/projects \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"projectName":"Customer Churn","description":"Experiments for churn prediction"}'
```

**Success (`200 OK`):**

```json
{"success":true,"project_id":"7b2b1d08-26ee-42bc-92e9-39d57a6df2f0"}
```

`project_id` is the UUID generated for the new project.

**Errors:** `400` if the trimmed name is empty; `409` if the database unique constraint detects an existing project with the same user and name (`{"detail":"Project with this name aleready exist."}`); `401` invalid bearer token; `422` schema validation; `429` rate limit. Database and dependency failures may return `500`.

## List projects

### `GET /projects`

Returns project rows whose `user_id` equals the authenticated user's ID. Use this to populate a project list. Rate limit: 5/minute.

**Headers:** `Authorization: Bearer <access_token>`. No query, body, or pagination parameters.

```bash
curl http://localhost:8000/projects \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):** When rows are returned, the response is a JSON array of serialized SQLAlchemy `Projects` objects, with fields corresponding to `id`, `user_id`, `project_name`, `description`, `created_at`, and `updated_at`. When there are no rows, service code returns:

```json
{"message":"No projects are available at the moment. Please create a project to get started."}
```

There is no stable envelope shared between empty and non-empty results.

**Errors:** `401`, `429`, or database errors. No custom not-found status is used for an empty list.

## Get project

### `GET /projects/{project_id}`

Requests one project by path id. Rate limit: 5/minute.

**Headers:** `Authorization: Bearer <access_token>`.

| Path parameter | Type | Required |
|---|---|---:|
| `project_id` | string (database UUID) | Yes |

```bash
curl http://localhost:8000/projects/7b2b1d08-26ee-42bc-92e9-39d57a6df2f0 \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Response:** A matching row is returned as a serialized project object; if no row matches, the service returns `{"message":"No project available."}` with HTTP `200`. The implementation constructs its SQL filter with Python `and` between expressions rather than SQLAlchemy `and_`; whether both id and owner conditions are applied as intended is **Not confirmed from implementation**.

**Errors:** `401`, `429`, `422` for malformed routing input only if rejected by downstream parsing, or database errors.

## Update project name

### Declared route: `PATCH /projects/{id}/name`

The route decorator uses `{id}`, but the handler argument is named `project_id`. In FastAPI, `project_id` is consequently a required query parameter; the `id` path segment is not used by the handler. A usable request must provide both the path segment and query parameter. Application startup/route compatibility for this mismatch is **Not confirmed from implementation**.

The handler also requires `name` as a query parameter (not a JSON body). Rate limit: 5/minute.

**Headers:** `Authorization: Bearer <access_token>`.

| Parameter | Location | Type | Required |
|---|---|---|---:|
| `id` | path | string | Yes |
| `project_id` | query | string | Yes |
| `name` | query | string | Yes |

```bash
curl -X PATCH 'http://localhost:8000/projects/7b2b1d08-26ee-42bc-92e9-39d57a6df2f0/name?project_id=7b2b1d08-26ee-42bc-92e9-39d57a6df2f0&name=Customer%20Churn%20V2' \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):** `{"message":"Name change successfull"}`.

**Other behavior:** the service attempts to reject duplicate names with `ValueError("Project name already exists")`, which is not translated to an HTTP error by the route. A missing project can trigger an attribute error during the duplicate-name check before the service checks whether the project exists. Exact resulting error response is **Not confirmed from implementation**. Rate limit and authentication failures follow common behavior.

## Update project description

### Declared route: `PATCH /projects/{id}/description`

Like the name route, the decorator's `{id}` does not correspond to the required handler parameter `project_id`; `project_id` is a query parameter and the path id is unused. Compatibility at application startup is **Not confirmed from implementation**.

`description` is also a required query parameter. The handler trims it before saving. Rate limit: 5/minute.

**Headers:** `Authorization: Bearer <access_token>`.

| Parameter | Location | Type | Required |
|---|---|---|---:|
| `id` | path | string | Yes |
| `project_id` | query | string | Yes |
| `description` | query | string | Yes |

```bash
curl -X PATCH 'http://localhost:8000/projects/7b2b1d08-26ee-42bc-92e9-39d57a6df2f0/description?project_id=7b2b1d08-26ee-42bc-92e9-39d57a6df2f0&description=Updated%20experiment%20notes' \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):** `{"message":"Description change successfull"}`. If the service does not find a project, it returns `{"message":"No project available."}` with `200`.

## Delete project

### `DELETE /projects/{project_id}`

Deletes a matching project row. The route passes the authenticated user id and project id to the service; related database cascade behavior is not established by this handler. Rate limit: 5/minute.

**Headers:** `Authorization: Bearer <access_token>`. No body or query parameters.

```bash
curl -X DELETE http://localhost:8000/projects/7b2b1d08-26ee-42bc-92e9-39d57a6df2f0 \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):**

```json
{"message":"Project delete successfull."}
```

If no row is found, the service returns `{"message":"Project Not found"}` with `200`. The query is built with a Python `and` between SQLAlchemy expressions, so owner filtering is **Not confirmed from implementation**. Do not rely on an access-control guarantee from this behavior without correcting and verifying the implementation.
