# Loomi

**Train Machine Learning Models Without Writing Code.**

Loomi is a no-code machine learning platform built with FastAPI that aims to make machine learning accessible without requiring users to write code.

Upload a dataset, configure your columns, select a machine learning algorithm, and train models through a streamlined workflow. Loomi supports both classification and regression tasks, with model evaluation metrics and trained model downloads.

> 🚧 **Project Status:** Under Active Development
> Core model training functionality is nearly complete. Automatic best-model suggestions are planned for a future update.

## ✨ Features

* **No-Code Machine Learning:** Train machine learning models without writing Python code.
* **Dataset Upload:** Upload CSV files and use your own datasets for training.
* **Classification & Regression:** Support for two fundamental supervised machine learning tasks.
* **Flexible Column Configuration:** Customize how individual dataset columns are handled during training.
* **Algorithm Selection:** Choose which machine learning algorithm to use.
* **Model Evaluation:** View relevant evaluation metrics based on the selected task.
* **Trained Model Export:** Download trained machine learning models.
* **Authentication:** User authentication powered by Supabase Auth.
* **Background Processing:** Handle long-running training tasks using Celery and Redis.
* **API Rate Limiting:** Protect API endpoints with rate limiting.
* **Containerized Setup:** Use Docker and Docker Compose for running the application.

## 🧠 How It Works

Loomi is designed to simplify the machine learning workflow.

1. **Upload a Dataset:** Upload your CSV file containing the data you want to use.
2. **Select a Task:** Choose between classification and regression.
3. **Configure Columns:** Decide how individual columns should be handled.
4. **Choose an Algorithm:** Select the machine learning algorithm for your task.
5. **Train Your Model:** Start training without writing code.
6. **Evaluate Results:** Review the relevant evaluation metrics for your model.
7. **Download Your Model:** Export your trained model for further use.

### 🔮 Planned: Intelligent Model Suggestions

Loomi aims to introduce an intelligent suggestion system that recommends suitable machine learning algorithms and configuration options based on the uploaded dataset.

The goal is to make model training even simpler for users who are unfamiliar with machine learning algorithms.

## 🛠️ Tech Stack

| Technology     | Purpose                             |
| -------------- | ----------------------------------- |
| Python         | Core programming language           |
| FastAPI        | Backend API framework               |
| Scikit-learn   | Machine learning and model training |
| Supabase Auth  | Authentication                      |
| PostgreSQL     | Database                            |
| Celery         | Background task processing          |
| Redis          | Celery message broker               |
| Docker         | Containerization                    |
| Docker Compose | Application orchestration           |

## 🏗️ Architecture

Loomi uses a backend architecture designed to separate API requests, authentication, database operations, and long-running model training tasks.

```mermaid
flowchart TD
    A[Client] --> B[FastAPI Backend]
    B --> C[Supabase Auth]
    B --> D[PostgreSQL]
    B --> E[Celery Task Queue]
    E --> F[Redis]
    E --> G[Celery Worker]
    G --> H[Scikit-learn]
    H --> I[Trained Model]
    G --> J[Evaluation Metrics]
```

The frontend is planned as a separate React application and is intended to be developed with future contributions.

## 🚀 Getting Started

### Prerequisites

Make sure you have the following installed:

* Python
* Docker
* Docker Compose
* A Supabase project
* Redis (if running services outside Docker Compose)

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/theshahnawazali/Loomi.git
cd loomi
```

**2. Configure environment variables**

Create a `.env` file in the appropriate location and configure the required environment variables.

Your configuration may include Supabase credentials and service settings. Refer to the project's environment configuration for the exact variable names.

**3. Start the application**

If your Docker Compose configuration includes the required services:

```bash
docker compose up --build
```

**4. Access the API**

Once the backend is running, access the interactive API documentation at:

```text
http://localhost:8000/docs
```

You can also explore the ReDoc documentation at:

```text
http://localhost:8000/redoc
```

> Note: The commands and URLs above assume the default FastAPI development port and a Docker Compose configuration that starts the required services. Adjust them to match your actual setup.

## 📚 API Documentation

Loomi uses FastAPI to expose its backend functionality.

The API documentation is available through the automatically generated Swagger UI and ReDoc interfaces.

For additional project-specific documentation, see the [`docs/`](docs/) directory.

## 📁 Project Documentation

Detailed documentation is maintained separately from this README.

```text
docs/
└── api/
```

As the project grows, additional API documentation and technical guides can be added here.

## 🗺️ Roadmap

Loomi is actively evolving. The following are planned improvements and areas of development.

* [x] FastAPI backend foundation
* [x] Supabase authentication integration
* [x] PostgreSQL database integration
* [x] Celery and Redis integration
* [x] Docker-based setup
* [x] Classification and regression training functionality (under final development)
* [x] Manual algorithm selection
* [x] Per-column configuration
* [x] Model evaluation
* [x] Trained model downloads
* [ ] Automatic best-algorithm suggestions
* [ ] Intelligent default configuration recommendations
* [ ] React frontend
* [ ] Further improvements to the training workflow

The roadmap may change as development progresses and new requirements emerge.

## 🤝 Contributing

Contributions are welcome, especially as Loomi grows beyond its initial backend implementation.

Some areas where contributions could be useful:

* React frontend development
* Machine learning workflow improvements
* Algorithm recommendation systems
* API improvements
* Documentation
* Testing and bug fixes

If you want to contribute:

1. Fork the repository.
2. Create a new branch for your changes.
3. Make your changes and test them.
4. Submit a pull request with a clear description.

For larger changes, consider opening an issue first to discuss the proposed implementation.

## 📌 Current Limitations

Loomi is still under active development.

* Automatic algorithm recommendations are not yet implemented.
* The React frontend is planned for future development.
* The platform is currently focused on classification and regression.
* Deployment beyond the current Docker Compose setup is still under consideration.

## 📄 License

The project license has not yet been specified.

A license can be added here once the project has an established licensing choice.

---

<p align="center">
  **Loomi — Making Machine Learning More Accessible.**
</p>
