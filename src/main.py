import argparse
import sys
from src.infrastructure.db.connection import DbConnection
from src.infrastructure.db.repositories_dao import RepositoriesDao
from src.infrastructure.github.graphql_client import GitHubGraphQLClient
from src.services.crawl_stars_service import CrawlStarsService

def main():
    parser = argparse.ArgumentParser(description="GitHub Repository Crawler")
    parser.add_argument("command", choices=["setup-db", "crawl"], help="Command to run")
    parser.add_argument("--limit", type=int, default=100000, help="Number of repositories to crawl")
    
    args = parser.parse_args()
    
    db_conn = DbConnection()
    dao = RepositoriesDao(db_conn)
    
    if args.command == "setup-db":
        print("Setting up database schema...")
        dao.setup_schema()
        print("Schema setup complete.")
    
    elif args.command == "crawl":
        github_client = GitHubGraphQLClient()
        service = CrawlStarsService(github_client, dao)
        try:
            service.crawl(target_count=args.limit)
        except Exception as e:
            print(f"Error during crawl: {e}")
            sys.exit(1)

if __name__ == "__main__":
    main()
