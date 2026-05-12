from dagster import ScheduleDefinition
from .jobs import hr_analytics_job

daily_schedule = ScheduleDefinition(
    job=hr_analytics_job,
    cron_schedule="0 6 * * *",
    name="daily_hr_analytics_schedule",
)