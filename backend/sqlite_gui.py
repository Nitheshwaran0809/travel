"""
SQLite GUI for Smart Travel Planner Database
Separate web interface for database management
"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import sqlite3
import json
import uvicorn
from typing import List, Dict, Any

app = FastAPI(title="SQLite Database GUI")

DATABASE_PATH = "travel_planner.db"

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_table_info() -> List[Dict[str, Any]]:
    """Get information about all tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get all table names
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    table_info = []
    for table in tables:
        table_name = table['name']
        
        # Get table schema
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        # Get row count
        cursor.execute(f"SELECT COUNT(*) as count FROM {table_name}")
        count = cursor.fetchone()['count']
        
        table_info.append({
            'name': table_name,
            'columns': [dict(col) for col in columns],
            'row_count': count
        })
    
    conn.close()
    return table_info

@app.get("/", response_class=HTMLResponse)
async def database_gui():
    """Main database GUI interface"""
    
    table_info = get_table_info()
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Smart Travel Planner - Database GUI</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <script>
            tailwind.config = {{
                theme: {{
                    extend: {{
                        colors: {{
                            turquoise: {{
                                50: '#f0fdfa',
                                500: '#14b8a6',
                                600: '#0d9488',
                                700: '#0f766e'
                            }}
                        }}
                    }}
                }}
            }}
        </script>
    </head>
    <body class="bg-gray-50">
        <div class="min-h-screen">
            <!-- Header -->
            <div class="bg-white shadow-sm border-b">
                <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
                    <div class="flex items-center justify-between">
                        <h1 class="text-2xl font-bold text-gray-900">🗃️ SQLite Database GUI</h1>
                        <div class="text-sm text-gray-500">Smart Travel Planner Database</div>
                    </div>
                </div>
            </div>

            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                <!-- Database Overview -->
                <div class="bg-white rounded-lg shadow-sm p-6 mb-8">
                    <h2 class="text-xl font-semibold text-gray-900 mb-4">Database Overview</h2>
                    <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div class="bg-turquoise-50 p-4 rounded-lg">
                            <div class="text-2xl font-bold text-turquoise-600">{len(table_info)}</div>
                            <div class="text-sm text-gray-600">Total Tables</div>
                        </div>
                        <div class="bg-blue-50 p-4 rounded-lg">
                            <div class="text-2xl font-bold text-blue-600">{sum(t['row_count'] for t in table_info)}</div>
                            <div class="text-sm text-gray-600">Total Records</div>
                        </div>
                        <div class="bg-green-50 p-4 rounded-lg">
                            <div class="text-2xl font-bold text-green-600">SQLite</div>
                            <div class="text-sm text-gray-600">Database Type</div>
                        </div>
                    </div>
                </div>

                <!-- Tables -->
                <div class="space-y-6">
    """
    
    for table in table_info:
        html_content += f"""
                    <div class="bg-white rounded-lg shadow-sm">
                        <div class="p-6 border-b border-gray-200">
                            <div class="flex items-center justify-between">
                                <h3 class="text-lg font-semibold text-gray-900">📋 {table['name']}</h3>
                                <div class="flex items-center space-x-4">
                                    <span class="text-sm text-gray-500">{table['row_count']} records</span>
                                    <button onclick="viewTableData('{table['name']}')" 
                                            class="bg-turquoise-500 text-white px-3 py-1 rounded text-sm hover:bg-turquoise-600">
                                        View Data
                                    </button>
                                </div>
                            </div>
                        </div>
                        
                        <div class="p-6">
                            <h4 class="font-medium text-gray-900 mb-3">Columns</h4>
                            <div class="overflow-x-auto">
                                <table class="min-w-full divide-y divide-gray-200">
                                    <thead class="bg-gray-50">
                                        <tr>
                                            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                                            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
                                            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Nullable</th>
                                            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Primary Key</th>
                                        </tr>
                                    </thead>
                                    <tbody class="bg-white divide-y divide-gray-200">
        """
        
        for col in table['columns']:
            html_content += f"""
                                        <tr>
                                            <td class="px-4 py-2 text-sm font-medium text-gray-900">{col['name']}</td>
                                            <td class="px-4 py-2 text-sm text-gray-500">{col['type']}</td>
                                            <td class="px-4 py-2 text-sm text-gray-500">{'No' if col['notnull'] else 'Yes'}</td>
                                            <td class="px-4 py-2 text-sm text-gray-500">{'Yes' if col['pk'] else 'No'}</td>
                                        </tr>
            """
        
        html_content += """
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
        """
    
    html_content += """
                </div>

                <!-- Data Viewer Modal -->
                <div id="dataModal" class="fixed inset-0 bg-black bg-opacity-50 hidden z-50">
                    <div class="flex items-center justify-center min-h-screen p-4">
                        <div class="bg-white rounded-lg max-w-6xl w-full max-h-[80vh] overflow-hidden">
                            <div class="p-6 border-b border-gray-200">
                                <div class="flex items-center justify-between">
                                    <h3 id="modalTitle" class="text-lg font-semibold text-gray-900">Table Data</h3>
                                    <button onclick="closeModal()" class="text-gray-400 hover:text-gray-600">
                                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                                        </svg>
                                    </button>
                                </div>
                            </div>
                            <div id="modalContent" class="p-6 overflow-auto max-h-[60vh]">
                                Loading...
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            async function viewTableData(tableName) {
                document.getElementById('modalTitle').textContent = `Data: ${tableName}`;
                document.getElementById('dataModal').classList.remove('hidden');
                
                try {
                    const response = await fetch(`/table/${tableName}`);
                    const data = await response.json();
                    
                    let html = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-gray-200">';
                    
                    if (data.length > 0) {
                        // Headers
                        html += '<thead class="bg-gray-50"><tr>';
                        Object.keys(data[0]).forEach(key => {
                            html += `<th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">${key}</th>`;
                        });
                        html += '</tr></thead>';
                        
                        // Data rows
                        html += '<tbody class="bg-white divide-y divide-gray-200">';
                        data.forEach(row => {
                            html += '<tr>';
                            Object.values(row).forEach(value => {
                                let displayValue = value;
                                if (typeof value === 'string' && value.length > 100) {
                                    displayValue = value.substring(0, 100) + '...';
                                }
                                html += `<td class="px-4 py-2 text-sm text-gray-900">${displayValue || ''}</td>`;
                            });
                            html += '</tr>';
                        });
                        html += '</tbody>';
                    } else {
                        html += '<tbody><tr><td class="px-4 py-8 text-center text-gray-500">No data found</td></tr></tbody>';
                    }
                    
                    html += '</table></div>';
                    document.getElementById('modalContent').innerHTML = html;
                    
                } catch (error) {
                    document.getElementById('modalContent').innerHTML = '<div class="text-red-500">Error loading data: ' + error.message + '</div>';
                }
            }
            
            function closeModal() {
                document.getElementById('dataModal').classList.add('hidden');
            }
            
            // Close modal on escape key
            document.addEventListener('keydown', function(event) {
                if (event.key === 'Escape') {
                    closeModal();
                }
            });
        </script>
    </body>
    </html>
    """
    
    return html_content

@app.get("/table/{table_name}")
async def get_table_data(table_name: str):
    """Get data from a specific table"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 100")
        rows = cursor.fetchall()
        data = [dict(row) for row in rows]
        conn.close()
        return data
    except Exception as e:
        conn.close()
        return {"error": str(e)}

if __name__ == "__main__":
    print("🚀 Starting SQLite Database GUI...")
    print("📊 Access at: http://127.0.0.1:8001")
    uvicorn.run("sqlite_gui:app", host="127.0.0.1", port=8001, reload=True)
