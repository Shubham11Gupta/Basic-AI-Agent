#!/usr/bin/env python
"""Quick start script for the Web Research AI Agent."""

import asyncio
import sys
import os
import shutil

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ai_agent import WebResearchAgent


async def main():
    """Interactive quick start for the AI agent."""
    
    print("\n" + "=" * 70)
    print(" " * 15 + "🤖 Web Research AI Agent - Quick Start")
    print("=" * 70 + "\n")
    
    # Check that Ollama CLI is installed locally
    if not shutil.which("ollama"):
        print("⚠️  Ollama CLI not found!")
        print("Please install Ollama locally before running this script:")
        print("https://ollama.com/docs/installation\n")
        return
    
    try:
        agent = WebResearchAgent()
        print("✅ Agent initialized successfully!\n")
    except Exception as e:
        print(f"❌ Error: {e}")
        return
    
    while True:
        print("\nChoose an option:")
        print("1. Search for a topic")
        print("2. Get AI summary of a topic")
        print("3. Ask a question about a topic")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            topic = input("Enter topic to search: ").strip()
            if topic:
                print(f"\n🔍 Searching for '{topic}'...\n")
                results = agent.search_topic(topic, num_results=5)
                
                for i, result in enumerate(results, 1):
                    print(f"{i}. {result['title']}")
                    print(f"   📎 {result['link']}")
                    print(f"   📝 {result['body'][:150]}...\n")
        
        elif choice == "2":
            topic = input("Enter topic to research: ").strip()
            if topic:
                print(f"\n📚 Researching '{topic}' and generating summary...")
                try:
                    research_data = await agent.full_research(topic, num_results=3)
                    print(f"\n--- Summary for '{topic}' ---\n")
                    print(research_data["summary"])
                except Exception as e:
                    print(f"❌ Error: {e}")
        
        elif choice == "3":
            topic = input("Enter topic: ").strip()
            question = input("Enter your question: ").strip()
            if topic and question:
                print(f"\n💭 Thinking about: {question}\n")
                try:
                    response = agent.chat_about_topic(topic, question)
                    print(f"--- Response ---\n{response}\n")
                except Exception as e:
                    print(f"❌ Error: {e}")
        
        elif choice == "4":
            print("\n👋 Thank you for using the Web Research AI Agent!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user")
        sys.exit(0)
