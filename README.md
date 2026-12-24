# Loomi

Loomi is a **no-code AutoML platform**. A user uploads a CSV, Loomi profiles every column, the user chooses how each column should be cleaned and encoded, picks an algorithm, and Loomi trains, evaluates and stores the model, all without writing code.

> **Status:** backend only. The frontend is not part of this repository yet.

---

## Table of contents

1. [Features](#features)
2. [Tech stack](#tech-stack)
3. [Architecture](#architecture)
4. [How a training run works](#how-a-training-run-works)
5. [Supported Algorithms](#supported-algorithms)
6. [Project structure](#project-structure)
7. [Getting started](#getting-started)
8. [Configuration](#configuration)
9. [Database schema](#database-schema)
10. [Training in detail](#training-in-detail)
11. [Design decisions](#design-decisions)
12. [Roadmap](#roadmap)
13. [Troubleshooting](#troubleshooting)
14. [API documentation](#api-documentation)

---

## Features

- **Authentication** with Supabase Auth. Every project belongs to a user.
- **Projects**: create, edit and delete projects (name and description).
- **Dataset upload**: CSV files are stored in Supabase Storage. A project currently holds **one** dataset. Dataset endpoints are rate limited to **5 requests per minute**.
- **Automatic profiling**: for every column Loomi records the data type, missing value count, unique count and basic statistics, and whether the column looks categorical.
- **Per-column preprocessing**: the user chooses an imputation strategy and an encoding strategy for each column.
- **Asynchronous training**: training runs in a Celery worker, so the API answers immediately and the client polls for the status.
- **Multiple algorithms**: linear / logistic regression, random forest and SVM, for both regression and classification.
- **Honest evaluation**: every training run reports metrics on both the training set and the held-out test set, so overfitting is visible.
- **Reproducible runs**: each training stores a snapshot of the exact preprocessing configuration, hyperparameters, split size and random seed it used.

## Tech stack

| Area | Technology |
|---|---|
| API | FastAPI |
| Background jobs | Celery with Redis as broker |
| Database | PostgreSQL (SQLAlchemy 2.0 ORM, JSONB columns) |
| Migrations | Alembic |
| Auth and file storage | Supabase Auth and Supabase Storage |
| Machine learning | scikit-learn, pandas, joblib |
| Validation | Pydantic |
| Packaging | Docker and Docker Compose |

## Architecture

```mermaid
flowchart LR
    Client[Client] --> API[FastAPI]
    API --> DB[(PostgreSQL)]
    API --> Redis[(Redis)]
    API --> Storage[(Supabase Storage)]
    Redis --> Worker[Celery worker]
    Worker --> DB
    Worker --> Storage
```

- The **API** validates requests, writes rows and queues work. It never trains a model itself.
- The **worker** loads the dataset, builds the preprocessing pipeline, trains and evaluates the model, and writes the result back to the database.
- **PostgreSQL** stores metadata only. Datasets and model files live in Supabase Storage, and the database keeps just their paths.

## How a training run works

```
POST train  ->  "queued" row  ->  instant response  ->  Celery worker  ->  "done" / "failed"
Client polls the training row until the status is final.
```

1. The API validates the request and creates a `training` row with status `queued`, then queues the Celery task with the training id (as a string).
2. The worker opens its **own** database session, marks the row `running` and stores the Celery task id.
3. The dataset is downloaded from Supabase Storage into a pandas DataFrame.
4. The preprocessing configuration is read from the training row (the snapshot taken at request time).
5. The `Trainer`:
   1. validates the data (target column exists, dataset is not empty),
   2. detects the task (regression or classification) if the request did not specify it,
   3. splits the data into train and test sets,
   4. fits the preprocessing pipeline on the **train set only** and applies it to both sets,
   5. builds the model from the registry and fits it,
   6. evaluates on train and test.
6. Metrics, row counts and the final status are written to the `training` row. If anything fails, the status becomes `failed` and the reason is stored in `error_message`.

## Supported Algorithms

Pass the `key` as the model name in the training request. Hyperparameters are validated against a per-model config, and unknown fields are rejected.

| Key | Regression | Classification |
|---|---|---|
| `linear` | LinearRegression | LogisticRegression |
| `ridge` | Ridge | RidgeClassifier |
| `ridge-cv` | RidgeCV | RidgeClassifierCV |
| `lasso` | Lasso | – |
| `lasso-cv` | LassoCV | – |
| `elastic-net` | ElasticNet | – |
| `elastic-net-cv` | ElasticNetCV | – |
| `logistic` | – | LogisticRegression |
| `logistic-cv` | – | LogisticRegressionCV |
| `decision-tree` | DecisionTreeRegressor | DecisionTreeClassifier |
| `random-forest` | RandomForestRegressor | RandomForestClassifier |
| `gradient-boosting` | GradientBoostingRegressor | GradientBoostingClassifier |
| `svm` | SVR | SVC |
| `knn` | KNeighborsRegressor | KNeighborsClassifier |
| `naive-bayes` | – | GaussianNB |

A dash (–) means the algorithm does not support that task.

## Project structure

```
app/
├── routes/                    # FastAPI routers (projects, datasets, profiling, training, ...)
├── models/                    # SQLAlchemy ORM models
├── database/
│   ├── connection.py          # DB session helpers
│   └── celery_app.py          # Celery application
├── tasks/
│   └── run_training.py        # Celery task that orchestrates a training run
├── ml/
│   ├── handler.py             # load_dataset(): Supabase Storage -> DataFrame
│   ├── trainer.py             # Trainer: split, preprocess, fit, evaluate
│   ├── evaluation.py          # Evaluator: metrics for train and test
│   └── models/
│       ├── registry.py        # MODEL_REGISTRY: algorithm -> task -> sklearn class
│       ├── config.py          # MODEL_CONFIGS: Pydantic validation of hyperparameters
│       └── factory.py         # get_model(): validate params and build the estimator
└── preprocessing/
    ├── engine/
    │   ├── preprocessor.py    # Public class: fit_transform, transform, save, load
    │   ├── pipeline_builder.py# Builds one sklearn ColumnTransformer from the config
    │   └── validator.py       # Rejects invalid configurations before training
    ├── handlers.py            # Turns a column's chosen strategy into a sklearn step
    ├── strategies/            # Registries: strategy name -> sklearn object
    │   ├── imputation/
    │   └── encoding/
    ├── schemas/               # Pydantic schemas for the preprocessing config
    └── exceptions.py          # Custom exceptions (InvalidConfigError, ...)
alembic/                       # Database migrations
```

## Getting started

### Prerequisites

- Docker and Docker Compose
- A Supabase project (for Auth and Storage)

### 1. Configure the environment

Create a `.env` file in the project root (see [Configuration](#configuration)). **Never commit this file.**

### 2. Start everything

```bash
docker compose up --build
```

This starts the API, the Celery worker, Redis and the database defined in `docker-compose.yml`.

### 3. Run the database migrations

```bash
docker compose exec <api-service> alembic upgrade head
```

Replace `<api-service>` with the name of the API service in your `docker-compose.yml`.

### 4. Open the interactive API docs

Swagger UI is served by FastAPI at `/docs` (for example `http://localhost:8000/docs`, depending on the port mapping in your compose file).

> The Celery worker does **not** reload code automatically. After changing any file used by a task (trainer, preprocessing, models), restart the worker:
> ```bash
> docker compose restart <worker-service>
> ```

## Configuration

| Variable | Description |
|---|---|
| `SUPABASE_URL` | URL of your Supabase project |
| `SUPABASE_KEY` | Supabase API key used by the backend |
| `PROJECT_URL` | Base URL of the project |
| `REDIS_URL` | Redis connection string, used as the Celery broker |
| `SECRET_KEY` | Secret used for signing and verifying tokens |
| `ALGORITHM` | Token signing algorithm (for example `HS256`) |

Example `.env` template (use your own values and keep real secrets out of version control):

```env
SUPABASE_URL=""
PROJECT_URL=""
SUPABASE_KEY=""

REDIS_URL=""

SECRET_KEY=""
ALGORITHM=HS256
```

## Database schema

Five tables, plus `alembic_version`, which Alembic manages itself. User accounts live in Supabase (`auth.users`), so there is no users table. All primary keys are UUIDs.

```mermaid
erDiagram
    projects ||--o{ datasets : has
    datasets ||--o{ profiling : "profiled by"
    datasets ||--o{ training : "trained on"
    training ||--o{ model : produces
```

A project holds **one** dataset for now. The application enforces this rule, not the database (`datasets.project_id` is not unique), so the limit can be lifted later without a migration.

### `projects`

| Column | Type | Nullable | Notes |
|---|---|---|---|
| `id` | uuid | no | Primary key |
| `user_id` | uuid | yes | Supabase user id of the owner |
| `project_name` | varchar | no | |
| `description` | varchar | yes | |
| `created_at` | timestamptz | no | |
| `updated_at` | timestamptz | yes | |

### `datasets`

| Column | Type | Nullable | Notes |
|---|---|---|---|
| `id` | uuid | no | Primary key |
| `project_id` | uuid | no | References `projects.id` |
| `name` | varchar | no | Original file name |
| `file_path` | varchar | no | Path in Supabase Storage, **unique** |
| `file_size` | int4 | no | Size of the file |
| `row_count` | int4 | no | |
| `column_count` | int4 | no | |
| `target_value` | varchar | yes | Target selected for this dataset |
| `created_at` | timestamptz | no | |

### `profiling`

One row per dataset column.

| Column | Type | Nullable | Notes |
|---|---|---|---|
| `id` | uuid | no | Primary key |
| `dataset_id` | uuid | no | References `datasets.id` |
| `column_name` | varchar | no | |
| `dtypes` | varchar | no | Raw pandas dtype, for example `int64` or `object` |
| `missing_count` | int4 | no | |
| `unique_count` | int4 | no | |
| `null_count` | int4 | no | |
| `user_impute_strategy` | imputestrategy (enum) | yes | Chosen by the user |
| `user_encode_strategy` | encodestrategy (enum) | yes | Chosen by the user |
| `is_categorical` | bool | no | |
| `config_json` | jsonb | yes | Extra per-column settings |

### `training`

One row per training run.

| Column | Type | Nullable | Notes |
|---|---|---|---|
| `id` | uuid | no | Primary key |
| `dataset_id` | uuid | no | References `datasets.id` |
| `algorithm` | varchar | no | For example `linear`, `random-forest`, `svm` |
| `task` | varchar | no | `regression` or `classification` |
| `target_column` | varchar | no | |
| `hyperparams` | jsonb | no | |
| `test_size` | float8 | no | |
| `random_state` | int4 | no | |
| `preprocessing_config` | jsonb | no | Snapshot of the column configuration used for this run |
| `status` | varchar | no | `queued`, `running`, `done` or `failed` |
| `metrics` | jsonb | no | `{"train": {...}, "test": {...}}` |
| `n_train` | int4 | yes | Rows in the train split |
| `n_test` | int4 | yes | Rows in the test split |
| `error_message` | text | yes | Reason when the run failed |
| `created_at` | timestamptz | no | |
| `started_at` | timestamptz | no | |
| `finished_at` | timestamptz | yes | |

### `model`

| Column | Type | Nullable | Notes |
|---|---|---|---|
| `id` | uuid | no | Primary key |
| `dataset_id` | uuid | yes | Dataset the model was trained on |
| `model_name` | varchar | no | **Unique** |
| `scores` | jsonb | no | Evaluation scores of the model |
| `training_id` | uuid | no | References `training.id` |

Notes:

- `training.preprocessing_config` is a **snapshot**. Editing the live column settings later never changes how an old run was trained, so every run stays reproducible.
- The `model` table does not store the path of the model file yet. A path column will be added together with the model upload step (see the [Roadmap](#roadmap)).
- Deleting database rows does **not** delete files in Supabase Storage. Application code must remove the dataset and model files itself.


## Training in detail

### Request body

```json
{
  "algorithm": "linear",
  "task": "classification",
  "target": "Survived",
  "hyperparams": { "max_iter": 500 },
  "test_size": 0.2,
  "preprocessing_config": {
    "columns": [
      { "name": "Pclass",   "dtype": "int64",   "is_categorical": false, "user_impute_strategy": "none",          "user_encode_strategy": "none" },
      { "name": "Sex",      "dtype": "object",  "is_categorical": true,  "user_impute_strategy": "none",          "user_encode_strategy": "onehot" },
      { "name": "Age",      "dtype": "float64", "is_categorical": false, "user_impute_strategy": "median",        "user_encode_strategy": "none" },
      { "name": "Embarked", "dtype": "object",  "is_categorical": true,  "user_impute_strategy": "most_frequent", "user_encode_strategy": "onehot" }
    ]
  }
}
```

| Field | Required | Description |
|---|---|---|
| `algorithm` | yes | `linear`, `random-forest` or `svm` |
| `target` | yes | Column to predict |
| `task` | no | `regression` or `classification`. Detected automatically when omitted |
| `hyperparams` | no | Algorithm-specific parameters (validated, see below) |
| `test_size` | no | Fraction held out for testing. Default `0.2` |
| `preprocessing_config` | yes | List of **feature** columns and how to treat each. The target column must **not** be in this list |

Only columns listed in `preprocessing_config` are used as features. Everything else (IDs, free-text names, and so on) is dropped. This is intentional: columns such as a passenger ID or a unique name carry no signal and make a model memorise the training data.

### Preprocessing

Each column gets its own small pipeline: **impute, then encode**. A column with no strategies passes through unchanged.

| Step | Strategy | Notes |
|---|---|---|
| Imputation | `none` | No imputation |
| | `mean`, `median` | Numeric columns only |
| | `most_frequent` | Numeric or categorical |
| | `constant` | Requires `fill_value` |
| Encoding | `none` | No encoding |
| | `onehot` | Unknown categories at prediction time become all zeros instead of crashing |
| | `ordinal` | Unknown categories become `-1` |

The configuration is checked by the validator before anything is trained. Invalid combinations (for example `mean` on a text column, or `constant` without a `fill_value`) fail with a clear message.

The preprocessing is **fitted on the training split only** and then applied to the test split, which prevents data leakage.

### Task detection

When `task` is not given, it is guessed from the target column:

- non-numeric or boolean target: classification
- integer target with 10 or fewer distinct values: classification
- anything else: regression

You can always override this by sending `task` explicitly.

### Algorithms and hyperparameters

| `algorithm` | Regression | Classification |
|---|---|---|
| `linear` | `LinearRegression` | `LogisticRegression` |
| `random-forest` | `RandomForestRegressor` | `RandomForestClassifier` |
| `svm` | `SVR` | `SVC` |

Hyperparameters are validated with Pydantic models (`app/ml/models/config.py`). Unknown parameter names are **rejected** instead of silently ignored, so a typo such as `max_depthh` returns an error.

| Model | Accepted hyperparameters |
|---|---|
| `LinearRegression` | `fit_intercept`, `copy_X`, `positive` |
| `LogisticRegression` | `penalty`, `C`, `fit_intercept`, `random_state`, `solver`, `max_iter` |
| `RandomForestRegressor` | `n_estimators`, `max_depth`, `min_samples_split`, `min_samples_leaf`, `bootstrap`, `random_state`, `n_jobs`, `verbose`, `criterion` |
| `RandomForestClassifier` | the same, plus `class_weight` |
| `SVR` | `C`, `kernel`, `degree`, `gamma`, `coef0`, `shrinking`, `tol`, `cache_size`, `verbose`, `max_iter`, `epsilon` |
| `SVC` | the same as `SVR` without `epsilon`, plus `probability`, `class_weight`, `random_state` |

### Metrics

Metrics are computed on **both** the training and the test set:

```json
{
  "train": { "accuracy": 0.80, "f1_weighted": 0.80 },
  "test":  { "accuracy": 0.81, "f1_weighted": 0.81 }
}
```

| Task | Metrics |
|---|---|
| Regression | `r2`, `mae`, `rmse` |
| Classification | `accuracy`, `f1_weighted` |

A large gap between the train and test score is a sign of overfitting.

### Saved model

A trained model is saved with `joblib` together with the fitted preprocessing pipeline, so that predictions apply exactly the same transformations that were used in training. Model files live in Supabase Storage. Storing their path in the `model` table is on the [Roadmap](#roadmap).


## Design decisions

- **Registry pattern**: algorithms and strategies are dictionary entries, so extending Loomi never means editing the trainer.
- **Factories instead of shared objects**: a registry that stored ready-made estimators would share one fitted object between columns and corrupt the pipeline.
- **Snapshot of the configuration**: each training keeps its own copy of the preprocessing config, so history stays reproducible.
- **Fit on train only**: imputers and encoders learn from the training split alone.
- **Metadata in the database, files in storage**: keeps the database small and backups cheap.
- **Celery worker has its own session**: the request session is closed once the response is sent, so the task opens and closes its own.
- **Ids are passed as strings** to Celery, then converted back to UUIDs inside the task.

## Roadmap

- [x] Authentication, projects and dataset upload
- [x] Column profiling and per-column strategy selection
- [x] Asynchronous training with Celery
- [x] Regression and classification with train and test metrics
- [x] Upload the trained model to storage, add a path column to `model` and create its row
- [x] More algorithms (decision tree, gradient boosting)
- [x] Scaling strategies (standard, min-max, robust)
- [ ] Prediction endpoint
- [ ] Outlier handling
- [ ] Feature engineering (for example extracting a title from a name, family size)
- [ ] Feature selection
- [ ] Multiple datasets per project
- [ ] Model comparison
- [ ] Explainability (SHAP)
- [ ] Frontend

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| Code changes have no effect on training | The Celery worker keeps old code in memory. Restart the worker. |
| `could not convert string to float: 'male'` | A text column reached the model without an encoding. Choose an encoding for every categorical column. |
| `Found array with 0 feature(s)` | No column survived preprocessing. Check that `preprocessing_config` lists the feature columns. |
| A training stays in `running` forever | The task crashed before it could update the row. Check the worker logs. |
| `422 Unprocessable Entity` on train | The request body does not match the schema. The response says which field is missing or invalid. |
| Hyperparameter validation error | The name is not accepted for that model. See the hyperparameter table above. |
| `Unknown imputation` / `Unknown encoding` | The strategy value is not in the registry. Check spelling and casing (`"most_frequent"`, `"onehot"`). |
| Dataset fails to load | Check the file path in the `dataset` row and the Supabase credentials. |

## API documentation

- **Swagger UI**: available at `/docs` while the API is running.
- **Detailed endpoint reference** (inputs, outputs, error responses): maintained in a separate document. *Add the link here.*
