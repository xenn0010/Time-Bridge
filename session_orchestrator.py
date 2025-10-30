import schedule
import time
import pytz
from datetime import datetime
import os
import json
from config import USER_A_TIMEZONE, USER_B_TIMEZONE, MORNING_START, EVENING_END, SUMMARIES_DIR, NOTIFICATIONS_ENABLED
from gemini_live import GeminiLive

class SessionOrchestrator:
    def __init__(self):
        self.current_context = None
        self.active_user = None
        self.gemini_live = GeminiLive()

    def load_context(self, user):
        """Load previous context for a user."""
        summary_file = os.path.join(SUMMARIES_DIR, f"{user}_summary.json")
        if os.path.exists(summary_file):
            with open(summary_file, 'r') as f:
                self.current_context = json.load(f)
        else:
            self.current_context = None

    def save_context(self, user, summary):
        """Save context summary for a user."""
        summary_file = os.path.join(SUMMARIES_DIR, f"{user}_summary.json")
        with open(summary_file, 'w') as f:
            f.write(summary)

    def is_user_awake(self, user_timezone):
        """Check if it's morning/evening in user's timezone."""
        tz = pytz.timezone(user_timezone)
        now = datetime.now(tz)
        current_time = now.strftime("%H:%M")
        return MORNING_START <= current_time <= EVENING_END

    def start_session(self, user):
        """Start a session for the user."""
        print(f"Starting session for {user}")
        self.active_user = user
        self.load_context(user)
        summary = self.gemini_live.run_session(user, self.current_context)
        self.save_context(user, summary)
        self.active_user = None
        print(f"Session ended for {user}")

    def schedule_sessions(self):
        """Schedule sessions based on time zones."""
        def check_and_start_a():
            if self.is_user_awake(USER_A_TIMEZONE) and self.active_user is None:
                self.start_session("User_A")

        def check_and_start_b():
            if self.is_user_awake(USER_B_TIMEZONE) and self.active_user is None:
                self.start_session("User_B")

        # Schedule checks every minute (adjust as needed)
        schedule.every(1).minutes.do(check_and_start_a)
        schedule.every(1).minutes.do(check_and_start_b)

    def run(self):
        """Run the orchestration loop."""
        self.schedule_sessions()
        print("Pipelex running... Monitoring time zones.")
        while True:
            schedule.run_pending()
            time.sleep(1)

    def notify(self, message):
        """Placeholder for notifications."""
        if NOTIFICATIONS_ENABLED:
            print(f"Notification: {message}")
