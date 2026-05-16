# Coral Agents

**Query any API, database, or file as SQL. Powered by DuckDB and CrewAI. No ETL. No warehouse. No glue code.**

## Key Features

- 🔌 **Multiple Data Sources** - APIs, Databases, Files (CSV, JSON, Parquet, Excel)
- 🤖 **AI-Powered** - CrewAI agents for query planning, optimization, and exploration
- ⚡ **Direct SQL** - No data movement, no ETL, no warehouse setup
- 🧬 **Coral Engine** - Built on DuckDB for powerful, serverless SQL
- 📦 **Simple API** - Query multiple sources with one SQL statement
- 🚀 **Production-Ready** - Caching, error handling, authentication support

## Quick Example

```python
from coral_agents import DataCrew
from coral_agents.connectors import APIConnector, APIConnectorConfig

# Create a crew
crew = DataCrew()

# Register data sources
crew.register_connector(
    "github",
    APIConnector(APIConnectorConfig(
        name="github",
        url="https://api.github.com/repos/duckdb/duckdb"
    ))
)

# Query with SQL
results = crew.query("""
    SELECT 
        name,
        description,
        stargazers_count as stars,
        language
    FROM github
""")
```

## Installation

```bash
git clone https://github.com/coral-agents/coral-agents.git
cd coral_agents
pip install -e .
```

## Data Sources

### APIs
- REST endpoints with authentication
- Automatic schema detection
- Built-in caching

### Databases
- PostgreSQL, MySQL, SQLite
- Snowflake, BigQuery
- Direct SQL pass-through

### Files
- CSV, JSON, Parquet
- Excel workbooks
- Local or remote

## Agents

### Query Planner
Analyzes queries and creates optimal execution plans

### Data Explorer
Discovers schemas and catalogs available data

### SQL Optimizer
Refines queries for performance

## Architecture

```
User Query
    ↓
DataCrew (Agent Orchestrator)
    ├→ QueryPlanner (optional)
    ├→ SQLOptimizer (optional)
    └→ CoralEngine
         ├→ Connector 1 (API)
         ├→ Connector 2 (Database)
         └→ Connector 3 (File)
    ↓
Results (via DuckDB)
```

## Use Cases

- **Cross-platform analytics** - Join API data with database data
- **Data discovery** - Find and explore available data
- **Query optimization** - Improve performance of complex queries
- **Real-time reporting** - Direct querying without data sync
- **Data validation** - Compare data across sources

## Documentation

- [README](README.md) - Overview and quick start
- [ARCHITECTURE](ARCHITECTURE.md) - System design and components
- [CONTRIBUTING](CONTRIBUTING.md) - How to contribute
- [examples/](examples/) - Code examples and usage

## Examples

### Query Multiple Sources

```python
# Join API and database
results = crew.query("""
    SELECT 
        u.name,
        COUNT(o.id) as orders,
        SUM(o.total) as revenue
    FROM api('https://api.example.com/users') u
    LEFT JOIN db('postgresql://localhost/orders') o
        ON u.id = o.user_id
    GROUP BY u.name
""")
```

### Query Files

```python
# Join multiple CSV files
results = crew.query("""
    SELECT 
        p.category,
        SUM(s.amount) as revenue
    FROM file('sales.csv') s
    JOIN file('products.csv') p
        ON s.product_id = p.id
    GROUP BY p.category
""")
```

### Plan and Optimize

```python
# See execution plan
plan = crew.plan_query("SELECT * FROM huge_table WHERE ...")

# Get optimized query
optimized = crew.optimize_query("SELECT * FROM huge_table WHERE ...")

# Execute with optimization
results = crew.query(query, optimize=True)
```

## Command Line

Interactive CLI for querying:

```bash
python examples/cli.py
```

Commands:
- `api <name> <url>` - Register API
- `db <name> <connection>` - Register database
- `file <name> <path>` - Register file
- `query <sql>` - Execute SQL
- `list` - List connectors
- `schema` - Show schemas
- `plan <sql>` - Plan query
- `optimize <sql>` - Optimize query

## Performance

### Caching
- Query result caching
- Configurable TTL
- Per-connector cache control

### Optimization
- Predicate push-down
- Column projection
- Join reordering
- Parallel source fetching

### Scalability
- Stateless design
- Horizontal scaling ready
- In-memory or disk-based execution

## Security

- Bearer token authentication for APIs
- Connection string security for databases
- File system permissions for files
- Audit logging via CrewAI

## Requirements

- Python 3.9+
- DuckDB 0.9+
- CrewAI 0.25+
- SQLAlchemy 2.0+
- Pandas 2.0+

## Contributing

We welcome contributions! See [CONTRIBUTING](CONTRIBUTING.md) for guidelines.

## License

MIT License - See [LICENSE](LICENSE) for details

## Community

- 📖 [Documentation](https://docs.coral-agents.dev)
- 💬 [Discord](https://discord.gg/coral-agents)
- 🐛 [Issues](https://github.com/coral-agents/coral-agents/issues)
- 🤝 [Discussions](https://github.com/coral-agents/coral-agents/discussions)

## Roadmap

- [ ] Spark datasources
- [ ] Streaming connectors
- [ ] Distributed query execution
- [ ] Visual query builder
- [ ] Performance monitoring dashboard
- [ ] Native Snowflake/BigQuery drivers
- [ ] Kafka streaming source

---

Built with ❤️ for the open data community
