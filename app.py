import tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import datetime, timedelta
import database as db
import utils

# Color scheme - pastel colors matching calendar image
COLORS = {
    "bg": "#FAFAFA",
    "accent": "#4A90E2",
    "text": "#333333",
    "border": "#DDDDDD",
    "success": "#4CAF50",
    "danger": "#F44336",
    "warning": "#FF9800",
    "weekend_bg": "#F0F0F0",
}

# Pastel colors for terrain types
TERRAIN_COLORS = {
    "5*5": "#C8E6C9",      # Light green
    "6*6": "#F8BBD0",      # Light pink
    "7*7": "#FFF9C4",      # Light yellow
    "8*8": "#E1BEE7",      # Light purple
}


class ReservationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Match - Terrain Reservation System")
        self.root.geometry("1400x900")
        self.root.configure(bg=COLORS["bg"])

        # Initialize database
        db.create_database()

        # Current week start date
        today = utils.get_today()
        today_obj = datetime.strptime(today, "%Y-%m-%d")
        # Calculate Monday of current week
        self.week_start = today_obj - timedelta(days=today_obj.weekday())
        self.week_start = self.week_start.strftime("%Y-%m-%d")
        
        self.current_terrain = "All Terrains"

        # Create UI
        self.setup_ui()
        self.refresh_calendar()

    def setup_ui(self):
        """Set up the main UI layout with week calendar."""
        # Top header with title and navigation
        header_frame = tk.Frame(self.root, bg=COLORS["bg"])
        header_frame.pack(fill=tk.X, padx=20, pady=15)

        # Title and month display
        title_frame = tk.Frame(header_frame, bg=COLORS["bg"])
        title_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.month_label = tk.Label(
            title_frame,
            text="",
            font=("Arial", 18, "bold"),
            bg=COLORS["bg"],
            fg=COLORS["text"],
        )
        self.month_label.pack(side=tk.LEFT, anchor="w")

        # Navigation buttons
        nav_frame = tk.Frame(header_frame, bg=COLORS["bg"])
        nav_frame.pack(side=tk.RIGHT)

        tk.Button(
            nav_frame,
            text="◀ Previous Week",
            command=self.prev_week,
            bg=COLORS["accent"],
            fg="white",
            relief=tk.FLAT,
            padx=15,
            pady=8,
            font=("Arial", 9),
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            nav_frame,
            text="Today",
            command=self.goto_today,
            bg=COLORS["success"],
            fg="white",
            relief=tk.FLAT,
            padx=15,
            pady=8,
            font=("Arial", 9),
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            nav_frame,
            text="Next Week ▶",
            command=self.next_week,
            bg=COLORS["accent"],
            fg="white",
            relief=tk.FLAT,
            padx=15,
            pady=8,
            font=("Arial", 9),
        ).pack(side=tk.LEFT, padx=5)

        # Filter bar
        filter_frame = tk.Frame(self.root, bg=COLORS["bg"])
        filter_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(
            filter_frame,
            text="Filter by Terrain:",
            font=("Arial", 10, "bold"),
            bg=COLORS["bg"],
        ).pack(side=tk.LEFT, padx=5)

        terrain_options = ["All Terrains"] + utils.get_terrain_types()
        self.terrain_var = tk.StringVar(value="All Terrains")
        self.terrain_var.trace_add("write", lambda *args: self.on_terrain_change())

        terrain_menu = tk.OptionMenu(filter_frame, self.terrain_var, *terrain_options)
        terrain_menu.config(bg=COLORS["accent"], fg="white", relief=tk.FLAT, width=15)
        terrain_menu.pack(side=tk.LEFT, padx=5)

        # Calendar canvas with scrollbar
        canvas_frame = tk.Frame(self.root, bg=COLORS["bg"])
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        scrollbar = tk.Scrollbar(canvas_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.calendar_canvas = tk.Canvas(
            canvas_frame,
            bg="white",
            highlightthickness=0,
            yscrollcommand=scrollbar.set,
        )
        self.calendar_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.calendar_canvas.yview)

        self.calendar_frame = tk.Frame(self.calendar_canvas, bg="white")
        self.calendar_window = self.calendar_canvas.create_window(
            0, 0, window=self.calendar_frame, anchor="nw"
        )

        self.calendar_canvas.bind(
            "<Configure>",
            lambda e: self.calendar_canvas.itemconfig(self.calendar_window, width=e.width),
        )

        # Bottom button bar
        bottom_frame = tk.Frame(self.root, bg=COLORS["bg"])
        bottom_frame.pack(fill=tk.X, padx=20, pady=15)

        tk.Button(
            bottom_frame,
            text="+ Add Reservation",
            command=self.open_add_dialog,
            bg=COLORS["accent"],
            fg="white",
            font=("Arial", 11, "bold"),
            relief=tk.FLAT,
            padx=25,
            pady=12,
        ).pack(side=tk.LEFT)

    def get_week_dates(self):
        """Get all 7 dates for the current week starting from week_start."""
        week_start_obj = datetime.strptime(self.week_start, "%Y-%m-%d")
        dates = []
        for i in range(7):
            date = week_start_obj + timedelta(days=i)
            dates.append(date.strftime("%Y-%m-%d"))
        return dates

    def refresh_calendar(self):
        """Refresh the calendar view to show week grid."""
        # Clear current calendar
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()

        # Update month label
        week_start_obj = datetime.strptime(self.week_start, "%Y-%m-%d")
        month_str = week_start_obj.strftime("%B %Y")
        self.month_label.config(text=month_str)

        # Get week dates
        week_dates = self.get_week_dates()

        # Create header with day names
        header_frame = tk.Frame(self.calendar_frame, bg=COLORS["bg"])
        header_frame.pack(fill=tk.X, pady=(0, 10))

        # Time column header
        tk.Label(
            header_frame,
            text="Time",
            font=("Arial", 9, "bold"),
            bg=COLORS["bg"],
            width=8,
            anchor="center",
            padx=5,
        ).pack(side=tk.LEFT)

        # Day headers
        day_names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        for date_str in week_dates:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            # weekday() returns 0=Monday, 1=Tuesday, ..., 6=Sunday
            weekday_num = date_obj.weekday()
            if weekday_num == 6:  # Sunday
                day_name = day_names[0]
            else:
                day_name = day_names[weekday_num + 1]
            day_num = date_obj.strftime("%d")

            day_label = tk.Label(
                header_frame,
                text=f"{day_name[:3]}\n{day_num}",
                font=("Arial", 9, "bold"),
                bg=COLORS["accent"],
                fg="white",
                width=16,
                padx=3,
                pady=5,
            )
            day_label.pack(side=tk.LEFT, padx=2, fill=tk.BOTH, expand=True)

        # Create time grid
        hours = list(range(9, 22))  # 9 AM to 10 PM

        # Get all reservations for the week once
        all_reservations = {}
        for date_str in week_dates:
            if self.current_terrain == "All Terrains":
                all_reservations[date_str] = list(db.get_reservations(date_str))
            else:
                all_reservations[date_str] = list(db.get_reservations_by_terrain(date_str, self.current_terrain))

        for hour in hours:
            hour_str = f"{hour:02d}:00"
            row_frame = tk.Frame(self.calendar_frame, bg="white", height=60)
            row_frame.pack(fill=tk.X, pady=1)

            # Time label
            time_label = tk.Label(
                row_frame,
                text=hour_str,
                font=("Arial", 8),
                bg=COLORS["bg"],
                width=8,
                anchor="center",
                padx=5,
            )
            time_label.pack(side=tk.LEFT, fill=tk.Y)

            # Get all reservations for this week
            all_reservations = {}
            for date_str in week_dates:
                if self.current_terrain == "All Terrains":
                    all_reservations[date_str] = list(db.get_reservations(date_str))
                else:
                    all_reservations[date_str] = list(db.get_reservations_by_terrain(date_str, self.current_terrain))

            # Day columns for this hour
            for date_str in week_dates:
                day_frame = tk.Frame(
                    row_frame,
                    bg=COLORS["weekend_bg"],
                    relief=tk.SOLID,
                    bd=1,
                    highlightthickness=0,
                )
                day_frame.pack(side=tk.LEFT, padx=1, fill=tk.BOTH, expand=True)

                # Get reservations for this day
                reservations = all_reservations.get(date_str, [])

                # Find reservations that start at this hour
                for res in reservations:
                    res_start = int(res["start_time"].split(":")[0])

                    # Only show event if it starts in this hour
                    if res_start == hour:
                        # Calculate height based on duration
                        duration_hours = (utils.time_to_minutes(res["end_time"]) - utils.time_to_minutes(res["start_time"])) / 60
                        
                        bg_color = TERRAIN_COLORS.get(res["terrain_type"], "#FFE5B4")
                        
                        event_frame = tk.Frame(
                            day_frame,
                            bg=bg_color,
                            relief=tk.RAISED,
                            bd=1,
                            cursor="hand2",
                            height=int(60 * duration_hours),
                        )
                        event_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
                        event_frame.pack_propagate(False)

                        # Event content
                        content_label = tk.Label(
                            event_frame,
                            text=res["client_name"],
                            font=("Arial", 7, "bold"),
                            bg=bg_color,
                            fg=COLORS["text"],
                            wraplength=80,
                            justify=tk.CENTER,
                        )
                        content_label.pack(pady=2, padx=2)

                        time_label_event = tk.Label(
                            event_frame,
                            text=f"{res['start_time']}-{res['end_time']}",
                            font=("Arial", 6),
                            bg=bg_color,
                            fg=COLORS["text"],
                        )
                        time_label_event.pack(pady=0, padx=2)

                        # Bind click event
                        for widget in [event_frame, content_label, time_label_event]:
                            widget.bind(
                                "<Button-1>",
                                lambda e, rid=res["id"]: self.open_edit_dialog(rid),
                            )

        self.calendar_canvas.configure(scrollregion=self.calendar_canvas.bbox("all"))


    def open_add_dialog(self):
        """Open dialog to add a new reservation."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Reservation")
        dialog.geometry("400x500")
        dialog.configure(bg=COLORS["bg"])
        dialog.transient(self.root)
        dialog.grab_set()

        # Center the dialog
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

        # Form fields
        fields = {}

        # Client name
        tk.Label(dialog, text="Client Name *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(20, 5)
        )
        fields["name"] = tk.Entry(dialog, font=("Arial", 10), width=30)
        fields["name"].pack(padx=20, pady=(0, 10))

        # Phone number
        tk.Label(dialog, text="Phone Number *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(10, 5)
        )
        fields["phone"] = tk.Entry(dialog, font=("Arial", 10), width=30)
        fields["phone"].pack(padx=20, pady=(0, 10))

        # Terrain type
        tk.Label(dialog, text="Terrain Type *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(10, 5)
        )
        fields["terrain"] = tk.StringVar(value=utils.get_terrain_types()[0])
        terrain_menu = tk.OptionMenu(
            dialog, fields["terrain"], *utils.get_terrain_types()
        )
        terrain_menu.config(bg=COLORS["accent"], fg="white", relief=tk.FLAT, width=27)
        terrain_menu.pack(padx=20, pady=(0, 10))

        # Date
        tk.Label(dialog, text="Date (YYYY-MM-DD) *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(10, 5)
        )
        fields["date"] = tk.Entry(dialog, font=("Arial", 10), width=30)
        fields["date"].insert(0, utils.get_today())
        fields["date"].pack(padx=20, pady=(0, 10))

        # Start time
        tk.Label(dialog, text="Start Time (HH:MM) *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(10, 5)
        )
        fields["start_time"] = tk.Entry(dialog, font=("Arial", 10), width=30)
        fields["start_time"].pack(padx=20, pady=(0, 10))

        # End time
        tk.Label(dialog, text="End Time (HH:MM) *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(10, 5)
        )
        fields["end_time"] = tk.Entry(dialog, font=("Arial", 10), width=30)
        fields["end_time"].pack(padx=20, pady=(0, 10))

        # Buttons
        button_frame = tk.Frame(dialog, bg=COLORS["bg"])
        button_frame.pack(fill=tk.X, padx=20, pady=20)

        tk.Button(
            button_frame,
            text="Save",
            command=lambda: self.save_reservation(dialog, fields, None),
            bg=COLORS["success"],
            fg="white",
            relief=tk.FLAT,
            width=15,
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Cancel",
            command=dialog.destroy,
            bg=COLORS["border"],
            relief=tk.FLAT,
            width=15,
        ).pack(side=tk.LEFT, padx=5)

    def open_edit_dialog(self, reservation_id):
        """Open dialog to edit an existing reservation."""
        res = db.get_reservation_by_id(reservation_id)
        if not res:
            messagebox.showerror("Error", "Reservation not found!")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Reservation")
        dialog.geometry("400x500")
        dialog.configure(bg=COLORS["bg"])
        dialog.transient(self.root)
        dialog.grab_set()

        # Center the dialog
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

        # Form fields
        fields = {}

        # Client name
        tk.Label(dialog, text="Client Name *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(20, 5)
        )
        fields["name"] = tk.Entry(dialog, font=("Arial", 10), width=30)
        fields["name"].insert(0, res["client_name"])
        fields["name"].pack(padx=20, pady=(0, 10))

        # Phone number
        tk.Label(dialog, text="Phone Number *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(10, 5)
        )
        fields["phone"] = tk.Entry(dialog, font=("Arial", 10), width=30)
        fields["phone"].insert(0, res["phone_number"])
        fields["phone"].pack(padx=20, pady=(0, 10))

        # Terrain type
        tk.Label(dialog, text="Terrain Type *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(10, 5)
        )
        fields["terrain"] = tk.StringVar(value=res["terrain_type"])
        terrain_menu = tk.OptionMenu(
            dialog, fields["terrain"], *utils.get_terrain_types()
        )
        terrain_menu.config(bg=COLORS["accent"], fg="white", relief=tk.FLAT, width=27)
        terrain_menu.pack(padx=20, pady=(0, 10))

        # Date
        tk.Label(dialog, text="Date (YYYY-MM-DD) *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(10, 5)
        )
        fields["date"] = tk.Entry(dialog, font=("Arial", 10), width=30)
        fields["date"].insert(0, res["date"])
        fields["date"].pack(padx=20, pady=(0, 10))

        # Start time
        tk.Label(dialog, text="Start Time (HH:MM) *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(10, 5)
        )
        fields["start_time"] = tk.Entry(dialog, font=("Arial", 10), width=30)
        fields["start_time"].insert(0, res["start_time"])
        fields["start_time"].pack(padx=20, pady=(0, 10))

        # End time
        tk.Label(dialog, text="End Time (HH:MM) *", font=("Arial", 10, "bold"), bg=COLORS["bg"]).pack(
            anchor="w", padx=20, pady=(10, 5)
        )
        fields["end_time"] = tk.Entry(dialog, font=("Arial", 10), width=30)
        fields["end_time"].insert(0, res["end_time"])
        fields["end_time"].pack(padx=20, pady=(0, 10))

        # Buttons
        button_frame = tk.Frame(dialog, bg=COLORS["bg"])
        button_frame.pack(fill=tk.X, padx=20, pady=20)

        tk.Button(
            button_frame,
            text="Update",
            command=lambda: self.save_reservation(dialog, fields, reservation_id),
            bg=COLORS["success"],
            fg="white",
            relief=tk.FLAT,
            width=12,
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Delete",
            command=lambda: self.delete_reservation(reservation_id, dialog),
            bg=COLORS["danger"],
            fg="white",
            relief=tk.FLAT,
            width=12,
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Cancel",
            command=dialog.destroy,
            bg=COLORS["border"],
            relief=tk.FLAT,
            width=12,
        ).pack(side=tk.LEFT, padx=5)

    def save_reservation(self, dialog, fields, reservation_id):
        """Save or update a reservation with validation."""
        # Validate all fields
        name = fields["name"].get().strip()
        phone = fields["phone"].get().strip()
        terrain = fields["terrain"].get()
        date = fields["date"].get().strip()
        start_time = fields["start_time"].get().strip()
        end_time = fields["end_time"].get().strip()

        # Validation
        if not name:
            messagebox.showerror("Validation Error", "Client name is required!")
            return

        if not utils.validate_phone_number(phone):
            messagebox.showerror("Validation Error", "Please enter a valid phone number!")
            return

        if not utils.validate_date_format(date):
            messagebox.showerror("Validation Error", "Date must be in YYYY-MM-DD format!")
            return

        if not utils.validate_time_format(start_time):
            messagebox.showerror("Validation Error", "Start time must be in HH:MM format!")
            return

        if not utils.validate_time_format(end_time):
            messagebox.showerror("Validation Error", "End time must be in HH:MM format!")
            return

        if not utils.is_time_in_business_hours(start_time):
            messagebox.showerror("Validation Error", "Start time must be between 08:00 and 22:00!")
            return

        if not utils.is_time_in_business_hours(end_time):
            messagebox.showerror("Validation Error", "End time must be between 08:00 and 22:00!")
            return

        if not utils.is_time_after(end_time, start_time):
            messagebox.showerror("Validation Error", "End time must be after start time!")
            return

        # Check for conflicts (exclude current reservation if updating)
        if not db.check_availability(date, terrain, start_time, end_time, exclude_id=reservation_id):
            conflicts = db.detect_conflicts(date, terrain, start_time, end_time, exclude_id=reservation_id)
            
            # Try to suggest next available slot
            next_slot = db.find_next_available_slot(date, terrain, utils.time_difference_minutes(start_time, end_time))
            
            if next_slot:
                msg = f"Time slot conflicts with existing reservation(s)!\n\nNext available slot:\n{next_slot[0]} - {next_slot[1]}"
                
                if messagebox.askyesno("Conflict Detected", f"{msg}\n\nUse suggested slot?"):
                    fields["start_time"].delete(0, tk.END)
                    fields["start_time"].insert(0, next_slot[0])
                    fields["end_time"].delete(0, tk.END)
                    fields["end_time"].insert(0, next_slot[1])
                    return
            else:
                messagebox.showerror("Conflict Error", "Time slot conflicts with existing reservation!\nNo available slots found for this day.")
                return

        # Save to database
        try:
            if reservation_id:
                db.update_reservation(reservation_id, name, phone, terrain, date, start_time, end_time)
                messagebox.showinfo("Success", "Reservation updated successfully!")
            else:
                db.add_reservation(name, phone, terrain, date, start_time, end_time)
                messagebox.showinfo("Success", "Reservation added successfully!")

            dialog.destroy()
            self.refresh_calendar()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to save reservation: {str(e)}")

    def delete_reservation(self, reservation_id, dialog=None):
        """Delete a reservation with confirmation."""
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this reservation?"):
            try:
                db.delete_reservation(reservation_id)
                messagebox.showinfo("Success", "Reservation deleted successfully!")
                if dialog:
                    dialog.destroy()
                self.refresh_calendar()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete reservation: {str(e)}")

    def prev_week(self):
        """Go to previous week."""
        week_start_obj = datetime.strptime(self.week_start, "%Y-%m-%d")
        self.week_start = (week_start_obj - timedelta(days=7)).strftime("%Y-%m-%d")
        self.refresh_calendar()

    def next_week(self):
        """Go to next week."""
        week_start_obj = datetime.strptime(self.week_start, "%Y-%m-%d")
        self.week_start = (week_start_obj + timedelta(days=7)).strftime("%Y-%m-%d")
        self.refresh_calendar()

    def goto_today(self):
        """Go to current week."""
        today = utils.get_today()
        today_obj = datetime.strptime(today, "%Y-%m-%d")
        self.week_start = (today_obj - timedelta(days=today_obj.weekday())).strftime("%Y-%m-%d")
        self.refresh_calendar()

    def on_terrain_change(self):
        """Handle terrain filter change."""
        self.current_terrain = self.terrain_var.get()
        self.refresh_calendar()


def main():
    root = tk.Tk()
    app = ReservationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
