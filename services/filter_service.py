import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from app.database import engine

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

    

def get_filtered_jobs():
    try:
        query = text("""
            SELECT
                j.id,
                (j.required_no - j.filled_no) AS capacity,
                j.work_type,
                j.priority,
                ST_AsGeoJSON(jl.location)::json AS location
            FROM jobs j
            INNER JOIN job_locations jl
                ON j.id = jl.job_id
            WHERE j.is_active = 1
        """)

        with engine.connect() as connection:
            rows = connection.execute(query).mappings().all()

            return [dict(row) for row in rows]

    except Exception as e:
        raise Exception(f"Database query failed: {str(e)}")