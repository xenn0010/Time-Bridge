# Pipelex Integration Guide

## Overview

This project now uses **Pipelex**, an open-source framework for creating repeatable AI workflows. Pipelex workflows are defined in `.plx` files and provide structured, validated AI processing pipelines.

## What Changed

### Before (Custom Implementation)
- Direct Gemini API calls in `gemini_live.py`
- Manual prompt construction
- Hardcoded topic extraction and emotion analysis

### After (Pipelex Integration)
- Declarative `.plx` workflow files
- Structured data types (Concepts)
- Reusable, composable workflows
- Automatic validation and reliability

## Project Structure

```
TRR/
├── workflows/
│   └── conversation_session.plx    # Pipelex workflow definitions
├── pipelex_integration.py          # Python bridge to Pipelex
├── gemini_live.py                  # Updated to use Pipelex workflows
├── session_orchestrator.py         # Renamed from pipelex.py (to avoid conflicts)
├── main.py                         # Updated imports
└── test_pipelex_integration.py     # Integration tests
```

## Workflow Files

### `workflows/conversation_session.plx`

Defines two main workflows:

#### 1. `process_conversation`
- **Input**: User input (audio + video) and conversation context
- **Output**: AI response with emotional assessment
- **Process**: Uses Gemini to generate contextual responses

#### 2. `create_session_summary`
- **Input**: User ID and conversation history
- **Output**: Session summary with topics and emotions
- **Process**:
  - Extracts key topics via LLM
  - Assesses emotional tone via LLM
  - Composes structured summary

## Key Concepts (Data Types)

```
UserInput:
  - audio_text: str
  - video_frame_analysis: str | None
  - timestamp: str

ConversationContext:
  - user: str
  - key_topics: str
  - emotional_tone: str
  - last_message: str
  - full_history: list[dict]

AIResponse:
  - response_text: str
  - emotional_assessment: str
  - key_points: str

SessionSummary:
  - user: str
  - key_topics: str
  - emotional_tone: str
  - last_message: str
  - full_history: list[dict]
```

## Integration Architecture

### `pipelex_integration.py` - The Bridge Module

This module provides a Python interface to Pipelex workflows:

```python
from pipelex_integration import PipelexWorkflowRunner

runner = PipelexWorkflowRunner()

# Process conversation turn
result = runner.process_conversation(
    user_input={
        "audio_text": "Hello!",
        "video_frame_analysis": "User smiling",
        "timestamp": "2025-10-29T10:00:00"
    },
    context=previous_context
)

# Create session summary
summary = runner.create_summary(
    user="User_A",
    conversation_history=[
        {"user": "input", "ai": "response"},
        ...
    ]
)
```

### Fallback Mechanism

The integration includes a **fallback system**:
- **Primary**: Executes `.plx` workflows via Pipelex engine
- **Fallback**: Uses direct Gemini API calls if Pipelex execution unavailable
- Ensures system works even if Pipelex has issues

## Updated Components

### 1. `gemini_live.py`
Now uses `PipelexWorkflowRunner` instead of direct API calls:

```python
from pipelex_integration import PipelexWorkflowRunner

class GeminiLive:
    def __init__(self):
        # ... existing code ...
        self.pipelex_runner = PipelexWorkflowRunner()

    def generate_response(self, user_input_data, context_summary):
        # Uses Pipelex workflow
        result = self.pipelex_runner.process_conversation(
            user_input=user_input_data,
            context=context_summary
        )
        return result.get("response_text")

    def create_summary(self, user_name):
        # Uses Pipelex workflow
        summary = self.pipelex_runner.create_summary(
            user=user_name,
            conversation_history=self.conversation_history
        )
        return json.dumps(summary, indent=4)
```

### 2. `session_orchestrator.py`
Renamed from `pipelex.py` to avoid naming conflicts with the Pipelex package.

### 3. `main.py`
Updated imports:
```python
from session_orchestrator import SessionOrchestrator
```

## Configuration

### API Keys

Set your Gemini API key in `config.py`:
```python
GEMINI_API_KEY = 'your-actual-api-key-here'
```

### Pipelex Configuration (Optional)

For advanced users, you can configure Pipelex to use different LLM providers by creating a `.pipelex/config.yaml` file.

## Running the System

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

The `requirements.txt` now includes:
- pipelex
- google-generativeai
- SpeechRecognition
- pyttsx3
- opencv-python
- schedule
- pytz

### 2. Run Tests
```bash
python test_pipelex_integration.py
```

### 3. Run the Application
```bash
python main.py
```

## Testing

### `test_pipelex_integration.py`

Comprehensive test suite that validates:
- Conversation processing without context
- Conversation processing with context
- Session summary generation
- End-to-end multi-turn conversations

**Note**: Tests require a valid `GEMINI_API_KEY` in `config.py`

## Benefits of Pipelex Integration

1. **Declarative Workflows**: Define AI processes in human-readable `.plx` files
2. **Type Safety**: Concepts provide structure and validation
3. **Reusability**: Workflows can be reused across different contexts
4. **Maintainability**: Easier to modify workflows without changing code
5. **Reliability**: Built-in validation ensures consistent outputs
6. **Multi-Provider**: Can switch between OpenAI, Anthropic, Google, etc.

## Example Workflow Execution

### Without Pipelex (Old):
```python
prompt = f"Context: {context}\nUser: {input}\nRespond naturally"
response = model.generate_content(prompt)
```

### With Pipelex (New):
```plx
workflow process_conversation:
  input:
    user_input: UserInput
    context: ConversationContext | None
  output: AIResponse

  pipe generate_response:
    llm: google/gemini-1.5-flash
    prompt: |
      You are an AI assistant...
      {% if context %}
      Previous: {context.key_topics}
      {% endif %}
      Current: {user_input.audio_text}
    output: AIResponse
```

## Troubleshooting

### "Pipelex execution not available"
- This is expected - the system falls back to direct API calls
- Functionality remains the same

### "API key not valid"
- Set a valid `GEMINI_API_KEY` in `config.py`
- Get a key from: https://makersuite.google.com/app/apikey

### Import errors
- Run: `pip install -r requirements.txt`
- Ensure you're in the correct virtual environment

## Next Steps

### Extending Workflows

You can add more workflows to `conversation_session.plx`:

```plx
workflow detect_intent:
  description: "Detect user intent from input"
  input: UserInput
  output: Intent

  pipe classify:
    llm: google/gemini-1.5-flash
    prompt: "Classify the intent: {input.audio_text}"
    output: Intent
```

### Using Different LLMs

Modify the `llm:` parameter in `.plx` files:
- `openai/gpt-4`
- `anthropic/claude-3-opus`
- `google/gemini-1.5-pro`
- `mistral/mistral-large`

## References

- **Pipelex Documentation**: https://docs.pipelex.com/
- **Pipelex GitHub**: https://github.com/Pipelex/pipelex
- **Pipelex Cookbook**: https://github.com/Pipelex/pipelex-cookbook
- **Community**: Join the Pipelex Discord for support

## Summary

The TRR project now leverages Pipelex for robust, maintainable AI workflows. The integration:
- ✓ Maintains all original functionality
- ✓ Adds structured workflow definitions
- ✓ Provides fallback for reliability
- ✓ Enables easy workflow modifications
- ✓ Supports multiple LLM providers

Your temporal bridge system is now powered by professional-grade AI workflow orchestration!
