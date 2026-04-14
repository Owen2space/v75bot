from datetime import datetime, time
import pytz

class TimezoneHelper:
    """Handle timezone conversions and session checks."""
    
    def __init__(self, timezone_str='Europe/London'):
        self.tz = pytz.timezone(timezone_str)
    
    def now(self):
        """Get current time in configured timezone."""
        return datetime.now(self.tz)
    
    def is_new_day(self, last_reset_time):
        """Check if we've crossed into a new trading day."""
        if last_reset_time is None:
            return True
        current = self.now()
        return current.date() > last_reset_time.date()
    
    def is_in_session(self, sessions):
        """Check if current time is within any trading session."""
        if not sessions:
            return True  # 24/7 if no sessions defined
        
        current_time = self.now().time()
        for session in sessions:
            start = datetime.strptime(session['start'], '%H:%M').time()
            end = datetime.strptime(session['end'], '%H:%M').time()
            if start <= current_time <= end:
                return True
        return False
