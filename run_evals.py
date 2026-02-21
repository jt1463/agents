import json
import os
import asyncio
import import_hopscript  # Your new hopscript file
import import_scoreboard # Your new scoreboard file

async def run_evals():
    # 1. Load the test bed
    if not os.path.exists('test_bed.json'):
        print("❌ Error: test_bed.json not found.")
        return

    with open('test_bed.json', 'r') as f:
        test_data = json.load(f)

    print(f"🚀 Starting Unified Evaluation for {len(test_data)} prompts...")

    for test in test_data:
        prompt = test['prompt']
        print(f"\n[ID {test['id']}] Prompt: {prompt[:60]}...")

        # --- RUN SCOREBOARD (Synchronous) ---
        print("   > Running Scoreboard...")
        try:
            # We call it normally
            test['scoreboard_res'] = import_scoreboard.run_scoreboard_logic(prompt)
        except Exception as e:
            test['scoreboard_res'] = f"Scoreboard Error: {e}"

        # --- RUN HOPSCRIPT (Asynchronous) ---
        print("   > Running HopScript...")
        try:
            # We MUST use 'await' here because it's an async function
            test['hopscript_res'] = await import_hopscript.run_hopscript_logic(prompt)
        except Exception as e:
            test['hopscript_res'] = f"HopScript Error: {e}"

        # --- SAVE PROGRESS ---
        # Saving after every prompt ensures no data is lost if you stop early
        with open('test_bed.json', 'w') as f:
            json.dump(test_data, f, indent=4)
        
        print(f"✅ Finished ID {test['id']}")

    print("\n✨ All evaluations complete! Check test_bed.json for the results.")

if __name__ == "__main__":
    # Start the async event loop
    asyncio.run(run_evals())