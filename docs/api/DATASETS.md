# Datasets API Documentation

## Upload Dataset

**Method:** `POST`

**Endpoint:** `/projects/{project_id}/datasets`

**Description:** Upload a dataset file to a specific project.

**Authentication:** Required

**Rate Limit:** 5 requests per minute

**Content-Type:** `multipart/form-data`

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| project_id | Integer | Yes | Unique ID of the project |

### Query Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| filename | String | Yes | Name of the uploaded dataset |

### Request Body

| Field | Type | Required | Description |
|---|---|---|---|
| file | File (UploadFile) | Yes | Dataset file to upload |

### Example Request

```bash
curl -X POST \
  "https://api.example.com/projects/42/datasets?filename=sales.csv" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@sales.csv"
```

### Responses

**Success:** [Actual success status and response]

**Possible Errors:**

| Status | Description |
|---|---|
| 401 | Authentication required |
| 403 | Insufficient permissions |
| 404 | Project not found |
| 413 | File too large, if size limit is enforced |
| 422 | Invalid request parameters |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

### Business Rules

- The user must be authenticated.
- The dataset is associated with the specified project.
- Maximum 5 requests are allowed per minute under the configured rate limit.

## Get Dataset Information

**Method:** `GET`

**Endpoint:** `/datasets/{dataset_id}`

**Description:** Retrieve information about a specific dataset using its unique ID.

**Authentication:** Required

**Rate Limit:** 5 requests per minute

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| dataset_id | Integer | Yes | Unique identifier of the dataset |

### Query Parameters

None.

### Request Body

None.

### Headers

| Header | Required | Description |
|---|---|---|
| Authorization | Yes | Bearer access token |

### Example Request

```bash
curl -X GET \
  "https://api.example.com/datasets/101" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Responses

**Success Response**

Status: `200 OK` (assuming this is what the implementation returns)

```json
{
  "success": true,
  "message": "Dataset retrieved successfully",
  "data": {
    "id": 101,
    "name": "sales.csv"
  }
}
```

**Possible Error Responses**

| Status | Description |
|---|---|
| 401 | Authentication required |
| 403 | Access denied |
| 404 | Dataset not found |
| 422 | Invalid dataset ID |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

### Business Rules

- The user must be authenticated.
- The dataset is identified by its unique ID.
- Access permissions depend on the actual authorization logic.

## Dataset Preview

**Method:** `GET`

**Endpoint:** `/datasets/{project_id}/preview`

**Description:** Retrieve a preview of the dataset associated with a specific project.

**Authentication:** Required

**Rate Limit:** 5 requests per minute

**Content-Type:** `application/json` (for a typical JSON response; verify implementation)

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| project_id | Integer | Yes | Unique identifier of the project whose dataset preview is requested |

### Query Parameters

None.

### Request Body

None.

### Headers

| Header | Required | Description |
|---|---|---|
| Authorization | Yes | Bearer access token |

### Example Request

```bash
curl -X GET \
  "https://api.example.com/datasets/42/preview" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Success Response

**Status:** `200 OK` (expected; verify implementation)

```json
{
  "success": true,
  "message": "Dataset preview retrieved successfully",
  "data": {
    "columns": ["name", "age", "city"],
    "rows": [
      ["Rahul", 25, "Delhi"],
      ["Aman", 30, "Mumbai"]
    ]
  }
}
```

### Possible Error Responses

| Status | Description |
|---|---|
| 401 | Authentication required |
| 403 | Access denied |
| 404 | Project or dataset not found |
| 422 | Invalid project ID |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

### Business Rules

- The user must be authenticated.
- The project is identified by its unique ID.
- Dataset preview is retrieved for the specified project.
- Access permissions and preview size depend on the actual implementation.

## Get Project Datasets

**Method:** `GET`

**Endpoint:** `/project/{project_id}/datasets`

**Description:** Retrieve the datasets associated with a specific project.

**Authentication:** Required

**Rate Limit:** 5 requests per minute

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| project_id | Integer | Yes | Unique identifier of the project whose datasets are to be retrieved |

### Query Parameters

None.

### Request Body

None.

### Headers

| Header | Required | Description |
|---|---|---|
| Authorization | Yes | Bearer access token |

### Example Request

```bash
curl -X GET \
  "https://api.example.com/project/42/datasets" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Success Response

**Status:** `200 OK` (verify against implementation)

```json
{
  "success": true,
  "message": "Project datasets retrieved successfully",
  "data": [
    {
      "id": 101,
      "filename": "sales.csv",
      "project_id": 42
    },
    {
      "id": 102,
      "filename": "customers.csv",
      "project_id": 42
    }
  ]
}
```

### Possible Error Responses

| Status | Description |
|---|---|
| 401 | Authentication required |
| 403 | Access denied |
| 404 | Project not found |
| 422 | Invalid project ID |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

### Business Rules

- The user must be authenticated.
- The project is identified by its unique ID.
- Datasets associated with the specified project are retrieved.
- Access control depends on the actual authorization logic.

## Get Dataset Columns

**Method:** `GET`

**Endpoint:** `/datasets/{dataset_id}/columns`

**Description:** Retrieve the column names and information of a specific dataset.

**Authentication:** Required

**Rate Limit:** 5 requests per minute

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| dataset_id | Integer | Yes | Unique identifier of the dataset |

### Query Parameters

None.

### Request Body

None.

### Headers

| Header | Required | Description |
|---|---|---|
| Authorization | Yes | Bearer access token |

### Example Request

```bash
curl -X GET \
  "https://api.example.com/datasets/101/columns" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Success Response

**Status:** `200 OK` (verify against implementation)

```json
{
  "success": true,
  "message": "Dataset columns retrieved successfully",
  "data": {
    "columns": [
      "name",
      "age",
      "email",
      "city"
    ]
  }
}
```

### Possible Error Responses

| Status | Description |
|---|---|
| 401 | Authentication required |
| 403 | Access denied |
| 404 | Dataset not found |
| 422 | Invalid dataset ID |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

### Business Rules

- The user must be authenticated.
- The dataset is identified by its unique ID.
- Column information is retrieved for the specified dataset.
- Access permissions depend on the actual authorization logic.

## Delete Dataset

**Method:** `DELETE`

**Endpoint:** `/datasets/{dataset_id}`

**Description:** Delete a specific dataset using its unique ID.

**Authentication:** Required

**Rate Limit:** 5 requests per minute

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| dataset_id | Integer | Yes | Unique identifier of the dataset to be deleted |

### Query Parameters

None.

### Request Body

None.

### Headers

| Header | Required | Description |
|---|---|---|
| Authorization | Yes | Bearer access token |

### Example Request

```bash
curl -X DELETE \
  "https://api.example.com/datasets/101" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Success Response

**Status:** `200 OK` (verify against implementation)

```json
{
  "success": true,
  "message": "Dataset deleted successfully"
}
```

### Possible Error Responses

| Status | Description |
|---|---|
| 401 | Authentication required |
| 403 | Access denied |
| 404 | Dataset not found |
| 422 | Invalid dataset ID |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

### Business Rules

- The user must be authenticated.
- The dataset is identified by its unique ID.
- Only authorized users can delete the dataset.
- Related files and records deletion behavior depends on the implementation.
- Deletion may be permanent or soft deletion, depending on the implementation.

## Set Target Column

**Method:** `POST`

**Endpoint:** `/datasets/{dataset_id}/target`

**Description:** Set the target column for a specific dataset.

**Authentication:** Required

**Rate Limit:** 5 requests per minute

**Content-Type:** `application/json`

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| dataset_id | Integer | Yes | Unique identifier of the dataset |

### Query Parameters

None.

### Request Body

**Model:** `TargetColumn`

```json
{
  "target_column": "churn"
}
```

> Example only. Actual field names and validation rules depend on the `TargetColumn` model.

### Body Parameters

| Field | Type | Required | Description |
|---|---|---|---|
| target_column | String | Verify | Name of the column selected as the target |

### Headers

| Header | Required | Description |
|---|---|---|
| Authorization | Yes | Bearer access token |
| Content-Type | Yes | application/json |

### Example Request

```bash
curl -X POST \
  "https://api.example.com/datasets/101/target" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "target_column": "churn"
  }'
```

### Success Response

**Status:** `200 OK` (verify against implementation)

```json
{
  "success": true,
  "message": "Target column set successfully",
  "data": {}
}
```

### Possible Error Responses

| Status | Description |
|---|---|
| 401 | Authentication required |
| 403 | Access denied |
| 404 | Dataset not found |
| 422 | Invalid request or validation error |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

### Business Rules

- The user must be authenticated.
- The dataset is identified by its unique ID.
- The target column must belong to the specified dataset, if enforced by the implementation.
- Only authorized users can modify the target column, if authorization is enforced.

