GET_REPOSITORIES_QUERY = """
query($query: String!, $after: String) {
  search(query: $query, type: REPOSITORY, first: 100, after: $after) {
    repositoryCount
    pageInfo {
      endCursor
      hasNextPage
    }
    nodes {
      ... on Repository {
        id
        nameWithOwner
        url
        description
        stargazerCount
        createdAt
      }
    }
  }
  rateLimit {
    limit
    cost
    remaining
    resetAt
  }
}
"""
