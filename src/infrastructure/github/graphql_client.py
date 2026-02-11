import os
import time
import httpx
from typing import Dict, Any, Optional
from src.infrastructure.github.queries import GET_REPOSITORIES_QUERY

class GitHubGraphQLClient:
    def __init__(self):
        self.token = os.getenv("GITHUB_TOKEN")
        self.url = "https://api.github.com/graphql"
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    def execute_query(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        retries = 3
        for i in range(retries):
            try:
                with httpx.Client(timeout=30.0) as client:
                    response = client.post(
                        self.url,
                        json={"query": query, "variables": variables},
                        headers=self.headers
                    )
                    
                    if response.status_code == 403 or response.status_code == 429:
                        # Simple rate limit handling
                        reset_at = response.headers.get("X-RateLimit-Reset")
                        if reset_at:
                            wait_time = max(0, int(reset_at) - int(time.time())) + 1
                            print(f"Rate limited. Waiting for {wait_time}s...")
                            time.sleep(wait_time)
                            continue
                        else:
                            time.sleep(60)
                            continue

                    response.raise_for_status()
                    data = response.json()
                    
                    if "errors" in data:
                        # Handle specific GraphQL errors if needed
                        print(f"GraphQL errors: {data['errors']}")
                        # If it's a rate limit error inside GraphQL
                        if any("rate limit" in e.get("message", "").lower() for e in data["errors"]):
                            time.sleep(60)
                            continue
                        raise Exception(f"GraphQL error: {data['errors']}")
                        
                    return data
            except httpx.HTTPError as e:
                if i == retries - 1:
                    raise e
                time.sleep(2 ** i)
        
        raise Exception("Failed to execute query after retries")

    def fetch_repositories(self, search_query: str, after: Optional[str] = None) -> Dict[str, Any]:
        return self.execute_query(GET_REPOSITORIES_QUERY, {"query": search_query, "after": after})
