from dagster import define_asset_job, AssetSelection

hr_analytics_job = define_asset_job(
    name="hr_analytics_job",
    selection=AssetSelection.all(),
    description="Kör hela HR Analytics pipeline: dlt ingest + dbt transform",
)