#!/usr/bin/env python3
"""
Simple FastAPI server for UI Testing Flow Generator
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import json
from datetime import datetime
from typing import Dict, List, Optional

app = FastAPI(title="UI Testing Flow Generator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple data storage
DATA_DIR = "data/companies"
os.makedirs(DATA_DIR, exist_ok=True)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ui-testing-flow-generator"}

@app.get("/")
def read_root():
    return {
        "message": "Welcome to the UI Testing Flow Generator API",
        "version": "1.0.0",
        "endpoints": {
            "/health": "Health check",
            "/api/v1/companies": "List companies",
            "/api/v1/companies/{company_id}/stats": "Get company stats",
            "/api/v1/companies/{company_id}/crawl": "Start crawling (POST)",
            "/docs": "API documentation"
        }
    }

@app.get("/api/v1/companies")
async def list_companies():
    """List all companies with UI graphs"""
    companies = []
    
    if os.path.exists(DATA_DIR):
        for filename in os.listdir(DATA_DIR):
            if filename.endswith('_ui_graph.json'):
                company_id = filename.replace('_ui_graph.json', '')
                companies.append(company_id)
    
    return {
        "companies": companies,
        "count": len(companies)
    }

@app.get("/api/v1/companies/{company_id}/stats")
async def get_graph_stats(company_id: str):
    """Get statistics about a company's graph"""
    
    file_path = os.path.join(DATA_DIR, f"{company_id}_ui_graph.json")
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Graph not found for company")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            graph_data = json.load(f)
        
        return {
            "company_id": company_id,
            "total_nodes": len(graph_data.get('nodes', {})),
            "total_edges": len(graph_data.get('edges', [])),
            "entry_points": len(graph_data.get('entry_points', [])),
            "last_updated": graph_data.get('updated_at', 'unknown'),
            "file_path": file_path
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading graph: {str(e)}")

@app.post("/api/v1/companies/{company_id}/crawl")
async def crawl_company_website(company_id: str, start_url: str):
    """Start crawling a company's website to build/update UI graph"""
    
    # For now, create a sample graph
    sample_graph = {
        "company_id": company_id,
        "nodes": {
            "node_1": {
                "id": "node_1",
                "step_name": "Enter email",
                "element_type": "input",
                "interaction_type": "type",
                "selector": {
                    "primary": "input[type='email']",
                    "fallbacks": ["#email", "[name='email']"],
                    "text_content": None,
                    "aria_label": "Email address"
                },
                "discovered_at": datetime.now().isoformat()
            },
            "node_2": {
                "id": "node_2", 
                "step_name": "Click submit button",
                "element_type": "button",
                "interaction_type": "click",
                "selector": {
                    "primary": "button[type='submit']",
                    "fallbacks": [".submit-btn", "#submit"],
                    "text_content": "Submit",
                    "aria_label": None
                },
                "discovered_at": datetime.now().isoformat()
            }
        },
        "edges": [
            {
                "from_node": "node_1",
                "to_node": "node_2",
                "condition": None,
                "weight": 1.0
            }
        ],
        "entry_points": ["node_1"],
        "metadata": {"start_url": start_url},
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    
    # Save the sample graph
    file_path = os.path.join(DATA_DIR, f"{company_id}_ui_graph.json")
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(sample_graph, f, indent=2, ensure_ascii=False)
        
        return {
            "message": f"Sample graph created for {company_id}",
            "company_id": company_id,
            "start_url": start_url,
            "status": "completed",
            "nodes_created": len(sample_graph["nodes"]),
            "file_path": file_path
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating graph: {str(e)}")

@app.get("/api/v1/companies/{company_id}/graph")
async def get_company_graph(company_id: str):
    """Get the UI graph for a specific company"""
    
    file_path = os.path.join(DATA_DIR, f"{company_id}_ui_graph.json")
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Graph not found for company")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            graph_data = json.load(f)
        return graph_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading graph: {str(e)}")

@app.delete("/api/v1/companies/{company_id}/graph")
async def delete_company_graph(company_id: str):
    """Delete a company's UI graph"""
    
    file_path = os.path.join(DATA_DIR, f"{company_id}_ui_graph.json")
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Graph not found")
    
    try:
        os.remove(file_path)
        return {"message": f"Graph deleted for {company_id}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting graph: {str(e)}")

if __name__ == "__main__":
    print("🚀 Starting UI Testing Flow Generator Server...")
    print("📊 Server will be available at: http://localhost:8001")
    print("📖 API documentation at: http://localhost:8001/docs")
    print("💡 Health check at: http://localhost:8001/health")
    
    uvicorn.run(app, host="0.0.0.0", port=8001)
