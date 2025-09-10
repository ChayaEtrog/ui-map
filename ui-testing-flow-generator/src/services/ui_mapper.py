import json
import os
import sys
from typing import Dict, Optional, List
from datetime import datetime
import asyncio
import logging

# Add parent directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, '..')
sys.path.insert(0, src_dir)

try:
    from api.models.graph_models import UIGraph, TestInstruction
except ImportError as e:
    print(f"Import error in ui_mapper.py: {e}")
    # Create dummy classes for now
    class UIGraph:
        def __init__(self, company_id, **kwargs):
            self.company_id = company_id
            self.nodes = kwargs.get('nodes', {})
            self.edges = kwargs.get('edges', [])
            self.entry_points = kwargs.get('entry_points', [])
            self.updated_at = datetime.now()
        def dict(self):
            return {"company_id": self.company_id, "nodes": self.nodes, "edges": self.edges}
    
    class TestInstruction:
        def __init__(self, instruction, company_id, context=None):
            self.instruction = instruction
            self.company_id = company_id
            self.context = context

logger = logging.getLogger(__name__)

class UIMapperService:
    def __init__(self, data_dir: str = "data/companies"):
        self.data_dir = data_dir
        self.ensure_data_directory()
        
    def ensure_data_directory(self):
        """Ensure the data directory exists"""
        os.makedirs(self.data_dir, exist_ok=True)
    
    def get_graph_file_path(self, company_id: str) -> str:
        """Get the file path for a company's graph"""
        return os.path.join(self.data_dir, f"{company_id}_ui_graph.json")
    
    def save_graph(self, graph: UIGraph) -> bool:
        """Save company graph to file"""
        try:
            file_path = self.get_graph_file_path(graph.company_id)
            
            # Convert to dict and handle datetime serialization
            graph_dict = graph.dict()
            graph_dict = self._serialize_datetime(graph_dict)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(graph_dict, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Graph saved for company {graph.company_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving graph for {graph.company_id}: {e}")
            return False
    
    def load_graph(self, company_id: str) -> Optional[UIGraph]:
        """Load company graph from file"""
        try:
            file_path = self.get_graph_file_path(company_id)
            
            if not os.path.exists(file_path):
                logger.info(f"No existing graph found for company {company_id}")
                return None
            
            with open(file_path, 'r', encoding='utf-8') as f:
                graph_dict = json.load(f)
            
            # Deserialize datetime objects
            graph_dict = self._deserialize_datetime(graph_dict)
            
            return UIGraph(**graph_dict)
            
        except Exception as e:
            logger.error(f"Error loading graph for {company_id}: {e}")
            return None
    
    def _serialize_datetime(self, obj):
        """Recursively serialize datetime objects to strings"""
        if isinstance(obj, dict):
            return {k: self._serialize_datetime(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._serialize_datetime(item) for item in obj]
        elif isinstance(obj, datetime):
            return obj.isoformat()
        else:
            return obj
    
    def _deserialize_datetime(self, obj):
        """Recursively deserialize datetime strings back to datetime objects"""
        if isinstance(obj, dict):
            result = {}
            for k, v in obj.items():
                if k in ['created_at', 'updated_at', 'discovered_at', 'last_validated'] and isinstance(v, str):
                    try:
                        result[k] = datetime.fromisoformat(v)
                    except:
                        result[k] = v
                else:
                    result[k] = self._deserialize_datetime(v)
            return result
        elif isinstance(obj, list):
            return [self._deserialize_datetime(item) for item in obj]
        else:
            return obj
    
    def get_all_companies(self) -> List[str]:
        """Get list of all companies with saved graphs"""
        companies = []
        
        if not os.path.exists(self.data_dir):
            return companies
            
        for filename in os.listdir(self.data_dir):
            if filename.endswith('_ui_graph.json'):
                company_id = filename.replace('_ui_graph.json', '')
                companies.append(company_id)
        
        return companies
    
    def get_graph_stats(self, company_id: str) -> Optional[Dict]:
        """Get statistics about a company's graph"""
        graph = self.load_graph(company_id)
        
        if not graph:
            return None
        
        element_types = {}
        for node in graph.nodes.values():
            element_type = node.element_type.value
            element_types[element_type] = element_types.get(element_type, 0) + 1
        
        return {
            "company_id": company_id,
            "total_nodes": len(graph.nodes),
            "total_edges": len(graph.edges),
            "element_types": element_types,
            "entry_points": len(graph.entry_points),
            "last_updated": graph.updated_at.isoformat() if graph.updated_at else None
        }
    
    async def crawl_and_update_graph(self, company_id: str, start_url: str) -> UIGraph:
        """Crawl website and update company graph"""
        from playwright.async_api import async_playwright
        from services.graph_builder import GraphBuilder
        
        # Load existing graph or create new one
        existing_graph = self.load_graph(company_id)
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                # Create graph builder
                builder = GraphBuilder(page, company_id)
                
                if existing_graph:
                    # Merge with existing graph
                    builder.graph = existing_graph
                    logger.info(f"Loaded existing graph with {len(existing_graph.nodes)} nodes")
                
                # Perform crawling
                updated_graph = await builder.build_interactive_graph(start_url)
                
                # Save updated graph
                self.save_graph(updated_graph)
                
                return updated_graph
                
            finally:
                await browser.close()
    
    async def generate_test_from_instruction(self, instruction: TestInstruction) -> Dict:
        """Generate Playwright test from natural language instruction"""
        
        graph = self.load_graph(instruction.company_id)
        if not graph:
            return {"error": "No graph found for company"}
        
        # Filter relevant nodes based on instruction
        relevant_nodes = self._filter_relevant_nodes(graph, instruction.instruction)
        
        # Generate basic Playwright code
        playwright_code = self._generate_basic_playwright_code(relevant_nodes, instruction.instruction)
        
        return {
            "instruction": instruction.instruction,
            "company_id": instruction.company_id,
            "relevant_nodes_count": len(relevant_nodes),
            "relevant_nodes": [{"id": node.id, "step_name": node.step_name, "element_type": node.element_type} for node in relevant_nodes],
            "playwright_code": playwright_code,
            "generated_at": datetime.now().isoformat()
        }
    
    def _filter_relevant_nodes(self, graph: UIGraph, instruction: str) -> List:
        """Filter graph nodes relevant to the instruction"""
        
        instruction_lower = instruction.lower()
        relevant_nodes = []
        
        # Keywords to look for in instruction
        keywords = instruction_lower.split()
        
        for node in graph.nodes.values():
            node_text = (
                node.step_name.lower() + " " + 
                (node.selector.text_content or "").lower() + " " +
                (node.selector.aria_label or "").lower()
            )
            
            # Check if any keyword matches node content
            if any(keyword in node_text for keyword in keywords):
                relevant_nodes.append(node)
        
        return relevant_nodes
    
    def _generate_basic_playwright_code(self, nodes: List, instruction: str) -> str:
        """Generate basic Playwright test code"""
        
        code_lines = [
            "// Generated Playwright test",
            f"// Instruction: {instruction}",
            "",
            "import { test, expect } from '@playwright/test';",
            "",
            "test('UI Flow Test', async ({ page }) => {",
        ]
        
        for i, node in enumerate(nodes[:10]):  # Limit to 10 steps
            step_code = [
                f"  // Step {i+1}: {node.step_name}",
                f"  const element{i+1} = page.locator('{node.selector.primary}');",
            ]
            
            if node.interaction_type.value == "click":
                step_code.append(f"  await element{i+1}.click();")
            elif node.interaction_type.value == "type":
                if node.representative_values and node.representative_values.typical_values:
                    value = node.representative_values.typical_values[0]
                    step_code.append(f"  await element{i+1}.fill('{value}');")
                else:
                    step_code.append(f"  await element{i+1}.fill('test input');")
            elif node.interaction_type.value == "select":
                step_code.append(f"  await element{i+1}.selectOption({{ index: 1 }});")
            
            step_code.append("  await page.waitForTimeout(1000);")
            step_code.append("")
            
            code_lines.extend(step_code)
        
        code_lines.append("});")
        
        return "\n".join(code_lines)