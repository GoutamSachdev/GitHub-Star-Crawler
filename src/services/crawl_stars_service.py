import datetime
from typing import List, Tuple
from src.domain.repository import Repository
from src.domain.star_snapshot import StarSnapshot
from src.infrastructure.github.graphql_client import GitHubGraphQLClient
from src.infrastructure.db.repositories_dao import RepositoriesDao

class CrawlStarsService:
    def __init__(self, github_client: GitHubGraphQLClient, dao: RepositoriesDao):
        self.github_client = github_client
        self.dao = dao

    def crawl(self, target_count: int = 100000):
        total_fetched = 0
        now = datetime.datetime.now(datetime.timezone.utc)
        
        # We need multiple queries to bypass the 1000 results limit of GitHub Search
        # We'll vary the creation date to get different buckets
        start_date = datetime.date(2010, 1, 1)
        end_date = datetime.date.today()
        current_date_pointer = start_date
        
        print(f"Starting crawl for {target_count} repositories...")

        while total_fetched < target_count:
            # Each query will fetch up to 1000 repositories (10 pages of 100)
            date_str = current_date_pointer.strftime("%Y-%m-%d")
            # Get repos created on this specific day (to keep buckets small and below 1000)
            search_query = f"stars:>50 created:{date_str}"
            
            print(f"Fetching repos created on {date_str}...")
            
            after_cursor = None
            fetched_in_bucket = 0
            
            while fetched_in_bucket < 1000: # Search limit
                result = self.github_client.fetch_repositories(search_query, after_cursor)
                search_data = result.get("data", {}).get("search", {})
                nodes = search_data.get("nodes", [])
                
                if not nodes:
                    break
                
                domain_repos = []
                domain_snapshots = []
                
                for node in nodes:
                    if not node: continue
                    
                    repo = Repository(
                        node_id=node["id"],
                        name_with_owner=node["nameWithOwner"],
                        url=node["url"],
                        description=node.get("description"),
                        created_at=node["createdAt"]
                    )
                    snapshot = StarSnapshot(
                        repository_node_id=node["id"],
                        star_count=node["stargazerCount"],
                        captured_at=now
                    )
                    domain_repos.append(repo)
                    domain_snapshots.append(snapshot)
                
                # Persistence
                self.dao.upsert_repositories(domain_repos)
                self.dao.insert_star_snapshots(domain_snapshots)
                
                total_fetched += len(nodes)
                fetched_in_bucket += len(nodes)
                
                print(f"Progress: {total_fetched}/{target_count}")
                
                if total_fetched >= target_count:
                    break
                
                page_info = search_data.get("pageInfo", {})
                if not page_info.get("hasNextPage"):
                    break
                after_cursor = page_info.get("endCursor")

            # Move to next day
            current_date_pointer += datetime.timedelta(days=1)
            if current_date_pointer > end_date:
                # Reset or stop if we ran out of dates (unlikely for 100k)
                break

        print(f"Crawl completed. Total repositories processed: {total_fetched}")
