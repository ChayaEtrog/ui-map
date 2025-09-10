from playwright.async_api import Page, Locator
from typing import Optional, List
import asyncio
import logging
from api.models.graph_models import Selector

logger = logging.getLogger(__name__)

class SelfHealingService:
    def __init__(self, page: Page):
        self.page = page
        
    async def find_element_with_fallback(self, selector: Selector) -> Optional[Locator]:
        """Find element using primary selector with fallback strategies"""
        
        # Try primary selector first
        try:
            locator = self.page.locator(selector.primary)
            if await locator.count() > 0 and await locator.first.is_visible():
                logger.debug(f"Found element with primary selector: {selector.primary}")
                return locator.first
        except Exception as e:
            logger.debug(f"Primary selector failed: {e}")
        
        # Try fallback selectors
        for fallback in selector.fallbacks:
            try:
                locator = self.page.locator(fallback)
                if await locator.count() > 0 and await locator.first.is_visible():
                    logger.info(f"Found element with fallback selector: {fallback}")
                    return locator.first
            except Exception as e:
                logger.debug(f"Fallback selector {fallback} failed: {e}")
        
        # Try XPath if available
        if selector.xpath:
            try:
                locator = self.page.locator(f"xpath={selector.xpath}")
                if await locator.count() > 0 and await locator.first.is_visible():
                    logger.info(f"Found element with XPath: {selector.xpath}")
                    return locator.first
            except Exception as e:
                logger.debug(f"XPath selector failed: {e}")
        
        # Try text-based search
        if selector.text_content:
            try:
                locator = self.page.get_by_text(selector.text_content)
                if await locator.count() > 0 and await locator.first.is_visible():
                    logger.info(f"Found element by text: {selector.text_content}")
                    return locator.first
            except Exception as e:
                logger.debug(f"Text selector failed: {e}")
        
        logger.warning(f"Could not find element with any selector strategy")
        return None
    
    async def _find_similar_element(self, target_text: str) -> Optional[Locator]:
        """Find elements with similar text using fuzzy matching"""
        
        try:
            # Get all clickable elements
            all_elements = await self.page.locator("button, input, a, [role='button'], [onclick]").all()
            
            target_words = set(target_text.lower().split())
            best_match = None
            best_score = 0
            
            for element in all_elements:
                if await element.is_visible() and await element.is_enabled():
                    element_text = await element.text_content() or ""
                    element_words = set(element_text.lower().split())
                    
                    # Calculate similarity score
                    intersection = target_words.intersection(element_words)
                    if intersection:
                        score = len(intersection) / len(target_words.union(element_words))
                        
                        if score > best_score and score > 0.5:  # Minimum similarity threshold
                            best_score = score
                            best_match = element
            
            return best_match
            
        except Exception as e:
            logger.error(f"Error in fuzzy matching: {e}")
            return None