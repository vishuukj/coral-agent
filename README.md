# 🪸 Coral Agents

SQL query agents that work directly with APIs, databases, and files using Coral/DuckDB. No ETL, no warehouse, no glue code.

## What is this?

Coral Agents empowers AI to query any data source as if it were SQL. Using a CrewAI-powered agent architecture and DuckDB's Coral engine, you can:

- **Query APIs directly** - REST endpoints, GraphQL, webhooks
- **Connect to databases** - PostgreSQL, MySQL, SQLite, Snowflake, BigQuery
- **Query files** - CSV, JSON, Parquet, Excel
- **Combine sources** - JOIN data from different systems in one SQL query
- **No data movement** - Direct querying without ETL or data warehouses

## Quick Start

### Installation

```bash
git clone https://github.com/coral-agents/coral-agents.git
cd coral_agents
pip install -e .
```

### Basic Usage

```python
from coral_agents import DataCrew

# Create a data crew
crew = DataCrew()

# Query multiple sources with SQL
result = crew.query("""
    SELECT 
        users.id,
        users.name,
        orders.total,
        orders.date
    FROM api('https://api.example.com/users') as users
    JOIN db('postgresql://localhost/orders') as orders
        ON users.id = orders.user_id
    WHERE orders.date > '2024-01-01'
""")

print(result)
```

## Architecture

### Components

- **Connectors** - Adapters for different data sources (API, Database, File)
- **Coral Engine** - DuckDB-based SQL query engine
- **Agents** - CrewAI-powered intelligence for data discovery, optimization, and querying
- **CLI** - Command-line interface for interactive querying

### Directory Structure

```
coral_agents/
├── src/
│   ├── agents/           # CrewAI agent implementations
│   ├── connectors/       # Data source connectors
│   ├── core/             # Core engine and query execution
│   └── __init__.py
├── examples/             # Example scripts and workflows
├── tests/                # Test suite
├── README.md
└── pyproject.toml
```

## Features

### 🔌 Connectors

- **API Connector** - Query REST APIs with authentication
- **Database Connector** - Direct database access (PostgreSQL, MySQL, SQLite, etc.)
- **File Connector** - Query CSV, JSON, Parquet, Excel files
- **Cache Layer** - Automatic result caching

### 🤖 Agents

- **Query Planner** - Optimizes query execution
- **Data Explorer** - Discovers available tables and schemas
- **SQL Optimizer** - Refines queries for performance
- **Data Validator** - Ensures data quality

### ⚙️ Engine

- Built on DuckDB's Coral (lightweight, serverless SQL engine)
- No database setup required
- In-memory or disk-based caching
- Transaction support

## Examples

### Query a REST API

```python
from coral_agents.connectors import APIConnector
from coral_agents.core import CoralEngine

engine = CoralEngine()

# Register API as virtual table
engine.register_connector(
    name="github_repos",
    connector=APIConnector(
        url="https://api.github.com/repos/coral-agents/coral-agents",
        method="GET"
    )
)

# Query it with SQL
result = engine.execute("""
    SELECT 
        name,
        description,
        stars,
        language
    FROM github_repos
    WHERE stars > 100
""")
```

### Join API with Database

```python
from coral_agents.connectors import APIConnector, DatabaseConnector
from coral_agents.core import CoralEngine

engine = CoralEngine()

# Register sources
engine.register_connector("users_api", APIConnector(...))
engine.register_connector("orders_db", DatabaseConnector(...))

# Join across sources
result = engine.execute("""
    SELECT 
        u.name,
        COUNT(o.id) as order_count,
        SUM(o.total) as total_spent
    FROM users_api u
    LEFT JOIN orders_db o ON u.id = o.user_id
    GROUP BY u.name
    ORDER BY total_spent DESC
""")
```

### Query Files

```python
from coral_agents.connectors import FileConnector
from coral_agents.core import CoralEngine

engine = CoralEngine()

# Register files as tables
engine.register_connector("sales", FileConnector("data/sales.csv"))
engine.register_connector("products", FileConnector("data/products.parquet"))

# Query across file types
result = engine.execute("""
    SELECT 
        p.category,
        SUM(s.amount) as revenue,
        AVG(s.amount) as avg_transaction
    FROM sales s
    JOIN products p ON s.product_id = p.id
    GROUP BY p.category
""")
```

## Roadmap

- [ ] Support for Spark datasources
- [ ] Real-time streaming connectors
- [ ] Advanced caching strategies
- [ ] Distributed query execution
- [ ] Visual query builder
- [ ] Performance monitoring dashboard
- [ ] More database drivers (Snowflake, BigQuery native)

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT

## Support

- 📖 [Documentation](https://docs.coral-agents.dev)
- 💬 [Discord Community](https://discord.gg/coral-agents)
- 🐛 [Issue Tracker](https://github.com/coral-agents/coral-agents/issues)

---

Built with ❤️ by the Coral Agents community
