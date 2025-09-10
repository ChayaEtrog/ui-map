from typing import List
import requests
from bs4 import BeautifulSoup

class Crawler:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.visited_urls = set()
        self.elements = []

    def crawl(self, url: str) -> List[str]:
        if url in self.visited_urls:
            return self.elements
        
        self.visited_urls.add(url)
        response = requests.get(url)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            self.extract_elements(soup)
            links = self.get_links(soup)
            for link in links:
                self.crawl(link)
        
        return self.elements

    def extract_elements(self, soup: BeautifulSoup):
        for element in soup.find_all(['input', 'button', 'select']):
            self.elements.append({
                'tag': element.name,
                'attributes': element.attrs,
                'text': element.get_text(strip=True)
            })

    def get_links(self, soup: BeautifulSoup) -> List[str]:
        links = []
        for anchor in soup.find_all('a', href=True):
            link = anchor['href']
            if link.startswith('/'):
                link = self.base_url + link
            if self.base_url in link and link not in self.visited_urls:
                links.append(link)
        return links