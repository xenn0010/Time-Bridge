domain ConversationSession:
  description: "AI conversation session with multimodal input and context continuity"

concept UserInput:
  description: "User's input from multimodal sources"
  audio_text: str
  video_frame_analysis: str | None
  timestamp: str

concept ConversationContext:
  description: "Previous conversation context for continuity"
  user: str
  key_topics: str
  emotional_tone: str
  last_message: str
  full_history: list[dict]

concept AIResponse:
  description: "AI generated response with metadata"
  response_text: str
  emotional_assessment: str
  key_points: str

concept SessionSummary:
  description: "Summary of the entire session"
  user: str
  key_topics: str
  emotional_tone: str
  last_message: str
  full_history: list[dict]

workflow process_conversation:
  description: "Process user input with context and generate AI response"
  input:
    user_input: UserInput
    context: ConversationContext | None
  output: AIResponse

  pipe generate_response:
    llm: google/gemini-1.5-flash
    prompt: |
      You are an AI assistant having a conversation with {context.user if context else "a user"}.

      {% if context %}
      Previous conversation context:
      - Key topics: {context.key_topics}
      - Emotional tone: {context.emotional_tone}
      - Last message: {context.last_message}

      Previous conversation history:
      {% for turn in context.full_history[-3:] %}
      User: {turn.user}
      AI: {turn.ai}
      {% endfor %}
      {% endif %}

      Current user input: {user_input.audio_text}

      {% if user_input.video_frame_analysis %}
      Visual context: {user_input.video_frame_analysis}
      {% endif %}

      Provide a thoughtful, contextual response. Also assess the emotional tone of the conversation.
    output: AIResponse

workflow create_session_summary:
  description: "Create a comprehensive summary of the conversation session"
  input:
    user: str
    conversation_history: list[dict]
  output: SessionSummary

  pipe extract_topics:
    llm: google/gemini-1.5-flash
    prompt: |
      Analyze this conversation and extract the key topics discussed:

      {% for turn in conversation_history %}
      User: {turn.user}
      AI: {turn.ai}
      {% endfor %}

      Provide a concise summary of the main topics (1-2 sentences).
    output: str

  pipe assess_emotion:
    llm: google/gemini-1.5-flash
    prompt: |
      Analyze the emotional tone of this conversation:

      {% for turn in conversation_history %}
      User: {turn.user}
      AI: {turn.ai}
      {% endfor %}

      Describe the overall emotional tone (e.g., Positive, Neutral, Concerned, Excited).
    output: str

  pipe build_summary:
    operator: compose
    output: SessionSummary
    fields:
      user: {user}
      key_topics: {extract_topics}
      emotional_tone: {assess_emotion}
      last_message: {conversation_history[-1].ai}
      full_history: {conversation_history}
