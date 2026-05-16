"""Example: Using Data Crew with agent coordination."""

import asyncio
from src.core.data_crew import DataCrew
from src.connectors import APIConnectorConfig, APIConnector


async def main():
    """Example of using Data Crew for agent-coordinated querying."""
    
    # Create a data crew
    crew = DataCrew(enable_optimization=True)
    
    # Register a connector
    github_config = APIConnectorConfig(
        name="github",
        url="https://api.github.com/repos/duckdb/duckdb",
        method="GET"
    )
    github_connector = APIConnector(github_config)
    crew.register_connector("github", github_connector)
    
    # Explore available data
    print("Step 1: Exploring data sources...")
    print("=" * 50)
    try:
        exploration = crew.explore_sources(["github"])
        print(exploration)
    except Exception as e:
        print(f"Note: Exploration requires CrewAI setup: {e}")
    
    print("\n" + "=" * 50)
    print("\nStep 2: Planning query execution...")
    print("=" * 50)
    
    query = """
        SELECT name, stars, language 
        FROM github 
        WHERE stars > 100
    """
    
    try:
        plan = crew.plan_query(query)
        print(plan)
    except Exception as e:
        print(f"Note: Query planning requires CrewAI setup: {e}")
    
    print("\n" + "=" * 50)
    print("\nStep 3: Optimizing query...")
    print("=" * 50)
    
    try:
        optimized = crew.optimize_query(query)
        print("Optimized query:")
        print(optimized)
    except Exception as e:
        print(f"Note: Query optimization requires CrewAI setup: {e}")
    
    print("\n" + "=" * 50)
    print("\nStep 4: Executing query...")
    print("=" * 50)
    
    try:
        results = crew.query(query, optimize=True)
        print("Results:")
        print(results)
    except Exception as e:
        print(f"Execution completed with note: {e}")


if __name__ == "__main__":
    asyncio.run(main())
