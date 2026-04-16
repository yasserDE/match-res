import sqlite3
import os
from datetime import datetime

DB_NAME = "reservations.db"


def create_database():
    """Create the SQLite database and tables if they don't exist."""
    if not os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_name TEXT NOT NULL,
                phone_number TEXT NOT NULL,
                terrain_type TEXT NOT NULL,
                date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        conn.commit()
        conn.close()


def add_reservation(client_name, phone_number, terrain_type, date, start_time, end_time):
    """Add a new reservation to the database."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO reservations (client_name, phone_number, terrain_type, date, start_time, end_time)
        VALUES (?, ?, ?, ?, ?, ?)
    """,
        (client_name, phone_number, terrain_type, date, start_time, end_time),
    )

    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def get_reservations(date=None):
    """Get all reservations or filter by date."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if date:
        cursor.execute(
            "SELECT * FROM reservations WHERE date = ? ORDER BY start_time",
            (date,),
        )
    else:
        cursor.execute(
            "SELECT * FROM reservations ORDER BY date, start_time"
        )

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_reservation_by_id(reservation_id):
    """Get a specific reservation by ID."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM reservations WHERE id = ?", (reservation_id,))
    row = cursor.fetchone()
    conn.close()
    return row


def update_reservation(
    reservation_id, client_name, phone_number, terrain_type, date, start_time, end_time
):
    """Update an existing reservation."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE reservations
        SET client_name = ?, phone_number = ?, terrain_type = ?, date = ?, start_time = ?, end_time = ?
        WHERE id = ?
    """,
        (client_name, phone_number, terrain_type, date, start_time, end_time, reservation_id),
    )

    conn.commit()
    conn.close()


def delete_reservation(reservation_id):
    """Delete a reservation by ID."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM reservations WHERE id = ?", (reservation_id,))

    conn.commit()
    conn.close()


def get_reservations_by_terrain(date, terrain_type):
    """Get reservations for a specific terrain and date."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM reservations
        WHERE date = ? AND terrain_type = ?
        ORDER BY start_time
    """,
        (date, terrain_type),
    )

    rows = cursor.fetchall()
    conn.close()
    return rows


def check_availability(date, terrain_type, start_time, end_time, exclude_id=None):
    """Check if a time slot is available (no conflicts)."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if exclude_id:
        cursor.execute(
            """
            SELECT * FROM reservations
            WHERE date = ? AND terrain_type = ? AND id != ?
            AND start_time < ? AND end_time > ?
        """,
            (date, terrain_type, exclude_id, end_time, start_time),
        )
    else:
        cursor.execute(
            """
            SELECT * FROM reservations
            WHERE date = ? AND terrain_type = ?
            AND start_time < ? AND end_time > ?
        """,
            (date, terrain_type, end_time, start_time),
        )

    conflicts = cursor.fetchall()
    conn.close()
    return len(conflicts) == 0


def detect_conflicts(date, terrain_type, start_time, end_time, exclude_id=None):
    """Detect all conflicts for a given time slot."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if exclude_id:
        cursor.execute(
            """
            SELECT * FROM reservations
            WHERE date = ? AND terrain_type = ? AND id != ?
            AND start_time < ? AND end_time > ?
        """,
            (date, terrain_type, exclude_id, end_time, start_time),
        )
    else:
        cursor.execute(
            """
            SELECT * FROM reservations
            WHERE date = ? AND terrain_type = ?
            AND start_time < ? AND end_time > ?
        """,
            (date, terrain_type, end_time, start_time),
        )

    conflicts = cursor.fetchall()
    conn.close()
    return conflicts


def find_next_available_slot(date, terrain_type, duration_minutes=60):
    """Find the next available time slot for the given date and terrain."""
    from utils import time_to_minutes, minutes_to_time

    reservations = get_reservations_by_terrain(date, terrain_type)
    
    # Convert to minutes for easier calculation
    start_hour = 8  # 08:00
    end_hour = 22   # 22:00
    
    occupied_slots = []
    for res in reservations:
        start_min = time_to_minutes(res["start_time"])
        end_min = time_to_minutes(res["end_time"])
        occupied_slots.append((start_min, end_min))
    
    occupied_slots.sort()
    
    current_min = start_hour * 60
    end_min = end_hour * 60
    
    # Check each slot
    for occupied_start, occupied_end in occupied_slots:
        # Check if we fit before this occupied slot
        if current_min + duration_minutes <= occupied_start:
            return (minutes_to_time(current_min), minutes_to_time(current_min + duration_minutes))
        current_min = max(current_min, occupied_end)
    
    # Check if we fit at the end
    if current_min + duration_minutes <= end_min:
        return (minutes_to_time(current_min), minutes_to_time(current_min + duration_minutes))
    
    return None  # No available slot
