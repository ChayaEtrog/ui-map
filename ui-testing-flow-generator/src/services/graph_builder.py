from typing import Dict, List, Set, Optional, Any
from playwright.async_api import Page, Locator, async_playwright
import asyncio
import json
import hashlib
from api.models.graph_models import *
from services.self_healing import SelfHealingService
import logging

logger = logging.getLogger(__name__)

class GraphBuilder:
    def __init__(self, page: Page, company_id: str):
        self.page = page
        self.company_id = company_id
        self.graph = UIGraph(company_id=company_id)
        self.visited_states = set()
        self.self_healing = SelfHealingService(page)
        
    async def build_interactive_graph(self, start_url: str, max_depth: int = 3) -> UIGraph:
        """Recursively crawl and build the UI graph"""
        logger.info(f"Starting recursive crawl for {self.company_id} at {start_url}")
        
        try:
            await self.page.goto(start_url, timeout=30000)
            await self.page.wait_for_load_state("networkidle", timeout=10000)
            
            # Start recursive crawling from the initial state
            await self._recursive_crawl(depth=0, max_depth=max_depth, parent_node_id=None)
            
            return self.graph
        except Exception as e:
            logger.error(f"Error during crawling: {e}")
            return self.graph
    
    async def _recursive_crawl(self, depth: int, max_depth: int, parent_node_id: Optional[str]) -> None:
        """Recursively discover and interact with elements"""
        if depth >= max_depth:
            return
            
        # Get current page state hash to avoid infinite loops
        state_hash = await self._get_page_state_hash()
        if state_hash in self.visited_states:
            return
            
        self.visited_states.add(state_hash)
        logger.info(f"Crawling depth {depth}, state hash: {state_hash[:8]}")
        
        # Discover all interactive elements
        interactive_elements = await self._discover_interactive_elements()
        
        for element_data in interactive_elements:
            try:
                # Create graph node for this element
                node = await self._create_graph_node(element_data)
                self.graph.add_node(node)
                
                # Add edge from parent if exists
                if parent_node_id:
                    edge = GraphEdge(from_node=parent_node_id, to_node=node.id)
                    self.graph.add_edge(edge)
                
                # Only interact with enabled elements to discover new states
                if depth < max_depth - 1 and element_data.get("is_enabled", True):
                    await self._interact_and_discover(node, depth + 1, max_depth)
                
            except Exception as e:
                logger.error(f"Error processing element: {e}")
                continue

    async def _discover_interactive_elements(self) -> List[Dict[str, Any]]:
        """Discover all interactive elements on current page"""
        
        selectors = [
            "button", "input", "select", "textarea", "a[href]", 
            "[role='button']", "[onclick]", "[data-testid]",
            "[type='submit']", "[type='button']", "[type='number']",
            "[type='text']", "[type='email']", "[type='tel']", "[type='password']",
            ".btn", ".button", ".clickable", ".form-control",
            "[placeholder*='number']", "[placeholder*='amount']", "[placeholder*='income']",
            "[placeholder*='age']", "[placeholder*='children']", "[placeholder*='child']"
        ]
        
        elements = []
        
        for selector in selectors:
            try:
                locators = await self.page.locator(selector).all()
                
                for i, locator in enumerate(locators[:5]):  # Limit to 5 elements per selector
                    # Check if element is visible and enabled, OR if it's visible but we want to document disabled elements too
                    if await locator.is_visible():
                        is_enabled = await locator.is_enabled()
                        element_data = await self._extract_element_data(locator, selector, i, is_enabled)
                        if element_data:
                            elements.append(element_data)
                            
            except Exception as e:
                logger.debug(f"Error with selector {selector}: {e}")
                
        return elements[:20]  # Limit total elements to prevent explosion
    
    async def _extract_element_data(self, locator: Locator, base_selector: str, index: int, is_enabled: bool = True) -> Optional[Dict[str, Any]]:
        """Extract comprehensive data from an element"""
        try:
            # Get element attributes
            tag_name = await locator.evaluate("el => el.tagName.toLowerCase()")
            element_type = await locator.get_attribute("type") or tag_name
            text_content = (await locator.text_content() or "").strip()[:100]  # Limit text length
            aria_label = await locator.get_attribute("aria-label")
            data_testid = await locator.get_attribute("data-testid")
            placeholder = await locator.get_attribute("placeholder")
            
            # Create multiple selector strategies
            selectors = await self._create_selector_strategies(locator, base_selector, index, {
                "text": text_content,
                "aria_label": aria_label,
                "data_testid": data_testid,
                "placeholder": placeholder
            })
            
            # Determine element and interaction types
            element_type_enum = self._determine_element_type(tag_name, element_type, text_content)
            interaction_type = self._determine_interaction_type(element_type_enum, tag_name)
            
            # Generate representative values for numeric inputs
            representative_values = None
            if element_type_enum in [ElementType.NUMBER_INPUT, ElementType.INPUT] and "number" in (element_type or ""):
                representative_values = self._generate_representative_values(element_type_enum)
            
            return {
                "tag_name": tag_name,
                "element_type": element_type_enum,
                "interaction_type": interaction_type,
                "selector": selectors,
                "text_content": text_content,
                "representative_values": representative_values,
                "is_enabled": is_enabled,
                "attributes": {
                    "aria_label": aria_label,
                    "data_testid": data_testid,
                    "placeholder": placeholder
                }
            }
            
        except Exception as e:
            logger.error(f"Error extracting element data: {e}")
            return None

    async def _create_selector_strategies(self, locator: Locator, base_selector: str, index: int, attrs: Dict[str, str]) -> Selector:
        """Create multiple selector strategies for self-healing"""
        
        primary = f"{base_selector}:nth-child({index + 1})"
        fallbacks = []
        
        # Add attribute-based selectors
        if attrs.get("data_testid"):
            fallbacks.append(f"[data-testid='{attrs['data_testid']}']")
            primary = f"[data-testid='{attrs['data_testid']}']"  # Prefer data-testid as primary
            
        if attrs.get("aria_label"):
            fallbacks.append(f"[aria-label='{attrs['aria_label']}']")
            
        if attrs.get("text") and len(attrs["text"]) > 0:
            fallbacks.append(f"text='{attrs['text'][:30]}'")  # Limit text length
            
        if attrs.get("placeholder"):
            fallbacks.append(f"[placeholder='{attrs['placeholder']}']")
        
        # Generate simple XPath
        try:
            xpath = await locator.evaluate("el => { let path = ''; let current = el; while (current && current.tagName) { path = current.tagName.toLowerCase() + (path ? '/' + path : ''); current = current.parentElement; if (path.split('/').length > 5) break; } return '//' + path; }")
        except:
            xpath = None
        
        return Selector(
            primary=primary,
            fallbacks=fallbacks,
            xpath=xpath,
            text_content=attrs.get("text"),
            aria_label=attrs.get("aria_label"),
            data_testid=attrs.get("data_testid")
        )

    def _determine_element_type(self, tag_name: str, input_type: Optional[str], text_content: Optional[str]) -> ElementType:
        """Determine the element type based on tag and attributes"""
        
        if tag_name == "button":
            return ElementType.BUTTON
        elif tag_name == "input":
            if input_type == "number":
                return ElementType.NUMBER_INPUT
            elif input_type in ["checkbox"]:
                return ElementType.CHECKBOX
            elif input_type in ["radio"]:
                return ElementType.RADIO
            else:
                return ElementType.INPUT
        elif tag_name == "select":
            return ElementType.SELECT
        elif tag_name == "a":
            return ElementType.LINK
        elif text_content and any(keyword in text_content.lower() for keyword in ["send", "submit", "chat", "message"]):
            return ElementType.CHAT_INPUT
        else:
            return ElementType.BUTTON

    def _determine_interaction_type(self, element_type: ElementType, tag_name: str) -> InteractionType:
        """Determine the appropriate interaction type"""
        
        interaction_map = {
            ElementType.BUTTON: InteractionType.CLICK,
            ElementType.LINK: InteractionType.CLICK,
            ElementType.INPUT: InteractionType.TYPE,
            ElementType.NUMBER_INPUT: InteractionType.TYPE,
            ElementType.CHAT_INPUT: InteractionType.TYPE,
            ElementType.SELECT: InteractionType.SELECT,
            ElementType.CHECKBOX: InteractionType.CHECK,
            ElementType.RADIO: InteractionType.CHECK,
        }
        
        return interaction_map.get(element_type, InteractionType.CLICK)

    def _generate_representative_values(self, element_type: ElementType) -> RepresentativeValues:
        """Generate representative numeric values for testing"""
        
        if element_type == ElementType.NUMBER_INPUT:
            return RepresentativeValues(
                boundary_values=[0, 1, -1, 100, 1000],
                typical_values=[2, 5, 10, 25, 50],
                edge_cases=[0.5, 1.5, 2.5, 99.9],
                custom_values=[]
            )
        
        return RepresentativeValues()

    async def _create_graph_node(self, element_data: Dict[str, Any]) -> GraphNode:
        """Create a graph node from element data"""
        
        # Generate unique node ID
        node_id = hashlib.md5(
            f"{element_data['selector'].primary}_{element_data['text_content']}_{element_data['element_type']}".encode()
        ).hexdigest()[:12]
        
        # Generate step name
        step_name = self._generate_step_name(element_data)
        
        return GraphNode(
            id=node_id,
            step_name=step_name,
            element_type=element_data["element_type"],
            interaction_type=element_data["interaction_type"],
            selector=element_data["selector"],
            representative_values=element_data.get("representative_values"),
            metadata=element_data.get("attributes", {})
        )

    def _generate_step_name(self, element_data: Dict[str, Any]) -> str:
        """Generate a descriptive step name"""
        
        element_type = element_data["element_type"]
        text = element_data.get("text_content", "").strip()
        aria_label = element_data.get("attributes", {}).get("aria_label", "")
        placeholder = element_data.get("attributes", {}).get("placeholder", "")
        
        # Use the most descriptive text available
        description = text or aria_label or placeholder or f"unnamed_{element_type}"
        
        # Clean and format the description
        description = description.replace("\n", " ").strip()[:50]
        
        action_map = {
            InteractionType.CLICK: "Click",
            InteractionType.TYPE: "Enter",
            InteractionType.SELECT: "Select",
            InteractionType.CHECK: "Check"
        }
        
        action = action_map.get(element_data["interaction_type"], "Interact")
        
        return f"{action} {description}"

    async def _interact_and_discover(self, node: GraphNode, depth: int, max_depth: int) -> None:
        """Interact with element and discover new states"""
        
        try:
            # Find the element using self-healing
            locator = await self.self_healing.find_element_with_fallback(node.selector)
            if not locator:
                logger.warning(f"Could not find element for node {node.id}")
                return
            
            # Store current state before interaction
            pre_interaction_state = await self._get_page_state_hash()
            
            # Perform interaction based on type
            await self._perform_interaction(locator, node)
            
            # Wait for potential dynamic changes
            await asyncio.sleep(1)
            try:
                await self.page.wait_for_load_state("networkidle", timeout=3000)
            except:
                pass  # Continue even if timeout
            
            # Check if page state changed after interaction
            post_interaction_state = await self._get_page_state_hash()
            
            if pre_interaction_state != post_interaction_state:
                # New state discovered, continue crawling
                await self._recursive_crawl(depth, max_depth, node.id)
            
        except Exception as e:
            logger.error(f"Error during interaction with node {node.id}: {e}")

    async def _perform_interaction(self, locator: Locator, node: GraphNode) -> None:
        """Perform the appropriate interaction with an element"""
        
        try:
            if node.interaction_type == InteractionType.CLICK:
                await locator.click(timeout=5000)
                
            elif node.interaction_type == InteractionType.TYPE:
                # Use representative values for numeric inputs
                if node.representative_values and node.element_type == ElementType.NUMBER_INPUT:
                    test_value = node.representative_values.typical_values[0] if node.representative_values.typical_values else 2
                    await locator.fill(str(test_value), timeout=5000)
                else:
                    await locator.fill("test input", timeout=5000)
                    
            elif node.interaction_type == InteractionType.SELECT:
                options = await locator.locator("option").all()
                if options and len(options) > 1:
                    await locator.select_option(index=1, timeout=5000)
                    
            elif node.interaction_type == InteractionType.CHECK:
                await locator.check(timeout=5000)
                
        except Exception as e:
            logger.error(f"Error performing interaction {node.interaction_type}: {e}")

    async def _get_page_state_hash(self) -> str:
        """Generate a hash representing the current page state"""
        
        try:
            # Get page URL and basic content
            url = self.page.url
            
            # Get visible text content (limited)
            visible_text = await self.page.evaluate("""
                () => {
                    const text = document.body ? document.body.innerText : '';
                    return text.substring(0, 500); // Limit text length
                }
            """)
            
            state_data = f"{url}_{visible_text}"
            return hashlib.md5(state_data.encode()).hexdigest()
            
        except Exception as e:
            logger.error(f"Error getting page state hash: {e}")
            return f"error_{hash(str(e))}"