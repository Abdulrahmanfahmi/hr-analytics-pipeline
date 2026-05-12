import subprocess
import sys
import os
from dagster import asset, AssetExecutionContext, MetadataValue
import duckdb

# Absolut sökväg till projektroten
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DUCKDB_PATH = os.path.join(PROJECT_ROOT, "dlt", "data", "hr_analytics.duckdb")
DBT_PROJECT_DIR = os.path.join(PROJECT_ROOT, "dbt", "hr_analytics")
DLT_SCRIPT = os.path.join(PROJECT_ROOT, "dlt", "jobtech_pipeline.py")


@asset(
    group_name="ingestion",
    description="Hämtar jobbannonser från JobTech API och laddar till DuckDB via dlt",
)
def raw_job_ads(context: AssetExecutionContext):
    context.log.info(f"Startar dlt pipeline... DuckDB: {DUCKDB_PATH}")

    result = subprocess.run(
        [sys.executable, DLT_SCRIPT],
        capture_output=True,
        text=True,
        cwd=os.path.join(PROJECT_ROOT, "dlt"),
    )

    if result.returncode != 0:
        raise Exception(f"dlt pipeline failed:\n{result.stderr}")

    context.log.info(result.stdout)

    con = duckdb.connect(DUCKDB_PATH)
    count = con.execute("SELECT COUNT(*) FROM raw.job_ads").fetchone()[0]
    con.close()

    context.add_output_metadata({
        "row_count": MetadataValue.int(count),
        "duckdb_path": MetadataValue.text(DUCKDB_PATH),
    })
    return count


@asset(
    group_name="transformation",
    description="Kör dbt-transformationer och skapar dimensionella modeller",
    deps=[raw_job_ads],
)
def dbt_models(context: AssetExecutionContext):
    context.log.info("Startar dbt run...")

    result = subprocess.run(
        [
            "dbt", "run",
            "--project-dir", DBT_PROJECT_DIR,
            "--profiles-dir", DBT_PROJECT_DIR,
        ],
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
    )

    context.log.info(result.stdout)

    if result.returncode != 0:
        raise Exception(f"dbt run failed:\n{result.stderr}")

    con = duckdb.connect(DUCKDB_PATH)
    count = con.execute("SELECT COUNT(*) FROM marts.fact_job_ads").fetchone()[0]
    con.close()

    context.add_output_metadata({
        "fact_row_count": MetadataValue.int(count),
    })
    context.log.info(f"dbt klar! {count} rader i fact_job_ads")
    return count