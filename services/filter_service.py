import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from app.database import engine
from services.scoring_service import recommend_jobs
import geocoder

load_dotenv()


def get_active_work_types():
    try:
        query = text("""
            SELECT id, name
            FROM work_type
            WHERE is_active = 1
        """)

        with engine.connect() as connection:
            rows = connection.execute(query).fetchall()

            output = "" + ", ".join(
             f"id:{row.id}, activity:{row.name}"
            for row in rows
            )

            return output

    except Exception as e:
        raise Exception(f"Database query failed: {str(e)}")

    

def get_filtered_jobs(filters: dict):
    try:
        current_location = get_current_location()

        latitude = current_location["latitude"]
        longitude = current_location["longitude"]

        query = """
            SELECT
                j.id,
                (j.required_no - j.filled_no) AS capacity,
                j.work_type,
                j.priority,
                ROUND(
                    (
                        ST_Distance(
                            jl.location::geography,
                            ST_SetSRID(
                                ST_MakePoint(:longitude, :latitude),
                                4326
                            )::geography
                        ) / 1000
                    )::numeric,
                    2
                ) AS distance
            FROM jobs j
            INNER JOIN job_locations jl
                ON j.id = jl.job_id
            WHERE j.is_active = 1
        """

        params = {
            "latitude": latitude,
            "longitude": longitude
        }

        if filters.get("start_datetime"):
            query += " AND j.start_time >= :start_datetime"
            params["start_datetime"] = filters["start_datetime"]

        if filters.get("end_datetime"):
            query += " AND j.end_time <= :end_datetime"
            params["end_datetime"] = filters["end_datetime"]

        if filters.get("work_type") not in (None, ""):
            query += " AND j.work_type = :work_type"
            params["work_type"] = filters["work_type"]

        # Maximum distance filter (kilometres)
        if filters.get("max_distance") not in (None, ""):
            query += """
                AND ST_DWithin(
                    jl.location::geography,
                    ST_SetSRID(
                        ST_MakePoint(:longitude, :latitude),
                        4326
                    )::geography,
                    :max_distance * 1000
                )
            """
            params["max_distance"] = float(filters["max_distance"])

        with engine.connect() as connection:
            rows = connection.execute(
                text(query),
                params
            ).mappings().all()

            jobs = [dict(row) for row in rows]

            # Apply AHP-TOPSIS ranking
            recommended_jobs = recommend_jobs(jobs)

            return recommended_jobs

    except Exception as e:
        raise Exception(f"Database query failed: {str(e)}")
    
def get_current_location():
    try:
        location = geocoder.ip('me')

        if location.latlng:
            return {
                "latitude": location.latlng[0],
                "longitude": location.latlng[1]
            }

        raise Exception("Unable to determine location")

    except Exception as e:
        raise Exception(f"Location detection failed: {str(e)}")