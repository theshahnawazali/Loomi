# API Endpoint Reference

These are the HTTP routes registered by `backend/app/main.py` and its routers. Paths are relative to the backend origin and do not include the frontend's optional `/api` proxy prefix.

## System

| Method | Path | Auth | Limit | Details |
|---|---|---:|---|---|
| GET | `/` | No | 5/minute | [System endpoints](./api/SYSTEM.md#root) |
| GET | `/health` | No | None declared | [System endpoints](./api/SYSTEM.md#health) |
| GET | `/docs` | No | None declared | [System endpoints](./api/SYSTEM.md#interactive-api-documentation) |
| GET | `/docs/oauth2-redirect` | No | None declared | [System endpoints](./api/SYSTEM.md#interactive-api-documentation) |
| GET | `/openapi.json` | No | None declared | [System endpoints](./api/SYSTEM.md#interactive-api-documentation) |
| GET | `/redoc` | No | None declared | [System endpoints](./api/SYSTEM.md#interactive-api-documentation) |

## Authentication

| Method | Path | Auth | Limit | Details |
|---|---|---:|---|---|
| POST | `/auth/signup` | No | 5/minute | [Authentication](./api/AUTHENTICATION.md#sign-up) |
| POST | `/auth/login` | No | 5/minute | [Authentication](./api/AUTHENTICATION.md#login) |
| POST | `/auth/refresh` | Yes | 5/minute | [Authentication](./api/AUTHENTICATION.md#refresh-session) |
| GET | `/auth/logout` | Yes | 2/minute | [Authentication](./api/AUTHENTICATION.md#logout) |
| GET | `/auth/me` | Yes | 5/minute | [Authentication](./api/AUTHENTICATION.md#get-current-user) |
| PATCH | `/auth/me` | Yes | 5/minute | [Authentication](./api/AUTHENTICATION.md#update-current-user) |
| POST | `/auth/update-password` | Yes | None declared | [Authentication](./api/AUTHENTICATION.md#update-password) |

## Projects

| Method | Path | Auth | Limit | Details |
|---|---|---:|---|---|
| POST | `/projects` | Yes | 5/minute | [Projects](./api/PROJECTS.md#create-project) |
| GET | `/projects` | Yes | 5/minute | [Projects](./api/PROJECTS.md#list-projects) |
| GET | `/projects/{project_id}` | Yes | 5/minute | [Projects](./api/PROJECTS.md#get-project) |
| PATCH | `/projects/{id}/name` | Yes | 5/minute | [Projects](./api/PROJECTS.md#update-project-name) |
| PATCH | `/projects/{id}/description` | Yes | 5/minute | [Projects](./api/PROJECTS.md#update-project-description) |
| DELETE | `/projects/{project_id}` | Yes | 5/minute | [Projects](./api/PROJECTS.md#delete-project) |

**Implementation note:** the two project update route templates contain `{id}`, but their handler arguments are named `project_id` and have no default. FastAPI's actual route registration/parameter validation should be treated as authoritative; whether these endpoints initialize successfully is **not confirmed from implementation without running the application**.

## Datasets

| Method | Path | Auth | Limit | Details |
|---|---|---:|---|---|
| POST | `/projects/{project_id}/datasets` | Yes | 5/minute | [Datasets](./api/DATASETS.md#upload-dataset) |
| GET | `/datasets/{dataset_id}` | Yes | 5/minute | [Datasets](./api/DATASETS.md#get-dataset-information) |
| GET | `/datasets/{project_id}/preview` | Yes | 5/minute | [Datasets](./api/DATASETS.md#preview-first-10-rows) |
| GET | `/project/{project_id}/datasets` | Yes | 5/minute | [Datasets](./api/DATASETS.md#get-full-dataset) |
| GET | `/datasets/{dataset_id}/columns` | Yes | 5/minute | [Datasets](./api/DATASETS.md#get-profiled-columns) |
| DELETE | `/datasets/{dataset_id}` | Yes | 5/minute | [Datasets](./api/DATASETS.md#delete-dataset) |
| POST | `/datasets/{dataset_id}/target` | Yes | 5/minute | [Datasets](./api/DATASETS.md#set-target-column) |

The path variables called `project_id` in the preview and full-dataset paths are queried against `Datasets.id` by the handlers, not against `Datasets.project_id`.

## Training

| Method | Path | Auth | Limit | Details |
|---|---|---:|---|---|
| POST | `/projects/{dataset_id}/train` | Yes | 5/minute | [Training](./api/TRAINING.md#start-a-training-run) |

## Models and predictions

| Method | Path | Auth | Limit | Details |
|---|---|---:|---|---|
| GET | `/model/{dataset_id}` | Yes | 5/minute | [Models](./api/MODELS.md#list-models-for-a-dataset) |
| GET | `/model/score/{dataset_id}/{unique_id}` | Yes | 5/minute | [Models](./api/MODELS.md#get-model-scores) |
| POST | `/model/change-name` | Yes | 5/minute | [Models](./api/MODELS.md#change-model-name) |
| POST | `/model/pridict` | Yes | 5/minute | [Models](./api/MODELS.md#make-a-prediction) |

## Inventory

**31 HTTP routes** are documented: 27 application route declarations (2 system, 7 authentication, 6 project, 7 dataset, 1 training, and 4 model routes) plus FastAPI's 4 automatically generated OpenAPI/interactive-documentation routes (`/docs`, `/docs/oauth2-redirect`, `/openapi.json`, and `/redoc`). Application startup behavior for the project name/description routes is flagged above.
