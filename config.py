import pytz

# Configuration for the Temporal Bridge system

# User time zones (adjust as needed)
USER_A_TIMEZONE = 'America/New_York'  # Example: East Coast US
USER_B_TIMEZONE = 'Europe/London'     # Example: UK

# Session windows (local time)
MORNING_START = '08:00'  # 8 AM local time
EVENING_END = '22:00'    # 10 PM local time

# Gemini API key (set your own - required for Gemini to work)
GEMINI_API_KEY = 'your-gemini-api-key-here'

# Temporary storage directory for summaries
SUMMARIES_DIR = 'summaries'

# Session duration in minutes (optional, for testing)
SESSION_DURATION_MINUTES = 30

# Notification settings (placeholder)
NOTIFICATIONS_ENABLED = True
