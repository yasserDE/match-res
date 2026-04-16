#!/usr/bin/env python
"""Script to populate sample reservations matching the calendar image."""

import database as db
import sqlite3
from datetime import datetime, timedelta

# Create database
db.create_database()

# Get the current week's Monday
today = datetime.now()
week_start = today - timedelta(days=today.weekday())

# Sample data inspired by the calendar image
sample_reservations = [
    # Sunday
    ("Yoga Session", "123-456-7890", "7*7", week_start.strftime("%Y-%m-%d"), "11:00", "12:00"),
    ("Dinner w/ girls", "234-567-8901", "8*8", week_start.strftime("%Y-%m-%d"), "19:00", "20:30"),
    
    # Monday
    ("Kayura AM Skincare Routine", "345-678-9012", "5*5", (week_start + timedelta(days=1)).strftime("%Y-%m-%d"), "09:00", "10:00"),
    ("Hair Oil / Scalp Massage", "456-789-0123", "6*6", (week_start + timedelta(days=1)).strftime("%Y-%m-%d"), "10:00", "11:00"),
    ("Shop on Kayuraeffect.com", "567-890-1234", "6*6", (week_start + timedelta(days=1)).strftime("%Y-%m-%d"), "11:00", "15:00"),
    ("Buy Kayura Diwali Gift Boxes", "678-901-2345", "7*7", (week_start + timedelta(days=1)).strftime("%Y-%m-%d"), "14:00", "18:00"),
    ("Diwali Party Prep", "789-012-3456", "8*8", (week_start + timedelta(days=1)).strftime("%Y-%m-%d"), "16:00", "17:00"),
    ("Diwali Party", "890-123-4567", "5*5", (week_start + timedelta(days=1)).strftime("%Y-%m-%d"), "17:00", "21:00"),
    ("Kayura PM Skincare Routine", "901-234-5678", "5*5", (week_start + timedelta(days=1)).strftime("%Y-%m-%d"), "21:00", "22:00"),
    
    # Tuesday
    ("Kayura AM Skincare Routine", "012-345-6789", "5*5", (week_start + timedelta(days=2)).strftime("%Y-%m-%d"), "09:00", "10:00"),
    ("Hair Oil / Scalp Massage", "123-456-7890", "6*6", (week_start + timedelta(days=2)).strftime("%Y-%m-%d"), "10:00", "11:00"),
    ("Pilates", "234-567-8901", "7*7", (week_start + timedelta(days=2)).strftime("%Y-%m-%d"), "11:30", "12:30"),
    ("Shop on Kayuraeffect.com", "345-678-9012", "6*6", (week_start + timedelta(days=2)).strftime("%Y-%m-%d"), "13:30", "18:00"),
    ("Catch up on DWTS", "456-789-0123", "8*8", (week_start + timedelta(days=2)).strftime("%Y-%m-%d"), "20:00", "21:00"),
    ("Kayura PM Skincare Routine", "567-890-1234", "5*5", (week_start + timedelta(days=2)).strftime("%Y-%m-%d"), "21:00", "22:00"),
    
    # Wednesday
    ("Kayura AM Skincare Routine", "678-901-2345", "5*5", (week_start + timedelta(days=3)).strftime("%Y-%m-%d"), "09:00", "10:00"),
    ("Shop on Kayuraeffect.com", "789-012-3456", "6*6", (week_start + timedelta(days=3)).strftime("%Y-%m-%d"), "10:00", "13:00"),
    ("Chai and journaling", "890-123-4567", "7*7", (week_start + timedelta(days=3)).strftime("%Y-%m-%d"), "13:00", "14:00"),
    ("Yoga", "901-234-5678", "8*8", (week_start + timedelta(days=3)).strftime("%Y-%m-%d"), "16:00", "17:00"),
    ("Kayura PM Skincare Routine", "012-345-6789", "5*5", (week_start + timedelta(days=3)).strftime("%Y-%m-%d"), "21:00", "22:00"),
]

# Insert sample reservations
for res in sample_reservations:
    try:
        db.add_reservation(*res)
        print(f"✓ Added: {res[0]} on {res[4]}")
    except Exception as e:
        print(f"✗ Failed to add {res[0]}: {e}")

print("\n✓ Sample data added successfully!")
