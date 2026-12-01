import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox


# 1. BLUE/PURPLE COLOR PALETTE AND FONT

BG_COLOR = "#202A44"
PANEL_COLOR = "#2F3B5C"
BUTTON_COLOR = "#536AA3"
HOVER_COLOR = "#7188C4"
TEXT_COLOR = "#F5F7FF"
FONT_MAIN = ("Arial", 8, "bold")


# 2. MAIN WINDOW & DYNAMIC CANVAS SETTINGS

root = tk.Tk()
root.title("My Paint Studio")
root.configure(bg=BG_COLOR)

screen_w = root.winfo_screenwidth()
screen_h = root.winfo_screenheight()

CANVAS_WIDTH = min(900, screen_w - 30)
CANVAS_HEIGHT = min(550, int(screen_h * 0.52))

canvas_frame = tk.Frame(
    root,
    bg=BUTTON_COLOR,
    padx=4,
    pady=4
)

canvas_frame.pack(
    padx=8,
    pady=6
)

canvas = tk.Canvas(
    canvas_frame,
    width=CANVAS_WIDTH,
    height=CANVAS_HEIGHT,
    bg="#F8F9FC",
    cursor="cross",
    highlightthickness=0
)

canvas.pack()


# 3. DRAWING SETTINGS

current_color = "black"
brush_size = 5
tool = "brush"

start_x = start_y = None
last_x = last_y = None
preview_shape = None

fill_var = tk.BooleanVar(value=False)

history = []
current_stroke = []
loaded_images = []


# 4. HELPER FUNCTIONS

def undo_action():
    """Remove the most recent drawing action."""

    if history:

        last_action = history.pop()

        for item_id in last_action:
            canvas.delete(item_id)

    else:

        messagebox.showinfo(
            "Undo",
            "Nothing left to undo!"
        )


def set_quick_color(color):
    """Change the current drawing color."""

    global current_color, tool

    current_color = color

    if tool == "eraser":
        tool = "brush"

    if color in ("black", "blue", "purple"):
        text_col = "white"
    else:
        text_col = "black"

    color_button.config(
        bg=current_color,
        fg=text_col
    )


def choose_color():
    """Open the color picker."""

    global current_color, tool

    selected = colorchooser.askcolor(
        title="Choose a Color"
    )

    if selected[1] is not None:

        current_color = selected[1]

        if tool == "eraser":
            tool = "brush"

        color_button.config(
            bg=current_color,
            fg="white"
        )


def set_tool(selected_tool):
    """Change the active drawing tool."""

    global tool

    tool = selected_tool


def change_brush_size(value):
    """Change the brush size."""

    global brush_size

    brush_size = int(float(value))

    size_label.config(
        text=f"Size: {brush_size}"
    )


def get_triangle_points(x1, y1, x2, y2):
    """Calculate triangle points."""

    top_x = (x1 + x2) / 2
    top_y = y1

    return [
        top_x, top_y,
        x1, y2,
        x2, y2
    ]


# 5. DRAWING EVENTS

def start_drawing(event):
    """Start drawing."""

    global last_x, last_y
    global start_x, start_y
    global current_stroke

    last_x = event.x
    last_y = event.y

    start_x = event.x
    start_y = event.y

    current_stroke = []


def draw_motion(event):
    """Draw while dragging."""

    global last_x, last_y

    if last_x is None or last_y is None:
        return

    if tool == "eraser":
        color = "#F8F9FC"
    else:
        color = current_color

    if tool in ("brush", "eraser"):

        item_id = canvas.create_line(
            last_x,
            last_y,
            event.x,
            event.y,
            fill=color,
            width=brush_size,
            capstyle=tk.ROUND,
            smooth=True
        )

        current_stroke.append(item_id)

        last_x = event.x
        last_y = event.y

    else:

        preview_shape_drawing(event)


def preview_shape_drawing(event):
    """Display a temporary shape."""

    global preview_shape

    if preview_shape is not None:
        canvas.delete(preview_shape)

    fill_color = (
        current_color
        if fill_var.get()
        else ""
    )

    if tool == "line":

        preview_shape = canvas.create_line(
            start_x,
            start_y,
            event.x,
            event.y,
            fill=current_color,
            width=brush_size,
            capstyle=tk.ROUND
        )

    elif tool == "rectangle":

        preview_shape = canvas.create_rectangle(
            start_x,
            start_y,
            event.x,
            event.y,
            outline=current_color,
            fill=fill_color,
            width=brush_size
        )

    elif tool == "oval":

        preview_shape = canvas.create_oval(
            start_x,
            start_y,
            event.x,
            event.y,
            outline=current_color,
            fill=fill_color,
            width=brush_size
        )

    elif tool == "triangle":

        points = get_triangle_points(
            start_x,
            start_y,
            event.x,
            event.y
        )

        preview_shape = canvas.create_polygon(
            points,
            outline=current_color,
            fill=fill_color,
            width=brush_size
        )


def finish_drawing(event):
    """Finish the current drawing action."""

    global preview_shape

    if tool in ("brush", "eraser"):

        if not current_stroke and start_x is not None:

            color = (
                "#F8F9FC"
                if tool == "eraser"
                else current_color
            )

            r = max(
                1,
                brush_size // 2
            )

            dot = canvas.create_oval(
                start_x - r,
                start_y - r,
                start_x + r,
                start_y + r,
                fill=color,
                outline=color
            )

            current_stroke.append(dot)

        if current_stroke:
            history.append(current_stroke)

    elif tool in (
        "line",
        "rectangle",
        "oval",
        "triangle"
    ):

        if preview_shape is not None:

            history.append([
                preview_shape
            ])

            preview_shape = None


# 6. CANVAS MANAGEMENT

def clear_canvas():
    """Clear the canvas after confirmation."""

    confirm = messagebox.askyesno(
        "Clear Canvas",
        "Are you sure you want to clear the canvas?"
    )

    if confirm:

        canvas.delete("all")
        history.clear()
        loaded_images.clear()


def open_image():
    """Open a PNG or GIF image."""

    file_path = filedialog.askopenfilename(
        filetypes=[
            ("PNG/GIF Images", "*.png *.gif"),
            ("All files", "*.*")
        ]
    )

    if file_path:

        try:

            img = tk.PhotoImage(
                file=file_path
            )

            loaded_images.append(img)

            img_id = canvas.create_image(
                0,
                0,
                anchor="nw",
                image=img
            )

            history.append([
                img_id
            ])

        except Exception as error:

            messagebox.showerror(
                "Error",
                f"Could not open image:\n{error}"
            )


def save_image():
    """Save the drawing as a PostScript image."""

    file_path = filedialog.asksaveasfilename(
        defaultextension=".ps",
        filetypes=[
            ("PostScript Image", "*.ps"),
            ("All files", "*.*")
        ]
    )

    if file_path:

        try:

            canvas.postscript(
                file=file_path,
                colormode="color"
            )

            messagebox.showinfo(
                "Saved",
                "Your drawing has been saved!"
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                f"Could not save image:\n{error}"
            )


# 7. BUTTON STYLE

def make_button(parent, text, command):

    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=BUTTON_COLOR,
        fg=TEXT_COLOR,
        activebackground=HOVER_COLOR,
        activeforeground=TEXT_COLOR,
        font=FONT_MAIN,
        relief="flat",
        padx=6,
        pady=4
    )


# 8. TOOLBAR


# Row 1: Drawing Tools

row1 = tk.Frame(
    root,
    bg=PANEL_COLOR,
    padx=5,
    pady=4
)

row1.pack(
    pady=2
)


make_button(
    row1,
    "Brush",
    lambda: set_tool("brush")
).pack(
    side="left",
    padx=2
)


make_button(
    row1,
    "Eraser",
    lambda: set_tool("eraser")
).pack(
    side="left",
    padx=2
)


make_button(
    row1,
    "Line",
    lambda: set_tool("line")
).pack(
    side="left",
    padx=2
)


make_button(
    row1,
    "Rectangle",
    lambda: set_tool("rectangle")
).pack(
    side="left",
    padx=2
)


make_button(
    row1,
    "Oval",
    lambda: set_tool("oval")
).pack(
    side="left",
    padx=2
)


make_button(
    row1,
    "Triangle",
    lambda: set_tool("triangle")
).pack(
    side="left",
    padx=2
)


# Row 2: Canvas Controls

row2 = tk.Frame(
    root,
    bg=PANEL_COLOR,
    padx=5,
    pady=4
)

row2.pack(
    pady=2
)


tk.Checkbutton(
    row2,
    text="Fill",
    variable=fill_var,
    bg=PANEL_COLOR,
    fg=TEXT_COLOR,
    selectcolor=BG_COLOR,
    activebackground=PANEL_COLOR,
    activeforeground=TEXT_COLOR,
    font=FONT_MAIN
).pack(
    side="left",
    padx=2
)


make_button(
    row2,
    "Undo",
    undo_action
).pack(
    side="left",
    padx=2
)


make_button(
    row2,
    "Clear",
    clear_canvas
).pack(
    side="left",
    padx=2
)


make_button(
    row2,
    "Open",
    open_image
).pack(
    side="left",
    padx=2
)


make_button(
    row2,
    "Save",
    save_image
).pack(
    side="left",
    padx=2
)


# Row 3: Colors and Brush Size

row3 = tk.Frame(
    root,
    bg=PANEL_COLOR,
    padx=4,
    pady=4
)

row3.pack(
    pady=2
)


# Color Button

color_button = make_button(
    row3,
    "Color",
    choose_color
)

color_button.pack(
    side="left",
    padx=2
)


# Quick Colors

quick_colors = [
    "black",
    "red",
    "blue",
    "green",
    "yellow",
    "purple"
]


for c in quick_colors:

    btn = tk.Button(
        row3,
        bg=c,
        activebackground=c,
        width=1,
        height=1,
        relief="raised",
        padx=4,
        command=lambda col=c: set_quick_color(col)
    )

    btn.pack(
        side="left",
        padx=1
    )


# Brush Size Label

size_label = tk.Label(
    row3,
    text=f"Size: {brush_size}",
    bg=PANEL_COLOR,
    fg=TEXT_COLOR,
    font=FONT_MAIN
)

size_label.pack(
    side="left",
    padx=(5, 2)
)


# Brush Size Slider: 1 - 100

size_slider = tk.Scale(
    row3,
    from_=1,
    to=100,
    orient="horizontal",
    command=change_brush_size,
    length=100,
    width=12,
    bg=PANEL_COLOR,
    fg=TEXT_COLOR,
    troughcolor=BUTTON_COLOR,
    activebackground=HOVER_COLOR,
    highlightthickness=0,
    font=FONT_MAIN
)

size_slider.set(brush_size)

size_slider.pack(
    side="left",
    padx=2
)


# 9. CONNECT MOUSE / TOUCH EVENTS

canvas.bind(
    "<Button-1>",
    start_drawing
)

canvas.bind(
    "<B1-Motion>",
    draw_motion
)

canvas.bind(
    "<ButtonRelease-1>",
    finish_drawing
)


# 10. RUN APPLICATION

root.mainloop()