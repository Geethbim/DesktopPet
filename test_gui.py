import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import os

# Simple GUI test: upload GIF, show preview, resize

def resource_path(relative_path):
    return os.path.join(os.path.abspath('.'), relative_path)

class PetGuiTest(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Desktop Pet GUI Test')
        self.geometry('400x400')
        self.gif_path = None
        self.frames = []
        self.current_frame = 0
        self.size_factor = 0.25

        self.upload_btn = tk.Button(self, text='Upload GIF', command=self.upload_gif)
        self.upload_btn.pack(pady=10)

        self.size_scale = tk.Scale(self, from_=10, to=200, orient='horizontal', label='Size (%)', command=self.resize_gif)
        self.size_scale.set(int(self.size_factor * 100))
        self.size_scale.pack(pady=10)

        self.canvas = tk.Canvas(self, width=200, height=200, bg='white')
        self.canvas.pack(pady=10)
        self.pet = None

        self.ok_btn = tk.Button(self, text='OK', command=self.confirm)
        self.ok_btn.pack(pady=10)

        self.reminder_btn = tk.Button(self, text='Add Reminder', command=self.open_reminder_form)
        self.reminder_btn.pack(pady=10)

        self.confirmed = False

        self.after(100, self.animate)

    def open_reminder_form(self):
        self.reminder_window = tk.Toplevel(self)
        self.reminder_window.title('Add Reminder')
        self.reminder_window.geometry('300x250+{}+{}'.format(
            (self.winfo_screenwidth() // 2) - 150,
            (self.winfo_screenheight() // 2) - 125))

        tk.Label(self.reminder_window, text='Date (YYYY-MM-DD):').pack(pady=5)
        self.date_entry = tk.Entry(self.reminder_window)
        self.date_entry.pack(pady=5)

        tk.Label(self.reminder_window, text='Time (HH:MM):').pack(pady=5)
        self.time_entry = tk.Entry(self.reminder_window)
        self.time_entry.pack(pady=5)

        tk.Label(self.reminder_window, text='Note:').pack(pady=5)
        self.note_entry = tk.Entry(self.reminder_window)
        self.note_entry.pack(pady=5)

        self.reminder_confirm_btn = tk.Button(self.reminder_window, text='Confirm', command=self.save_reminder)
        self.reminder_confirm_btn.pack(pady=10)

    def save_reminder(self):
        import json
        import datetime
        date = self.date_entry.get()
        time = self.time_entry.get()
        note = self.note_entry.get()
        try:
            dt = datetime.datetime.strptime(f'{date} {time}', '%Y-%m-%d %H:%M')
        except Exception:
            tk.messagebox.showerror('Error', 'Invalid date or time format.')
            return
        reminder = {'datetime': dt.strftime('%Y-%m-%d %H:%M'), 'note': note}
        reminders = []
        try:
            with open('reminders_test.json', 'r') as f:
                reminders = json.load(f)
        except Exception:
            reminders = []
        reminders.append(reminder)
        with open('reminders_test.json', 'w') as f:
            json.dump(reminders, f)
        tk.messagebox.showinfo('Saved', 'Reminder saved!')
        self.reminder_window.destroy()
    def confirm(self):
        self.confirmed = True
        self.ok_btn.config(text='Confirmed!', state='disabled')

    def upload_gif(self):
        file_path = filedialog.askopenfilename(filetypes=[('GIF files', '*.gif')])
        if file_path:
            self.gif_path = file_path
            self.load_gif()

    def resize_gif(self, val):
        self.size_factor = int(val) / 100.0
        self.load_gif()

    def load_gif(self):
        if not self.gif_path:
            return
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
        self.show_frame()

    def show_frame(self):
        self.canvas.delete('all')
        if self.frames:
            self.pet = self.canvas.create_image(100, 100, anchor='center', image=self.frames[self.current_frame])

    def animate(self):
        if self.frames:
            self.current_frame = (self.current_frame + 1) % len(self.frames)
            self.show_frame()
        self.after(100, self.animate)

if __name__ == '__main__':
    app = PetGuiTest()
    app.mainloop()
