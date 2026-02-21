import subprocess
import sys
import os

# CONFIG: Choose the script and the prompt
SCRIPT_TO_TEST = "scoreboard.py"
TEST_PROMPT = "Is there a rain delay in the NZ vs PAK match today (Feb 21, 2026)?"

def test_script():
    # Automatically find your venv python
    python_exe = sys.executable 
    
    print(f"🧪 Testing {SCRIPT_TO_TEST} with prompt: '{TEST_PROMPT}'")
    print(f"📂 Using Environment: {python_exe}\n")
    print("-" * 50)

    # Use Popen to stream output in real-time
    process = subprocess.Popen(
        [python_exe, SCRIPT_TO_TEST, TEST_PROMPT],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding='utf-8'
    )

    # Read output as it happens
    while True:
        output = process.stdout.readline()
        if output == '' and process.poll() is not None:
            break
        if output:
            print(f"[OUTPUT]: {output.strip()}")

    # Check for errors
    stderr = process.communicate()[1]
    if stderr:
        print(f"\n❌ ERRORS FOUND:\n{stderr}")
    
    if process.returncode == 0:
        print("-" * 50)
        print("✅ Script finished successfully.")
    else:
        print(f"⚠️ Script failed with return code {process.returncode}")

if __name__ == "__main__":
    test_script()