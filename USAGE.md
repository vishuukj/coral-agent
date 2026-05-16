# Usage Guide

## Table of Contents

1. [Installation](#installation)
2. [Basic Concepts](#basic-concepts)
3. [Getting Started](#getting-started)
4. [API Connectors](#api-connectors)
5. [Database Connectors](#database-connectors)
6. [File Connectors](#file-connectors)
7. [Advanced Usage](#advanced-usage)
8. [Performance Tuning](#performance-tuning)
9. [Troubleshooting](#troubleshooting)

## Installation

### System Requirements

- Python 3.9+
- pip or conda
- 100MB disk space
- Network access (for API/database connectors)

### Basic Installation

```bash
# Clone repository
git clone https://github.com/coral-agents/coral-agents.git
cd coral_agents

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install package
pip install -e .
```

### Development Installation

```bash
# Install with development tools
pip install -e ".[dev]"

# Run tests to verify
pytest
```

## Basic Concepts

### Connectors

Connectors are adapters that allow Coral Agents to query different data sources using a unified SQL interface.

```python
from src.connectors import APIConnector, APIConnectorConfig

config = APIConnectorConfig(
    name="github",
    url="https://api.github.com/repos/duckdb/duckdb"
)
connector = APIConnector(config)
```

### Engine

The engine manages connectors and executes SQL queries using DuckDB.

```python
from src.core.engine import CoralEngine

engine = CoralEngine()
engine.register_connector("github", connector)
results = engine.query("SELECT * FROM github")
```

### Data Crew

High-level API that orchestrates agents for query planning and optimization.

```python
from src.core.data_crew import DataCrew

crew = DataCrew()
crew.register_connector("github", connector)
results = crew.query("SELECT * FROM github")
```

## Getting Started

### Step 1: Create a Simple Query

```python
from src.core.engine import CoralEngine
from src.connectors import APIConnectorConfig, APIConnector

# Create engine
engine = CoralEngine()

# Register API connector
config = APIConnectorConfig(
    name="jsonplaceholder",
    url="https://jsonplaceholder.typicode.com/posts/1"
)
connector = APIConnector(config)
engine.register_connector("posts", connector)

# Execute query
results = engine.query("SELECT * FROM posts LIMIT 5")
print(results)
```

### Step 2: Add Multiple Sources

```python
# Register multiple sources
engine.register_connector("posts", APIConnector(...))
engine.register_connector("users_db", DatabaseConnector(...))
engine.register_connector("analytics", FileConnector(...))

# Query across sources
results = engine.query("""
    SELECT 
        p.title,
        u.name,
        a.views
    FROM posts p
    LEFT JOIN users_db u ON p.user_id = u.id
    LEFT JOIN analytics a ON p.id = a.post_id
""")
```

### Step 3: Use Data Crew for Optimization

```python
from src.core.data_crew import DataCrew

crew = DataCrew(enable_optimization=True)

# Register sources
crew.register_connector("posts", APIConnector(...))
crew.register_connector("users", DatabaseConnector(...))

# Query with automatic optimization
results = crew.query("""
    SELECT p.title, COUNT(u.id) FROM posts p
    LEFT JOIN users u ON p.id = u.post_id
    GROUP BY p.title
""", optimize=True)
```

## API Connectors

### Basic Usage

```python
from src.connectors import APIConnectorConfig, APIConnector

config = APIConnectorConfig(
    name="my_api",
    url="https://api.example.com/data"
)
connector = APIConnector(config)
```

### With Authentication

```python
config = APIConnectorConfig(
    name="secured_api",
    url="https://api.example.com/data",
    auth_token="your-api-key-here"
)
```

### With Custom Headers

```python
config = APIConnectorConfig(
    name="api",
    url="https://api.example.com/data",
    headers={"X-Custom-Header": "value"}
)
```

### With Query Parameters

```python
config = APIConnectorConfig(
    name="api",
    url="https://api.example.com/data",
    params={"page": 1, "limit": 100}
)
```

### With JSON Path

```python
config = APIConnectorConfig(
    name="api",
    url="https://api.example.com/data",
    data_path="data.items[*]"  # Extract nested JSON
)
```

## Database Connectors

### PostgreSQL

```python
from src.connectors import DatabaseConnectorConfig, DatabaseConnector

config = DatabaseConnectorConfig(
    name="postgres_db",
    connection_string="postgresql://user:password@localhost:5432/dbname"
)
connector = DatabaseConnector(config)
```

### MySQL

```python
config = DatabaseConnectorConfig(
    name="mysql_db",
    connection_string="mysql+pymysql://user:password@localhost/dbname"
)
```

### SQLite

```python
config = DatabaseConnectorConfig(
    name="sqlite_db",
    connection_string="sqlite:///path/to/database.db"
)
```

### Snowflake

```python
config = DatabaseConnectorConfig(
    name="snowflake",
    connection_string="snowflake://user:password@account/db/schema"
)
```

## File Connectors

### CSV Files

```python
from src.connectors import FileConnectorConfig, FileConnector

config = FileConnectorConfig(
    name="sales",
    file_path="data/sales.csv",
    file_type="csv"
)
connector = FileConnector(config)
```

### JSON Files

```python
config = FileConnectorConfig(
    name="config",
    file_path="data/config.json",
    file_type="json"
)
```

### Parquet Files

```python
config = FileConnectorConfig(
    name="analytics",
    file_path="data/analytics.parquet",
    file_type="parquet"
)
```

### Excel Files

```python
config = FileConnectorConfig(
    name="report",
    file_path="data/report.xlsx",
    file_type="xlsx"
)
```

### Auto-Detect Format

```python
config = FileConnectorConfig(
    name="data",
    file_path="data/file.csv"
    # file_type omitted - auto-detected from extension
)
```

## Advanced Usage

### Query Planning

```python
crew = DataCrew()
crew.register_connector("source1", connector1)

# Get execution plan without running
plan = crew.plan_query("SELECT * FROM source1 WHERE id > 100")
print(plan)
```

### Query Optimization

```python
# Get optimized version of query
optimized = crew.optimize_query("SELECT * FROM large_table WHERE ...")
print(optimized)
```

### Schema Discovery

```python
import asyncio

async def explore():
    schemas = await crew.engine.get_available_tables()
    for source, tables in schemas.items():
        print(f"Source: {source}")
        for table, columns in tables.items():
            print(f"  {table}: {columns}")

asyncio.run(explore())
```

### Caching Control

```python
# Disable caching for a connector
config = APIConnectorConfig(
    name="realtime_api",
    url="...",
    cache_enabled=False
)

# Manual cache clear
connector.clear_cache()
```

### Context Manager

```python
from src.core.engine import CoralEngine

with CoralEngine() as engine:
    engine.register_connector("data", connector)
    results = engine.query("SELECT * FROM data")
# Engine automatically closed
```

## Performance Tuning

### Query Optimization

1. **Use column projection** - SELECT specific columns, not *
   ```sql
   -- Good
   SELECT name, email FROM users WHERE active = true

   -- Avoid
   SELECT * FROM users WHERE active = true
   ```

2. **Filter early** - Move WHERE clauses closer to sources
   ```sql
   -- Good
   SELECT * FROM api_data WHERE status = 'active'

   -- Avoid
   SELECT * FROM api_data WHERE UPPER(status) = 'ACTIVE'
   ```

3. **Join order** - Put smaller result sets first
   ```sql
   -- Good (if filters reduce api_data more than db_data)
   SELECT * FROM api_data 
   JOIN db_data ON api_data.id = db_data.id
   WHERE api_data.status = 'active'
   ```

### Caching Strategy

```python
# Cache long-running API calls
config = APIConnectorConfig(
    name="expensive_api",
    url="...",
    cache_enabled=True,
    cache_ttl=3600  # 1 hour
)

# Short cache for frequently changing data
config = APIConnectorConfig(
    name="realtime_api",
    url="...",
    cache_enabled=True,
    cache_ttl=60  # 1 minute
)
```

### Database Connection Pooling

```python
config = DatabaseConnectorConfig(
    name="db",
    connection_string="...",
    pool_size=10,      # More connections
    max_overflow=20    # Allow overflow
)
```

## Troubleshooting

### API Connection Issues

```python
# Check if API is reachable
config = APIConnectorConfig(
    name="api",
    url="https://api.example.com",
    timeout=60  # Increase timeout
)

# Add headers for authentication
config = APIConnectorConfig(
    name="api",
    url="https://api.example.com",
    headers={"Authorization": "Bearer token"}
)
```

### Database Connection Errors

```python
# Test connection string
from sqlalchemy import create_engine

try:
    engine = create_engine("postgresql://user:pass@host/db")
    engine.connect()
    print("✓ Connection successful")
except Exception as e:
    print(f"✗ Connection failed: {e}")
```

### File Not Found

```python
from pathlib import Path

file_path = "data/file.csv"
if not Path(file_path).exists():
    print(f"File not found: {file_path}")
    print(f"Current directory: {Path.cwd()}")
    print(f"Available files: {list(Path('.').glob('**/*.csv'))}")
```

### Out of Memory

```python
# Use disk-based storage instead of memory
from src.core.engine import CoralEngine

engine = CoralEngine(database="coral.duckdb")  # Disk-based
```

### Slow Queries

```python
# Use optimizer
crew = DataCrew(enable_optimization=True)

# Check execution plan
plan = crew.plan_query(your_query)
print(plan)

# Get optimized version
optimized = crew.optimize_query(your_query)
print(optimized)
```

## Best Practices

1. **Use type hints** - Makes code more maintainable
2. **Handle errors** - Always wrap queries in try-except
3. **Cache appropriately** - Balance freshness and performance
4. **Monitor usage** - Track query performance
5. **Validate inputs** - Especially for dynamic queries
6. **Use connection pooling** - For database connectors
7. **Clean up resources** - Use context managers
8. **Document queries** - Especially complex joins

---

For more help, see:
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design
- [examples/](examples/) - Code examples
- [README.md](README.md) - Overview
