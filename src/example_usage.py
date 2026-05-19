"""Example usage of the Web Research AI Agent."""

import asyncio
import json
from ai_agent import WebResearchAgent


async def main():
    """Demonstrate the AI agent capabilities."""
    
    # Initialize the agent
    try:
        agent = WebResearchAgent()
    except Exception as e:
        print(f"Error: {e}")
        print("Please install Ollama locally and ensure the model is available.")
        return

    # Example 1: Simple web search
    print("=" * 60)
    print("EXAMPLE 1: Simple Web Search")
    print("=" * 60)
    topic = "artificial intelligence trends 2024"
    results = agent.search_topic(topic, num_results=3)
    
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result['title']}")
        print(f"   URL: {result['link']}")
        print(f"   Summary: {result['body'][:200]}...")

    # Example 2: Full research with AI summary
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Full Research with AI Summary")
    print("=" * 60)
    
    research_topic = "climate change impacts on agriculture"
    print(f"\nResearching: {research_topic}")
    print("Fetching and analyzing content...")
    
    research_data = await agent.full_research(research_topic, num_results=3)
    
    print("\n--- Search Results ---")
    for i, result in enumerate(research_data["search_results"], 1):
        print(f"{i}. {result['title']}")
    
    print("\n--- AI Generated Summary ---")
    print(research_data["summary"])

    # Example 3: Interactive chat about a topic
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Interactive Chat")
    print("=" * 60)
    
    topic = "quantum computing"
    question = "What are the main applications of quantum computing in healthcare?"
    
    print(f"\nTopic: {topic}")
    print(f"Question: {question}\n")
    
    response = agent.chat_about_topic(topic, question)
    print(f"Response:\n{response}")

    # Example 4: Research with detailed logging
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Research Workflow")
    print("=" * 60)
    
    workflow_topic = "remote work trends"
    print(f"\nResearching: {workflow_topic}")
    
    workflow_data = await agent.full_research(workflow_topic, num_results=3)
    
    print("\n--- Full Research Results ---")
    print(json.dumps({
        "topic": workflow_data["topic"],
        "num_results": len(workflow_data["search_results"]),
        "summary": workflow_data["summary"]
    }, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
