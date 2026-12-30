# Models and Predictions API

These endpoints list trained models, retrieve stored scores, rename a model, and make predictions using a saved model artifact. They all require a valid Supabase access token in `Authorization: Bearer <access_token>` and have an IP-based rate limit of 5 requests per minute. No endpoint in this module checks that the authenticated user owns the dataset or model.

The backend paths below do not include the optional `/api` Vite proxy prefix. UUID path and body values are parsed as UUIDs by FastAPI/Pydantic; malformed UUIDs are rejected with `422`.

## List models for a dataset

### `GET /model/{dataset_id}`

Returns database model records whose `dataset_id` matches the path value. Call this after a training run has completed and created its model record.

**Headers:** `Authorization: Bearer <access_token>`.

| Parameter | Location | Type | Required |
|---|---|---|---:|
| `dataset_id` | Path | UUID | Yes |

```bash
curl 'http://localhost:8000/model/9a2e6a4d-8cf8-4d5f-a63d-4ebf7f5f2cce' \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):** When models exist, the service returns a list of serialized `Models` records. Source fields include:

| Field | Type | Meaning |
|---|---|---|
| `id` | UUID | Model row identifier |
| `dataset_id` | UUID or null | Dataset the model is associated with |
| `model_name` | string | Display name |
| `unique_name` | string | Unique model identifier used by other model endpoints and the storage filename |
| `scores` | object | Scores stored on the model row |
| `training_id` | integer | Related training row id |

When there are no model rows, the response is the plain string `"No Model found"` with status `200`, not an empty array or error object.

**Errors:** `401` invalid/missing/expired bearer token (missing required header may be `422`); `422` invalid UUID; `429` rate limit exceeded; database errors may produce `500`. The handler filters by dataset id only and does not check ownership.

## Get model scores

### `GET /model/score/{dataset_id}/{unique_id}`

Retrieves scores from a model row. Both path values are parsed as UUIDs.

**Headers:** `Authorization: Bearer <access_token>`.

| Parameter | Location | Type | Required |
|---|---|---|---:|
| `dataset_id` | Path | UUID | Yes |
| `unique_id` | Path | UUID | Yes |

```bash
curl 'http://localhost:8000/model/score/9a2e6a4d-8cf8-4d5f-a63d-4ebf7f5f2cce/4e5d2c0f-70a5-4ea9-beb8-4dd1dd8eb93c' \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):** If a row is found:

```json
{
  "message": "Data fetch successful",
  "scores": {
    "train": {},
    "test": {}
  }
}
```

The `scores` object is returned from the model record's JSONB field; its keys depend on training metrics.

When no row matches, the service returns `{"message":"No data found"}` with status `200`.

**Implementation caveat:** the SQL filter is written with Python `and` between SQLAlchemy comparisons instead of SQLAlchemy's conjunction operator. Therefore, whether the query reliably matches both `dataset_id` and `unique_name` is **Not confirmed from implementation**. No ownership check is made.

**Errors:** `401`, `422` for malformed UUIDs, `429`, or database errors (`500`).

## Change model name

### `POST /model/change-name`

Changes a model's display name. The model record is located using dataset id and unique id from the JSON body.

**Headers:** `Authorization: Bearer <access_token>`, `Content-Type: application/json`.

**Body (`ChangeModelName`):**

| Field | Type | Required | Constraints |
|---|---|---:|---|
| `dataset_id` | UUID | Yes | Must be a valid UUID |
| `unique_id` | UUID | Yes | Must be a valid UUID |
| `name` | string | Yes | No length or empty-string constraint is declared |

```bash
curl -X POST http://localhost:8000/model/change-name \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{
    "dataset_id": "9a2e6a4d-8cf8-4d5f-a63d-4ebf7f5f2cce",
    "unique_id": "4e5d2c0f-70a5-4ea9-beb8-4dd1dd8eb93c",
    "name": "Churn model v2"
  }'
```

**Success (`200 OK`):** On update, `{"message":"Model name change successfull"}`. If the record is not found, `{"message":"No data found"}`.

If the service catches an exception while querying or committing, it rolls back and returns `{"message":"unable to set model name"}` with `200`; the exception is not propagated. This service query also uses Python `and` between SQLAlchemy conditions, and matching both identifiers is **Not confirmed from implementation**. No ownership check is made.

**Errors:** `401`, `422` for invalid/missing body fields, and `429`. Database exceptions caught by the service are represented by the success-status message above.

## Make a prediction

### `POST /model/pridict`

Loads a saved model artifact from the private Supabase `models` bucket and runs `predict` on one input record. The route spelling is `pridict` in source; clients must use this exact path.

**Headers:** `Authorization: Bearer <access_token>`, `Content-Type: application/json`.

**Body (`NewPrediction`):**

| Field | Type | Required | Constraints |
|---|---|---:|---|
| `dataset_id` | UUID | Yes | Used as the first storage path component |
| `unique_id` | UUID | Yes | Used as the artifact filename stem |
| `input_data` | object | Yes | One record represented as column-name/value pairs; field-level validation is not declared |

The stored artifact path is `{dataset_id}/{unique_id}.pkl`. Its storage bucket is `models`; the service downloads and deserializes the artifact with `joblib`, then passes `pandas.DataFrame([input_data])` to the model's `predict` method. Input keys and value types must match what the saved model expects; the API does not validate them itself.

```bash
curl -X POST http://localhost:8000/model/pridict \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{
    "dataset_id": "9a2e6a4d-8cf8-4d5f-a63d-4ebf7f5f2cce",
    "unique_id": "4e5d2c0f-70a5-4ea9-beb8-4dd1dd8eb93c",
    "input_data": {
      "age": 42,
      "monthly_charges": 89.5
    }
  }'
```

**Success (`200 OK`):**

```json
{
  "prediction": ["predicted value"]
}
```

`prediction` is `model.predict(...).tolist()`, normally a one-element array serialized as a JSON list. The value/type depends on the loaded model and its target.

**Errors:** `401`, `422` for invalid request UUIDs or missing fields, and `429`. Storage download, artifact deserialization, invalid feature input, and prediction exceptions are not caught by the route or service, so their exact HTTP response bodies/statuses are **Not confirmed from implementation**. The handler does not check that the authenticated user owns the dataset or artifact.
