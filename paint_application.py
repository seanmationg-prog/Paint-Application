import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox

# 1. PEACH COLOR PALETTE AND FONT
PEACH_BG = "#FFE8D6"
PEACH_PANEL = "#FFD7BA"
PEACH_BUTTON = "#FFBE98"
PEACH_HOVER = "#FFA877"
TEXT_COLOR = "#5C3D2E"
FONT_MAIN = ("Arial", 8, "bold")

# 2. MAIN WINDOW & DYNAMIC MOBILE CANVAS SETTINGS
root = tk.Tk()
root.title("My Paint Application")
root.configure(bg=PEACH_BG)

screen_w = root.winfo_screenwidth()
screen_h = root.winfo_screenheight()
CANVAS_WIDTH = min(900, screen_w - 30)
CANVAS_HEIGHT = min(550, int(screen_h * 0.52))

canvas_frame = tk.Frame(root, bg=PEACH_BUTTON, padx=3, pady=3)
canvas_frame.pack(padx=8, pady=6)

canvas = tk.Canvas(canvas_frame, width=CANVAS_WIDTH, height=CANVAS_HEIGHT,
                   bg="white", cursor="cross", highlightthickness=0)
canvas.pack()

# 3. DRAWING SETTINGS & UNDO HISTORY
current_color = "black"
brush_size = 5
tool = "brush"
start_x = start_y = None
last_x = last_y = None
preview_shape = None
fill_var = tk.BooleanVar(value=False)

history = []         # List of completed strokes/shapes (each is a list of item IDs)
current_stroke = []  # Item IDs belonging to the current drag action
loaded_images = []   # Keep references to opened images so Tkinter doesn't delete them

# 4. HELPER & TOOL FUNCTIONS
def undo_action():
    """Remove the most recent stroke, shape, or opened image."""
    if history:
        last_action = history.pop()
        for item_id in last_action:
            canvas.delete(item_id)
    else:
        messagebox.showinfo("Undo", "Nothing left to undo!")

def set_quick_color(color):
    """Immediately switch to a preset color."""
    global current_color, tool
    current_color = color
    if tool == "eraser":
        tool = "brush"
    text_col = "white" if color in ("black", "blue", "purple") else TEXT_COLOR
    color_button.config(bg=current_color, fg=text_col)

def choose_color():
    """Open the color chooser and update the drawing color."""
    global current_color, tool
    selected = colorchooser.askcolor(title="Choose a color")
    if selected[1] is not None:
        current_color = selected[1]
        if tool == "eraser":
            tool = "brush"
        color_button.config(bg=current_color, fg=TEXT_COLOR)

def set_tool(selected_tool):
    """Change the active drawing tool."""
    global tool
    tool = selected_tool

def change_brush_size(value):
    """Update the brush size using the slider (1 to 100)."""
    global brush_size
    brush_size = int(float(value))

def get_triangle_points(x1, y1, x2, y2):
    """Calculate the three vertices of a triangle inside a bounding box."""
    top_x = (x1 + x2) / 2
    top_y = y1
    return [top_x, top_y, x1, y2, x2, y2]

# 5. TOUCH / MOUSE DRAWING EVENTS
def start_drawing(event):
    """Record starting position and begin tracking a new undo group."""
    global last_x, last_y, start_x, start_y, current_stroke
    last_x, last_y = event.x, event.y
    start_x, start_y = event.x, event.y
    current_stroke = []

def draw_motion(event):
    """Draw while dragging across the canvas."""
    global last_x, last_y
    if last_x is None or last_y is None:
        return
    color = "white" if tool == "eraser" else current_color

    if tool in ("brush", "eraser"):
        item_id = canvas.create_line(
            last_x, last_y, event.x, event.y,
            fill=color, width=brush_size,
            capstyle=tk.ROUND, smooth=True
        )
        current_stroke.append(item_id)
        last_x, last_y = event.x, event.y
    else:
        preview_shape_drawing(event)

def preview_shape_drawing(event):
    """Show a temporary shape while dragging."""
    global preview_shape
    if preview_shape is not None:
        canvas.delete(preview_shape)

    fill_color = current_color if fill_var.get() else ""

    if tool == "line":
        preview_shape = canvas.create_line(
            start_x, start_y, event.x, event.y,
            fill=current_color, width=brush_size, capstyle=tk.ROUND
        )
    elif tool == "rectangle":
        preview_shape = canvas.create_rectangle(
            start_x, start_y, event.x, event.y,
            outline=current_color, fill=fill_color, width=brush_size
        )
    elif tool == "oval":
        preview_shape = canvas.create_oval(
            start_x, start_y, event.x, event.y,
            outline=current_color, fill=fill_color, width=brush_size
        )
    elif tool == "triangle":
        points = get_triangle_points(start_x, start_y, event.x, event.y)
        preview_shape = canvas.create_polygon(
            points, outline=current_color, fill=fill_color, width=brush_size
        )

def finish_drawing(event):
    """Finalize the stroke or shape and save it to the Undo history."""
    global preview_shape
    if tool in ("brush", "eraser"):
        # Handle single tap dots
        if not current_stroke and start_x is not None:
            color = "white" if tool == "eraser" else current_color
            r = max(1, brush_size // 2)
            dot = canvas.create_oval(
                start_x - r, start_y - r, start_x + r, start_y + r,
                fill=color, outline=color
            )
            current_stroke.append(dot)
        if current_stroke:
            history.append(current_stroke)
    elif tool in ("line", "rectangle", "oval", "triangle"):
        if preview_shape is not None:
            history.append([preview_shape])
            preview_shape = None

# 6. CANVAS MANAGEMENT (CLEAR, OPEN, SAVE)
def clear_canvas():
    """Ask for confirmation before clearing the canvas."""
    confirm = messagebox.askyesno("Confirm Clear", "Are you sure you want to clear the canvas?")
    if confirm:
        canvas.delete("all")
        history.clear()
        loaded_images.clear()

def open_image():
    """Open a PNG or GIF image natively in Tkinter without Pillow."""
    file_path = filedialog.askopenfilename(
        filetypes=[("PNG/GIF Images", "*.png *.gif"), ("All files", "*.*")]
    )
    if file_path:
        try:
            img = tk.PhotoImage(file=file_path)
            loaded_images.append(img)
            img_id = canvas.create_image(0, 0, anchor="nw", image=img)
            history.append([img_id])
        except Exception as error:
            messagebox.showerror("Error", f"Could not open image (use PNG/GIF):\n{error}")

def save_image():
    """Save the canvas drawing as a PostScript (.ps) vector image natively."""
    file_path = filedialog.asksaveasfilename(
        defaultextension=".ps",
        filetypes=[("PostScript Image", "*.ps"), ("All files", "*.*")]
    )
    if file_path:
        try:
            canvas.postscript(file=file_path, colormode="color")
            messagebox.showinfo("Saved", "Your drawing has been saved!")
        except Exception as error:
            messagebox.showerror("Error", f"Could not save image:\n{error}")

# 7. COMPACT MOBILE TOOLBARS
def make_button(parent, text, command):
    return tk.Button(parent, text=text, command=command,
                     bg=PEACH_BUTTON, fg=TEXT_COLOR,
                     activebackground=PEACH_HOVER, activeforeground=TEXT_COLOR,
                     font=FONT_MAIN, relief="flat", padx=5, pady=3)

# Row 1: Tools
row1 = tk.Frame(root, bg=PEACH_PANEL, padx=4, pady=3)
row1.pack(pady=2)

make_button(row1, "Brush", lambda: set_tool("brush")).pack(side="left", padx=2)
make_button(row1, "Eraser", lambda: set_tool("eraser")).pack(side="left", padx=2)
make_button(row1, "Line", lambda: set_tool("line")).pack(side="left", padx=2)
make_button(row1, "Rect", lambda: set_tool("rectangle")).pack(side="left", padx=2)
make_button(row1, "Oval", lambda: set_tool("oval")).pack(side="left", padx=2)
make_button(row1, "Triangle", lambda: set_tool("triangle")).pack(side="left", padx=2)

# Row 2: Fill, Undo, Clear, Open, Save
row2 = tk.Frame(root, bg=PEACH_PANEL, padx=4, pady=3)
row2.pack(pady=2)

tk.Checkbutton(row2, text="Fill", variable=fill_var,
               bg=PEACH_PANEL, fg=TEXT_COLOR, selectcolor=PEACH_BG,
               activebackground=PEACH_PANEL, font=FONT_MAIN).pack(side="left", padx=2)
make_button(row2, "Undo", undo_action).pack(side="left", padx=2)
make_button(row2, "Clear", clear_canvas).pack(side="left", padx=2)
make_button(row2, "Open", open_image).pack(side="left", padx=2)
make_button(row2, "Save", save_image).pack(side="left", padx=2)

# Row 3: Color Picker, Quick Colors, & Brush Size
row3 = tk.Frame(root, bg=PEACH_PANEL, padx=4, pady=3)
row3.pack(pady=2)

color_button = make_button(row3, "Color", choose_color)
color_button.pack(side="left", padx=2)

quick_colors = ["black", "red", "blue", "green", "yellow", "purple"]
for c in quick_colors:
    btn = tk.Button(row3, bg=c, activebackground=c, width=2, height=1,
                    relief="raised", command=lambda col=c: set_quick_color(col))
    btn.pack(side="left", padx=1)

size_slider = tk.Scale(row3, from_=1, to=100, orient="horizontal",
                       command=change_brush_size, length=90,
                       bg=PEACH_PANEL, fg=TEXT_COLOR,
                       troughcolor=PEACH_BUTTON, highlightthickness=0, font=FONT_MAIN)
size_slider.set(5)
size_slider.pack(side="left", padx=3)

# 8. CONNECT TOUCH/MOUSE EVENTS
canvas.bind("<Button-1>", start_drawing)
canvas.bind("<B1-Motion>", draw_motion)
canvas.bind("<ButtonRelease-1>", finish_drawing)

# 9. RUN THE APPLICATION
root.mainloop()
