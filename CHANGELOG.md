# Changelog

All notable changes to the Loomi backend are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> **How to read this file:** every release lists what was **Added**, **Changed**, **Fixed**,
> **Removed** or **Deprecated**, and **Security** fixes. Changes that need an action from you
> (a database migration, a new environment variable) are marked with **Action required**.

## [Unreleased]

## [0.1.0] - 2026-12-31

### Added
- Prediction endpoint: trained models can now be loaded and used for predictions on new data.
- Central logging module (`get_logger`, `configure_logging`) used across the backend.
- `StorageService` for Supabase Storage with two kinds of clients: a cached client for the API
  and a fresh client per task for the Celery worker.
- Upload of the trained model file to Supabase Storage.
- Supported algorithms: ridge, ridge-cv, lasso, lasso-cv, elastic-net, elastic-net-cv, logistic, logistic-cv, decision-tree, random-forest, gradient-boosting, svm, knn and naive-bayes, for regression and classification where applicable.
- Per-model hyperparameter validation with Pydantic configs (unknown fields are rejected).
- Trained model upload to the Supabase `models` bucket.

### Fixed
- Training crashed with `KeyError: 'user_scale_strategy'` when a column had no scaling strategy set. Missing or `none` values now skip the scaler.
- Celery worker failing with `Event loop is closed` and `bound to a different event loop`
  when the async Supabase client was reused across tasks. The worker now runs all async calls
  on one persistent event loop per process and uses its own client.

## [0.1.0] - YYYY-MM-DD

First release of the Loomi backend, a no-code AutoML platform. It covers the whole path from
uploading a CSV to a trained and evaluated model. There is no frontend yet.

### Added

**Accounts and data**
- Authentication with Supabase Auth.
- Projects: create, edit and delete.
- Dataset upload to Supabase Storage (one dataset per project, rate limited to 5 requests per minute).
- Automatic column profiling: data type, missing and unique counts, categorical detection.

**Preprocessing**
- Per-column imputation: `mean`, `median`, `most_frequent`, `constant`.
- Per-column encoding: `onehot`, `ordinal`.
- Configuration validation before training, with clear error messages.
- Preprocessing is fitted on the training split only, which prevents data leakage.

**Training**
- Asynchronous training with Celery and Redis (`queued`, `running`, `done`, `failed`).
- Algorithms: linear / logistic regression, random forest and SVM, for regression and classification.
- Validated hyperparameters: unknown parameter names are rejected.
- Automatic task detection (regression or classification) when the task is not given.
- Metrics on both the train and the test set: `r2`, `mae`, `rmse` for regression,
  `accuracy` and `f1_weighted` for classification.
- A snapshot of the preprocessing configuration is stored with every training run.

**Platform**
- Docker Compose setup, Alembic migrations and Swagger docs at `/docs`.

### Known limitations
- One dataset per project.
- No scaling, outlier handling, feature engineering or feature selection yet.
- Random forest and SVM are registered but not yet tested end to end.

<!--
Link references. Replace OWNER/REPO with your GitHub path, then keep these updated on every release.
[Unreleased]: https://github.com/OWNER/REPO/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/OWNER/REPO/releases/tag/v0.1.0
-->