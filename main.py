import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
import requests
import random
import sys
import datetime

# Ensure tkcalendar is imported at module load so PyInstaller detects the dependency
# If tkcalendar is not available at runtime (on some installs), we'll fall back to a simple date entry UI.
try:
    from tkcalendar import Calendar
except Exception:
    Calendar = None

def resource_path(relative_path):
    return os.path.join(os.path.abspath('.'), relative_path)

class PetWindow(tk.Toplevel):
    def __init__(self, master, gif_path, size_factor):
        super().__init__(master)
        self.overrideredirect(True)
        self.wm_attributes('-topmost', True)
        self.wm_attributes('-transparentcolor', 'white')
        self.configure(bg='white')
        self.gif_path = gif_path
        self.size_factor = size_factor
        self.frames = []
        self.current_frame = 0
        self.load_gif()
        self.canvas = tk.Canvas(self, width=self.frames[0].width(), height=self.frames[0].height(), bg='white', highlightthickness=0)
        self.canvas.pack()
        self.pet = self.canvas.create_image(0, 0, anchor='nw', image=self.frames[0])
        self.screen_width = self.winfo_screenwidth()
        self.screen_height = self.winfo_screenheight()
        self.pet_width = self.frames[0].width()
        self.pet_height = self.frames[0].height()
        self.x = self.screen_width - self.pet_width
        self.y = self.screen_height - self.pet_height - 40
        self.geometry(f'+{self.x}+{self.y}')
        self._drag_data = {'x': 0, 'y': 0}
        self.bind('<ButtonPress-1>', self.start_drag)
        self.bind('<B1-Motion>', self.do_drag)
        # Also bind the canvas so clicking the GIF area starts dragging
        self.canvas.bind('<ButtonPress-1>', self.start_drag)
        self.canvas.bind('<B1-Motion>', self.do_drag)
        self.after(100, self.animate)
    def start_drag(self, event):
        self._drag_data['x'] = event.x
        self._drag_data['y'] = event.y
    def do_drag(self, event):
        new_x = self.winfo_x() + event.x - self._drag_data['x']
        new_y = self.winfo_y() + event.y - self._drag_data['y']
        self.geometry(f'+{new_x}+{new_y}')
        # Move the note window if it exists
        if hasattr(self.master, 'note_window') and self.master.note_window and self.master.note_window.winfo_exists():
            note_x = max(0, new_x - 60)
            note_y = max(0, new_y - 90)
            self.master.note_window.geometry(f'220x80+{note_x}+{note_y}')
    def load_gif(self):
        try:
            img = Image.open(self.gif_path)
            self.frames = []
            orig_w, orig_h = img.size
            new_w = max(1, int(orig_w * self.size_factor))
            new_h = max(1, int(orig_h * self.size_factor))
            try:
                while True:
                    frame = img.copy().convert('RGBA').resize((new_w, new_h), Image.LANCZOS)
                    self.frames.append(ImageTk.PhotoImage(frame))
                    img.seek(len(self.frames))
            except EOFError:
                pass
            if not self.frames:
                raise Exception('No frames found in GIF')
        except Exception:
            blank = Image.new('RGBA', (100, 100), (255, 255, 255, 0))
            self.frames = [ImageTk.PhotoImage(blank)]
        self.current_frame = 0
    def animate(self):
        self.current_frame = (self.current_frame + 1) % len(self.frames)
        self.canvas.itemconfig(self.pet, image=self.frames[self.current_frame])
        self.after(100, self.animate)
    def update_pet(self, gif_path, size_factor):
        self.gif_path = gif_path
        self.size_factor = size_factor
        self.load_gif()
        self.canvas.config(width=self.frames[0].width(), height=self.frames[0].height())
        self.pet_width = self.frames[0].width()
        self.pet_height = self.frames[0].height()
        self.canvas.itemconfig(self.pet, image=self.frames[0])
        self.x = self.screen_width - self.pet_width
        self.y = self.screen_height - self.pet_height - 40
        self.geometry(f'+{self.x}+{self.y}')

class PetGui(tk.Tk):
    def get_reminders_path(self):
        """Return a writable path for reminders.json in the user's AppData folder.

        Use %APPDATA%\DesktopPet\reminders.json so the installed EXE can save reminders
        even when running from Program Files or a PyInstaller temp folder.
        """
        appdata = os.getenv('APPDATA') or os.path.expanduser('~')
        app_dir = os.path.join(appdata, 'DesktopPet')
        try:
            os.makedirs(app_dir, exist_ok=True)
        except Exception:
            # fallback to current directory
            return os.path.join(os.path.abspath('.'), 'reminders.json')
        return os.path.join(app_dir, 'reminders.json')

    def start_random_health_tips(self):
        import threading, random
        def schedule_next():
            # Random interval between 30 and 90 minutes
            interval = random.randint(30, 90) * 60 * 1000
            self.after(interval, self.generate_health_tip)
        self.generate_health_tip()
        schedule_next()
        self._health_tip_scheduler = schedule_next

    def generate_health_tip(self):
        import threading
        threading.Thread(target=lambda: self.get_pc_user_health_tip(), daemon=True).start()

    def get_pc_user_health_tip(self):
        try:
            tips = []

            # Step 1: Get topic list
            url = "https://odphp.health.gov/myhealthfinder/api/v4/itemlist.json?Type=topic"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            topics = data.get("Result", {}).get("Items", [])
            topic_ids = []

            # Collect available TopicId
            for item in topics:
                if isinstance(item, dict) and "Id" in item:
                    topic_ids.append(item["Id"])

            if topic_ids:
                # Step 2: Pick a random topic id
                topic_id = random.choice(topic_ids)

                # Step 3: Fetch tips for that topic
                tip_url = f"https://odphp.health.gov/myhealthfinder/api/v4/topicsearch.json?TopicId={topic_id}"
                tip_response = requests.get(tip_url, timeout=10)
                tip_response.raise_for_status()
                tip_data = tip_response.json()

                resources = tip_data.get("Result", {}).get("Resources", {}).get("all", {}).get("Resources", [])
                for res in resources:
                    desc = res.get("MyHFDescription", "").strip()
                    if desc:
                        tips.append(desc)

            # Step 4: Mix in PC-specific ergonomic tips
            pc_tips = [
                "Follow the 20-20-20 rule: every 20 minutes, look 20 feet away for 20 seconds.",
                "Sit with your feet flat on the floor and your back supported.",
                "Adjust your monitor so the top is at or just below eye level.",
                "Keep your wrists straight and relaxed when typing.",
                "Take a 5-minute stretch break every hour.",
                "Blink often to keep your eyes moist and reduce strain.",
                "Keep your screen about an arm’s length away.",
                "Relax your shoulders — avoid hunching forward.",
                "Use a chair with proper lumbar support.",
                "Drink water regularly to stay hydrated during long sessions."
            ]

            tips.extend(pc_tips)

            # Step 5: Show a random tip
            if tips:
                tip = random.choice(tips)
                self.show_reminder_note(tip, gif_type='tip')
            else:
                self.show_reminder_note("Remember to take care of your health!", gif_type='tip')

        except Exception as e:
            self.show_reminder_note("Remember to take care of your health!", gif_type='tip')

        finally:
            if hasattr(self, "_health_tip_scheduler"):
                self._health_tip_scheduler()
        import threading
        threading.Thread(target=fetch_tip, daemon=True).start()
    def __init__(self):
        super().__init__()
        self.title('DesktopPet')
        self.geometry('400x400+{}+{}'.format(
            (self.winfo_screenwidth() // 2) - 200,
            (self.winfo_screenheight() // 2) - 200))
        self.gif_path = resource_path(os.path.join('assets', 'minions-minion.gif'))
        self.size_factor = 0.25
        self.pet_window = PetWindow(self, self.gif_path, self.size_factor)
        self.pet_visible = True
        # Start periodic reminder checks so saved reminders are shown at the correct time
        try:
            self.check_reminders()
        except Exception:
            pass
        # Pet selection dropdown
        self.pet_options = {
            'Minion': {
                'main': resource_path(os.path.join('assets', 'minion', 'main.gif')),
                'reminder': resource_path(os.path.join('assets', 'minion', 'reminder.gif')),
                'tip': resource_path(os.path.join('assets', 'minion', 'tip.gif'))
            },
            'Dog': {
                'main': resource_path(os.path.join('assets', 'dog', 'main.gif')),
                'reminder': resource_path(os.path.join('assets', 'dog', 'reminder.gif')),
                'tip': resource_path(os.path.join('assets', 'dog', 'tip.gif'))
            }
        }
        self.selected_pet = tk.StringVar(value='Minion')
        # Show full pet list as thumbnails (buttons) instead of a dropdown
        self.pet_frame = tk.Frame(self)
        self.pet_frame.pack(pady=10)
        self._pet_thumbs = {}
        for pet_name, paths in self.pet_options.items():
            try:
                thumb_img = Image.open(paths['main']).convert('RGBA')
                thumb_img.thumbnail((96, 96), Image.LANCZOS)
                tk_thumb = ImageTk.PhotoImage(thumb_img)
            except Exception:
                # fallback blank
                blank = Image.new('RGBA', (96, 96), (255, 255, 255, 0))
                tk_thumb = ImageTk.PhotoImage(blank)
            self._pet_thumbs[pet_name] = tk_thumb
            btn = tk.Button(self.pet_frame, image=tk_thumb, text=pet_name, compound='top', command=lambda n=pet_name: self.change_pet(n))
            btn.pack(side='left', padx=8)
        self.gif_path = self.pet_options[self.selected_pet.get()]['main']
    def change_pet(self, pet_name):
        # Set selected pet and update the floating pet immediately
        self.selected_pet.set(pet_name)
        self.gif_path = self.pet_options[pet_name]['main']
        # Update pet window
        self.pet_window.update_pet(self.gif_path, self.size_factor)
        # Hide the main selection window while options window is open
        try:
            self.withdraw()
        except Exception:
            pass
        # Open the options window for the selected pet
        self.open_pet_options(pet_name)

    def open_pet_options(self, pet_name):
        # Create a modal-like Toplevel with pet options
        self.options_window = tk.Toplevel(self)
        self.options_window.title(f'{pet_name} — Options')
        # Do not set transient(self) because the root may be withdrawn; it can prevent the Toplevel from appearing
        self.options_window.grab_set()
        # Preview image (first frame)
        preview_frame = tk.Frame(self.options_window)
        preview_frame.pack(pady=8, padx=8)
        try:
            img = Image.open(self.pet_options[pet_name]['main'])
            img.seek(0)
            w, h = img.size
            scale = min(200 / w, 200 / h, 1.0)
            img = img.copy().convert('RGBA')
            img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
            preview_img = ImageTk.PhotoImage(img)
        except Exception:
            blank = Image.new('RGBA', (200, 200), (255, 255, 255, 0))
            preview_img = ImageTk.PhotoImage(blank)
        preview_label = tk.Label(preview_frame, image=preview_img)
        preview_label.image = preview_img
        preview_label.pack()

        # Size control
        size_frame = tk.Frame(self.options_window)
        size_frame.pack(fill='x', padx=12, pady=6)
        tk.Label(size_frame, text='Size (%)').pack(anchor='w')
        size_scale = tk.Scale(size_frame, from_=10, to=200, orient='horizontal', command=self.resize_gif)
        size_scale.set(int(self.size_factor * 100))
        size_scale.pack(fill='x')

        # Action buttons
        btn_frame = tk.Frame(self.options_window)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text='Confirm & Close', command=lambda: self._close_options(confirm=True)).pack(side='left', padx=6)
        # Keep a reference to the toggle button so toggle_pet can update its text
        show_text = 'Hide Pet' if getattr(self, 'pet_visible', True) else 'Show Pet'
        self.onoff_btn = tk.Button(btn_frame, text=show_text, command=self.toggle_pet)
        self.onoff_btn.pack(side='left', padx=6)
        tk.Button(btn_frame, text='Add Reminder', command=self.open_reminder_form).pack(side='left', padx=6)
        tk.Button(btn_frame, text='Check Tips', command=self.generate_health_tip).pack(side='left', padx=6)
        # Button to go back to pet selection
        tk.Button(self.options_window, text='Change Pet', command=self._change_pet_back).pack(pady=6)

        # When options window is closed, ensure thumbnail selector is visible again
        self.options_window.protocol('WM_DELETE_WINDOW', self._change_pet_back)

    def check_reminders(self):
        import json, datetime
        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
        reminders_file = self.get_reminders_path()
        try:
            with open(reminders_file, 'r') as f:
                reminders = json.load(f)
        except Exception:
            reminders = []
        for r in reminders:
            if r['datetime'] == now:
                self.show_reminder_note(r['note'])
                reminders.remove(r)
                try:
                    with open(reminders_file, 'w') as f:
                        json.dump(reminders, f)
                except Exception:
                    pass
                break
        self.after(60000, self.check_reminders)

    def show_reminder_note(self, note, gif_type='reminder'):
        if hasattr(self, 'note_window') and self.note_window and self.note_window.winfo_exists():
            return
        # Save current GIF path to restore later
        self._prev_gif_path = self.gif_path
        # Change to selected pet's GIF (reminder or tip)
        pet_gifs = self.pet_options[self.selected_pet.get()]
        gif_path = pet_gifs.get(gif_type, pet_gifs['reminder'])
        self.gif_path = gif_path
        # Get current position before updating GIF
        current_x = self.pet_window.winfo_x()
        current_y = self.pet_window.winfo_y()
        self.pet_window.update_pet(self.gif_path, self.size_factor)
        self.pet_window.geometry(f'+{current_x}+{current_y}')
        self.note_window = tk.Toplevel(self)
        self.note_window.overrideredirect(True)
        self.note_window.attributes('-topmost', True)
        # Always use pet_window's current position for note placement
        pet_x = current_x
        pet_y = current_y
        note_x = max(0, pet_x - 60)
        note_y = max(0, pet_y - 90)
        # Dynamically calculate window size based on note length
        min_width = 220
        min_height = 80
        chars_per_line = 30
        lines = (len(note) // chars_per_line) + 1
        width = min_width + min(200, (max(len(line) for line in note.split('\n')) // 2)) if len(note) > chars_per_line else min_width
        height = min_height + (lines * 20)
        self.note_window.geometry(f'{width}x{height}+{note_x}+{note_y}')
        self.note_window.configure(bg='#222222')
        self.note_window.attributes('-alpha', 0.85)
        note_label = tk.Label(self.note_window, text=note, fg='white', bg='#222222', font=('Arial', 12), wraplength=width-20)
        note_label.pack(pady=10)
        thank_btn = tk.Button(self.note_window, text='Thank You', command=self.hide_reminder_note)
        thank_btn.pack(pady=5)

    def hide_reminder_note(self):
        if hasattr(self, 'note_window') and self.note_window:
            self.note_window.destroy()
        # Restore previous GIF and position
        if hasattr(self, '_prev_gif_path'):
            self.gif_path = self._prev_gif_path
            # Get current position before updating GIF
            current_x = self.pet_window.winfo_x()
            current_y = self.pet_window.winfo_y()
            self.pet_window.update_pet(self.gif_path, self.size_factor)
            self.pet_window.geometry(f'+{current_x}+{current_y}')

    def open_reminder_form(self):
        # If options window had a local grab, release it so the reminder dialog can receive events
        prev_options = getattr(self, 'options_window', None)
        try:
            if prev_options and prev_options.winfo_exists():
                prev_options.grab_release()
        except Exception:
            prev_options = None

        self.reminder_window = tk.Toplevel(self)
        self.reminder_window.title('Add Reminder')
        self.reminder_window.geometry('400x420+{}+{}'.format(
            (self.winfo_screenwidth() // 2) - 200,
            (self.winfo_screenheight() // 2) - 210))

        tk.Label(self.reminder_window, text='Select Date:').pack(pady=5)
        if Calendar is not None:
            try:
                self.cal = Calendar(self.reminder_window, selectmode='day', date_pattern='yyyy-mm-dd')
                self.cal.pack(pady=5)
            except Exception:
                # If Calendar import exists but fails to initialize, fall back
                self.cal = None
        else:
            # Fallback: simple date entry in YYYY-MM-DD format
            today = datetime.date.today().strftime('%Y-%m-%d')
            self.date_entry_fallback = tk.Entry(self.reminder_window)
            self.date_entry_fallback.insert(0, today)
            self.date_entry_fallback.pack(pady=5)

        tk.Label(self.reminder_window, text='Time (HH:MM):').pack(pady=5)
        self.hour_var = tk.StringVar(value='12')
        self.minute_var = tk.StringVar(value='00')
        time_frame = tk.Frame(self.reminder_window)
        tk.Spinbox(time_frame, from_=0, to=23, textvariable=self.hour_var, width=3, format='%02.0f').pack(side='left')
        tk.Label(time_frame, text=':').pack(side='left')
        tk.Spinbox(time_frame, from_=0, to=59, textvariable=self.minute_var, width=3, format='%02.0f').pack(side='left')
        time_frame.pack(pady=5)

        tk.Label(self.reminder_window, text='Note:').pack(pady=5)
        self.note_entry = tk.Entry(self.reminder_window)
        self.note_entry.pack(pady=5)

        self.confirm_details_btn = tk.Button(self.reminder_window, text='Confirm Details', command=self.confirm_reminder_details)
        self.confirm_details_btn.pack(pady=10)
        # Add a Cancel button to allow closing the reminder window
        tk.Button(self.reminder_window, text='Cancel', command=lambda: self._on_close_reminder(prev_options)).pack(pady=5)

        # Make the reminder window modal so it receives events; when closed, restore previous grab
        try:
            self.reminder_window.transient(prev_options or self)
            self.reminder_window.grab_set()
        except Exception:
            pass
        self.reminder_window.protocol('WM_DELETE_WINDOW', lambda: self._on_close_reminder(prev_options))

    def confirm_reminder_details(self):
        # Support both tkcalendar.Calendar and fallback date entry
        if hasattr(self, 'cal') and self.cal:
            date = self.cal.get_date()
        elif hasattr(self, 'date_entry_fallback'):
            date = self.date_entry_fallback.get()
        else:
            date = datetime.date.today().strftime('%Y-%m-%d')
        hour = self.hour_var.get()
        minute = self.minute_var.get()
        time = f'{hour}:{minute}'
        note = self.note_entry.get()
        details = f"Date: {date}\nTime: {time}\nNote: {note}"
        # Ask for confirmation; make the messagebox parent the reminder window so it behaves correctly
        if messagebox.askokcancel('Confirm Reminder', f'Please confirm your details:\n\n{details}', parent=getattr(self, 'reminder_window', None)):
            self.save_reminder()
            # After saving we should return -- save_reminder destroys the reminder window
            return

        # Load previous reminders
        import json
        reminders_file = self.get_reminders_path()
        try:
            with open(reminders_file, 'r') as f:
                reminders = json.load(f)
        except Exception:
            reminders = []
        if reminders:
            tk.Label(self.reminder_window, text='Previous Reminders:').pack(pady=5)
            for r in reminders:
                tk.Label(self.reminder_window, text=f"{r['datetime']}: {r['note']}", anchor='w', justify='left').pack(fill='x', padx=10)

    def _on_close_reminder(self, prev_options=None):
        """Close the reminder window and restore grab to the options window if present."""
        try:
            if hasattr(self, 'reminder_window') and self.reminder_window and self.reminder_window.winfo_exists():
                self.reminder_window.destroy()
        except Exception:
            pass
        try:
            # Restore grab to the previous options window if it exists, otherwise to self.options_window
            if prev_options and getattr(prev_options, 'winfo_exists', lambda: False)():
                prev_options.grab_set()
            elif hasattr(self, 'options_window') and self.options_window and self.options_window.winfo_exists():
                self.options_window.grab_set()
        except Exception:
            pass

    def save_reminder(self):
        import json
        import datetime
        # Support both tkcalendar.Calendar and fallback date entry
        if hasattr(self, 'cal') and self.cal:
            date = self.cal.get_date()
        elif hasattr(self, 'date_entry_fallback'):
            date = self.date_entry_fallback.get()
        else:
            date = datetime.date.today().strftime('%Y-%m-%d')
        hour = self.hour_var.get()
        minute = self.minute_var.get()
        time = f'{hour}:{minute}'
        note = self.note_entry.get()
        try:
            dt = datetime.datetime.strptime(f'{date} {time}', '%Y-%m-%d %H:%M')
        except Exception:
            messagebox.showerror('Error', 'Invalid date or time format.', parent=getattr(self, 'reminder_window', None))
            return
        reminder = {'datetime': dt.strftime('%Y-%m-%d %H:%M'), 'note': note}
        reminders = []
        reminders_file = self.get_reminders_path()
        try:
            with open(reminders_file, 'r') as f:
                reminders = json.load(f)
        except Exception:
            reminders = []
        reminders.append(reminder)
        try:
            with open(reminders_file, 'w') as f:
                json.dump(reminders, f)
        except Exception:
            # If writing fails (permissions, etc.), ignore so UI flow continues
            pass
        messagebox.showinfo('Saved', 'Reminder saved!', parent=getattr(self, 'reminder_window', None))
        try:
            self.reminder_window.destroy()
        except Exception:
            pass
        # If the options window was open, re-acquire its grab so it becomes interactive again
        try:
            if hasattr(self, 'options_window') and self.options_window and self.options_window.winfo_exists():
                self.options_window.grab_set()
        except Exception:
            pass
    # ...do not recreate main GUI buttons here...
    def upload_gif(self):
        file_path = filedialog.askopenfilename(filetypes=[('GIF files', '*.gif')])
        if file_path:
            self.gif_path = file_path
            self.pet_window.update_pet(self.gif_path, self.size_factor)
    def resize_gif(self, val):
        self.size_factor = int(val) / 100.0
        self.pet_window.update_pet(self.gif_path, self.size_factor)
    def confirm(self):
        self.confirmed = True
        self.ok_btn.config(text='Confirmed!', state='disabled')
        self.withdraw()  # Close the GUI window, keep pet visible
    def toggle_pet(self):
        if self.pet_visible:
            self.pet_window.withdraw()
            self.onoff_btn.config(text='Show Pet')
        else:
            self.pet_window.deiconify()
            self.onoff_btn.config(text='Hide Pet')
        self.pet_visible = not self.pet_visible

    def _change_pet_back(self):
        # Close options window and show selector
        try:
            if hasattr(self, 'options_window') and self.options_window:
                self.options_window.grab_release()
                self.options_window.destroy()
        except Exception:
            pass
        try:
            self.deiconify()
            self.pet_frame.pack(pady=10)
        except Exception:
            pass

    def _close_options(self, confirm=False):
        # Confirm changes (size already applied via resize_gif) and close
        if confirm:
            self.ok_btn = getattr(self, 'ok_btn', None)
            if self.ok_btn:
                self.ok_btn.config(text='Confirmed!', state='disabled')
        self._change_pet_back()

if __name__ == '__main__':
    app = PetGui()
    app.mainloop()
