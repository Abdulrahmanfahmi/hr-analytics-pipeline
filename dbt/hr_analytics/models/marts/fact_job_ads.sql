with stg as (
    select * from {{ ref('stg_job_ads') }}
),
dim_occ as (select * from {{ ref('dim_occupation') }}),
dim_loc as (select * from {{ ref('dim_location') }}),
dim_emp as (select * from {{ ref('dim_employer') }}),
dim_et  as (select * from {{ ref('dim_employment_type') }}),

joined as (
    select
        stg.job_ad_id,
        dim_occ.occupation_key,
        dim_loc.location_key,
        dim_emp.employer_key,
        dim_et.employment_type_key,
        stg.number_of_vacancies,
        stg.experience_required,
        stg.scope_min,
        stg.scope_max,
        stg.publication_date,
        stg.last_publication_date,
        stg.application_deadline,
        stg.headline,
        stg.webpage_url,
        stg.fetched_occupation_field,
        stg.fetched_at,
        row_number() over (
            partition by stg.job_ad_id
            order by stg.fetched_at desc
        ) as rn
    from stg
    left join dim_occ on stg.occupation_id = dim_occ.occupation_id
    left join dim_loc
        on stg.municipality = dim_loc.municipality
        and coalesce(stg.city, '') = coalesce(dim_loc.city, '')
    left join dim_emp
        on stg.employer_org_number = dim_emp.employer_org_number
        and stg.employer_name = dim_emp.employer_name
    left join dim_et
        on stg.employment_type_id = dim_et.employment_type_id
        and coalesce(stg.duration_label, '') = coalesce(dim_et.duration_label, '')
        and coalesce(stg.working_hours_type, '') = coalesce(dim_et.working_hours_type, '')
)

select * exclude(rn)
from joined
where rn = 1