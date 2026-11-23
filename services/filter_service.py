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