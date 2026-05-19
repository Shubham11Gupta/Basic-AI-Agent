"""Main AI Agent for web research and summarization."""

import asyncio
import os
import shlex
import shutil
import subprocess
from typing import List, Dict, Optional
from dotenv import load_dotenv
from .web_search import WebSearcher
import logging

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OllamaError(Exception):
    pass


class WebResearchAgent:
    """AI Agent that researches topics using local Ollama models."""

    def __init__(self, model: Optional[str] = None, ollama_path: Optional[str] = None):
        """
        Initialize the web research agent.

        Args:
            model: Ollama model name to use (defaults to OLLAMA_MODEL or llama2)
            ollama_path: Optional path to the Ollama CLI executable
        """
        self.model = model or os.getenv("OLLAMA_MODEL", "llama2")
        self.ollama_path = ollama_path or os.getenv("OLLAMA_PATH", "ollama")

        if not self._is_ollama_available():
            raise RuntimeError(
                f"Ollama CLI not found at '{self.ollama_path}'. Install Ollama locally: https://ollama.com/docs/installation"
            )

        self._ensure_model_installed()
        self.search_engine = WebSearcher()

    def _is_ollama_available(self) -> bool:
        if os.path.sep in self.ollama_path or (os.path.altsep and os.path.altsep in self.ollama_path):
            return os.path.isfile(self.ollama_path)
        return shutil.which(self.ollama_path) is not None

    def _run_ollama(self, args: List[str], input_text: Optional[str] = None) -> str:
        cmd = [self.ollama_path] + args
        logger.debug("Running Ollama command: %s", " ".join(shlex.quote(arg) for arg in cmd))
        try:
            process = subprocess.run(
                cmd,
                input=input_text,
                capture_output=True,
                text=True,
                check=False,
            )
        except FileNotFoundError as exc:
            raise OllamaError(f"Ollama CLI not found at {self.ollama_path}") from exc

        if process.returncode != 0:
            raise OllamaError(
                f"Ollama command failed ({process.returncode}): {' '.join(cmd)}\n{process.stderr.strip()}"
            )

        return process.stdout.strip()

    def _ensure_model_installed(self) -> None:
        try:
            self._run_ollama(["inspect", self.model])
            logger.info(f"Ollama model '{self.model}' is already installed.")
        except OllamaError:
            logger.info(f"Ollama model '{self.model}' not found locally. Pulling model...")
            self._run_ollama(["pull", self.model])
            logger.info(f"Ollama model '{self.model}' installed successfully.")

    def _call_llm(self, prompt: str, system_message: str = "") -> str:
        """Call the local Ollama model with a prompt."""
        if system_message:
            prompt = f"System: {system_message}\n\n{prompt}"

        try:
            return self._run_ollama(["run", self.model, "--prompt", prompt])
        except OllamaError as exc:
            logger.error(f"LLM call failed: {exc}")
            raise

    def search_topic(self, topic: str, num_results: int = 5) -> List[Dict]:
        """Search the web for a given topic."""
        logger.info(f"Searching for: {topic}")
        return self.search_engine.search(topic, max_results=num_results)

    async def research_topic(self, topic: str, num_results: int = 5, fetch_content: bool = True) -> Dict:
        """
        Research a topic by searching and fetching relevant content.
        
        Args:
            topic: Topic to research
            num_results: Number of search results to fetch
            fetch_content: Whether to fetch full content from URLs
            
        Returns:
            Dictionary containing search results and extracted content
        """
        # Step 1: Search for topic
        search_results = self.search_topic(topic, num_results)
        
        if not search_results:
            logger.warning(f"No results found for topic: {topic}")
            return {"topic": topic, "results": [], "summary": "No results found"}

        result_data = {
            "topic": topic,
            "search_results": search_results,
            "fetched_content": {}
        }

        # Step 2: Fetch content if requested
        if fetch_content:
            urls = [r["link"] for r in search_results if r.get("link")]
            logger.info(f"Fetching content from {len(urls)} URLs")
            
            async with WebSearcher() as searcher:
                result_data["fetched_content"] = await searcher.fetch_multiple(urls)

        return result_data

    def generate_summary(self, research_data: Dict) -> str:
        """
        Generate an AI-powered summary of research findings.
        
        Args:
            research_data: Dictionary containing search results and content
            
        Returns:
            AI-generated summary
        """
        topic = research_data.get("topic", "")
        search_results = research_data.get("search_results", [])
        
        # Build context from search results
        context = "\n\n".join([
            f"Source: {r['title']}\n{r['body']}" 
            for r in search_results[:3]
        ])

        prompt = f"""Based on the following search results about "{topic}", 
provide a comprehensive but concise summary (2-3 paragraphs):

{context}

Summary:"""

        system_message = "You are an expert research assistant. Provide accurate, well-organized summaries."
        
        try:
            summary = self._call_llm(prompt, system_message)
            logger.info("Summary generated successfully")
            return summary
        except Exception as e:
            logger.error(f"Failed to generate summary: {e}")
            return "Summary generation failed"

    async def full_research(self, topic: str, num_results: int = 5) -> Dict:
        """
        Perform complete research: search, fetch content, and summarize.
        
        Args:
            topic: Topic to research
            num_results: Number of search results to fetch
            
        Returns:
            Dictionary containing search results, content, and AI summary
        """
        # Research the topic
        research_data = await self.research_topic(topic, num_results)
        
        # Generate AI summary
        summary = self.generate_summary(research_data)
        research_data["summary"] = summary
        
        return research_data

    def chat_about_topic(self, topic: str, question: str) -> str:
        """
        Have a conversation about a topic.
        
        Args:
            topic: Topic context
            question: Question to ask about the topic
            
        Returns:
            AI response
        """
        prompt = f"""Topic: {topic}

Question: {question}

Please provide a helpful and accurate answer:"""

        system_message = f"You are an expert assistant knowledgeable about {topic}."
        
        return self._call_llm(prompt, system_message)
