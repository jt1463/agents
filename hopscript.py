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
    """Scrapes clean text from a URL asynchronously."""
    try:
        async with session.get(url, timeout=10) as response:
            if response.status == 200:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                # Remove script/style elements to get cleaner text
                for script in soup(["script", "style"]):
                    script.extract()
                return {"url": url, "content": soup.get_text(separator=' ', strip=True)[:3000]}
    except Exception as e:
        return {"url": url, "content": f"Error: {e}"}

async def multi_hop_workflow(user_prompt):
    # Step 1: Generate Optimized Search Prompt via LLM
    print("\n[Step 1] Optimizing search query...")
    search_query_res = ai_client.chat.completions.create(
        model="openai:gpt-4o-mini",
        messages=[{"role": "system", "content": "Convert user request into a precise search engine query for live sports scores."},
                  {"role": "user", "content": user_prompt}]
    )
    optimized_query = search_query_res.choices[0].message.content
    print(f" > Search Query: {optimized_query}")

    # Step 2: Get URLs from Tavily
    print("[Step 2] Fetching top URLs from Tavily...")
    search_data = tavily.search(query=optimized_query, search_depth="advanced", max_results=3)
    urls = [r['url'] for r in search_data['results']]

    # Step 3: Parallel Scraping
    print(f"[Step 3] Scraping {len(urls)} URLs in parallel...")
    async with aiohttp.ClientSession() as session:
        tasks = [scrape_url(session, url) for url in urls]
        scraped_results = await asyncio.gather(*tasks)

    # Step 4: LLM Evaluates Best Fit Context
    print("[Step 4] Evaluating best data chunk...")
    all_context = "\n\n".join([f"SOURCE: {r['url']}\nCONTENT: {r['content']}" for r in scraped_results])
    
    evaluation_res = ai_client.chat.completions.create(
        model="openai:gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a data filter. Pick the single most accurate and recent chunk of text regarding the current score from the provided sources. Return only that text."},
            {"role": "user", "content": all_context}
        ]
    )
    best_chunk = evaluation_res.choices[0].message.content

    # Step 5: Final Score Interpretation
    print("[Step 5] Interpreting final score...")
    final_res = ai_client.chat.completions.create(
        model="openai:gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a professional score reporter. Summarize the match status clearly based on the provided data."},
            {"role": "user", "content": f"Best Data: {best_chunk}\n\nQuestion: {user_prompt}"}
        ]
    )
    
    # Step 6: Comparison with Direct LLM
    direct_res = ai_client.chat.completions.create(
        model="openai:gpt-4o-mini",
        messages=[{"role": "user", "content": user_prompt}]
    )

    return final_res.choices[0].message.content, direct_res.choices[0].message.content

if __name__ == "__main__":
    prompt = input("Enter match request: ")
    agent_ans, direct_ans = asyncio.run(multi_hop_workflow(prompt))

    print("\n" + "="*50)
    print("DIRECT LLM (No Search):")
    print(direct_ans)
    print("\nAGENT WORKFLOW (Search + Scrape + Evaluate):")
    print(agent_ans)
    print("="*50)

if __name__ == "__main__":
    # If a prompt is passed as a command line argument, use it
    if len(sys.argv) > 1:
        query = sys.argv[1]
    else:
        query = input("Enter match query: ")
    
    # Replace 'your_main_function' with the name of the function 
    # that returns the final string answer.
    output = multi_hop_workflow(query)
    
    # Print ONLY the final answer so the Governor can capture it
    print(output)