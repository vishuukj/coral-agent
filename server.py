"""
Coral Agents - Web Server API

Simple FastAPI server for Coral Agents with web interface.
Run with: python server.py
Then visit: http://localhost:8000
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import json
from datetime import datetime
import asyncio

# Try to import Coral components, with graceful fallback
try:
    from src.core.engine import CoralEngine
    from src.core.data_crew import DataCrew
    from src.connectors import (
        APIConnectorConfig, APIConnector,
        DatabaseConnectorConfig, DatabaseConnector,
        FileConnectorConfig, FileConnector
    )
    CORAL_AVAILABLE = True
except ImportError:
    CORAL_AVAILABLE = False

app = FastAPI(
    title="🪸 Coral Agents API",
    description="Query any API, database, or file as SQL",
    version="0.1.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
engine = None
crew = None
connectors: Dict[str, Any] = {}


# Request/Response Models
class ConnectorRegisterRequest(BaseModel):
    name: str
    type: str  # "api", "database", "file"
    url: Optional[str] = None
    connection_string: Optional[str] = None
    file_path: Optional[str] = None
    auth_token: Optional[str] = None


class QueryRequest(BaseModel):
    sql: str
    optimize: bool = False


class QueryResponse(BaseModel):
    success: bool
    query: str
    results: Any = None
    error: Optional[str] = None
    execution_time: float = 0.0


# HTML Interface
HTML_INTERFACE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🪸 Coral Agents - Web Interface</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        header {
            background: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            text-align: center;
        }
        
        h1 {
            color: #667eea;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .subtitle {
            color: #666;
            font-size: 1.1em;
        }
        
        .main-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 20px;
        }
        
        .panel {
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .panel h2 {
            color: #667eea;
            margin-bottom: 15px;
            font-size: 1.3em;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }
        
        .form-group {
            margin-bottom: 15px;
        }
        
        label {
            display: block;
            margin-bottom: 5px;
            color: #333;
            font-weight: 500;
        }
        
        input, select, textarea {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-family: monospace;
            font-size: 0.9em;
        }
        
        textarea {
            resize: vertical;
            min-height: 100px;
        }
        
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-weight: bold;
            transition: transform 0.2s;
        }
        
        button:hover {
            transform: translateY(-2px);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        .results {
            background: #f5f5f5;
            padding: 15px;
            border-radius: 5px;
            margin-top: 15px;
            max-height: 300px;
            overflow-y: auto;
            font-family: monospace;
            font-size: 0.85em;
        }
        
        .status {
            padding: 10px;
            border-radius: 5px;
            margin-top: 10px;
            font-weight: bold;
        }
        
        .status.success {
            background: #d4edda;
            color: #155724;
        }
        
        .status.error {
            background: #f8d7da;
            color: #721c24;
        }
        
        .connector-list {
            display: grid;
            gap: 10px;
            max-height: 200px;
            overflow-y: auto;
        }
        
        .connector-item {
            background: #f0f0f0;
            padding: 10px;
            border-radius: 5px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .connector-name {
            font-weight: bold;
            color: #667eea;
        }
        
        .connector-type {
            font-size: 0.8em;
            color: #999;
        }
        
        .loading {
            display: inline-block;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: #667eea;
            animation: pulse 1.5s infinite;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .tab-buttons {
            display: flex;
            gap: 10px;
            margin-bottom: 15px;
        }
        
        .tab-button {
            padding: 8px 16px;
            background: #f0f0f0;
            border: 2px solid transparent;
            border-radius: 5px;
            cursor: pointer;
            font-weight: bold;
        }
        
        .tab-button.active {
            background: #667eea;
            color: white;
            border-color: #667eea;
        }
        
        .tab-content {
            display: none;
        }
        
        .tab-content.active {
            display: block;
        }
        
        @media (max-width: 768px) {
            .main-content {
                grid-template-columns: 1fr;
            }
            h1 {
                font-size: 1.5em;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🪸 Coral Agents</h1>
            <p class="subtitle">Query any API, database, or file as SQL • No ETL • No Warehouse</p>
        </header>
        
        <div class="main-content">
            <!-- Left Panel -->
            <div class="panel">
                <h2>📊 Connectors</h2>
                
                <div class="tab-buttons">
                    <button class="tab-button active" onclick="switchTab('tab-api')">API</button>
                    <button class="tab-button" onclick="switchTab('tab-db')">Database</button>
                    <button class="tab-button" onclick="switchTab('tab-file')">File</button>
                </div>
                
                <!-- API Connector -->
                <div id="tab-api" class="tab-content active">
                    <div class="form-group">
                        <label>Name:</label>
                        <input type="text" id="api-name" placeholder="e.g., github">
                    </div>
                    <div class="form-group">
                        <label>URL:</label>
                        <input type="text" id="api-url" placeholder="https://api.example.com/data">
                    </div>
                    <div class="form-group">
                        <label>Auth Token (optional):</label>
                        <input type="password" id="api-token" placeholder="Bearer token">
                    </div>
                    <button onclick="registerConnector('api')">Register API</button>
                </div>
                
                <!-- Database Connector -->
                <div id="tab-db" class="tab-content">
                    <div class="form-group">
                        <label>Name:</label>
                        <input type="text" id="db-name" placeholder="e.g., postgres">
                    </div>
                    <div class="form-group">
                        <label>Connection String:</label>
                        <input type="text" id="db-conn" placeholder="postgresql://user:pass@localhost/db">
                    </div>
                    <button onclick="registerConnector('database')">Register Database</button>
                </div>
                
                <!-- File Connector -->
                <div id="tab-file" class="tab-content">
                    <div class="form-group">
                        <label>Name:</label>
                        <input type="text" id="file-name" placeholder="e.g., sales">
                    </div>
                    <div class="form-group">
                        <label>File Path:</label>
                        <input type="text" id="file-path" placeholder="data/sales.csv">
                    </div>
                    <button onclick="registerConnector('file')">Register File</button>
                </div>
                
                <div id="status-register" class="status" style="display: none;"></div>
                
                <h3 style="margin-top: 30px; margin-bottom: 15px; color: #333;">Registered Connectors:</h3>
                <div id="connector-list" class="connector-list">
                    <p style="color: #999;">No connectors registered yet</p>
                </div>
            </div>
            
            <!-- Right Panel -->
            <div class="panel">
                <h2>💬 SQL Query</h2>
                <div class="form-group">
                    <label>SQL Query:</label>
                    <textarea id="query-input" placeholder="SELECT * FROM your_connector LIMIT 10">SELECT * FROM api LIMIT 5</textarea>
                </div>
                <div class="form-group">
                    <label>
                        <input type="checkbox" id="optimize-query"> Optimize query (use AI agents)
                    </label>
                </div>
                <button onclick="executeQuery()" style="width: 100%; padding: 12px;">🚀 Execute Query</button>
                
                <div id="status-query" class="status" style="display: none;"></div>
                
                <h3 style="margin-top: 30px; margin-bottom: 15px; color: #333;">Results:</h3>
                <div id="results" class="results">
                    <p style="color: #999;">Results will appear here...</p>
                </div>
            </div>
        </div>
        
        <!-- Bottom Info Panel -->
        <div class="panel">
            <h2>ℹ️ About Coral Agents</h2>
            <p style="margin-bottom: 10px;">
                <strong>Coral Agents</strong> is a SQL query engine that allows you to query any data source (APIs, Databases, Files) 
                using a single unified SQL interface. No ETL, no data warehouse, no glue code required.
            </p>
            <p style="margin-bottom: 10px;">
                <strong>Features:</strong> AI-powered query optimization, automatic schema discovery, multi-source joins, 
                intelligent caching, and production-ready error handling.
            </p>
            <p>
                <strong>Documentation:</strong> Check README.md, USAGE.md, and ARCHITECTURE.md for detailed information.
            </p>
        </div>
    </div>
    
    <script>
        const API_BASE = '/api';
        
        function switchTab(tabId) {
            // Hide all tabs
            document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-button').forEach(el => el.classList.remove('active'));
            
            // Show selected tab
            document.getElementById(tabId).classList.add('active');
            event.target.classList.add('active');
        }
        
        async function registerConnector(type) {
            try {
                let payload = { type };
                
                if (type === 'api') {
                    payload.name = document.getElementById('api-name').value;
                    payload.url = document.getElementById('api-url').value;
                    payload.auth_token = document.getElementById('api-token').value || undefined;
                } else if (type === 'database') {
                    payload.name = document.getElementById('db-name').value;
                    payload.connection_string = document.getElementById('db-conn').value;
                } else if (type === 'file') {
                    payload.name = document.getElementById('file-name').value;
                    payload.file_path = document.getElementById('file-path').value;
                }
                
                if (!payload.name) {
                    showStatus('register', 'error', 'Please provide a name');
                    return;
                }
                
                showStatus('register', 'loading', 'Registering...');
                
                const response = await fetch(`${API_BASE}/connectors`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    showStatus('register', 'success', `✓ Connector "${payload.name}" registered`);
                    loadConnectors();
                    // Clear form
                    if (type === 'api') {
                        document.getElementById('api-name').value = '';
                        document.getElementById('api-url').value = '';
                    }
                } else {
                    showStatus('register', 'error', data.detail || 'Failed to register');
                }
            } catch (error) {
                showStatus('register', 'error', error.message);
            }
        }
        
        async function executeQuery() {
            try {
                const sql = document.getElementById('query-input').value;
                const optimize = document.getElementById('optimize-query').checked;
                
                if (!sql.trim()) {
                    showStatus('query', 'error', 'Please enter a query');
                    return;
                }
                
                showStatus('query', 'loading', 'Executing...');
                
                const response = await fetch(`${API_BASE}/query`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ sql, optimize })
                });
                
                const data = await response.json();
                
                if (response.ok && data.success) {
                    showStatus('query', 'success', `✓ Query executed in ${data.execution_time.toFixed(3)}s`);
                    displayResults(data.results);
                } else {
                    showStatus('query', 'error', data.error || 'Query failed');
                    displayResults(null);
                }
            } catch (error) {
                showStatus('query', 'error', error.message);
                displayResults(null);
            }
        }
        
        async function loadConnectors() {
            try {
                const response = await fetch(`${API_BASE}/connectors`);
                const data = await response.json();
                
                const list = document.getElementById('connector-list');
                
                if (data.connectors && data.connectors.length > 0) {
                    list.innerHTML = data.connectors.map(c => `
                        <div class="connector-item">
                            <div>
                                <div class="connector-name">${c.name}</div>
                                <div class="connector-type">${c.type}</div>
                            </div>
                        </div>
                    `).join('');
                } else {
                    list.innerHTML = '<p style="color: #999;">No connectors registered yet</p>';
                }
            } catch (error) {
                console.error('Failed to load connectors:', error);
            }
        }
        
        function displayResults(results) {
            const resultsDiv = document.getElementById('results');
            
            if (!results) {
                resultsDiv.innerHTML = '<p style="color: #999;">No results</p>';
                return;
            }
            
            if (Array.isArray(results) && results.length > 0) {
                resultsDiv.innerHTML = '<pre>' + JSON.stringify(results, null, 2) + '</pre>';
            } else if (typeof results === 'object') {
                resultsDiv.innerHTML = '<pre>' + JSON.stringify(results, null, 2) + '</pre>';
            } else {
                resultsDiv.innerHTML = '<pre>' + String(results) + '</pre>';
            }
        }
        
        function showStatus(type, status, message) {
            const statusDiv = document.getElementById(`status-${type}`);
            statusDiv.className = `status ${status}`;
            statusDiv.textContent = message;
            statusDiv.style.display = 'block';
        }
        
        // Load connectors on page load
        window.addEventListener('load', loadConnectors);
    </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the web interface."""
    return HTML_INTERFACE


@app.get("/api/status")
async def status():
    """Get server status."""
    return {
        "status": "running",
        "timestamp": datetime.now().isoformat(),
        "coral_available": CORAL_AVAILABLE,
        "connectors_count": len(connectors)
    }


@app.get("/api/connectors")
async def list_connectors():
    """List registered connectors."""
    connector_list = [
        {
            "name": name,
            "type": type(conn).__name__.replace("Connector", "").lower()
        }
        for name, conn in connectors.items()
    ]
    return {"connectors": connector_list}


@app.post("/api/connectors")
async def register_connector(req: ConnectorRegisterRequest):
    """Register a new connector."""
    if not CORAL_AVAILABLE:
        raise HTTPException(status_code=503, detail="Coral Agents not available")
    
    try:
        if req.type == "api":
            config = APIConnectorConfig(
                name=req.name,
                url=req.url or "",
                auth_token=req.auth_token
            )
            connector = APIConnector(config)
        elif req.type == "database":
            config = DatabaseConnectorConfig(
                name=req.name,
                connection_string=req.connection_string or ""
            )
            connector = DatabaseConnector(config)
        elif req.type == "file":
            config = FileConnectorConfig(
                name=req.name,
                file_path=req.file_path or ""
            )
            connector = FileConnector(config)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown connector type: {req.type}")
        
        connectors[req.name] = connector
        
        return {
            "success": True,
            "name": req.name,
            "type": req.type,
            "message": f"Connector '{req.name}' registered successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/query")
async def execute_query(req: QueryRequest):
    """Execute a SQL query."""
    if not CORAL_AVAILABLE:
        raise HTTPException(status_code=503, detail="Coral Agents not available")
    
    import time
    start_time = time.time()
    
    try:
        # Initialize engine if needed
        global engine
        if engine is None:
            engine = CoralEngine()
        
        # Register all connectors with engine
        for name, connector in connectors.items():
            engine.register_connector(name, connector)
        
        # Execute query
        results = engine.execute(req.sql)
        execution_time = time.time() - start_time
        
        # Convert results to serializable format
        if results and isinstance(results, list):
            serializable_results = [
                {k: str(v) if not isinstance(v, (int, float, bool, str, type(None))) else v 
                 for k, v in row.items()} 
                if isinstance(row, dict) else row
                for row in results
            ]
        else:
            serializable_results = results
        
        return QueryResponse(
            success=True,
            query=req.sql,
            results=serializable_results,
            execution_time=execution_time
        ).dict()
    except Exception as e:
        return QueryResponse(
            success=False,
            query=req.sql,
            error=str(e),
            execution_time=time.time() - start_time
        ).dict()


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    
    print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║           🪸 CORAL AGENTS - WEB SERVER STARTING                ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝

✓ FastAPI server starting...
✓ Coral Agents: {}

🌐 Open your browser and go to:

   👉 http://localhost:8000

📊 API Documentation:
   👉 http://localhost:8000/docs

Press Ctrl+C to stop the server.
""".format("Available" if CORAL_AVAILABLE else "⚠️  Not available (install dependencies)"))
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
