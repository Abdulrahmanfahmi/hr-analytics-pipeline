-- models/marts/dim_occupation.sql

with source as (
    select distinct
        occupation_id,
        occupation_label,
        occupation_group_id,
        occupation_group_label,
        occupation_field_id,
        occupation_field_label
    from {{ ref('stg_job_ads') }}
    where occupation_id is not null
)

select
    {{ dbt_utils.generate_surrogate_key(['occupation_id']) }} as occupation_key,
    occupation_id,
    occupation_label,
    occupation_group_id,
    occupation_group_label,
    occupation_field_id,
    occupation_field_label
from source