# dlt/jobtech_pipeline.py

import dlt
import requests
import os
from datetime import datetime, UTC
from settings import OCCUPATION_FIELDS, JOBTECH_API_URL, ADS_PER_FIELD, DUCKDB_PATH


@dlt.resource(name="job_ads", write_disposition="replace")
def fetch_job_ads():
    """Fetch job ads from JobTech API for all occupation fields."""
    headers = {"accept": "application/json"}

    for field in OCCUPATION_FIELDS:
        print(f"Hämtar annonser för: {field['label']}...")
        params = {
            "occupation-field": field["concept_id"],
            "limit": ADS_PER_FIELD,
            "offset": 0,
        }

        response = requests.get(JOBTECH_API_URL, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        hits = data.get("hits", [])
        print(f"  → {len(hits)} annonser hittade")

        for hit in hits:
            yield {
                "id":                       hit.get("id"),
                "headline":                 hit.get("headline"),
                "publication_date":         hit.get("publication_date"),
                "last_publication_date":    hit.get("last_publication_date"),
                "application_deadline":     hit.get("application_deadline"),
                "number_of_vacancies":      hit.get("number_of_vacancies"),
                "webpage_url":              hit.get("webpage_url"),
                "occupation_id":            hit.get("occupation", {}).get("concept_id"),
                "occupation_label":         hit.get("occupation", {}).get("label"),
                "occupation_group_id":      hit.get("occupation_group", {}).get("concept_id"),
                "occupation_group_label":   hit.get("occupation_group", {}).get("label"),
                "occupation_field_id":      hit.get("occupation_field", {}).get("concept_id"),
                "occupation_field_label":   hit.get("occupation_field", {}).get("label"),
                "employer_name":            hit.get("employer", {}).get("name"),
                "employer_org_number":      hit.get("employer", {}).get("organization_number"),
                "employer_workplace":       hit.get("employer", {}).get("workplace"),
                "city":                     hit.get("workplace_address", {}).get("city"),
                "municipality":             hit.get("workplace_address", {}).get("municipality"),
                "region":                   hit.get("workplace_address", {}).get("region"),
                "country":                  hit.get("workplace_address", {}).get("country"),
                "longitude":                (hit.get("workplace_address", {}).get("coordinates") or [None, None])[0],
                "latitude":                 (hit.get("workplace_address", {}).get("coordinates") or [None, None])[1],
                "employment_type_id":       hit.get("employment_type", {}).get("concept_id"),
                "employment_type_label":    hit.get("employment_type", {}).get("label"),
                "duration_label":           hit.get("duration", {}).get("label"),
                "working_hours_type":       hit.get("working_hours_type", {}).get("label"),
                "scope_min":                hit.get("scope_of_work", {}).get("min"),
                "scope_max":                hit.get("scope_of_work", {}).get("max"),
                "salary_type":              hit.get("salary_type", {}).get("label"),
                "experience_required":      hit.get("experience_required"),
                "description_text":         hit.get("description", {}).get("text"),
                "fetched_occupation_field": field["label"],
                "fetched_at":               datetime.now(UTC).isoformat(),
            }


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)

    pipeline = dlt.pipeline(
        pipeline_name="jobtech_pipeline",
        destination=dlt.destinations.duckdb(DUCKDB_PATH),
        dataset_name="raw",
    )

    load_info = pipeline.run(fetch_job_ads())
    print(load_info)