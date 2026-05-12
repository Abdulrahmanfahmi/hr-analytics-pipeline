-- models/staging/stg_job_ads.sql

with source as (
    select * from raw.job_ads
),

deduplicated as (
    select *,
        row_number() over (
            partition by id
            order by fetched_at desc
        ) as rn
    from source
),

renamed as (
    select
        -- IDs
        id                              as job_ad_id,
        occupation_id,
        occupation_group_id,
        occupation_field_id,
        employment_type_id,

        -- Job details
        headline,
        number_of_vacancies,
        experience_required,
        webpage_url,

        -- Occupation
        occupation_label,
        occupation_group_label,
        occupation_field_label,

        -- Employer
        employer_name,
        employer_org_number,
        employer_workplace,

        -- Location
        city,
        municipality,
        region,
        country,
        longitude,
        latitude,

        -- Employment type
        employment_type_label,
        duration_label,
        working_hours_type,
        scope_min,
        scope_max,
        salary_type,

        -- Dates
        publication_date::timestamp         as publication_date,
        last_publication_date::timestamp    as last_publication_date,
        application_deadline::timestamp     as application_deadline,

        -- Metadata
        fetched_occupation_field,
        fetched_at::timestamp               as fetched_at

    from deduplicated
    where rn = 1
)

select * from renamed