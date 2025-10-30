"""
Test script for Pipelex integration
This tests the Pipelex workflow integration without requiring hardware
"""

import json
import os
from datetime import datetime
from config import GEMINI_API_KEY


def check_api_key():
    """Check if a valid API key is configured"""
    if not GEMINI_API_KEY or GEMINI_API_KEY == 'your-gemini-api-key-here':
        print("=" * 60)
        print("WARNING: No valid Gemini API key configured")
        print("=" * 60)
        print("To run these tests, please set a valid GEMINI_API_KEY in config.py")
        print("\nThe tests will demonstrate the integration structure,")
        print("but will fail without a valid API key.")
        print("=" * 60)
        return False
    return True


def test_conversation_workflow():
    """Test the conversation processing workflow"""
    print("=" * 60)
    print("Testing Pipelex Conversation Workflow")
    print("=" * 60)

    from pipelex_integration import PipelexWorkflowRunner
    from pipelex_integration import PipelexWorkflowRunner
    runner = PipelexWorkflowRunner()

    # Test 1: Simple conversation without context
    print("\nTest 1: Conversation without context")
    print("-" * 60)

    user_input = {
        "audio_text": "Hello, how are you today?",
        "video_frame_analysis": "User appears happy and engaged",
        "timestamp": datetime.now().isoformat()
    }

    try:
        result = runner.process_conversation(user_input, context=None)
        print(f"Response: {result.get('response_text', 'N/A')}")
        print(f"Emotional Assessment: {result.get('emotional_assessment', 'N/A')}")
        print(f"Key Points: {result.get('key_points', 'N/A')}")
        print("[PASS] Test 1 passed")
    except Exception as e:
        print(f"[FAIL] Test 1 failed: {e}")

    # Test 2: Conversation with context
    print("\n\nTest 2: Conversation with context")
    print("-" * 60)

    context = {
        "user": "User_A",
        "key_topics": "Weather and weekend plans",
        "emotional_tone": "Positive",
        "last_message": "That sounds like a great plan!",
        "full_history": [
            {"user": "What's the weather like?", "ai": "It's sunny today!"},
            {"user": "I'm thinking of going hiking", "ai": "That sounds like a great plan!"}
        ]
    }

    user_input_2 = {
        "audio_text": "What trail do you recommend?",
        "video_frame_analysis": "User appears excited",
        "timestamp": datetime.now().isoformat()
    }

    try:
        result = runner.process_conversation(user_input_2, context=context)
        print(f"Response: {result.get('response_text', 'N/A')}")
        print(f"Emotional Assessment: {result.get('emotional_assessment', 'N/A')}")
        print("[PASS] Test 2 passed")
    except Exception as e:
        print(f"[FAIL] Test 2 failed: {e}")


def test_summary_workflow():
    """Test the session summary workflow"""
    print("\n\n" + "=" * 60)
    print("Testing Pipelex Summary Workflow")
    print("=" * 60)

    from pipelex_integration import PipelexWorkflowRunner
    runner = PipelexWorkflowRunner()

    conversation_history = [
        {"user": "Hello, how are you?", "ai": "I'm doing well, thank you! How can I help you today?"},
        {"user": "I'm planning a trip to Japan", "ai": "That's exciting! What are you most interested in seeing?"},
        {"user": "I want to visit temples and try authentic ramen", "ai": "Great choices! Kyoto has beautiful temples, and Tokyo has amazing ramen shops."},
        {"user": "Can you recommend a good time to visit?", "ai": "Spring (March-May) for cherry blossoms or fall (September-November) for autumn colors are ideal."}
    ]

    try:
        summary = runner.create_summary("User_A", conversation_history)
        print(f"\nGenerated Summary:")
        print(json.dumps(summary, indent=2))
        print("\n[PASS] Summary test passed")
    except Exception as e:
        print(f"[FAIL] Summary test failed: {e}")


def test_end_to_end():
    """Test end-to-end workflow"""
    print("\n\n" + "=" * 60)
    print("Testing End-to-End Workflow")
    print("=" * 60)

    from pipelex_integration import PipelexWorkflowRunner
    runner = PipelexWorkflowRunner()
    conversation_history = []

    # Simulate a multi-turn conversation
    turns = [
        "Hi there, I'm interested in learning about AI",
        "What are the main types of machine learning?",
        "Can you explain neural networks?",
        "That's fascinating, thank you!"
    ]

    context = None

    for i, user_message in enumerate(turns, 1):
        print(f"\n--- Turn {i} ---")
        print(f"User: {user_message}")

        user_input = {
            "audio_text": user_message,
            "video_frame_analysis": "User appears engaged",
            "timestamp": datetime.now().isoformat()
        }

        try:
            result = runner.process_conversation(user_input, context)
            ai_response = result.get('response_text', 'No response')
            print(f"AI: {ai_response[:100]}...")

            # Add to history
            conversation_history.append({
                "user": user_message,
                "ai": ai_response
            })

            # Update context for next turn
            if context is None:
                context = {
                    "user": "Test_User",
                    "key_topics": "AI and Machine Learning",
                    "emotional_tone": "Engaged",
                    "last_message": ai_response,
                    "full_history": conversation_history
                }
            else:
                context["last_message"] = ai_response
                context["full_history"] = conversation_history

        except Exception as e:
            print(f"Error in turn {i}: {e}")

    # Create final summary
    print("\n--- Final Summary ---")
    try:
        summary = runner.create_summary("Test_User", conversation_history)
        print(json.dumps(summary, indent=2))
        print("\n[PASS] End-to-end test passed")
    except Exception as e:
        print(f"[FAIL] End-to-end test failed: {e}")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("PIPELEX INTEGRATION TEST SUITE")
    print("=" * 60)

    has_api_key = check_api_key()

    if has_api_key:
        test_conversation_workflow()
        test_summary_workflow()
        test_end_to_end()

        print("\n" + "=" * 60)
        print("TEST SUITE COMPLETE")
        print("=" * 60)
        print("\nNote: Tests use fallback mode if Pipelex execution is unavailable.")
        print("The fallback uses direct Gemini API calls to ensure functionality.")
    else:
        print("\n[SKIP] Tests skipped - configure API key to run tests")
        print("\nIntegration structure is ready:")
        print("- Pipelex workflows: workflows/conversation_session.plx")
        print("- Integration module: pipelex_integration.py")
        print("- Updated gemini_live.py to use Pipelex workflows")
