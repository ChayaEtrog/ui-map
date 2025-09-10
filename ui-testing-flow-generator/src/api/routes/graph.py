from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, List, Optional
import asyncio
import os
import sys

# Add parent directories to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, '..', '..')
sys.path.insert(0, src_dir)

try:
    from api.models.graph_models import *
    from services.ui_mapper import UIMapperService
except ImportError as e:
    print(f"Import error in graph.py: {e}")
    # Create dummy classes for now
    class UIMapperService:
        def __init__(self):
            pass
        def get_all_companies(self):
            return []
        def get_graph_stats(self, company_id):
            return None
        def load_graph(self, company_id):
            return None
        def get_graph_file_path(self, company_id):
            return f"data/companies/{company_id}_ui_graph.json"

router = APIRouter()
ui_mapper = UIMapperService()

@router.post("/companies/{company_id}/crawl")
async def crawl_company_website(
    company_id: str, 
    start_url: str,
    background_tasks: BackgroundTasks
):
    """Start crawling a company's website to build/update UI graph"""
    
    try:
        # Add crawling task to background
        background_tasks.add_task(
            _crawl_website_background, 
            company_id, 
            start_url
        )
        
        return {
            "message": f"Crawling started for {company_id}",
            "company_id": company_id,
            "start_url": start_url,
            "status": "in_progress"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def _crawl_website_background(company_id: str, start_url: str):
    """Background task for website crawling"""
    
    try:
        print(f"Starting crawl for {company_id} at {start_url}")
        
        # Perform crawling
        graph = await ui_mapper.crawl_and_update_graph(company_id, start_url)
        
        print(f"Crawling completed for {company_id}. Graph has {len(graph.nodes)} nodes.")
        
    except Exception as e:
        print(f"Error in background crawling: {e}")

@router.get("/companies/{company_id}/graph")
async def get_company_graph(company_id: str):
    """Get the UI graph for a specific company"""
    
    graph = ui_mapper.load_graph(company_id)
    
    if not graph:
        raise HTTPException(status_code=404, detail="Graph not found for company")
    
    return graph.dict()

@router.get("/companies/{company_id}/stats")
async def get_graph_stats(company_id: str):
    """Get statistics about a company's graph"""
    
    stats = ui_mapper.get_graph_stats(company_id)
    
    if not stats:
        raise HTTPException(status_code=404, detail="Graph not found for company")
    
    return stats

@router.get("/companies")
async def list_companies():
    """List all companies with UI graphs"""
    
    companies = ui_mapper.get_all_companies()
    
    return {
        "companies": companies,
        "count": len(companies)
    }

@router.post("/companies/{company_id}/test")
async def generate_test_from_instruction(company_id: str, instruction: TestInstruction):
    """Generate Playwright test from natural language instruction"""
    
    if instruction.company_id != company_id:
        instruction.company_id = company_id
    
    result = await ui_mapper.generate_test_from_instruction(instruction)
    
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    
    return result

@router.delete("/companies/{company_id}/graph")
async def delete_company_graph(company_id: str):
    """Delete a company's UI graph"""
    
    try:
        file_path = ui_mapper.get_graph_file_path(company_id)
        
        if os.path.exists(file_path):
            os.remove(file_path)
            return {"message": f"Graph deleted for {company_id}"}
        else:
            raise HTTPException(status_code=404, detail="Graph not found")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/test-crawl")
async def test_crawl_simple():
    """Test crawling functionality with a simple website"""
    
    try:
        company_id = "demo_company"
        start_url = "https://example.com"
        
        # Perform crawling
        graph = await ui_mapper.crawl_and_update_graph(company_id, start_url)
        
        return {
            "message": "Crawling completed successfully!",
            "company_id": company_id,
            "nodes_found": len(graph.nodes),
            "edges_found": len(graph.edges),
            "sample_nodes": [
                {
                    "id": node.id,
                    "step_name": node.step_name,
                    "element_type": node.element_type.value,
                    "interaction_type": node.interaction_type.value
                }
                for node in list(graph.nodes.values())[:5]
            ]
        }
        
    except Exception as e:
        return {
            "error": f"Crawling failed: {str(e)}",
            "message": "Make sure Playwright is installed correctly"
        }

@router.get("/companies/{company_id}/flow-analysis")
async def analyze_company_flow(company_id: str):
    """Analyze the UI flow and provide insights"""
    
    graph = ui_mapper.load_graph(company_id)
    
    if not graph:
        raise HTTPException(status_code=404, detail="Graph not found for company")
    
    # Analyze the flow
    analysis = {
        "company_id": company_id,
        "total_steps": len(graph.nodes),
        "flow_paths": len(graph.edges),
        "entry_points": _find_entry_points(graph),
        "interactive_elements": _analyze_element_types(graph),
        "potential_user_flows": _identify_user_flows(graph),
        "numeric_inputs": _find_numeric_inputs(graph)
    }
    
    return analysis

def _find_entry_points(graph):
    """Find nodes that don't have incoming edges"""
    nodes_with_incoming = {edge.to_node for edge in graph.edges}
    all_nodes = set(graph.nodes.keys())
    entry_points = all_nodes - nodes_with_incoming
    
    return [
        {
            "id": node_id,
            "step_name": graph.nodes[node_id].step_name,
            "element_type": graph.nodes[node_id].element_type.value
        }
        for node_id in entry_points
    ]

def _analyze_element_types(graph):
    """Count different types of interactive elements"""
    element_counts = {}
    for node in graph.nodes.values():
        elem_type = node.element_type.value
        element_counts[elem_type] = element_counts.get(elem_type, 0) + 1
    
    return element_counts

def _identify_user_flows(graph):
    """Identify possible user flows through the application"""
    flows = []
    
    # Find entry points
    nodes_with_incoming = {edge.to_node for edge in graph.edges}
    all_nodes = set(graph.nodes.keys())
    entry_points = all_nodes - nodes_with_incoming
    
    # For each entry point, trace possible paths
    for entry_id in list(entry_points)[:3]:  # Limit to 3 flows
        flow = _trace_flow_from_node(graph, entry_id, max_depth=5)
        if flow:
            flows.append({
                "entry_point": graph.nodes[entry_id].step_name,
                "steps": flow
            })
    
    return flows

def _trace_flow_from_node(graph, node_id, max_depth=5, visited=None):
    """Trace a flow from a given node"""
    if visited is None:
        visited = set()
    
    if node_id in visited or max_depth <= 0:
        return []
    
    visited.add(node_id)
    flow = [graph.nodes[node_id].step_name]
    
    # Find next nodes
    next_nodes = [edge.to_node for edge in graph.edges if edge.from_node == node_id]
    
    if next_nodes:
        # Follow the first path
        next_flow = _trace_flow_from_node(graph, next_nodes[0], max_depth-1, visited.copy())
        flow.extend(next_flow)
    
    return flow

def _find_numeric_inputs(graph):
    """Find inputs that could accept numeric values"""
    numeric_inputs = []
    
    for node in graph.nodes.values():
        if node.element_type.value in ['input', 'number_input']:
            placeholder = node.metadata.get('placeholder', '') or ''
            text_content = node.selector.text_content or ''
            
            # Check if it might be numeric based on placeholder or name
            numeric_keywords = ['number', 'amount', 'income', 'age', 'children', 'child', 'year', 'salary', 'price']
            
            if any(keyword in placeholder.lower() for keyword in numeric_keywords) or \
               any(keyword in text_content.lower() for keyword in numeric_keywords):
                numeric_inputs.append({
                    "id": node.id,
                    "step_name": node.step_name,
                    "placeholder": placeholder,
                    "representative_values": node.representative_values.dict() if node.representative_values else None
                })
    
    return numeric_inputs

@router.post("/companies/{company_id}/generate-demo-test")
async def generate_demo_test(company_id: str):
    """Generate a demo Playwright test based on discovered flow"""
    
    graph = ui_mapper.load_graph(company_id)
    
    if not graph:
        raise HTTPException(status_code=404, detail="Graph not found for company")
    
    # Create a demo instruction based on found elements
    demo_instruction = _create_demo_instruction(graph)
    
    test_instruction = TestInstruction(
        instruction=demo_instruction,
        company_id=company_id,
        context={"type": "auto_generated_demo"}
    )
    
    result = await ui_mapper.generate_test_from_instruction(test_instruction)
    
    return {
        **result,
        "demo_instruction": demo_instruction,
        "message": "Demo test generated based on discovered UI elements"
    }

def _create_demo_instruction(graph):
    """Create a demo instruction based on discovered elements"""
    
    button_actions = []
    input_actions = []
    
    for node in graph.nodes.values():
        if node.element_type.value == 'button':
            button_actions.append(node.step_name.lower())
        elif node.element_type.value in ['input', 'number_input']:
            input_actions.append(f"fill {node.step_name.lower()}")
    
    # Create a simple instruction
    if input_actions and button_actions:
        return f"Test the flow: {', '.join(input_actions[:2])}, then {', '.join(button_actions[:2])}"
    elif button_actions:
        return f"Test clicking: {', '.join(button_actions[:3])}"
    else:
        return "Test basic interaction with the discovered UI elements"