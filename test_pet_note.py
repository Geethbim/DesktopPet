import tkinter as tk
from PIL import Image, ImageTk
import os
import datetime

def resource_path(relative_path):
    return os.path.join(os.path.abspath('.'), relative_path)

class PetNoteTest(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Desktop Pet Note Test')
        self.geometry('500x400')
        self.gif_path = resource_path(os.path.join('assets', 'minions-minion.gif'))
        self.frames = []
        self.current_frame = 0
        self.size_factor = 0.25
        self.load_gif()
        self.canvas = tk.Canvas(self, width=200, height=200, bg='white')
        self.canvas.pack(pady=10)
        self.pet = self.canvas.create_image(100, 100, anchor='center', image=self.frames[0])
        self.note_window = None
        self.after(100, self.animate)
        self.check_reminders()

    def check_reminders(self):
        import json
        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
        try:
            with open('reminders_test.json', 'r') as f:
                reminders = json.load(f)
        except Exception:
            reminders = []
        for r in reminders:
            if r['datetime'] == now:
                self.show_note(r['note'])
                reminders.remove(r)
                with open('reminders_test.json', 'w') as f:
                    json.dump(reminders, f)
                break
        self.after(60000, self.check_reminders)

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

    def show_note(self, note):
        if self.note_window and self.note_window.winfo_exists():
            return
        self.note_window = tk.Toplevel(self)
        self.note_window.overrideredirect(True)
        self.note_window.attributes('-topmost', True)
        self.note_window.geometry('220x80+{}+{}'.format(self.winfo_x()+220, self.winfo_y()+120))
        self.note_window.configure(bg='#222222')
        self.note_window.attributes('-alpha', 0.85)
        note_label = tk.Label(self.note_window, text=note, fg='white', bg='#222222', font=('Arial', 12), wraplength=200)
        note_label.pack(pady=10)
        thank_btn = tk.Button(self.note_window, text='Thank You', command=self.hide_note)
        thank_btn.pack(pady=5)

    def hide_note(self):
        if self.note_window:
            self.note_window.destroy()

if __name__ == '__main__':
    app = PetNoteTest()
    app.mainloop()
