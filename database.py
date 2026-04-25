from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+pg8000://postgres:password@localhost:5432/axs_db")


engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def get_db_schema():
    """Get all table schemas from database"""
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT table_name, column_name, data_type 
            FROM information_schema.columns 
            WHERE table_schema = 'public'
            ORDER BY table_name, ordinal_position
        """))
        
        schema = {}
        for row in result:
            table = row[0]
            if table not in schema:
                schema[table] = []
            schema[table].append(f"{row[1]} ({row[2]})")
        
        return schema


import decimal
import datetime

def execute_query(sql: str):
    """Execute SQL query and return results"""
    with engine.connect() as conn:
        result = conn.execute(text(sql))
        columns = list(result.keys())
        rows = []
        for row in result.fetchall():
            cleaned_row = []
            for val in row:
                if isinstance(val, decimal.Decimal):
                    cleaned_row.append(float(val))
                elif isinstance(val, (datetime.date, datetime.datetime)):
                    cleaned_row.append(str(val))
                else:
                    cleaned_row.append(val)
            rows.append(cleaned_row)
        return {"columns": columns, "rows": rows}