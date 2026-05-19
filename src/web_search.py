"""Web search and scraping module for AI agent."""

import asyncio
import aiohttp
from duckduckgo_search import DDGS
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebSearcher:
    """Handles web searches and content extraction."""

    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.session = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    def search(self, query: str, max_results: int = 5) -> List[Dict[str, str]]:
        """Search the web using DuckDuckGo."""
        try:
            results = []
            with DDGS() as ddgs:
                for result in ddgs.text(query, max_results=max_results):
                    results.append({
                        "title": result.get("title", ""),
                        "link": result.get("link", ""),
                        "body": result.get("body", "")
                    })
            logger.info(f"Found {len(results)} results for query: {query}")
            return results
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []

    async def fetch_content(self, url: str) -> Optional[str]:
        """Fetch and extract text content from a URL."""
        if not self.session:
            raise RuntimeError("WebSearcher must be used as async context manager")
        
        try:
            async with self.session.get(url, timeout=self.timeout) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Remove script and style elements
                    for script in soup(["script", "style"]):
                        script.decompose()
                    
                    # Get text
                    text = soup.get_text()
                    # Clean up text
                    lines = (line.strip() for line in text.splitlines())
                    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                    text = ' '.join(chunk for chunk in chunks if chunk)
                    
                    logger.info(f"Successfully fetched content from {url}")
                    return text[:2000]  # Limit to first 2000 chars
                else:
                    logger.warning(f"Failed to fetch {url}: status {response.status}")
                    return None
        except asyncio.TimeoutError:
            logger.warning(f"Timeout fetching {url}")
            return None
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None

    async def fetch_multiple(self, urls: List[str]) -> Dict[str, Optional[str]]:
        """Fetch content from multiple URLs concurrently."""
        tasks = [self.fetch_content(url) for url in urls]
        results = await asyncio.gather(*tasks)
        return {url: content for url, content in zip(urls, results)}
