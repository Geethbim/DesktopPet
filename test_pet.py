import tkinter as tk
from PIL import Image, ImageTk
import os

# Simple test: show GIF at right bottom corner

def resource_path(relative_path):
    return os.path.join(os.path.abspath('.'), relative_path)

GIF_PATH = resource_path(os.path.join('assets', 'minions-minion.gif'))

class TestPet(tk.Tk):
    def __init__(self):
        super().__init__()
        self.overrideredirect(True)
        self.wm_attributes('-topmost', True)
        self.wm_attributes('-transparentcolor', 'white')
        self.configure(bg='white')

        # Load GIF frames
        try:
            img = Image.open(GIF_PATH)
            self.frames = []
            orig_w, orig_h = img.size
            new_w, new_h = orig_w // 4, orig_h // 4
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

        self.canvas = tk.Canvas(self, width=self.frames[0].width(), height=self.frames[0].height(), bg='white', highlightthickness=0)
        self.canvas.pack()
        self.pet = self.canvas.create_image(0, 0, anchor='nw', image=self.frames[0])

        self.screen_width = self.winfo_screenwidth()
        self.screen_height = self.winfo_screenheight()
        self.pet_width = self.frames[0].width()
        self.pet_height = self.frames[0].height()
        # Default position: right above the taskbar (40px up)
        self.x = self.screen_width - self.pet_width
        self.y = self.screen_height - self.pet_height - 40
        self.geometry(f'+{self.x}+{self.y}')

        # Enable dragging
        self._drag_data = {'x': 0, 'y': 0}
        self.bind('<ButtonPress-1>', self.start_drag)
        self.bind('<B1-Motion>', self.do_drag)

        self.after(100, self.animate)

    def start_drag(self, event):
        self._drag_data['x'] = event.x
        self._drag_data['y'] = event.y

    def do_drag(self, event):
        # Calculate new position
        new_x = self.winfo_x() + event.x - self._drag_data['x']
        new_y = self.winfo_y() + event.y - self._drag_data['y']
        self.geometry(f'+{new_x}+{new_y}')

    def animate(self):
        self.current_frame = (self.current_frame + 1) % len(self.frames)
        self.canvas.itemconfig(self.pet, image=self.frames[self.current_frame])
        self.after(100, self.animate)

if __name__ == '__main__':
    app = TestPet()
    app.mainloop()
