# Test simulation for Gemini Live + Pipelex Temporal Bridge
# This simulates the system without requiring actual hardware or API keys

import json
import os
from config import SUMMARIES_DIR

def simulate_session(user, context_summary=None):
    """Simulate a Gemini Live session."""
    print(f"Simulating session for {user}")
    if context_summary:
        print(f"Loaded context: {context_summary[:100]}...")

    # Simulate conversation
    simulated_responses = [
        f"Hello {user}, how are you today?",
        "That's interesting, tell me more.",
        "I understand. Let's continue our conversation."
    ]

    for response in simulated_responses:
        print(f"AI: {response}")
        # Simulate user input
        user_input = f"User says something to {user}"

    # Create summary
    summary = {
        "user": user,
        "key_topics": "Simulated topics",
        "emotional_tone": "Positive",
        "last_message": simulated_responses[-1],
        "full_history": [{"user": "input", "ai": resp} for resp in simulated_responses]
    }
    return json.dumps(summary, indent=4)

def test_context_handover():
    """Test context loading and saving."""
    print("Testing context handover...")

    # Simulate User_A session
    summary_a = simulate_session("User_A")
    summary_file_a = os.path.join(SUMMARIES_DIR, "User_A_summary.json")
    with open(summary_file_a, 'w') as f:
        f.write(summary_a)
    print("Saved User_A summary")

    # Simulate User_B session with User_A's context
    with open(summary_file_a, 'r') as f:
        context_a = json.load(f)
    summary_b = simulate_session("User_B", json.dumps(context_a))
    summary_file_b = os.path.join(SUMMARIES_DIR, "User_B_summary.json")
    with open(summary_file_b, 'w') as f:
        f.write(summary_b)
    print("Saved User_B summary")

    # Simulate User_A again with User_B's context
    with open(summary_file_b, 'r') as f:
        context_b = json.load(f)
    summary_a2 = simulate_session("User_A", json.dumps(context_b))
    with open(summary_file_a, 'w') as f:
        f.write(summary_a2)
    print("Updated User_A summary")

    print("Context handover test completed successfully!")

if __name__ == "__main__":
    test_context_handover()
