# Architecture & Scalability Answers

## 1. Scaling to 500 Million Repositories

If the target increased from 100,000 to 500,000,000 repositories, the following changes would be necessary:

- **Distributed Crawling**: Use a distributed task queue (like Celery with Redis/RabbitMQ) to parallelize requests across multiple worker nodes.
- **Token Management**: A single GitHub token would hit rate limits almost immediately. We would need a pool of tokens or an enterprise-tier agreement with higher limits.
- **Database Sharding/Partitioning**: 500M rows + historical snapshots would exceed a single standard Postgres instance's efficient handling. We would use:
    - **Table Partitioning**: Partition `star_snapshots` by date (e.g., daily or monthly).
    - **Sharding**: Use Citus or a similar tool to shard repositories across multiple nodes by `node_id`.
- **Bulk Loading**: Instead of single row inserts or small batch upserts, we would use `COPY` commands or batch loading utilities for high-throughput ingestion.
- **In-Memory Cache**: Use Redis to keep track of "last seen" versions of repositories to avoid unnecessary DB writes if metadata hasn't changed.
- **Stream Processing**: Use Kafka to stream crawled data before it hits the DB, allowing other services (analytics, search indexing) to consume it in real-time.

## 2. Schema Evolution & Metadata

To handle evolving metadata (Issues, PRs, Commits) efficiently:

### Proposed Schema Strategy
We avoid storing everything in a single JSON blob if we want efficiency. Instead, we use a **Normalized + Snapshot** approach:

- **Entities Tables**: `repositories`, `issues`, `pull_requests`. These store "current" static data.
- **Event/Snapshot Tables**: `star_snapshots`, `issue_comment_counts`, `pr_reviews`.
- **Efficient Updates**:
    - **Parent-Child Logic**: When fetching a PR, check its `last_updated_at`. If it matches our DB, skip fetching child comments.
    - **Delta Updates**: Only insert new comments/reviews rather than replacing the whole PR's data. This keeps "minimal rows affected" as requested.
    - **Audit Logs / History**: Instead of updating a row every time a count changes (which causes vacuum pressure in Postgres), we append to a snapshot/event table and use a `VIEW` or a `Materialized View` to get the latest state.

### Example for PR Comments
```sql
CREATE TABLE pull_requests (
    node_id TEXT PRIMARY KEY,
    repo_node_id TEXT REFERENCES repositories(node_id),
    title TEXT,
    updated_at TIMESTAMP
);

CREATE TABLE pr_comments (
    node_id TEXT PRIMARY KEY,
    pr_node_id TEXT REFERENCES pull_requests(node_id),
    author TEXT,
    body_hash TEXT, -- To detect edits
    created_at TIMESTAMP
);
```
Updates are efficient because we only insert *new* comments (discovered via GraphQL pagination filtered by `since` date).

## 3. Crawl Duration Optimization

- **Concurrent Requests**: Use `asyncio` and `httpx.AsyncClient` to fire multiple GraphQL requests concurrently while respecting the reset window.
- **Query Optimization**: Fetch only the fields needed. GitHub GraphQL cost is calculated based on the number of nodes. 100 nodes per request is the most efficient.
- **No-op detection**: If the repository's `pushedAt` or `updatedAt` hasn't changed since the last crawl, we might skip deeper metadata checks entirely.
