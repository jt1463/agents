import os
from tavily import TavilyClient

# 1. Initialize the client
# It will look for the TAVILY_API_KEY environment variable you set earlier
api_key = os.getenv("TAVILY_API_KEY")

if not api_key:
    print("Error: TAVILY_API_KEY not found in environment variables.")
else:
    tavily = TavilyClient(api_key=api_key)

    try:
        # 2. Execute a simple search
        print("Connecting to Tavily...")
        response = tavily.search(query="New Zealand vs Pakistan T20 world cup score", max_results=3)

        # 3. Print the results
        print("\n--- Search Results ---")
        for result in response['results']:
            print(f"Title: {result['title']}")
            print(f"URL:   {result['url']}\n")
        
        print("Success! Your Tavily API key is working.")

    except Exception as e:
        print(f"An error occurred: {e}")