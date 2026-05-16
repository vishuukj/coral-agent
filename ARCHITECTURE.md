# Architecture

## Overview

Coral Agents is designed as a modular system for querying heterogeneous data sources using SQL, powered by DuckDB/Coral and CrewAI agents.

## Core Components

### 1. **Engine Layer** (`src/core/`)

The engine is the heart of the system, managing SQL query execution and connector orchestration.

```
┌─────────────────────────────────────────┐
│     CoralEngine (DuckDB-based)          │
│  - Query execution                      │
│  - Connector registration               │
│  - Result caching & optimization        │
└─────────────────────────────────────────┘
```

**Key Classes:**
- `CoralEngine`: Main query execution engine using DuckDB
- `DataCrew`: High-level orchestrator using CrewAI agents

### 2. **Connector Layer** (`src/connectors/`)

Connectors abstract different data sources into a unified interface.

```
┌─────────────────────────────────────────┐
│     Connector (Abstract Base)            │
│  - get_schema()                         │
│  - execute_query()                      │
│  - Caching                              │
└─────────────────────────────────────────┘
        ↓
┌──────────────────┬──────────────────┬──────────────────┐
│  APIConnector    │ DatabaseConnector │  FileConnector   │
│  - REST APIs     │ - PostgreSQL      │  - CSV           │
│  - GraphQL       │ - MySQL           │  - JSON          │
│  - Webhooks      │ - SQLite          │  - Parquet       │
│                  │ - Snowflake       │  - Excel         │
└──────────────────┴──────────────────┴──────────────────┘
```

**Connector Interface:**
```python
class Connector(ABC):
    async def get_schema() -> Dict[str, List[str]]
    async def execute_query(query: str) -> List[Dict[str, Any]]
```

### 3. **Agent Layer** (`src/agents/`)

AI-powered agents for query planning, optimization, and data discovery.

```
┌────────────────────────────────────────────────────┐
│        CrewAI Agent Framework                      │
├────────────────────────────────────────────────────┤
│ ┌─────────────────┐  ┌──────────────────────┐     │
│ │ QueryPlanner    │  │ DataExplorer         │     │
│ │ - Analyzes SQL  │  │ - Discovers schemas  │     │
│ │ - Creates plans │  │ - Catalogs tables    │     │
│ └─────────────────┘  └──────────────────────┘     │
│ ┌──────────────────────────────────────────┐      │
│ │ SQLOptimizer                             │      │
│ │ - Optimizes queries                      │      │
│ │ - Suggests improvements                  │      │
│ └──────────────────────────────────────────┘      │
└────────────────────────────────────────────────────┘
```

## Data Flow

### Query Execution Flow

```
User Query
    ↓
DataCrew.query()
    ↓
[Optional] QueryPlanner Agent
    ├─ Analyzes query structure
    └─ Creates execution plan
    ↓
[Optional] SQLOptimizer Agent
    ├─ Optimizes query
    └─ Returns improved SQL
    ↓
CoralEngine.execute()
    ├─ Identify referenced connectors
    ├─ Fetch schemas if needed
    └─ Execute via DuckDB
    ↓
Results
```

### Multi-Source Join

```
SQL Query with Multiple Sources
    ↓
DuckDB Query Planner
    ├─ Parse query
    ├─ Identify join conditions
    └─ Optimize execution order
    ↓
For Each Source:
    ├─ Fetch required data
    ├─ Apply filters (push-down)
    ├─ Cache results
    └─ Return to DuckDB
    ↓
DuckDB Join Engine
    ├─ Combine results
    ├─ Apply remaining filters
    └─ Sort/aggregate
    ↓
Final Results
```

## Connector Architecture

Each connector implements the following pattern:

```
Data Source
    ↓
Connector.execute_query()
    ├─ Validate request
    ├─ Apply authentication
    ├─ Execute native query/fetch
    └─ Normalize to records
    ↓
Cache Layer (Optional)
    ├─ Check cache
    ├─ Store results
    └─ Handle TTL
    ↓
Normalize Format
    └─ Convert to List[Dict[str, Any]]
    ↓
Return to Engine
```

## Configuration

Configuration flows from multiple sources:

```
Environment Variables
    ↓
CoralConfig.from_env()
    ├─ CORAL_DATABASE_URL
    ├─ CORAL_CACHE_ENABLED
    ├─ CORAL_CACHE_TTL
    ├─ CORAL_API_TIMEOUT
    ├─ CORAL_AGENT_MODEL
    └─ ...
    ↓
get_config() → Global Instance
    ↓
Engine/Agent Initialization
```

## Extension Points

### Adding New Connectors

1. Create new connector class inheriting from `Connector`
2. Implement required abstract methods
3. Register with engine via `register_connector()`

### Adding New Agents

1. Create agent factory function in `src/agents/`
2. Define agent role, goal, and backstory
3. Create corresponding task factories
4. Integrate into `DataCrew`

### Custom Query Execution

Override `CoralEngine._execute_with_connectors()` for advanced scenarios.

## Performance Considerations

### Caching Strategy
- **Query-level caching**: Cache full query results
- **Source-level caching**: Each connector maintains its own cache
- **TTL management**: Configurable per connector
- **Cache invalidation**: Manual via `clear_cache()`

### Query Optimization
- **Predicate push-down**: Push filters to data sources
- **Column projection**: Only fetch needed columns
- **Join optimization**: Reorder joins for efficiency
- **Parallel execution**: Fetch from multiple sources concurrently

### Scalability
- Stateless design allows horizontal scaling
- Connectors can be load-balanced
- DuckDB provides efficient in-memory or disk-based execution
- Caching reduces repeated API calls

## Security

### Authentication
- API connectors support bearer token auth
- Database connectors use connection strings
- File connectors use system permissions

### Data Privacy
- No data centralization (files stay in place)
- Results can be encrypted in transit
- Audit logging available via CrewAI

### Validation
- Schema validation before query execution
- Type checking in pydantic models
- Input sanitization for SQL queries

## Future Enhancements

1. **Distributed Execution**: Spark/Ray backend support
2. **Streaming**: Real-time data connectors
3. **Lineage Tracking**: Data origin and transformation tracking
4. **Advanced Caching**: Distributed cache (Redis)
5. **Performance Monitoring**: Query metrics and dashboards
6. **GraphQL Support**: Query graph APIs more efficiently
7. **Custom Functions**: User-defined functions in SQL
