import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()

class DbConnection:
    def __init__(self):
        self.conn_str = os.getenv(
            "DATABASE_URL", 
            "postgresql://postgres:postgres@localhost:5432/postgres"
        )

    def get_connection(self):
        return psycopg.connect(self.conn_str, row_factory=dict_row)
