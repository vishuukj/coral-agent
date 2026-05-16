"""Example: Query CSV files with SQL."""

import asyncio
from pathlib import Path
from src.core.engine import CoralEngine
from src.connectors import FileConnectorConfig, FileConnector


async def main():
    """Example of querying CSV files with SQL."""
    
    # Create engine
    engine = CoralEngine()
    
    # Create sample CSV files for demonstration
    sample_sales_csv = """product_id,amount,date,region
1,100,2024-01-15,North
2,250,2024-01-15,South
1,150,2024-01-16,North
3,300,2024-01-16,East
2,200,2024-01-17,South"""
    
    sample_products_csv = """product_id,name,category,price
1,Widget A,Tools,50
2,Widget B,Tools,80
3,Gadget X,Electronics,200"""
    
    # Write sample files
    sales_file = "/tmp/sales.csv"
    products_file = "/tmp/products.csv"
    
    Path(sales_file).write_text(sample_sales_csv)
    Path(products_file).write_text(sample_products_csv)
    
    # Register file connectors
    sales_config = FileConnectorConfig(
        name="sales",
        file_path=sales_file,
        file_type="csv"
    )
    sales_connector = FileConnector(sales_config)
    engine.register_connector("sales", sales_connector)
    
    products_config = FileConnectorConfig(
        name="products",
        file_path=products_file,
        file_type="csv"
    )
    products_connector = FileConnector(products_config)
    engine.register_connector("products", products_connector)
    
    # Query joining two CSV files
    query = """
        SELECT 
            p.name,
            p.category,
            COUNT(s.product_id) as num_sales,
            ROUND(AVG(s.amount), 2) as avg_sale_amount,
            ROUND(SUM(s.amount), 2) as total_revenue
        FROM products p
        LEFT JOIN sales s ON p.product_id = s.product_id
        GROUP BY p.product_id, p.name, p.category
        ORDER BY total_revenue DESC
    """
    
    print("Example: Query CSV files with SQL")
    print("===================================\n")
    print("Query:")
    print(query)
    print("\nResults:")
    
    try:
        results = engine.execute(query)
        if results:
            print("\nRows found:")
            for row in results:
                print(row)
        else:
            print("No results returned. Note: DuckDB integration with file connectors")
            print("would require additional setup for full querying capabilities.")
    except Exception as e:
        print(f"Error: {e}")
        print("\nTip: For full SQL querying of files, use DuckDB's built-in")
        print("read_csv() and other read_* functions directly.")


if __name__ == "__main__":
    asyncio.run(main())
