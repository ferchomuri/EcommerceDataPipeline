"""Olist e-commerce ELT pipeline orchestrated with Apache Airflow.

The DAG re-uses the project's existing `src/` modules so that the same code
that powers the notebook and the unit tests also runs under Airflow:

    extract  ->  load  ->  transform  ->  report

Tasks exchange data through the local filesystem (a staging directory for the
extracted DataFrames and the SQLite data warehouse defined in `src/config.py`)
to keep XCom payloads small and the pipeline idempotent.
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

from airflow.decorators import dag, task

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

STAGING_DIR = PROJECT_ROOT / "airflow" / "staging"
REPORTS_DIR = PROJECT_ROOT / "airflow" / "reports"

DEFAULT_ARGS = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
    "email_on_failure": False,
    "email_on_retry": False,
}


@dag(
    dag_id="olist_elt_pipeline",
    description=(
        "Olist e-commerce ELT pipeline: extracts CSV + public-holidays API, "
        "loads everything into SQLite, runs the SQL/Pandas transformations and "
        "exports the resulting reporting tables."
    ),
    schedule="@monthly",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    default_args=DEFAULT_ARGS,
    max_active_runs=1,
    tags=["olist", "elt", "ecommerce", "sprint-project-01"],
)
def olist_elt_pipeline():
    """Build the ELT pipeline graph using Airflow's TaskFlow API."""

    @task()
    def extract_sources() -> dict[str, str]:
        """Extract data from the CSV files and the public holidays API.

        Each DataFrame is staged to disk as a pickle to preserve dtypes
        (notably the `datetime64[ns]` column on `public_holidays`) and to
        avoid pushing large payloads through XCom.

        Returns:
            dict[str, str]: Mapping from table name to the staged pickle path.
        """
        from src.config import (
            DATASET_ROOT_PATH,
            PUBLIC_HOLIDAYS_URL,
            get_csv_to_table_mapping,
        )
        from src.extract import extract

        STAGING_DIR.mkdir(parents=True, exist_ok=True)

        dataframes = extract(
            csv_folder=DATASET_ROOT_PATH,
            csv_table_mapping=get_csv_to_table_mapping(),
            public_holidays_url=PUBLIC_HOLIDAYS_URL,
        )

        staged_paths: dict[str, str] = {}
        for table_name, df in dataframes.items():
            path = STAGING_DIR / f"{table_name}.pkl"
            df.to_pickle(path)
            staged_paths[table_name] = str(path)
        return staged_paths

    @task()
    def load_warehouse(staged_paths: dict[str, str]) -> str:
        """Load the staged DataFrames into the SQLite data warehouse.

        Args:
            staged_paths: Mapping from table name to staged pickle path,
                produced by `extract_sources`.

        Returns:
            str: Absolute path to the SQLite database file.
        """
        import pandas as pd
        from sqlalchemy import create_engine

        from src.config import SQLITE_BD_ABSOLUTE_PATH
        from src.load import load

        Path(SQLITE_BD_ABSOLUTE_PATH).touch()
        engine = create_engine(f"sqlite:///{SQLITE_BD_ABSOLUTE_PATH}")

        dataframes = {
            table_name: pd.read_pickle(path)
            for table_name, path in staged_paths.items()
        }
        load(data_frames=dataframes, database=engine)
        return SQLITE_BD_ABSOLUTE_PATH

    @task()
    def transform_reports(db_path: str) -> list[str]:
        """Run all SQL/Pandas transformations and persist their results.

        Each query result is written back into the same SQLite database as a
        `report_<query_name>` table (so the warehouse is self-contained) and
        also exported as a CSV file under `airflow/reports/` for downstream
        consumers (BI tools, the notebook, etc.).

        Args:
            db_path: Absolute path to the SQLite database, returned by
                `load_warehouse`.

        Returns:
            list[str]: Paths to the exported CSV reports.
        """
        from sqlalchemy import create_engine

        from src.transform import run_queries

        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        engine = create_engine(f"sqlite:///{db_path}")

        query_results = run_queries(database=engine)

        exported: list[str] = []
        for query_name, df in query_results.items():
            csv_path = REPORTS_DIR / f"{query_name}.csv"
            df.to_csv(csv_path, index=False)
            df.to_sql(
                name=f"report_{query_name}",
                con=engine,
                if_exists="replace",
                index=False,
            )
            exported.append(str(csv_path))
        return exported

    @task()
    def summarize(report_paths: list[str]) -> None:
        """Log a short summary so the run is auditable from the Airflow UI."""
        import logging

        logger = logging.getLogger(__name__)
        logger.info("Olist ELT pipeline finished. %d reports exported:", len(report_paths))
        for path in report_paths:
            logger.info("  - %s", path)

    staged = extract_sources()
    db = load_warehouse(staged)
    reports = transform_reports(db)
    summarize(reports)


dag = olist_elt_pipeline()
