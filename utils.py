import re
from datetime import datetime, timedelta


def validate_time_format(time_str):
    """Validate if time string is in HH:MM format."""
    if not isinstance(time_str, str):
        return False
    pattern = r"^([01][0-9]|2[0-3]):[0-5][0-9]$"
    return bool(re.match(pattern, time_str))


def validate_date_format(date_str):
    """Validate if date string is in YYYY-MM-DD format."""
    if not isinstance(date_str, str):
        return False
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_phone_number(phone_str):
    """Validate phone number (basic validation)."""
    if not isinstance(phone_str, str):
        return False
    # Remove common separators
    cleaned = re.sub(r"[\s\-\(\)\.]+", "", phone_str)
    return len(cleaned) >= 7 and cleaned.isdigit()


def is_time_in_business_hours(time_str):
    """Check if time is within business hours (08:00 - 22:00)."""
    if not validate_time_format(time_str):
        return False
    hours, minutes = map(int, time_str.split(":"))
    total_minutes = hours * 60 + minutes
    return 8 * 60 <= total_minutes < 22 * 60


def time_to_minutes(time_str):
    """Convert HH:MM format to total minutes since midnight."""
    hours, minutes = map(int, time_str.split(":"))
    return hours * 60 + minutes


def minutes_to_time(minutes):
    """Convert total minutes since midnight to HH:MM format."""
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"


def is_time_after(time1, time2):
    """Check if time1 is after time2 (both in HH:MM format)."""
    return time_to_minutes(time1) > time_to_minutes(time2)


def time_difference_minutes(start_time, end_time):
    """Calculate difference between two times in minutes."""
    start_min = time_to_minutes(start_time)
    end_min = time_to_minutes(end_time)
    return end_min - start_min


def get_today():
    """Get today's date in YYYY-MM-DD format."""
    return datetime.now().strftime("%Y-%m-%d")


def get_date_after_days(date_str, days):
    """Get a date after N days."""
    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    new_date = date_obj + timedelta(days=days)
    return new_date.strftime("%Y-%m-%d")


def get_current_time():
    """Get current time in HH:MM format."""
    return datetime.now().strftime("%H:%M")


def get_date_display(date_str):
    """Convert YYYY-MM-DD to a nice readable format."""
    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    return date_obj.strftime("%A, %B %d, %Y")


def get_terrain_types():
    """Get list of available terrain types."""
    return ["5*5", "6*6", "7*7", "8*8"]


def get_terrain_color(terrain_type):
    """Get a color for each terrain type."""
    colors = {
        "5*5": "#FFE5B4",  # Peach
        "6*6": "#B4E5FF",  # Light Blue
        "7*7": "#FFCDD2",  # Light Red
        "8*8": "#E1BEE7",  # Light Purple
    }
    return colors.get(terrain_type, "#FFE5B4")  # Default to peach
