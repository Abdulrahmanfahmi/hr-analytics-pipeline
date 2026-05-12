-- models/marts/dim_location.sql

with source as (
    select distinct
        city,
        municipality,
        region,
        country,
        longitude,
        latitude
    from {{ ref('stg_job_ads') }}
    where municipality is not null or city is not null
)

select
    {{ dbt_utils.generate_surrogate_key(['city', 'municipality', 'region']) }} as location_key,
    city,
    municipality,
    region,
    country,
    longitude,
    latitude
from source