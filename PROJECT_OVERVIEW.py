"""
Coral Agents - Project Overview & Getting Started

🪸 SQL Query Agents Powered by Coral/DuckDB
Query any API, database, or file as SQL. No ETL, no warehouse, no glue code.
"""

PROJECT_STRUCTURE = """
coral_agents/
│
├── 📄 README.md               # Project overview
├── 📄 QUICKSTART.md           # Quick start guide  
├── 📄 ARCHITECTURE.md         # System design & components
├── 📄 CONTRIBUTING.md         # Contributing guidelines
├── 📄 USAGE.md                # Comprehensive usage guide
├── 📄 pyproject.toml          # Package configuration & dependencies
├── 📄 .gitignore              # Git ignore rules
│
├── 🔧 src/                    # Source code
│   ├── 📄 __init__.py
│   ├── 📄 config.py           # Configuration management
│   │
│   ├── 🔧 core/               # Core engine & orchestration
│   │   ├── 📄 engine.py       # DuckDB-based Coral engine
│   │   ├── 📄 data_crew.py    # Agent orchestrator
│   │   └── 📄 __init__.py
│   │
│   ├── 🔧 connectors/         # Data source adapters
│   │   ├── 📄 base.py         # Abstract connector base class
│   │   ├── 📄 api_connector.py    # REST API connector
│   │   ├── 📄 database_connector.py # Database connector
│   │   ├── 📄 file_connector.py    # CSV/JSON/Parquet connector
│   │   └── 📄 __init__.py
│   │
│   └── 🔧 agents/             # AI-powered agents (CrewAI)
│       ├── 📄 query_planner.py    # Query planning agent
│       ├── 📄 data_explorer.py    # Data discovery agent
│       ├── 📄 sql_optimizer.py    # Query optimization agent
│       └── 📄 __init__.py
│
├── 📚 examples/               # Example scripts
│   ├── 📄 01_api_and_db.py        # Query API + Database
│   ├── 📄 02_query_csv.py         # Query CSV files
│   ├── 📄 03_data_crew.py         # Data crew workflow
│   ├── 📄 04_advanced_workflow.py # Advanced multi-source analytics
│   └── 📄 cli.py                  # Interactive CLI
│
├── 🧪 tests/                  # Test suite
│   ├── 📄 __init__.py
│   └── 📄 test_core.py        # Core functionality tests
│
└── 🚀 quickstart.py           # Setup automation script
"""

QUICK_START = """
═══════════════════════════════════════════════════════════════
                     QUICK START GUIDE
═══════════════════════════════════════════════════════════════

1. INSTALLATION

   # Clone and setup
   cd coral_agents
   python -m venv venv
   source venv/bin/activate      # Windows: venv\\Scripts\\activate
   pip install -e .

   # Or run the quick setup
   python quickstart.py


2. BASIC USAGE

   from src.core.engine import CoralEngine
   from src.connectors import APIConnectorConfig, APIConnector

   # Create engine
   engine = CoralEngine()

   # Register API connector
   config = APIConnectorConfig(
       name="github",
       url="https://api.github.com/repos/duckdb/duckdb"
   )
   engine.register_connector("github", APIConnector(config))

   # Query with SQL
   results = engine.query("SELECT * FROM github")
   print(results)


3. USING DATA CREW (WITH AI AGENTS)

   from src.core.data_crew import DataCrew

   # Create crew with optimization
   crew = DataCrew(enable_optimization=True)

   # Register sources
   crew.register_connector("source1", connector1)
   crew.register_connector("source2", connector2)

   # Query with optional optimization
   results = crew.query('''
       SELECT * FROM source1 s1
       JOIN source2 s2 ON s1.id = s2.id
       WHERE s1.status = "active"
   ''', optimize=True)


4. INTERACTIVE CLI

   python examples/cli.py

   Commands:
   > api github https://api.github.com/repos/duckdb/duckdb
   > query SELECT * FROM github LIMIT 5
   > list
   > schema
   > help


5. RUN EXAMPLES

   # Multi-source querying
   python examples/03_data_crew.py

   # Advanced workflow
   python examples/04_advanced_workflow.py


6. RUN TESTS

   pip install -e ".[dev]"
   pytest
   pytest --cov=src  # With coverage
"""

KEY_FEATURES = """
═══════════════════════════════════════════════════════════════
                     KEY FEATURES
═══════════════════════════════════════════════════════════════

✓ MULTIPLE DATA SOURCES
  • REST APIs with authentication
  • Relational databases (PostgreSQL, MySQL, SQLite, Snowflake, BigQuery)
  • Files (CSV, JSON, Parquet, Excel)
  • Join across heterogeneous sources with one SQL query

✓ AI-POWERED AGENTS (CrewAI)
  • Query Planner - Analyzes and creates execution plans
  • Data Explorer - Discovers schemas and catalogs data
  • SQL Optimizer - Suggests query improvements

✓ NO ETL / NO WAREHOUSE
  • Direct querying without data movement
  • In-memory or disk-based execution
  • Automatic caching with TTL

✓ POWERFUL SQL ENGINE
  • Built on DuckDB (serverless, lightweight)
  • Full SQL support (joins, aggregations, subqueries)
  • Push-down optimization to source systems

✓ PRODUCTION READY
  • Caching layer
  • Error handling
  • Connection pooling
  • Async query execution
"""

ARCHITECTURE_OVERVIEW = """
═══════════════════════════════════════════════════════════════
                  ARCHITECTURE OVERVIEW
═══════════════════════════════════════════════════════════════

User Query
    ↓
DataCrew (Agent Orchestrator)
    ├→ QueryPlanner Agent (optional)
    ├→ SQLOptimizer Agent (optional)  
    └→ Execute via CoralEngine
        ├→ Connector 1 (API)
        ├→ Connector 2 (Database)
        └→ Connector 3 (File)
    ↓
DuckDB Query Execution
    ├─ Parse SQL
    ├─ Join results
    ├─ Apply filters
    └─ Aggregate/Sort
    ↓
Results

CONNECTOR INTERFACE (Unified)
─────────────────────────────────────────────────────

class Connector(ABC):
    async def get_schema() → Dict[str, List[str]]
        # Returns available tables and columns
    
    async def execute_query(query: str) → List[Dict[str, Any]]
        # Executes query and returns records
"""

EXAMPLE_SCENARIOS = """
═══════════════════════════════════════════════════════════════
                  EXAMPLE SCENARIOS
═══════════════════════════════════════════════════════════════

SCENARIO 1: Join API + Database
────────────────────────────────
SELECT 
    g.name,
    g.stars,
    db.contributors_count
FROM api('https://api.github.com/repos/X/Y') g
JOIN database('postgresql://localhost/stats') db
    ON g.name = db.project_name
WHERE g.stars > 100

SCENARIO 2: Multi-file Analytics
────────────────────────────────
SELECT 
    p.category,
    SUM(s.amount) as revenue
FROM file('sales.csv') s
JOIN file('products.parquet') p
    ON s.product_id = p.id
GROUP BY p.category
ORDER BY revenue DESC

SCENARIO 3: Real-time Dashboard
────────────────────────────────
SELECT 
    users.name,
    COUNT(orders.id) as order_count,
    SUM(orders.total) as lifetime_value
FROM api('https://api.example.com/users') users
LEFT JOIN db('postgresql://localhost/orders') orders
    ON users.id = orders.user_id
GROUP BY users.name
"""

FILE_DESCRIPTIONS = """
═══════════════════════════════════════════════════════════════
                  FILE DESCRIPTIONS
═══════════════════════════════════════════════════════════════

CORE FILES
──────────
engine.py
  Main DuckDB-based query execution engine. Manages connectors,
  executes SQL, and handles result caching.

data_crew.py
  High-level orchestrator that coordinates CrewAI agents for
  query planning, optimization, and execution.

CONNECTORS
──────────
base.py
  Abstract base class defining the connector interface:
  - get_schema() → schema information
  - execute_query() → execute and return records

api_connector.py
  REST API connector with:
  - Authentication support
  - JSON path extraction
  - Automatic schema detection
  - Result caching

database_connector.py
  SQL database connector supporting:
  - PostgreSQL, MySQL, SQLite, Snowflake, BigQuery
  - Connection pooling
  - Direct SQL pass-through

file_connector.py
  File-based connector for:
  - CSV, JSON, Parquet, Excel formats
  - Auto-format detection
  - Pandas DataFrame backend

AGENTS
──────
query_planner.py
  CrewAI agent that analyzes SQL queries and creates
  optimal execution plans.

data_explorer.py
  CrewAI agent that discovers available data sources,
  schemas, and relationships.

sql_optimizer.py
  CrewAI agent that optimizes SQL queries for
  performance and efficiency.

CONFIGURATION
──────────────
config.py
  Configuration management:
  - Load from environment variables
  - Manage defaults
  - Runtime configuration changes

EXAMPLES
────────
01_api_and_db.py
  Demonstrates querying GitHub API + PostgreSQL database

02_query_csv.py
  Shows how to query and join CSV files

03_data_crew.py
  Example using Data Crew with agents

04_advanced_workflow.py
  Full end-to-end analytics workflow with all features

cli.py
  Interactive command-line interface for exploratory querying

TESTS
─────
test_core.py
  Unit tests for:
  - Engine creation and query execution
  - Connector registration
  - Schema detection
  - File handling
"""

NEXT_STEPS = """
═══════════════════════════════════════════════════════════════
                    NEXT STEPS
═══════════════════════════════════════════════════════════════

1. EXPLORE THE CODE
   - Read ARCHITECTURE.md for system design
   - Browse examples/ directory
   - Check USAGE.md for comprehensive guide

2. SET UP YOUR FIRST CONNECTOR
   - Create a .env file with your API key or database URL
   - Register a connector
   - Test with a simple query

3. BUILD AN EXAMPLE
   - Start with examples/01_api_and_db.py
   - Replace URLs/connections with your own
   - Run and experiment

4. INTEGRATE INTO YOUR PROJECT
   - Install as a package
   - Import DataCrew or CoralEngine
   - Build your data workflows

5. CONTRIBUTE
   - Report issues
   - Submit feature requests
   - Send pull requests (see CONTRIBUTING.md)

6. EXPLORE ADVANCED FEATURES
   - Query planning with agents
   - SQL optimization
   - Performance tuning
   - Custom connectors

DOCUMENTATION
──────────────
📖 README.md        - Overview and features
📖 QUICKSTART.md    - Rapid start guide
📖 USAGE.md         - Comprehensive usage guide
📖 ARCHITECTURE.md  - System design details
📖 CONTRIBUTING.md  - How to contribute
"""

DEPENDENCIES = """
═══════════════════════════════════════════════════════════════
                  KEY DEPENDENCIES
═══════════════════════════════════════════════════════════════

CORE
────
duckdb              # SQL query engine
sqlalchemy          # Database abstraction
pandas              # Data manipulation
pydantic            # Data validation

AGENTS
──────
crewai              # Agent orchestration
crewai-tools        # Agent utilities

API SUPPORT
──────────
httpx               # Async HTTP client
pyarrow             # Data serialization

UTILITIES
─────────
python-dotenv       # Environment variable management
rich                # Terminal formatting
pyyaml              # YAML parsing

DEVELOPMENT
───────────
pytest              # Testing framework
pytest-asyncio      # Async test support
black               # Code formatting
ruff                # Linting
mypy                # Type checking
"""

if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║                  🪸 CORAL AGENTS 🪸                            ║
║                                                                ║
║     Query any API, database, or file as SQL                   ║
║     Powered by DuckDB & CrewAI Agents                         ║
║     No ETL • No Warehouse • No Glue Code                      ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)
    
    print(PROJECT_STRUCTURE)
    print(QUICK_START)
    print(KEY_FEATURES)
    print(ARCHITECTURE_OVERVIEW)
    print(EXAMPLE_SCENARIOS)
    print(FILE_DESCRIPTIONS)
    print(NEXT_STEPS)
    print(DEPENDENCIES)
    
    print("""
╔════════════════════════════════════════════════════════════════╗
║                  GET STARTED NOW!                             ║
║                                                                ║
║  1. Read README.md in the coral_agents/ directory             ║
║  2. Run: python quickstart.py                                 ║
║  3. Try: python examples/cli.py                               ║
║                                                                ║
║  Questions? Check USAGE.md or ARCHITECTURE.md                 ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)
