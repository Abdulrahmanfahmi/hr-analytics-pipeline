-- models/marts/dim_employment_type.sql

with source as (
    select distinct
        employment_type_id,
        employment_type_label,
        duration_label,
        working_hours_type,
        salary_type
    from {{ ref('stg_job_ads') }}
    where employment_type_id is not null
)

select
    {{ dbt_utils.generate_surrogate_key(['employment_type_id', 'duration_label', 'working_hours_type']) }} as employment_type_key,
    employment_type_id,
    employment_type_label,
    duration_label,
    working_hours_type,
    salary_type
from source