# Training API

## Start a training run

### `POST /projects/{dataset_id}/train`

Creates a `Training` database row and queues a Celery job. The worker loads the dataset from Supabase Storage, trains and evaluates the model, then updates the training row. This endpoint returns the queue acknowledgement immediately; it does not wait for training to finish.

| Property | Value |
|---|---|
| Authentication | Required; `Authorization: Bearer <access_token>` |
| Roles/permissions | No separate role or permission check is implemented |
| Rate limit | 5 requests per minute |
| Content type | `application/json` |

The path parameter is named `dataset_id` although it is nested under `/projects/`. It must be a UUID. The route does not check dataset ownership or confirm that the dataset exists before inserting the training row.

### Body (`TrainRequest`)

| Field | Type | Required | Default | Description |
|---|---|---:|---|---|
| `algorithm` | string | Yes | — | Algorithm key consumed by worker |
| `target` | string | Yes | — | Target column name |
| `task` | string or null | No | `null` | When present, must be `regression` or `classification` |
| `hyperparams` | object or null | No | `null` | Hyperparameter values |
| `test_size` | number | No | `0.2` | Test split fraction; no range constraint is declared at the request schema |
| `preprocessing_config` | object | No | `{}` | Configuration passed to the trainer |

The `algorithm`, target-column, hyperparameter, and preprocessing configuration semantics are validated/used in worker code; the request schema itself does not impose an algorithm enum or a schema on the config object. See project overview/trainer implementation for supported values; values are not repeated here if not confirmed by the endpoint schema and route.

### Example

```bash
curl -X POST 'http://localhost:8000/projects/9a2e6a4d-8cf8-4d5f-a63d-4ebf7f5f2cce/train' \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{
    "algorithm": "linear",
    "target": "churn",
    "task": "classification",
    "hyperparams": {},
    "test_size": 0.2,
    "preprocessing_config": {"columns":[]}
  }'
```

### Success response

**`200 OK`**

```json
{
  "training_id": "4e5d2c0f-70a5-4ea9-beb8-4dd1dd8eb93c",
  "task_id": "c7f18212-5e9c-4a3f-ae91-bd0f8af12d28",
  "status": "queued"
}
```

`training_id` identifies the database row; `task_id` identifies the Celery task; `status` is the immediate response literal and not a subsequently polled value.

### Errors

| Status | Cause |
|---|---|
| `401` | Bearer token invalid or expired; missing required authorization header may be `422` |
| `422` | Path UUID or body validation failure |
| `429` | Rate limit exceeded |
| `500` | Database or Celery enqueue failure |

FastAPI validation errors use `{"detail":[...]}`; no route-specific error envelope is added.

### Workflow and limitations

1. The endpoint inserts a training row, commits, then queues `run_training(training_id=...)`.
2. The worker marks the row `running`, loads the dataset and runs training.
3. Worker completion updates status and metrics to `done`, or sets `failed` and an error message.

No HTTP endpoint currently reads training status or metrics. Clients cannot follow completion using an API route in this repository; a status-read API is **Not implemented**. The worker source also leaves model artifact upload/model-row creation as TODOs. Refer to the database directly for persisted status/metrics.
