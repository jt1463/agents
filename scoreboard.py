import os
import aisuite as ai
from tavily import TavilyClient
import sys

# Initialize Clients
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
ai_client = ai.Client()

def run_comparison():
    user_prompt = input("\nEnter your score request (e.g., 'NZ vs PAK T20 score'): ")

    # --- PART 1: Direct LLM Request (The "Blind" Way) ---
    print(f"\n" + "-"*20 + " 1. DIRECT LLM RESPONSE " + "-"*20)
    try:
        direct_res = ai_client.chat.completions.create(
            model="openai:gpt-4o-mini",
            messages=[{"role": "user", "content": user_prompt}]
        )
        print(f"OpenAI says: {direct_res.choices[0].message.content}")
    except Exception as e:
        print(f"OpenAI Error: {e}")

    # --- PART 2: Agentic Workflow (The "Tavily" Way) ---
    print(f"\n" + "-"*20 + " 2. TAVILY AGENT WORKFLOW " + "-"*20)
    try:
        # Step A: Search for URLs
        print("[Workflow] Searching for live URLs...")
        search = tavily.search(query=user_prompt, search_depth="advanced", max_results=1)
        top_url = search['results'][0]['url']
        
        # Step B: Scrape Content
        print(f"[Workflow] Scraping content from: {top_url}")
        extract = tavily.extract(urls=[top_url])
        page_text = extract['results'][0]['raw_content'][:3000] # Get first 3000 chars

        # Step C: LLM Interpretation
        print("[Workflow] Interpreting scraped data...")
        agent_res = ai_client.chat.completions.create(
            model="openai:gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a live sports anchor. Use the scraped text to give a real-time update."},
                {"role": "user", "content": f"Web Content: {page_text}\n\nUser Question: {user_prompt}"}
            ]
        )
        print(f"Agent says: {agent_res.choices[0].message.content}")
        
    except Exception as e:
        print(f"Agent Error: {e}")

if __name__ == "__main__":
    run_comparison()
if __name__ == "__main__":
    # If a prompt is passed as a command line argument, use it
    if len(sys.argv) > 1:
        query = sys.argv[1]
    else:
        query = input("Enter match query: ")
    
    # Replace 'your_main_function' with the name of the function 
    # that returns the final string answer.
    output = run_comparison(query)
    
    # Print ONLY the final answer so the Governor can capture it
    print(output)