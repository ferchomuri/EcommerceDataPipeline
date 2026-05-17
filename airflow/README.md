# Olist ELT — Airflow DAG (optional task)

This folder contains an Apache Airflow DAG that orchestrates the same ELT
pipeline you find in `AnyoneAI - Sprint Project 01.ipynb`, re-using the
existing modules under `src/` so we keep a single source of truth for the
business logic.

## Pipeline graph

```text
extract_sources  ->  load_warehouse  ->  transform_reports  ->  summarize
```

| Task                | What it does                                                                                         | Persists to                                  |
| ------------------- | ---------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| `extract_sources`   | Reads the CSV files and calls the Brazilian public-holidays API via `src.extract.extract`.           | `airflow/staging/<table>.pkl` (one per table) |
| `load_warehouse`    | Loads each staged DataFrame into SQLite using `src.load.load`.                                       | `olist.db` (path from `src.config`)          |
| `transform_reports` | Runs every query in `src.transform.run_queries` and exports the results as CSVs and as `report_*` tables. | `airflow/reports/<query>.csv` + SQLite tables |
| `summarize`         | Logs a short summary of the run for auditability in the Airflow UI.                                  | Airflow logs                                  |

DataFrames are exchanged through the local filesystem (pickles + the SQLite
DB) instead of XCom, because the raw tables are too large for XCom to handle
efficiently. This also makes every task idempotent and easy to debug.

## Why this layout

The assignment instructs us to **not** modify the rest of the project so
that the unit tests under `tests/` keep passing. Everything Airflow-specific
lives inside this folder; the DAG simply imports `src.extract`, `src.load`
and `src.transform` and reuses them as-is.

## File layout

```text
airflow/
├── dags/
│   └── olist_elt_dag.py       # the DAG definition (TaskFlow API)
├── reports/                   # CSV exports written by transform_reports (created at runtime)
├── staging/                   # extracted DataFrames staged as pickles (created at runtime)
├── requirements-airflow.txt   # Airflow + provider versions
└── README.md
```

## Running the DAG locally

> Airflow is **not** in the project's main `requirements.txt` because it is
> heavy and platform-dependent. Install it in a separate virtual environment
> dedicated to orchestration.

### 1) Create a dedicated virtual environment

```bash
python3.10 -m venv venv-airflow
source venv-airflow/bin/activate
```

> Airflow officially supports Python 3.8–3.11. Avoid 3.12+ for now.

### 2) Install Airflow with a constraints file (recommended by the project)

```bash
AIRFLOW_VERSION=2.9.3
PYTHON_VERSION="$(python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
CONSTRAINTS_URL="https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-${PYTHON_VERSION}.txt"

pip install "apache-airflow==${AIRFLOW_VERSION}" --constraint "${CONSTRAINTS_URL}"

# Install the project's own runtime deps inside the same venv
pip install -r requirements.txt
```

### 3) Point Airflow at this DAGs folder

```bash
export AIRFLOW_HOME="$(pwd)/airflow_home"           # any folder you like
export AIRFLOW__CORE__DAGS_FOLDER="$(pwd)/airflow/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
```

### 4) Initialise the metadata DB and create an admin user

```bash
airflow db migrate
airflow users create \
    --username admin --password admin \
    --firstname Admin --lastname User \
    --role Admin --email admin@example.com
```

### 5) Start the scheduler and the webserver

In two separate terminals (with the same env vars exported):

```bash
airflow scheduler
```

```bash
airflow webserver --port 8080
```

Open <http://localhost:8080>, log in with `admin` / `admin`, find the
`olist_elt_pipeline` DAG, un-pause it and trigger a run.

## Running a single task without the webserver

Useful for quick local debugging:

```bash
airflow dags test olist_elt_pipeline $(date +%Y-%m-%d)
```

That single command runs the full DAG end-to-end in the current process and
prints all logs to stdout — no scheduler, no webserver required.

## Outputs

After a successful run you will find:

- `olist.db` — populated SQLite warehouse with the raw tables **and** the
  `report_*` reporting tables.
- `airflow/reports/*.csv` — one CSV per query result (revenue per state,
  top-10 categories, etc.) ready to be picked up by a BI tool.

## Schedule

The DAG is configured with `schedule="@monthly"` and `catchup=False`, which
matches the brief's note that the team wants to refresh the reports on a
monthly or annual basis. Change it to `@daily`, `@weekly` or any cron
expression as needed.
