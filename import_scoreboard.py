import os
import aisuite as ai
from tavily import TavilyClient
import sys

# Initialize Clients
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
ai_client = ai.Client()

def run_scoreboard_logic(user_prompt):
    """
    Core logic for the Scoreboard agent. 
    Returns the string response instead of just printing it.
    """
    try:
        # Step A: Search for URLs
        # Using a timeout or limit to prevent hanging
        search = tavily.search(query=user_prompt, search_depth="advanced", max_results=1)
        
        if not search['results']:
            return "No results found for this query."
            
        top_url = search['results'][0]['url']
        
        # Step B: Scrape Content
        extract = tavily.extract(urls=[top_url])
        page_text = extract['results'][0]['raw_content'][:3000] 

        # Step C: LLM Interpretation
        agent_res = ai_client.chat.completions.create(
            model="openai:gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a live sports anchor. Use the scraped text to give a real-time update. Be concise."},
                {"role": "user", "content": f"Web Content: {page_text}\n\nUser Question: {user_prompt}"}
            ]
        )
        
        return agent_res.choices[0].message.content
        
    except Exception as e:
        return f"Scoreboard Agent Error: {str(e)}"

# --- EXECUTABLE BLOCK ---
if __name__ == "__main__":
    # This part runs ONLY if you run 'python scoreboard.py' directly
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        query = input("Enter your score request: ")
    
    result = run_scoreboard_logic(query)
    print(f"\nFINAL RESULT:\n{result}")