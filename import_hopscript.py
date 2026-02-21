import os
import asyncio
import aiohttp
import sys
import aisuite as ai
from tavily import TavilyClient
from bs4 import BeautifulSoup

# Initialize clients
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
ai_client = ai.Client()

async def scrape_url(session, url):
    """Scrapes clean text asynchronously with safety checks."""
    try:
        async with session.get(url, timeout=12) as response:
            if response.status == 200:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                # --- SAFETY GUARD: Check if tags exist before extracting ---
                bad_tags = soup.find_all(["script", "style", "nav", "footer"])
                if bad_tags:
                    for tag in bad_tags:
                        tag.decompose()
                
                # Extract text and handle potential empty strings
                clean_text = soup.get_text(separator=' ', strip=True)
                if not clean_text:
                    return {"url": url, "content": "No readable text content found on this page."}
                
                return {"url": url, "content": clean_text[:3500]}
            return {"url": url, "content": f"Failed to load: Status {response.status}"}
    except Exception as e:
        return {"url": url, "content": f"Scrape Error: {str(e)}"}

async def run_hopscript_logic(user_prompt):
    """Importable async agent logic for the Multi-Hop workflow."""
    try:
        # Step 1: Query Optimization
        search_query_res = ai_client.chat.completions.create(
            model="openai:gpt-4o-mini",
            messages=[{"role": "system", "content": "You optimize search queries for live sports results. Be specific. Keep it under 400 chars"},
                      {"role": "user", "content": user_prompt}]
        )
        optimized_query = search_query_res.choices[0].message.content

        # Step 2: Tavily Search
        search_data = tavily.search(query=optimized_query, search_depth="advanced", max_results=3)
        urls = [r['url'] for r in search_data.get('results', [])]

        if not urls:
            return "The agent could not find any relevant web sources for this query."

        # Step 3: Parallel Scraping
        async with aiohttp.ClientSession() as session:
            tasks = [scrape_url(session, url) for url in urls]
            scraped_results = await asyncio.gather(*tasks)

        # Step 4: Data Validation & Evaluation
        # Filter out errors to ensure the LLM gets actual data
        valid_contexts = [f"SOURCE: {r['url']}\nCONTENT: {r['content']}" 
                         for r in scraped_results if "Error" not in r['content']]
        
        if not valid_contexts:
            return "The agent found sources, but they were protected or unreadable."

        all_context = "\n\n".join(valid_contexts)
        
        evaluation_res = ai_client.chat.completions.create(
            model="openai:gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a data filter. Summarize the most recent match data. Ignore irrelevant navigation text."},
                {"role": "user", "content": all_context}
            ]
        )
        best_chunk = evaluation_res.choices[0].message.content

        # Step 5: Final Narrative
        final_res = ai_client.chat.completions.create(
            model="openai:gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a professional sports reporter. Give a clear, factual answer."},
                {"role": "user", "content": f"Data: {best_chunk}\n\nUser Question: {user_prompt}"}
            ]
        )
        
        return final_res.choices[0].message.content

    except Exception as e:
        return f"HopScript System Error: {str(e)}"

# Executable for standalone testing
if __name__ == "__main__":
    p = sys.argv[1] if len(sys.argv) > 1 else input("Enter prompt: ")
    print(asyncio.run(run_hopscript_logic(p)))