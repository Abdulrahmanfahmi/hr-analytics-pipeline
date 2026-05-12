import os
from dagster import ConfigurableResource


class JobTechConfig(ConfigurableResource):
    api_url: str = "https://jobsearch.api.jobtechdev.se/search"
    ads_per_field: int = 100


class DuckDBConfig(ConfigurableResource):
    duckdb_path: str = "dlt/data/hr_analytics.duckdb"


class DbtConfig(ConfigurableResource):
    project_dir: str = "dbt/hr_analytics"
    profiles_dir: str = "dbt/hr_analytics"