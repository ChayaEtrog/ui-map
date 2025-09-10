from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel
from enum import Enum
import json
from datetime import datetime

class ElementType(str, Enum):
    BUTTON = "button"
    INPUT = "input"
    NUMBER_INPUT = "number_input"
    SELECT = "select"
    CHECKBOX = "checkbox"
    RADIO = "radio"
    LINK = "link"
    TEXT = "text"
    CHAT_INPUT = "chat_input"

class InteractionType(str, Enum):
    CLICK = "click"
    TYPE = "type"
    SELECT = "select"
    CHECK = "check"
    HOVER = "hover"
    WAIT = "wait"

class RepresentativeValues(BaseModel):
    """Representative numeric values for testing scenarios"""
    boundary_values: List[Union[int, float]] = [0, 1, -1, 999999, -999999]
    typical_values: List[Union[int, float]] = [2, 5, 10, 50, 100]
    edge_cases: List[Union[int, float]] = [0.5, 1.5, 2.5]
    custom_values: List[Union[int, float]] = []
    
    def get_all_values(self) -> List[Union[int, float]]:
        return list(set(self.boundary_values + self.typical_values + self.edge_cases + self.custom_values))

class Selector(BaseModel):
    """Multiple selector strategies for self-healing"""
    primary: str
    fallbacks: List[str] = []
    xpath: Optional[str] = None
    text_content: Optional[str] = None
    aria_label: Optional[str] = None
    data_testid: Optional[str] = None

class GraphNode(BaseModel):
    id: str
    step_name: str
    element_type: ElementType
    interaction_type: InteractionType
    selector: Selector
    representative_values: Optional[RepresentativeValues] = None
    conditions: Dict[str, Any] = {}
    metadata: Dict[str, Any] = {}
    discovered_at: datetime = datetime.now()
    last_validated: Optional[datetime] = None

class GraphEdge(BaseModel):
    from_node: str
    to_node: str
    condition: Optional[str] = None
    weight: float = 1.0
    interaction_data: Optional[Dict[str, Any]] = None

class UIGraph(BaseModel):
    company_id: str
    nodes: Dict[str, GraphNode] = {}
    edges: List[GraphEdge] = []
    entry_points: List[str] = []
    metadata: Dict[str, Any] = {}
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()
    
    def add_node(self, node: GraphNode) -> None:
        self.nodes[node.id] = node
        self.updated_at = datetime.now()
    
    def add_edge(self, edge: GraphEdge) -> None:
        self.edges.append(edge)
        self.updated_at = datetime.now()
    
    def get_neighbors(self, node_id: str) -> List[str]:
        return [edge.to_node for edge in self.edges if edge.from_node == node_id]

class TestInstruction(BaseModel):
    instruction: str
    company_id: str
    context: Optional[Dict[str, Any]] = None