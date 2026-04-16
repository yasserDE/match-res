# Smart Match - Terrain Reservation System

A professional desktop application for managing terrain (sports court) reservations with a beautiful Google Calendar + sticky notes UI.

## 🚀 Quick Start

### Requirements
- Python 3.7+
- No external dependencies (uses only Python standard library)

### Installation & Running

```bash
python app.py
```

That's it! The application will:
- Auto-create `reservations.db` (SQLite database)
- Launch the GUI interface

## ✨ Key Features

### 📅 Calendar-Style Schedule
- **Day-based timeline view** (08:00 - 22:00)
- Visual representation of all reservations
- Color-coded sticky notes per terrain type
- Quick date navigation (Previous, Today, Next)

### 🟨 Sticky Note Reservations
- **Beautiful pastel-colored cards** for each reservation
- Shows: Client name, phone, time range, terrain type
- Hover interactions and smooth UI
- Click to edit • Quick delete option

### ⚡ Smart Conflict Detection
- Real-time validation of time slots
- Prevents overlapping reservations
- **Auto-suggests next available time slot** if conflict detected
- Instant feedback during form submission

### 🟢 Availability Management
- Visual free/booked slots
- Configurable slot duration (30, 60, 90, 120 minutes)
- Terrain-type filtering
- Current time indicator (when viewing today)

### 📝 Easy Reservation Management
- ➕ **Add Reservation** (floating button)
- ✏️ **Edit** any reservation (click the card)
- ❌ **Delete** with confirmation
- All operations in centered popup dialogs (no new windows cluttering)

### 🧠 Smart Features
- **Next available slot suggestion** when conflicts occur
- **Phone validation** for proper contact info
- **Business hours enforcement** (08:00 - 22:00)
- **Current time indicator** on schedule view
- **Terrain type color coding** for quick visual identification

## 🗄️ Database Structure

Auto-created SQLite database with table:

```sql
reservations (
    id INTEGER PRIMARY KEY,
    client_name TEXT,
    phone_number TEXT,
    terrain_type TEXT,
    date TEXT (YYYY-MM-DD),
    start_time TEXT (HH:MM),
    end_time TEXT (HH:MM)
)
```

## 🎨 Terrain Types & Colors

- 🟨 Tennis Court (Peach)
- 🔵 Football Field (Light Blue)
- 🔴 Basketball Court (Light Red)
- 🟣 Volleyball Court (Light Purple)
- 🟢 Badminton Court (Light Green)

## 🧪 Validation Rules

✅ All fields required for new reservations
✅ Phone number must be valid (7+ digits)
✅ Date format: YYYY-MM-DD
✅ Time format: HH:MM (24-hour)
✅ End time must be after start time
✅ Times must be within 08:00 - 22:00
✅ No overlapping reservations on same terrain

## 📱 UI Layout

```
┌─────────────────────────────────────────┐
│ Top Bar (Date Controls + Terrain Filter)│
├─────────────────────────────────────────┤
│                                         │
│  Schedule Timeline (08:00 - 22:00)     │
│  with Sticky Note Reservations         │
│                                         │
│                                         │
└─────────────────────────────────────────┘
     [+ Add Reservation Button]
```

## 🎯 Quick UX Tips

1. **Add Reservation**: Click `+ Add Reservation` button
2. **Edit Reservation**: Click on any reservation card
3. **Change Date**: Use Previous/Today/Next buttons
4. **Filter by Terrain**: Select from terrain dropdown
5. **Adjust Slot Duration**: Choose from preset options (affects display granularity)
6. **Delete Reservation**: Click ✕ button on card or "Delete" in edit dialog

## 📂 File Structure

```
ayb/
├── app.py           # Main GUI application
├── database.py      # Database operations & business logic
├── utils.py         # Validation & utility functions
├── reservations.db  # Auto-created SQLite database
└── README.md        # This file
```

## ⚙️ Code Architecture

### `app.py` - Main UI
- `ReservationApp` class: Manages all UI components
- Dialog windows for add/edit operations
- Schedule rendering with sticky notes
- Event handlers for user interactions

### `database.py` - Data Layer
- `create_database()`: Initialize SQLite DB
- CRUD operations: `add_reservation()`, `update_reservation()`, `delete_reservation()`
- Query functions: `get_reservations()`, `get_reservations_by_terrain()`
- Conflict detection: `check_availability()`, `detect_conflicts()`
- Smart suggestions: `find_next_available_slot()`

### `utils.py` - Business Logic
- Validation functions for time, date, phone
- Time conversion utilities
- Terrain type management & coloring
- Date formatting helpers

## 🔧 Customization

### Change Business Hours
In `app.py` (line ~267) and `database.py`, modify:
```python
start_hour = 8   # Change to desired start hour
end_hour = 22    # Change to desired end hour
```

### Add Custom Terrain Types
Update `get_terrain_types()` in `utils.py` and add colors in `get_terrain_color()`.

### Modify Color Scheme
Edit `COLORS` dictionary in `app.py` or terrain colors in `utils.py`.

## 🐛 Troubleshooting

**Database locked error**: Close all instances and delete `reservations.db` to reset.

**UI text overlaps**: Try resizing the window, or adjust font sizes in code.

**Times showing incorrectly**: Ensure system uses 24-hour time format.

## 📄 License

Free to use and modify for your smart match/terrain reservation needs!

---

Built with ❤️ using Python, Tkinter, and SQLite
