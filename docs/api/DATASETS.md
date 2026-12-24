# Datasets API

Dataset routes require a valid Supabase access token in `Authorization: Bearer <access_token>`. No application role/permission layer is implemented. Most routes have a 5/minute IP-based rate limit.

The direct backend origin is `http://localhost:8000`. Paths below do not include the optional `/api` Vite proxy prefix.

## Upload dataset

### `POST /projects/{project_id}/datasets`

Uploads a CSV to the Supabase Storage bucket named `datasets`, creates a dataset metadata row, and queues background profiling. This operation is asynchronous for profiling. The handler's `project_id` path parameter is not referenced; the form field `data.id` is used as the stored project id.

**Headers:** `Authorization: Bearer <access_token>`. Send `multipart/form-data`; do not manually set its boundary.

**Path parameter:** `project_id` (string); required by route but **not confirmed to affect processing**.

**Multipart fields:**

| Field | Type | Required | Notes |
|---|---|---:|---|
| `data` | string containing JSON | Yes | Must parse as `UploadDatasets`: `{"filename":"...","id":"..."}` |
| `file` | uploaded file | Yes | Filename must end in `.csv` (case-insensitive) |

`data.filename` and `data.id` are required strings; no additional schema constraints are declared. Uploads must be nonempty and smaller than 15 MiB (a size at or above 15 MiB is rejected). CSV is decoded as UTF-8 with optional BOM and parsed by pandas.

```bash
curl -X POST http://localhost:8000/projects/PROJECT_UUID/datasets \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  -F 'data={"filename":"customers.csv","id":"PROJECT_UUID"}' \
  -F 'file=@customers.csv;type=text/csv'
```

**Success (`200 OK`):**

```json
{
  "success": true,
  "project_id": "PROJECT_UUID",
  "dataset_id": "DATASET_UUID",
  "filename": "customers.csv",
  "file_path": "generated-uuid.csv",
  "file_size_mb": 0.015,
  "row_count": 120,
  "column_count": 4,
  "response": "<Supabase storage upload response>",
  "task_id": "CELERY_TASK_ID",
  "status": "queued"
}
```

The storage `response` is returned directly from Supabase; its exact provider-specific structure is **Not confirmed from implementation**. `row_count` and `column_count` are computed immediately from the parsed CSV; background profiling later persists counts and per-column metadata.

**Errors:** `400` for non-CSV filename, empty file, invalid CSV/encoding; `413` for size >=15 MiB; `409` for duplicate dataset name in a project or duplicate storage path; `422` for malformed/missing multipart data or `data` JSON validation; `401` auth; `429` rate limit; `500` generic upload/database/profiling-queue failure (`{"detail":"Failed to upload dataset."}`). The handler attempts rollback for failures in its guarded operation.

## Get dataset information

### `GET /datasets/{dataset_id}`

Returns basic metadata for a dataset UUID. Authentication is required; rate limit 5/minute.

```bash
curl http://localhost:8000/datasets/DATASET_UUID \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):**

```json
{
  "id": "DATASET_UUID",
  "name": "customers.csv",
  "rows": 120,
  "columns": 4,
  "size": 0.015
}
```

The fields map to database `id`, `name`, `row_count`, `column_count`, and `file_size`. Although the model declares `file_size` as an integer, the upload handler assigns a size in MiB; persisted representation depends on database behavior.

If no dataset is found, the route returns `400` with `{"detail":"No dataset found with this dataset id."}`. The handler does not check dataset ownership.

## Preview first 10 rows

### `GET /datasets/{project_id}/preview`

Downloads a CSV from storage and returns at most its first 10 records as a JSON array of objects. Despite the path variable name, the handler queries `Datasets.id` using this value; it does not query by project id.

```bash
curl http://localhost:8000/datasets/DATASET_UUID/preview \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):** array of records keyed by CSV column names. CSV null values are converted to JSON `null`. Example shape:

```json
[
  {"customer_id":101,"churn":false},
  {"customer_id":102,"churn":true}
]
```

Values depend on CSV contents and pandas type inference. Missing dataset returns `400` with `{"detail":"No dataset found with this dataset id."}`. Storage/download/CSV errors are not translated by this handler and may become `500`. No ownership check is performed.

## Get full dataset

### `GET /project/{project_id}/datasets`

Downloads the dataset and returns records as a JSON array. The implementation searches for a dataset by `Datasets.id == project_id`, not by its associated project id. Despite the route wording, it does not return a collection of datasets.

```bash
curl http://localhost:8000/project/DATASET_UUID/datasets \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):** array of objects based on CSV records. The handler applies a null-replacement mask from `df.head(10)` to the full DataFrame; treatment of rows after the first ten is therefore **Not confirmed from implementation** and should not be assumed to be a reliable full-file serialization.

Missing dataset returns `400` with the same `detail` as the first-10 preview route. Storage/download errors may return `500`; no ownership check is performed. There is no pagination or response-size cap in the handler.

## Get profiled columns

### `GET /datasets/{dataset_id}/columns`

Returns column names from profiling rows for the given dataset id. Authentication is required; rate limit 5/minute.

```bash
curl http://localhost:8000/datasets/DATASET_UUID/columns \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):** JSON array of strings, for example `["customer_id","churn"]`. The query is against `DatasetConfigSchema.dataset_id`; this endpoint does not first verify that the dataset exists. The implementation's result for a dataset with no profiling records depends on SQLAlchemy result truthiness and is **Not confirmed from implementation**.

No ownership check is performed. Auth, validation, and rate-limit errors follow common behavior.

## Delete dataset

### `DELETE /datasets/{dataset_id}`

Removes the dataset file from Supabase Storage, deletes its profiling rows, then deletes and commits the dataset metadata row. Authentication is required; rate limit 5/minute.

```bash
curl -X DELETE http://localhost:8000/datasets/DATASET_UUID \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):**

```json
{
  "message": "Dataset delete successfull.",
  "responce": "<Supabase storage remove response>"
}
```

The provider response key is spelled `responce` in the implementation. Its value is provider-defined. When the dataset is missing, the handler has no explicit return, so FastAPI serializes a `null` response with `200`; this is not a not-found error. Storage failures are not caught here. The handler does not verify ownership.

## Set target column

### `POST /datasets/{dataset_id}/target`

Stores a target-column value on a dataset. The path `dataset_id` is not accepted as a handler argument; the actual dataset id is read from the JSON body.

**Headers:** `Authorization: Bearer <access_token>`, `Content-Type: application/json`.

**Path parameter:** `dataset_id` (string), required in URL but unused by handler.

**Body (`TargetColumn`):**

| Field | Type | Required |
|---|---|---:|
| `dataset_id` | string | Yes |
| `target` | string | Yes |

```bash
curl -X POST http://localhost:8000/datasets/DATASET_UUID/target \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"dataset_id":"DATASET_UUID","target":"churn"}'
```

For an existing dataset and successful commit, the response is `200 OK` with `{"message":"Target column set succesfully."}`. On caught SQLAlchemy `IntegrityError`, it rolls back and returns `200 OK` with `{"message":"Target column set unsuccesfull."}`. If there is no matching dataset, the function has no explicit return and produces `null` with `200`. The implementation does not verify that `target` is a column in the CSV or that the caller owns the dataset.
