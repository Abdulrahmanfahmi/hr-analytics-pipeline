-- models/marts/dim_employer.sql

with source as (
    select distinct
        employer_name,
        employer_org_number,
        employer_workplace
    from {{ ref('stg_job_ads') }}
    where employer_name is not null
)

select
    {{ dbt_utils.generate_surrogate_key(['employer_org_number', 'employer_name']) }} as employer_key,
    employer_name,
    employer_org_number,
    employer_workplace
from source