from typing import List
from src.domain.repository import Repository
from src.domain.star_snapshot import StarSnapshot
from src.infrastructure.db.connection import DbConnection

class RepositoriesDao:
    def __init__(self, db_connection: DbConnection):
        self.db = db_connection

    def setup_schema(self):
        with self.db.get_connection() as conn:
            with conn.cursor() as cur:
                # Core repository table
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS repositories (
                        id SERIAL PRIMARY KEY,
                        node_id TEXT UNIQUE NOT NULL,
                        name_with_owner TEXT NOT NULL,
                        url TEXT,
                        description TEXT,
                        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    );
                    CREATE INDEX IF NOT EXISTS idx_repositories_node_id ON repositories(node_id);
                """)
                
                # Star count history (Snapshot based)
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS star_snapshots (
                        id SERIAL PRIMARY KEY,
                        repository_node_id TEXT NOT NULL REFERENCES repositories(node_id) ON DELETE CASCADE,
                        star_count INTEGER NOT NULL,
                        captured_at TIMESTAMP WITH TIME ZONE NOT NULL,
                        UNIQUE(repository_node_id, captured_at)
                    );
                    CREATE INDEX IF NOT EXISTS idx_star_snapshots_node_id ON star_snapshots(repository_node_id);
                """)
                conn.commit()

    def upsert_repositories(self, repos: List[Repository]):
        with self.db.get_connection() as conn:
            with conn.cursor() as cur:
                for repo in repos:
                    cur.execute("""
                        INSERT INTO repositories (node_id, name_with_owner, url, description)
                        VALUES (%s, %s, %s, %s)
                        ON CONFLICT (node_id) DO UPDATE SET
                            name_with_owner = EXCLUDED.name_with_owner,
                            url = EXCLUDED.url,
                            description = EXCLUDED.description,
                            updated_at = CURRENT_TIMESTAMP
                    """, (repo.node_id, repo.name_with_owner, repo.url, repo.description))
                conn.commit()

    def insert_star_snapshots(self, snapshots: List[StarSnapshot]):
        with self.db.get_connection() as conn:
            with conn.cursor() as cur:
                for snapshot in snapshots:
                    cur.execute("""
                        INSERT INTO star_snapshots (repository_node_id, star_count, captured_at)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (repository_node_id, captured_at) DO NOTHING
                    """, (snapshot.repository_node_id, snapshot.star_count, snapshot.captured_at))
                conn.commit()
