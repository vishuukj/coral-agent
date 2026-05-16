"""CLI for interactive querying with Coral Agents."""

import sys
import asyncio
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.syntax import Syntax

from src.core.engine import CoralEngine
from src.core.data_crew import DataCrew
from src.connectors import (
    APIConnectorConfig, APIConnector,
    DatabaseConnectorConfig, DatabaseConnector,
    FileConnectorConfig, FileConnector
)


console = Console()


def print_welcome():
    """Print welcome message."""
    console.print(
        "\n[bold cyan]🪸 Coral Agents - SQL Query Engine[/bold cyan]\n"
        "Query APIs, databases, and files with SQL - no ETL required!\n"
    )


def print_help():
    """Print help message."""
    help_text = """
[bold]Commands:[/bold]
  
  [cyan]api[/cyan] <name> <url>              Register API connector
  [cyan]db[/cyan] <name> <connection_str>    Register database connector
  [cyan]file[/cyan] <name> <path>            Register file connector
  [cyan]list[/cyan]                          List registered connectors
  [cyan]schema[/cyan]                        Show schemas of all connectors
  [cyan]query[/cyan] <sql>                   Execute SQL query
  [cyan]plan[/cyan] <sql>                    Plan query execution
  [cyan]optimize[/cyan] <sql>                Optimize query
  [cyan]clear[/cyan]                         Clear all connectors
  [cyan]help[/cyan]                          Show this message
  [cyan]exit[/cyan] / [cyan]quit[/cyan]      Exit the CLI

[bold]Examples:[/bold]
  
  api github https://api.github.com/repos/duckdb/duckdb
  query SELECT * FROM github LIMIT 5
  
  db local postgresql://localhost/mydb
  query SELECT COUNT(*) FROM local.users
  
  file sales data/sales.csv
  query SELECT SUM(amount) FROM sales

[bold]Tips:[/bold]
  - Use [yellow]?[/yellow] for quick help
  - Use [yellow]tab[/yellow] for autocompletion (when available)
  - Multi-line queries: end with [yellow];[/yellow]
"""
    console.print(help_text)


async def register_api_connector(crew: DataCrew, name: str, url: str):
    """Register an API connector."""
    try:
        config = APIConnectorConfig(name=name, url=url)
        connector = APIConnector(config)
        crew.register_connector(name, connector)
        console.print(f"[green]✓[/green] Registered API connector: {name}")
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")


async def register_db_connector(crew: DataCrew, name: str, conn_str: str):
    """Register a database connector."""
    try:
        config = DatabaseConnectorConfig(name=name, connection_string=conn_str)
        connector = DatabaseConnector(config)
        crew.register_connector(name, connector)
        console.print(f"[green]✓[/green] Registered database connector: {name}")
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")


async def register_file_connector(crew: DataCrew, name: str, path: str):
    """Register a file connector."""
    try:
        if not Path(path).exists():
            console.print(f"[red]✗[/red] File not found: {path}")
            return
        
        config = FileConnectorConfig(name=name, file_path=path)
        connector = FileConnector(config)
        crew.register_connector(name, connector)
        console.print(f"[green]✓[/green] Registered file connector: {name}")
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")


async def execute_query(crew: DataCrew, query: str):
    """Execute a SQL query."""
    try:
        console.print("[cyan]Executing query...[/cyan]")
        results = crew.query(query)
        
        if results:
            table = Table(title="Query Results")
            # Add columns from first result
            if isinstance(results[0], dict):
                for key in results[0].keys():
                    table.add_column(key)
                for row in results:
                    table.add_row(*[str(v) for v in row.values()])
            else:
                table.add_column("Result")
                for row in results:
                    table.add_row(str(row))
            
            console.print(table)
        else:
            console.print("[yellow]No results returned[/yellow]")
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")


async def main():
    """Main CLI loop."""
    print_welcome()
    
    crew = DataCrew(enable_optimization=True)
    
    print_help()
    
    while True:
        try:
            # Get user input
            user_input = console.input("[bold cyan]coral>[/bold cyan] ").strip()
            
            if not user_input:
                continue
            
            # Parse command
            parts = user_input.split(None, 1)
            command = parts[0].lower() if parts else ""
            args = parts[1] if len(parts) > 1 else ""
            
            if command == "exit" or command == "quit":
                console.print("\n[cyan]Goodbye![/cyan]\n")
                break
            elif command == "help" or command == "?":
                print_help()
            elif command == "list":
                console.print("[bold]Registered connectors:[/bold]")
                if crew.engine.connectors:
                    for name in crew.engine.connectors:
                        console.print(f"  • {name}")
                else:
                    console.print("  (none)")
            elif command == "schema":
                try:
                    schemas = asyncio.run(crew.engine.get_available_tables())
                    console.print("[bold]Available schemas:[/bold]")
                    for source, schema in schemas.items():
                        console.print(f"\n  [cyan]{source}[/cyan]")
                        for table, columns in schema.items():
                            console.print(f"    • {table}: {', '.join(columns)}")
                except Exception as e:
                    console.print(f"[red]Error:[/red] {e}")
            elif command == "clear":
                crew.engine.connectors.clear()
                console.print("[green]✓[/green] Cleared all connectors")
            elif command == "api":
                api_parts = args.split(None, 1)
                if len(api_parts) < 2:
                    console.print("[red]Usage:[/red] api <name> <url>")
                else:
                    await register_api_connector(crew, api_parts[0], api_parts[1])
            elif command == "db":
                db_parts = args.split(None, 1)
                if len(db_parts) < 2:
                    console.print("[red]Usage:[/red] db <name> <connection_string>")
                else:
                    await register_db_connector(crew, db_parts[0], db_parts[1])
            elif command == "file":
                file_parts = args.split(None, 1)
                if len(file_parts) < 2:
                    console.print("[red]Usage:[/red] file <name> <path>")
                else:
                    await register_file_connector(crew, file_parts[0], file_parts[1])
            elif command == "query":
                if not args:
                    console.print("[red]Usage:[/red] query <sql>")
                else:
                    await execute_query(crew, args)
            elif command == "plan":
                if not args:
                    console.print("[red]Usage:[/red] plan <sql>")
                else:
                    try:
                        plan = crew.plan_query(args)
                        console.print("[bold]Query Plan:[/bold]")
                        console.print(plan)
                    except Exception as e:
                        console.print(f"[yellow]Note:[/yellow] {e}")
            elif command == "optimize":
                if not args:
                    console.print("[red]Usage:[/red] optimize <sql>")
                else:
                    try:
                        optimized = crew.optimize_query(args)
                        console.print("[bold]Optimized Query:[/bold]")
                        syntax = Syntax(optimized, "sql", theme="monokai", line_numbers=False)
                        console.print(syntax)
                    except Exception as e:
                        console.print(f"[yellow]Note:[/yellow] {e}")
            else:
                console.print(f"[red]Unknown command:[/red] {command}")
                console.print("Type [cyan]help[/cyan] for available commands")
        
        except KeyboardInterrupt:
            console.print("\n[cyan]Goodbye![/cyan]\n")
            break
        except Exception as e:
            console.print(f"[red]Error:[/red] {e}")


if __name__ == "__main__":
    asyncio.run(main())
