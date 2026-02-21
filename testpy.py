import os
import aisuite as ai

# 1. Setup - Make sure your key is in your environment variables!
# If you haven't set it in CMD yet, you can uncomment the line below:
# os.environ["OPENAI_API_KEY"] = "your-new-key-here"

client = ai.Client()

def start_chat():
    print("--- AI Chat Initialized (Type 'exit' to quit) ---")
    
    # We keep a simple list for the conversation context
    # System role defines how the AI behaves
    messages = [
        {"role": "system", "content": "You are a concise and helpful assistant."}
    ]

    while True:
        # Get user input from the command prompt
        user_input = input("\nYou: ")

        # Check for exit command
        if user_input.lower() in ["exit", "quit", "bye"]:
            print("Goodbye!")
            break

        # Add user message to the conversation
        messages.append({"role": "user", "content": user_input})

        try:
            # Send to LLM
            # We use gpt-4o-mini because it's the fastest and cheapest for testing
            response = client.chat.completions.create(
                model="openai:gpt-4o-mini",
                messages=messages,
                temperature=0.7
            )

            # Extract the text answer
            answer = response.choices[0].message.content
            print(f"\nAI: {answer}")

            # Optional: Add AI response to history so it remembers previous lines
            messages.append({"role": "assistant", "content": answer})

        except Exception as e:
            print(f"\n[Error]: {e}")

if __name__ == "__main__":
    start_chat()