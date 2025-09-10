import pytest
from src.services.ui_mapper import UIMapper
from src.services.crawler import Crawler
from src.services.graph_builder import GraphBuilder
from src.services.self_healing import SelfHealing

def test_ui_mapper():
    ui_mapper = UIMapper()
    # Add test cases for UI mapping functionality
    assert ui_mapper.map_element("input[type='text']") == {"type": "input", "attributes": {"type": "text"}}

def test_crawler():
    crawler = Crawler()
    # Add test cases for crawling functionality
    elements = crawler.crawl("http://example.com")
    assert len(elements) > 0  # Ensure that elements are found

def test_graph_builder():
    graph_builder = GraphBuilder()
    # Add test cases for graph building functionality
    graph = graph_builder.build_graph(["element1", "element2"])
    assert graph is not None  # Ensure that a graph is created

def test_self_healing():
    self_healing = SelfHealing()
    # Add test cases for self-healing functionality
    healed_element = self_healing.heal("missing_element")
    assert healed_element is not None  # Ensure that a similar element is found