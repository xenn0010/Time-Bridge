import google.generativeai as genai
import speech_recognition as sr
import pyttsx3
import cv2
import json
import os
from datetime import datetime
from config import GEMINI_API_KEY, SUMMARIES_DIR
from pipelex_integration import PipelexWorkflowRunner

class GeminiLive:
    def __init__(self):
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')  # Use appropriate model
        self.recognizer = sr.Recognizer()
        self.engine = pyttsx3.init()
        self.cap = cv2.VideoCapture(0)  # Camera capture
        self.conversation_history = []
        self.pipelex_runner = PipelexWorkflowRunner()

    def capture_audio(self):
        """Capture audio from microphone."""
        with sr.Microphone() as source:
            print("Listening...")
            audio = self.recognizer.listen(source)
            try:
                text = self.recognizer.recognize_google(audio)
                return text
            except sr.UnknownValueError:
                return "Sorry, I didn't catch that."
            except sr.RequestError:
                return "Speech recognition service unavailable."

    def capture_video_frame(self):
        """Capture a single frame from camera."""
        ret, frame = self.cap.read()
        if ret:
            # For simplicity, just return a placeholder; in real impl, process frame
            return "Video frame captured (emotion analysis placeholder)"
        return "No video frame available"

    def generate_response(self, user_input_data, context_summary=None):
        """Generate AI response using Pipelex workflows."""
        # Use Pipelex workflow to process conversation
        result = self.pipelex_runner.process_conversation(
            user_input=user_input_data,
            context=context_summary
        )
        return result.get("response_text", "No response generated")

    def speak_response(self, text):
        """Convert text to speech."""
        self.engine.say(text)
        self.engine.runAndWait()

    def run_session(self, user_name, context_summary=None):
        """Run a live session for a user."""
        print(f"Starting session for {user_name}")
        self.conversation_history = []

        while True:
            # Capture multimodal input
            audio_text = self.capture_audio()
            video_info = self.capture_video_frame()

            # Create structured input for Pipelex
            user_input_data = {
                "audio_text": audio_text,
                "video_frame_analysis": video_info,
                "timestamp": datetime.now().isoformat()
            }

            # Generate response using Pipelex workflow
            response = self.generate_response(user_input_data, context_summary)
            print(f"AI Response: {response}")

            # Speak response
            self.speak_response(response)

            # Add to history
            self.conversation_history.append({
                "user": audio_text,
                "ai": response
            })

            # Check for end session (simple keyword)
            if "end session" in audio_text.lower():
                break

        # Generate summary using Pipelex
        summary = self.create_summary(user_name)
        return summary

    def create_summary(self, user_name):
        """Create a structured summary of the session using Pipelex."""
        # Use Pipelex workflow to create intelligent summary
        summary = self.pipelex_runner.create_summary(
            user=user_name,
            conversation_history=self.conversation_history
        )
        return json.dumps(summary, indent=4)

    def close(self):
        """Clean up resources."""
        self.cap.release()
        cv2.destroyAllWindows()
