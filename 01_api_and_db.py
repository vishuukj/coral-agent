"""Example: Query a REST API and a database together."""

import asyncio
from src.core.engine import CoralEngine
from src.connectors import APIConnectorConfig, APIConnector, DatabaseConnectorConfig, DatabaseConnector


async def main():
    """Example of querying API and database with SQL."""
    
    # Create engine
    engine = CoralEngine()
    
    # Register API connector for GitHub repos
    github_api_config = APIConnectorConfig(
        name="github_repos",
        url="https://api.github.com/repos/duckdb/duckdb",
        method="GET"
    )
    github_connector = APIConnector(github_api_config)
    engine.register_connector("github_repos", github_connector)
    
    # Register database connector (example with PostgreSQL)
    # Requires actual database, this is a template
    db_config = DatabaseConnectorConfig(
        name="analytics_db",
        connection_string="postgresql://user:password@localhost/analytics"
    )
    db_connector = DatabaseConnector(db_config)
    engine.register_connector("analytics_db", db_connector)
    
    # Query combining both sources
    query = """
        SELECT 
            g.name,
            g.description,
            CAST(g.stargazers_count AS INT) as stars,
            g.language,
            a.total_downloads
        FROM github_repos g
        LEFT JOIN analytics_db.downloads a
            ON g.name = a.project_name
        WHERE CAST(g.stargazers_count AS INT) > 1000
        ORDER BY CAST(g.stargazers_count AS INT) DESC
    """
    
    print("Executing query:")
    print(query)
    print("\nResults:")
    
    try:
        results = engine.execute(query)
        for row in results:
            print(row)
    except Exception as e:
        print(f"Error: {e}")
        print("Note: This example requires an actual database connection")


if __name__ == "__main__":
    asyncio.run(main())
