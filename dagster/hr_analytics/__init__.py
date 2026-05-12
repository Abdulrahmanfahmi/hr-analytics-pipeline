from dagster import Definitions
from .assets import raw_job_ads, dbt_models
from .jobs import hr_analytics_job
from .schedules import daily_schedule

defs = Definitions(
    assets=[raw_job_ads, dbt_models],
    jobs=[hr_analytics_job],
    schedules=[daily_schedule],
)