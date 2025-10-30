"""
Integration module for Pipelex workflows
This module provides a bridge between the session orchestrator and Pipelex workflows
"""

import os
import json
import asyncio
from typing import Optional, Dict, List


class PipelexWorkflowRunner:
    """
    Wrapper class to execute Pipelex workflows programmatically
    """

    def __init__(self):
        self.workflow_dir = "workflows"
        self.conversation_workflow = os.path.join(self.workflow_dir, "conversation_session.plx")
        self.pipelex_available = False

        # Try to initialize Pipelex
        try:
            from pipelex.pipelex import Pipelex
            from pipelex.pipeline.execute import execute_pipeline
            Pipelex.make()
            self.pipelex_available = True
            self._execute_pipeline = execute_pipeline
            print("Pipelex initialized successfully")
        except Exception as e:
            print(f"Pipelex not available: {e}")
            print("Using fallback mode with direct Gemini API calls")

    def process_conversation(
        self,
        user_input: Dict[str, any],
        context: Optional[Dict] = None
    ) -> Dict[str, str]:
        """
        Process a conversation turn using the Pipelex workflow

        Args:
            user_input: Dictionary with audio_text, video_frame_analysis, timestamp
            context: Previous conversation context (optional)

        Returns:
            Dictionary with response_text, emotional_assessment, key_points
        """

        if not self.pipelex_available:
            return self._fallback_conversation(user_input, context)

        try:
            # Prepare inputs for the workflow
            inputs = {
                "user_input": user_input,
                "context": context
            }

            # Execute the workflow using async
            result = asyncio.run(self._execute_pipeline_async(
                pipe_code="process_conversation",
                inputs=inputs
            ))

            return result

        except Exception as e:
            print(f"Error executing Pipelex workflow: {e}")
            return self._fallback_conversation(user_input, context)

    async def _execute_pipeline_async(self, pipe_code: str, inputs: Dict) -> Dict:
        """
        Async wrapper for Pipelex pipeline execution
        """
        result = await self._execute_pipeline(
            pipe_code=pipe_code,
            inputs=inputs
        )
        return result.main_stuff if hasattr(result, 'main_stuff') else result

    def _fallback_conversation(
        self,
        user_input: Dict,
        context: Optional[Dict]
    ) -> Dict[str, str]:
        """
        Fallback method when Pipelex is not available
        Uses direct Gemini API call
        """
        import google.generativeai as genai
        from config import GEMINI_API_KEY

        # Configure Gemini
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')

        # Build prompt
        prompt_parts = []

        if context:
            prompt_parts.append(f"Previous conversation context:")
            prompt_parts.append(f"- Key topics: {context.get('key_topics', 'None')}")
            prompt_parts.append(f"- Emotional tone: {context.get('emotional_tone', 'Neutral')}")
            prompt_parts.append(f"- Last message: {context.get('last_message', '')}")

            history = context.get('full_history', [])
            if history:
                prompt_parts.append("\nRecent conversation:")
                for turn in history[-3:]:
                    prompt_parts.append(f"User: {turn.get('user', '')}")
                    prompt_parts.append(f"AI: {turn.get('ai', '')}")

        prompt_parts.append(f"\nCurrent user input: {user_input.get('audio_text', '')}")

        if user_input.get('video_frame_analysis'):
            prompt_parts.append(f"Visual context: {user_input['video_frame_analysis']}")

        prompt_parts.append("\nProvide a thoughtful, contextual response.")

        full_prompt = "\n".join(prompt_parts)

        # Generate response
        response = model.generate_content(full_prompt)

        return {
            "response_text": response.text,
            "emotional_assessment": "Neutral",
            "key_points": "Generated via fallback"
        }

    def create_summary(
        self,
        user: str,
        conversation_history: List[Dict]
    ) -> Dict:
        """
        Create a session summary using the Pipelex workflow

        Args:
            user: User identifier
            conversation_history: List of conversation turns

        Returns:
            Session summary dictionary
        """

        if not self.pipelex_available:
            return self._fallback_summary(user, conversation_history)

        try:
            inputs = {
                "user": user,
                "conversation_history": conversation_history
            }

            # Execute the summary workflow using async
            result = asyncio.run(self._execute_pipeline_async(
                pipe_code="create_session_summary",
                inputs=inputs
            ))

            return result

        except Exception as e:
            print(f"Error creating summary with Pipelex: {e}")
            return self._fallback_summary(user, conversation_history)

    def _fallback_summary(
        self,
        user: str,
        conversation_history: List[Dict]
    ) -> Dict:
        """
        Fallback summary creation without Pipelex
        """
        import google.generativeai as genai
        from config import GEMINI_API_KEY

        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')

        # Extract topics
        history_text = "\n".join([
            f"User: {turn.get('user', '')}\nAI: {turn.get('ai', '')}"
            for turn in conversation_history
        ])

        topics_prompt = f"Analyze this conversation and extract key topics (1-2 sentences):\n{history_text}"
        topics = model.generate_content(topics_prompt).text

        emotion_prompt = f"Describe the emotional tone of this conversation:\n{history_text}"
        emotion = model.generate_content(emotion_prompt).text

        return {
            "user": user,
            "key_topics": topics,
            "emotional_tone": emotion,
            "last_message": conversation_history[-1].get('ai', '') if conversation_history else '',
            "full_history": conversation_history
        }
