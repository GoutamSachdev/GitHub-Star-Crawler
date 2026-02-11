# GitHub Star Crawler

A high-performance GitHub repository crawler built with Python, GraphQL, and PostgreSQL. This project is designed to fetch star counts for over 100,000 repositories while adhering to clean architecture principles and handling GitHub's API rate limits.

## 🚀 Features

- **GitHub GraphQL API**: Uses the modern GraphQL API for efficient data fetching.
- **Rate Limit Resilience**: Intelligent retry mechanisms and exponential backoff for handling API limits.
- **Search Bucket Strategy**: Bypasses the 1,000-result search limit by bucketing repositories by creation date.
- **Clean Architecture**: Strictly separated layers (Domain, Infrastructure, Services).
- **PostgreSQL Persistence**: Efficiently stores repository metadata and historical star snapshots.
- **GitHub Actions Integration**: Automated daily crawling with a Postgres service container and CSV export.

## 🏗️ Architecture

The project follows a modular structure:

- `src/domain/`: Immutable business entities (Repositories, Snapshots).
- `src/infrastructure/`: 
  - `github/`: API client and GraphQL queries.
  - `db/`: Data Access Objects (DAO) and connection management.
- `src/services/`: Core logic for orchestrating the crawling process.
- `src/main.py`: Unified CLI for database setup and crawler execution.

## 🛠️ Setup

### Prerequisites

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) (Highly recommended Python package manager)
- PostgreSQL instance running locally

### Installation

1. **Clone the repository** (if applicable) and navigate to the folder.
2. **Install dependencies**:
   ```powershell
   uv sync
   ```
3. **Configure Environment**:
   Create a `.env` file based on `.env.example`:
   ```env
   GITHUB_TOKEN=your_personal_access_token
   DATABASE_URL=postgresql://postgres:123@localhost:5432/postgres
   ```

## 🏃 Usage

### 1. Initialize Database
Create the necessary tables and indexes:
```powershell
$env:PYTHONPATH="."; uv run python src/main.py setup-db
```

### 2. Run Crawler
Start fetching repository data. You can specify a custom limit:
```powershell
# Crawl 1,000 repositories
$env:PYTHONPATH="."; uv run python src/main.py crawl --limit 1000

# Crawl 100,000 repositories (Target)
$env:PYTHONPATH="."; uv run python src/main.py crawl --limit 100000
```

## 📊 CI/CD

The project includes a GitHub Actions workflow (`.github/workflows/main.yml`) that:
1. Spun up a PostgreSQL service container.
2. Initializes the schema.
3. Performs the crawl.
4. Exports the results as a `result.csv` artifact.

## 📄 Scalability & Design
For detailed discussion on how to scale this system to **500 million repositories** and handle evolving metadata (PRs, Issues, Commits), see:
👉 [**ARCHITECTURE_ANSWERS.md**](./ARCHITECTURE_ANSWERS.md)
