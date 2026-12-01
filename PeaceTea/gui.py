# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# Team PeaceTea | IT-2107
# Banker's Algorithm - Deadlock Avoidance (GUI version)
#
# This file contains the Tkinter interface, including the title screen,
# How to Play, party screen, and game screen.
#
# The GUI follows our proposed design, featuring Sir Gerald as a fallen
# angel whose form changes depending on the system's state.
#
# The GUI handles user inputs and displays the results, while the
# actual calculations are handled by bankers_algorithm.py.
#
# Team PeaceTea acknowledges the use of AI as a tool to help us
# develop and integrate our proposed GUI design into Tkinter.
# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

import os
import random
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

# the Banker's Algorithm (computation only)
from bankers_algorithm import (compute_need, compute_available,
                            safety_algorithm, resource_request, vec)
from bankers_algorithm import compute_total_allocation, trace_total_allocation

# pixel art (sprites + drawing helpers)
from pixel_art import (MONSTER, MONSTER_COLORS, LOCK, LOCK_COLORS, CLOUD, CLOUD_COLORS,
                    HERO, draw_sprite, draw_pixel_text, draw_pixel_text_centered,
                    draw_ground)

# member names, colors and limits
from settings import (MEMBERS, NIGHT, PANEL, OUTLINE, CREAM, TEXT, DARK, YELLOW,
                    GREEN, PINK, BLUE, PURPLE, RED, ORANGE, GREY,
                    WINDOW, WINDOW_EDGE, INPUT_BG, ROW_STRIPE,
                    MAX_PROCESSES, MAX_RESOURCES)

root = tk.Tk()
root.title("Deadlock Monster - Banker's Algorithm Simulator")
root.geometry("1100x760")
root.minsize(1100, 760)
root.configure(bg=NIGHT)

# open the window maximized (Windows/Mac use "zoomed", Linux uses -zoomed)
try:
    root.state("zoomed")
except tk.TclError:
    root.attributes("-zoomed", True)

# Use a pixel font if it is installed (Press Start 2P from Google Fonts),
# otherwise use Courier which also looks retro.
if "Press Start 2P" in tkfont.families():
    FONT_NAME = "Press Start 2P"
    F_SMALL = (FONT_NAME, 8)
    F_NORMAL = (FONT_NAME, 9)
    F_BIG = (FONT_NAME, 12)
else:
    FONT_NAME = "Courier"
    F_SMALL = (FONT_NAME, 10, "bold")
    F_NORMAL = (FONT_NAME, 11, "bold")
    F_BIG = (FONT_NAME, 15, "bold")
F_LOG = ("Courier", 10)

# Table (Treeview) style -> dark blue rows with a gold header, like an RPG menu
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", background=INPUT_BG, fieldbackground=INPUT_BG,
                foreground=CREAM, rowheight=24, font=F_SMALL, borderwidth=0)
style.configure("Treeview.Heading", background=YELLOW, foreground=DARK,
                font=F_SMALL, relief="flat")
style.map("Treeview.Heading", background=[("active", WINDOW_EDGE)])
# the highlighted row (the step being shown) is gold
style.map("Treeview", background=[("selected", YELLOW)], foreground=[("selected", DARK)])
# the scroll bar of the quest log: gold handle on a dark track
style.configure("Log.Vertical.TScrollbar", background=YELLOW, troughcolor=INPUT_BG,
                bordercolor=OUTLINE, arrowcolor=DARK, lightcolor=YELLOW, darkcolor=YELLOW)
style.map("Log.Vertical.TScrollbar", background=[("active", WINDOW_EDGE)])

# darker shade of each button color (the bottom edge that makes buttons look 3D)
SHADES = {GREEN: "#1f9e5a", PURPLE: "#5a3fb0", BLUE: "#1f6fbf", PINK: "#b8306b",
        RED: "#a83232", ORANGE: "#b86a0c", YELLOW: "#b8901a"}

# Sir Gerald's three forms
FORM_NAMES = {"fallen": "FALLEN ANGEL", "angel": "ANGEL FORM", "devil": "DEVIL FORM"}
FORM_COLORS = {"fallen": "#d6b8ff", "angel": YELLOW, "devil": RED}

current_page = None


# black "window blinds" that open when you change screens (a retro transition)
BLINDS = 8
blinds = []
for k in range(BLINDS):
    blinds.append(tk.Frame(root, bg=OUTLINE))


def show_page(page):
    global current_page
    current_page = page
    close_dialog()
    page.tkraise()
    open_blinds(0)


def open_blinds(step):
    """Each blind gets a little thinner every 30 ms until the new screen shows."""
    total_steps = 6
    size = (1 - step / total_steps) / BLINDS
    for k in range(BLINDS):
        if size > 0:
            blinds[k].place(x=0, rely=k / BLINDS, relwidth=1, relheight=size)
            blinds[k].lift()
        else:
            blinds[k].place_forget()
    if step < total_steps:
        root.after(30, lambda: open_blinds(step + 1))


# ---------- in-game dialog box (instead of the plain Windows pop-ups) ----------
dialog = None      # the dialog box that is open right now (or None)


def show_dialog(title, message, yes_command=None, title_color=RED):
    """Shows an RPG-style message box in the middle of the window.
    With yes_command it has YES / NO buttons, otherwise just OK."""
    outer, inner = make_dialog_box(title, title_color)
    tk.Label(inner, text=message, bg=WINDOW, fg=TEXT, font=F_SMALL, wraplength=480,
            justify="center").pack(pady=(0, 16))
    buttons = tk.Frame(inner, bg=WINDOW)
    buttons.pack()
    if yes_command is None:
        pixel_button(buttons, "OK", GREEN, close_dialog, 8).pack()
    else:
        def yes():
            close_dialog()
            yes_command()
        pixel_button(buttons, "YES", RED, yes, 8).pack(side="left", padx=10)
        pixel_button(buttons, "NO", BLUE, close_dialog, 8).pack(side="left", padx=10)


def make_dialog_box(title, title_color):
    """Opens an empty RPG-style box in the middle of the window, with a title.
    Returns (the whole box, the inside where things can be added)."""
    global dialog
    close_dialog()
    outer = tk.Frame(root, bg=OUTLINE, padx=4, pady=4)
    edge = tk.Frame(outer, bg=WINDOW_EDGE, padx=3, pady=3)
    edge.pack()
    inner = tk.Frame(edge, bg=WINDOW, padx=30, pady=18)
    inner.pack()
    tk.Label(inner, text=title, bg=WINDOW, fg=title_color, font=F_BIG).pack(pady=(0, 12))
    outer.place(relx=0.5, rely=0.5, anchor="center")
    outer.lift()
    dialog = outer
    return outer, inner


def close_dialog():
    global dialog
    if dialog is not None:
        dialog.destroy()
        dialog = None


def exit_game():
    show_dialog("QUIT GAME?", "Are you sure you want to quit?", root.destroy, YELLOW)


# ---------- game-style widgets ----------

def pixel_button(parent, text, color, command, width=18):
    """A chunky 3D game button. It turns gold when the mouse is on it and
    moves down a little when you press it (like a real arcade button)."""
    border = tk.Frame(parent, bg=OUTLINE, padx=3, pady=3)
    shade = tk.Frame(border, bg=SHADES.get(color, OUTLINE))     # dark bottom edge
    shade.pack()
    label = tk.Label(shade, text=text, bg=color, fg="white", font=F_NORMAL,
                    width=width, pady=7, cursor="hand2")
    label.pack(pady=(0, 4))

    def press(event):
        label.pack_configure(pady=(4, 0))       # button goes down

    def release(event):
        label.pack_configure(pady=(0, 4))       # button comes back up
        command()

    label.bind("<Enter>", lambda e: label.config(bg=YELLOW, fg=DARK))
    label.bind("<Leave>", lambda e: label.config(bg=color, fg="white"))
    label.bind("<ButtonPress-1>", press)
    label.bind("<ButtonRelease-1>", release)
    border.label = label        # so the font can be changed later
    return border


def pixel_panel(parent, title, tag_color=PINK):
    """A classic RPG window: black outline, cream border line, blue inside,
    and a gold title. Returns (outer frame to place, inner frame to use)."""
    outer = tk.Frame(parent, bg=OUTLINE, padx=3, pady=3)
    edge = tk.Frame(outer, bg=WINDOW_EDGE, padx=2, pady=2)
    edge.pack(fill="both", expand=True)
    inner = tk.Frame(edge, bg=WINDOW, padx=12, pady=8)
    inner.pack(fill="both", expand=True)
    title_row = tk.Frame(inner, bg=WINDOW)
    title_row.pack(anchor="w", pady=(0, 8))
    tk.Label(title_row, text="■", bg=WINDOW, fg=tag_color, font=F_NORMAL).pack(side="left")
    tk.Label(title_row, text=" " + title, bg=WINDOW, fg=YELLOW, font=F_NORMAL).pack(side="left")
    body = tk.Frame(inner, bg=WINDOW)
    body.pack(fill="both", expand=True)
    return outer, body


INPUT_EDGE = "#4a5aa8"     # border of an input box (it turns red if the value is wrong)


def pixel_entry(parent):
    entry = tk.Entry(parent, width=4, justify="center", font=F_NORMAL,
                    bg=INPUT_BG, fg=CREAM, relief="flat", insertbackground=YELLOW,
                    highlightthickness=3, highlightbackground=INPUT_EDGE,
                    highlightcolor=YELLOW, selectbackground=YELLOW, selectforeground=DARK)
    entry.bind("<FocusIn>", select_all)          # Tab into the box
    entry.bind("<Button-1>", click_box)          # click on the box
    entry.bind("<FocusOut>", put_back_zero)      # leave the box
    return entry


def select_all(event):
    """Selects the whole number in the box, so typing replaces it.
    (No need to erase the 0 first.)"""
    event.widget.select_range(0, "end")
    event.widget.icursor("end")


def click_box(event):
    event.widget.focus_set()
    select_all(event)
    return "break"        # stops tkinter from un-selecting the number again


def put_back_zero(event):
    """If a box was left empty, show 0 again."""
    if event.widget.get().strip() == "":
        event.widget.insert(0, "0")


def mark_bad(entry):
    """Gives an input box a red border, so you can see which value is wrong."""
    entry.config(highlightbackground=RED, highlightcolor=RED)


def mark_good(entry):
    entry.config(highlightbackground=INPUT_EDGE, highlightcolor=YELLOW)


def pixel_spinbox(parent, **options):
    return tk.Spinbox(parent, width=5, font=F_NORMAL, bg=INPUT_BG, fg=CREAM,
                    relief="flat", buttonbackground=YELLOW, justify="center",
                    insertbackground=YELLOW, readonlybackground=INPUT_BG,
                    highlightthickness=3, highlightbackground="#4a5aa8",
                      highlightcolor=YELLOW, **options)


def small_label(parent, text, color=TEXT):
    return tk.Label(parent, text=text, bg=WINDOW, fg=color, font=F_SMALL)


# the 4 screens are stacked on top of each other; we raise the one we want
title_page = tk.Frame(root, bg=NIGHT)
howto_page = tk.Frame(root, bg=NIGHT)
party_page = tk.Frame(root, bg=NIGHT)
sim_page = tk.Frame(root, bg=NIGHT)
for page in (title_page, howto_page, party_page, sim_page):
    page.place(x=0, y=0, relwidth=1, relheight=1)


def draw_sky(canvas, width, height):
    """Night sky made of color bands (like old games) + random stars."""
    bands = ["#140a2b", "#1b1035", "#22143f", "#2a194a", "#331e57", "#3c2464"]
    band_h = height // len(bands) + 1
    for i in range(len(bands)):
        canvas.create_rectangle(0, i * band_h, width, (i + 1) * band_h,
                                fill=bands[i], outline="")
    for k in range(45):
        sx = random.randint(0, width)
        sy = random.randint(0, max(10, height - 200))
        canvas.create_rectangle(sx, sy, sx + 4, sy + 4, fill=YELLOW,
                                outline="", tags="star")


def speech_bubble(canvas, x1, y1, x2, y2, tail_x, text, tag, font=F_SMALL):
    """A speech bubble with a little tail pointing down."""
    canvas.create_rectangle(x1, y1, x2, y2, fill=OUTLINE, outline="", tags=tag)
    canvas.create_rectangle(x1 + 4, y1 + 4, x2 - 4, y2 - 4, fill=CREAM, outline="", tags=tag)
    canvas.create_rectangle(tail_x, y2, tail_x + 16, y2 + 16, fill=OUTLINE, outline="", tags=tag)
    canvas.create_text((x1 + x2) // 2, (y1 + y2) // 2, text=text, fill=DARK,
                    font=font, justify="center", tags=tag)


# ---------------------------------------------------------------------
#  PICTURES (in the "assets" folder, or as a backup next to this file)
# ---------------------------------------------------------------------
PROGRAM_FOLDER = os.path.dirname(os.path.abspath(__file__))
AVATAR_FOLDER = os.path.join(PROGRAM_FOLDER, "assets")
avatar_pictures = []    # tkinter forgets pictures that are not kept in a list


def load_picture(file_name):
    """Returns the picture, or None if the file can't be found."""
    for folder in (AVATAR_FOLDER, PROGRAM_FOLDER):
        path = os.path.join(folder, file_name)
        if os.path.exists(path):
            picture = tk.PhotoImage(file=path)
            avatar_pictures.append(picture)
            return picture
    print("Picture not found:", file_name, "- put it in", AVATAR_FOLDER)
    return None


# Sir Gerald: fallen angel for the title (normal + big), and his 3 forms for the game
gerald_title = load_picture("gerald_fallen.png")
gerald_title_big = load_picture("gerald_fallen_big.png")
gerald_forms = {
    "fallen": load_picture("gerald_fallen_small.png"),
    "angel": load_picture("gerald_angel_small.png"),
    "devil": load_picture("gerald_devil_small.png"),
}

# the party:
#   member_pictures -> the cards on the party screen (+ victory pose on hover)
#   party_side      -> side view looking at Sir Gerald (title screen, normal + big)
#   party_poses     -> small "side", "win" and "lose" poses for the soul stage
member_pictures = []
party_win_cards = []      # victory pose shown when the mouse is on a party card
party_side = []
party_side_big = []
party_poses = {"side": [], "win": [], "lose": []}
for member in MEMBERS:
    name = member[2].replace(".png", "")          # "thea.png" -> "thea"
    member_pictures.append(load_picture(member[2]))
    party_win_cards.append(load_picture(name + "_win_card.png"))
    party_side.append(load_picture(name + "_side.png"))
    party_side_big.append(load_picture(name + "_side_big.png"))
    for pose in ("side", "win", "lose"):
        party_poses[pose].append(load_picture(name + "_" + pose + "_small.png"))


def draw_gerald_picture(canvas, x, bottom_y, picture, tag, size=8):
    """Draws a Sir Gerald picture standing at (x, bottom_y).
    If the picture is missing, it draws the old pixel monster instead."""
    if picture is not None:
        canvas.create_image(x, bottom_y, image=picture, anchor="s", tags=tag)
    else:
        draw_sprite(canvas, x - 8 * size, bottom_y - 20 * size, MONSTER, size,
                    MONSTER_COLORS, tag)


# ---------------------------------------------------------------------
#  TITLE SCREEN
#  It is redrawn every time the window changes size, so it always fills
#  the screen. The layout is designed for 1100 x 760 and then made bigger
#  by "zoom" (up to 1.6 times) on bigger screens. After drawing:
#    "middle" things are moved to the center of the window
#    "on_ground" things (Sir Gerald, the party, footer) move down to the grass
# ---------------------------------------------------------------------
title_canvas = tk.Canvas(title_page, bg=NIGHT, highlightthickness=0)
title_canvas.pack(fill="both", expand=True)

# the buttons are made only once; the redraw just puts them back in place
start_button = pixel_button(title_canvas, "\u25B6 START", GREEN, lambda: show_page(sim_page), 20)
howto_button = pixel_button(title_canvas, "HOW TO PLAY", ORANGE, lambda: open_how_to_play(), 20)
party_button = pixel_button(title_canvas, "PARTY MEMBERS", PURPLE, lambda: show_page(party_page), 20)
quit_button = pixel_button(title_canvas, "QUIT", BLUE, exit_game, 20)


def zoomed_font(font, zoom):
    """Returns the same font, but bigger: ("Courier", 10) -> ("Courier", 15)."""
    return (font[0], round(font[1] * zoom)) + tuple(font[2:])


def draw_title_screen(event=None):
    w = max(title_canvas.winfo_width(), 1100)
    h = max(title_canvas.winfo_height(), 760)
    zoom = min(w / 1100, h / 760, 1.6)       # 1 = normal size, 1.6 = biggest
    big = zoom >= 1.3                         # use the big pictures?
    title_canvas.delete("all")

    def z(value):
        """A position or size from the 1100 x 760 design, made bigger by zoom."""
        return int(value * zoom)

    # background that fills the whole window
    draw_sky(title_canvas, w, h)
    draw_sprite(title_canvas, w * 0.08, 70, CLOUD, round(8 * zoom), CLOUD_COLORS, "cloud")
    draw_sprite(title_canvas, w * 0.75, 60, CLOUD, round(7 * zoom), CLOUD_COLORS, "cloud")
    draw_sprite(title_canvas, w * 0.55, z(300), CLOUD, round(5 * zoom), CLOUD_COLORS, "cloud")
    draw_ground(title_canvas, w, h - z(120), z(120))

    # title, lock and subtitle ribbon
    draw_sprite(title_canvas, z(550) - round(6 * zoom) * 11 // 2, z(25), LOCK,
                round(6 * zoom), LOCK_COLORS, "middle")
    draw_pixel_text_centered(title_canvas, z(550), z(110), "DEADLOCK", round(10 * zoom),
                            "#d6b8ff", "middle")
    draw_pixel_text_centered(title_canvas, z(550), z(180), "MONSTER", round(10 * zoom),
                            PINK, "middle")
    title_canvas.create_rectangle(z(225), z(252), z(875), z(290), fill=OUTLINE, outline="",
                                tags="middle")
    title_canvas.create_rectangle(z(229), z(256), z(871), z(286), fill=YELLOW, outline="",
                                tags="middle")
    title_canvas.create_text(z(550), z(271), text="SAVE SIR GERALD WITH THE BANKER'S ALGORITHM",
                            fill=DARK, font=zoomed_font(F_NORMAL, zoom), tags="middle")

    # menu buttons (bigger font on bigger screens)
    menu = [(start_button, 345), (howto_button, 403), (party_button, 461), (quit_button, 519)]
    for button, y in menu:
        button.label.config(font=zoomed_font(F_NORMAL, zoom))
        title_canvas.create_window(z(550), z(y), window=button, tags="middle")
    title_canvas.create_text(z(550), z(578), text="- PRESS ENTER TO START -", fill=TEXT,
                            font=zoomed_font(F_NORMAL, zoom), tags=("blink", "middle"))

    # Sir Gerald, the fallen angel, on the left
    picture = gerald_title_big if big else gerald_title
    draw_gerald_picture(title_canvas, z(170), z(640), picture, ("monster", "on_ground", "left"))
    speech_bubble(title_canvas, z(30), z(300), z(290), z(372), z(160),
                "HELP ME... FIND A\nSAFE SEQUENCE OR I\nFALL FOREVER!", ("on_ground", "left"),
                zoomed_font(F_SMALL, zoom))

    # the party on the right, looking at Sir Gerald
    pictures = party_side_big if big else party_side
    for k in range(len(pictures)):
        if pictures[k] is not None:
            title_canvas.create_image(z(770 + k * 68), z(640), image=pictures[k],
                                    anchor="s", tags=("party", "on_ground", "right"))
    speech_bubble(title_canvas, z(760), z(405), z(1050), z(465), z(890),
                "WE'LL SAVE YOU,\nSIR GERALD!", ("on_ground", "right"),
                zoomed_font(F_SMALL, zoom))

    title_canvas.create_text(z(550), z(715), text="PT 101 - PLATFORM TECHNOLOGIES  |  FINAL PROJECT",
                            fill=TEXT, font=zoomed_font(F_SMALL, zoom), tags="on_ground")

    # move everything to the center of the window / down to the grass
    move_x = (w - z(1100)) // 2
    title_canvas.move("middle", move_x, (h - z(760)) // 3)
    title_canvas.move("on_ground", move_x, h - z(760))
    # on wide screens, Sir Gerald and the party stand further apart
    title_canvas.move("left", -move_x // 2, 0)
    title_canvas.move("right", move_x // 2, 0)


title_canvas.bind("<Configure>", draw_title_screen)


# ---------------------------------------------------------------------
#  HOW TO PLAY SCREEN (4 pages, like the tutorial of an old game)
#  Each page is a title + a list of (text, color) lines.
# ---------------------------------------------------------------------
HOW_TO_PLAY_PAGES = [
    ("THE STORY", [
        ("Sir Gerald was once a mighty angel...", YELLOW),
        ("but a DEADLOCK curse made him fall.", TEXT),
        ("Now he is a FALLEN ANGEL: half light, half darkness.", TEXT),
        ("", TEXT),
        ("Only a SAFE STATE can save him! Your party must use the", TEXT),
        ("Banker's Algorithm to find an order in which EVERY process", TEXT),
        ("can finish. Each finished process gives him 1 block of LIGHT.", TEXT),
    ]),
    ("CONTROLS", [
        ("1  SETUP", YELLOW),
        ("   Choose the number of processes and resource types, then", TEXT),
        ("   press CREATE INPUT TABLES (or LOAD SAMPLE to pick a result).", TEXT),
        ("   Click a box (or press TAB) and just type: the 0 is replaced.", "#d6b8ff"),
        ("2  TOTAL RESOURCES - how many of each resource there are", YELLOW),
        ("3  ALLOCATION - how many each process is holding right now", YELLOW),
        ("4  MAX - the most each process may ever need", YELLOW),
        ("   Then press RUN SAFETY ALGORITHM! (or STEP-BY-STEP, then", GREEN),
        ("   NEXT STEP to go through it one check at a time)", GREEN),
        ("5  RESOURCE REQUEST (optional)", YELLOW),
        ("   Pick a process, type what it asks for, press CHECK REQUEST.", TEXT),
        ("WATCH: the SOUL STAGE, the SCOREBOARD and the QUEST LOG.", TEXT),
        ("KEYS:  ENTER = start / run   ESC = home   LEFT / RIGHT = pages", "#d6b8ff"),
    ]),
    ("THE SAFETY ALGORITHM", [
        ("NEED = MAX - ALLOCATION  (what each process still needs)", YELLOW),
        ("AVAILABLE = the resources that are free right now", YELLOW),
        ("", TEXT),
        ("1. Start with WORK = AVAILABLE. No process is finished yet.", TEXT),
        ("2. Look for a process that is not finished yet and whose", TEXT),
        ("   NEED fits in WORK (every number is the same or smaller).", TEXT),
        ("   Example: NEED (1, 2, 2) fits in WORK (3, 3, 2).", "#d6b8ff"),
        ("3. That process can finish, so it gives back what it holds:", TEXT),
        ("   add its ALLOCATION to WORK, and mark it Finish = True.", TEXT),
        ("4. Go back to step 2. Stop when no other process can finish.", TEXT),
        ("", TEXT),
        ("Every process finished -> SAFE STATE (Sir Gerald: ANGEL)", GREEN),
        ("   The order they finished in is the SAFE SEQUENCE.", GREEN),
        ("A process is stuck     -> UNSAFE STATE (Sir Gerald: DEVIL)", RED),
        ("   Deadlock is possible.", RED),
    ]),
    ("RESOURCE REQUEST", [
        ("A process Pi asks for more resources (its REQUEST):", YELLOW),
        ("", TEXT),
        ("1. REQUEST <= NEED ?        NO -> DENIED", TEXT),
        ("   (it asked for more than its maximum claim)", "#d6b8ff"),
        ("2. REQUEST <= AVAILABLE ?   NO -> WAIT", TEXT),
        ("   (there are not enough free resources right now)", "#d6b8ff"),
        ("3. Pretend to give it (the TENTATIVE STATE):", TEXT),
        ("   AVAILABLE - REQUEST, ALLOCATION + REQUEST, NEED - REQUEST", TEXT),
        ("4. Run the SAFETY ALGORITHM on the tentative state", TEXT),
        ("", TEXT),
        ("   SAFE   -> GRANT the request", GREEN),
        ("   UNSAFE -> WAIT and undo it, because granting it", RED),
        ("             would turn Sir Gerald into a DEVIL!", RED),
    ]),
]

howto_canvas = tk.Canvas(howto_page, bg=NIGHT, highlightthickness=0)
howto_canvas.pack(fill="both", expand=True)
howto_page_number = 0

prev_button = pixel_button(howto_canvas, "◀ PREV", PURPLE, lambda: turn_page(-1), 10)
next_button = pixel_button(howto_canvas, "NEXT ▶", GREEN, lambda: turn_page(1), 10)
howto_back_button = pixel_button(howto_canvas, "HOME", BLUE, lambda: show_page(title_page), 10)


def open_how_to_play():
    global howto_page_number
    howto_page_number = 0
    draw_howto_screen()
    show_page(howto_page)


def turn_page(step):
    """Goes to the next (+1) or previous (-1) page, if there is one."""
    global howto_page_number
    new_page = howto_page_number + step
    if 0 <= new_page < len(HOW_TO_PLAY_PAGES):
        howto_page_number = new_page
        draw_howto_screen()


def draw_howto_screen(event=None):
    w = max(howto_canvas.winfo_width(), 1100)
    h = max(howto_canvas.winfo_height(), 760)
    howto_canvas.delete("all")
    draw_sky(howto_canvas, w, h)
    draw_ground(howto_canvas, w, h - 50, 50)
    draw_pixel_text_centered(howto_canvas, 550, 22, "HOW TO PLAY", 7, YELLOW, "middle")

    # the dialog box (same style as an RPG window)
    howto_canvas.create_rectangle(80, 75, 1020, 615, fill=OUTLINE, outline="", tags="middle")
    howto_canvas.create_rectangle(83, 78, 1017, 612, fill=WINDOW_EDGE, outline="", tags="middle")
    howto_canvas.create_rectangle(86, 81, 1014, 609, fill=WINDOW, outline="", tags="middle")

    title, lines = HOW_TO_PLAY_PAGES[howto_page_number]
    howto_canvas.create_text(115, 112, text="■ " + title, fill=YELLOW, font=F_BIG,
                            anchor="w", tags="middle")
    howto_canvas.create_text(985, 112, text="PAGE %d / %d" % (howto_page_number + 1,
                                                                len(HOW_TO_PLAY_PAGES)),
                            fill=TEXT, font=F_SMALL, anchor="e", tags="middle")
    y = 150
    for text, color in lines:
        howto_canvas.create_text(120, y, text=text, fill=color, font=F_SMALL,
                                anchor="nw", tags="middle")
        y = y + 30

    # page 1 also shows Sir Gerald's 3 forms
    if howto_page_number == 0:
        draw_gerald_picture(howto_canvas, 260, 565, gerald_forms["angel"], "middle", 5)
        draw_gerald_picture(howto_canvas, 550, 565, gerald_forms["fallen"], "middle", 5)
        draw_gerald_picture(howto_canvas, 840, 565, gerald_forms["devil"], "middle", 5)
        howto_canvas.create_text(405, 470, text="◀ SAFE", fill=GREEN, font=F_NORMAL,
                                tags="middle")
        howto_canvas.create_text(695, 470, text="UNSAFE ▶", fill=RED, font=F_NORMAL,
                            tags="middle")
        howto_canvas.create_text(260, 588, text="ANGEL FORM", fill=YELLOW, font=F_SMALL,
                                tags="middle")
        howto_canvas.create_text(550, 588, text="FALLEN ANGEL (NOW)", fill="#d6b8ff",
                                font=F_SMALL, tags="middle")
        howto_canvas.create_text(840, 588, text="DEVIL FORM", fill=RED, font=F_SMALL,
                                tags="middle")

    # buttons under the box
    if howto_page_number > 0:                                  # no PREV on page 1
        howto_canvas.create_window(330, 655, window=prev_button, tags="middle")
    howto_canvas.create_window(550, 655, window=howto_back_button, tags="middle")
    if howto_page_number < len(HOW_TO_PLAY_PAGES) - 1:         # no NEXT on the last page
        howto_canvas.create_window(770, 655, window=next_button, tags="middle")

    howto_canvas.move("middle", (w - 1100) // 2, (h - 760) // 3)


howto_canvas.bind("<Configure>", draw_howto_screen)


# ---------------------------------------------------------------------
#  PARTY MEMBERS SCREEN  (also redrawn when the window changes size)
# ---------------------------------------------------------------------
party_canvas = tk.Canvas(party_page, bg=NIGHT, highlightthickness=0)
party_canvas.pack(fill="both", expand=True)

back_button = pixel_button(party_canvas, "\u25C0 HOME", PURPLE, lambda: show_page(title_page), 14)
card_pictures = []        # the picture on each card (so hovering can change it)


def show_card_pose(k, cheering):
    """Mouse on a card -> victory pose. Mouse leaves -> normal picture."""
    if cheering and party_win_cards[k] is not None:
        party_canvas.itemconfig(card_pictures[k], image=party_win_cards[k])
    elif member_pictures[k] is not None:
        party_canvas.itemconfig(card_pictures[k], image=member_pictures[k])


def draw_party_screen(event=None):
    w = max(party_canvas.winfo_width(), 1100)
    h = max(party_canvas.winfo_height(), 760)
    party_canvas.delete("all")
    card_pictures.clear()
    draw_sky(party_canvas, w, h)
    draw_ground(party_canvas, w, h - 100, 100)
    draw_pixel_text_centered(party_canvas, 550, 40, "PARTY", 9, YELLOW, "middle")

    # one character card per member, side by side (like a character select)
    for k in range(len(MEMBERS)):
        name, game_class, picture_file, color = MEMBERS[k]
        picture = member_pictures[k]
        left = 45 + k * 205
        top = 110
        card = ("middle", "card%d" % k)
        # RPG window: black outline, cream border, member color on top, blue below
        party_canvas.create_rectangle(left, top, left + 196, top + 450, fill=OUTLINE,
                                    outline="", tags=card)
        party_canvas.create_rectangle(left + 3, top + 3, left + 193, top + 447,
                                    fill=WINDOW_EDGE, outline="", tags=card)
        party_canvas.create_rectangle(left + 7, top + 7, left + 189, top + 267, fill=color,
                                    outline="", tags=card)
        party_canvas.create_rectangle(left + 6, top + 270, left + 190, top + 444, fill=WINDOW,
                                    outline="", tags=card)

        # avatar picture 182 x 260 (if the file is missing, draw a pixel hero instead)
        if picture is not None:
            card_pictures.append(party_canvas.create_image(left + 98, top + 267, image=picture,
                                                        anchor="s", tags=card))
        else:
            card_pictures.append(None)
            hero_colors = {"K": OUTLINE, "H": "#5a3a1a", "S": "#ffcc99", "C": color}
            draw_sprite(party_canvas, left + 58, top + 60, HERO, 10, hero_colors, card)
            party_canvas.create_text(left + 98, top + 205, text="missing:\n" + picture_file,
                                fill=DARK, font=F_SMALL, justify="center", tags=card)

        party_canvas.create_text(left + 98, top + 298, text=name, fill=TEXT, font=F_BIG,
                                tags=card)
        party_canvas.create_text(left + 98, top + 335, text="CLASS:", fill=color, font=F_SMALL,
                                tags=card)
        party_canvas.create_text(left + 98, top + 368, text=game_class, fill=YELLOW,
                                font=F_SMALL, width=165, justify="center", tags=card)
        party_canvas.create_text(left + 98, top + 421, text="LV 99", fill=GREEN, font=F_SMALL,
                                tags=card)

        # mouse on the card -> victory pose (k=k keeps the right card number)
        if picture is not None:
            party_canvas.tag_bind("card%d" % k, "<Enter>", lambda e, k=k: show_card_pose(k, True))
            party_canvas.tag_bind("card%d" % k, "<Leave>", lambda e, k=k: show_card_pose(k, False))

    party_canvas.create_text(550, 585, text="PUT THE MOUSE ON A CARD TO CHEER!",
                            fill="#d6b8ff", font=F_SMALL, tags="middle")
    party_canvas.create_window(550, 630, window=back_button, tags="middle")

    # move everything to the center of the window
    party_canvas.move("middle", (w - 1100) // 2, (h - 760) // 3)


party_canvas.bind("<Configure>", draw_party_screen)


# ---------------------------------------------------------------------
#  GAME SCREEN  (scrollable, because the tables can get big)
# ---------------------------------------------------------------------

# top bar (the game HUD) with a cream line under it
hud = tk.Frame(sim_page, bg=OUTLINE)
hud.pack(fill="x")
tk.Frame(sim_page, bg=WINDOW_EDGE, height=3).pack(fill="x")
pixel_button(hud, "◀ HOME", PURPLE, lambda: show_page(title_page), 9).pack(side="left", padx=6, pady=6)
pixel_button(hud, "HOW TO PLAY", ORANGE, lambda: open_how_to_play(), 12).pack(side="left", padx=6, pady=6)
tk.Label(hud, text="STAGE 1: BANKER'S ALGORITHM", bg=OUTLINE, fg=YELLOW,
        font=F_NORMAL).pack(side="left", padx=20)
hud_status = tk.Label(hud, text="SIR GERALD: FALLEN ANGEL", bg=OUTLINE,
                    fg=FORM_COLORS["fallen"], font=F_SMALL)
hud_status.pack(side="right", padx=15)

# canvas + scrollbar = scrollable area
scroll_canvas = tk.Canvas(sim_page, bg=NIGHT, highlightthickness=0)
scrollbar = tk.Scrollbar(sim_page, orient="vertical", command=scroll_canvas.yview)
scroll_canvas.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side="right", fill="y")
scroll_canvas.pack(side="left", fill="both", expand=True)

content = tk.Frame(scroll_canvas, bg=NIGHT)      # everything goes in here
content_id = scroll_canvas.create_window((0, 0), window=content, anchor="nw")
# update the scroll area when the content grows, keep content as wide as the window
content.bind("<Configure>", lambda e: scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all")))
scroll_canvas.bind("<Configure>", lambda e: scroll_canvas.itemconfig(content_id, width=e.width))


def on_mouse_wheel(event):
    if current_page != sim_page:
        return
    if event.num == 4:            # Linux scroll up
        scroll_canvas.yview_scroll(-1, "units")
    elif event.num == 5:          # Linux scroll down
        scroll_canvas.yview_scroll(1, "units")
    else:                         # Windows / Mac
        scroll_canvas.yview_scroll(int(-event.delta / 120), "units")


root.bind_all("<MouseWheel>", on_mouse_wheel)
root.bind_all("<Button-4>", on_mouse_wheel)
root.bind_all("<Button-5>", on_mouse_wheel)

# ----- [1] setup -----
box1, setup_body = pixel_panel(content, "1 - SETUP")
box1.pack(fill="x", padx=10, pady=(10, 5))
small_label(setup_body, "PROCESSES").grid(row=0, column=0, padx=4)
process_spin = pixel_spinbox(setup_body, from_=1, to=MAX_PROCESSES)
process_spin.grid(row=0, column=1, padx=4)
small_label(setup_body, "RESOURCES").grid(row=0, column=2, padx=(14, 4))
resource_spin = pixel_spinbox(setup_body, from_=1, to=MAX_RESOURCES)
resource_spin.grid(row=0, column=3, padx=4)
# start with 3 processes and 3 resource types
process_spin.delete(0, "end")
process_spin.insert(0, "3")
resource_spin.delete(0, "end")
resource_spin.insert(0, "3")

# ----- [2] total resources -----
box2, total_frame = pixel_panel(content, "2 - TOTAL RESOURCES", BLUE)
box2.pack(fill="x", padx=10, pady=5)

# ----- [3] allocation  and  [4] max -----
row2 = tk.Frame(content, bg=NIGHT)
row2.pack(fill="x", padx=10, pady=5)
box3, alloc_frame = pixel_panel(row2, "3 - ALLOCATION MATRIX", GREEN)
box3.pack(side="left", fill="both", expand=True, padx=(0, 5))
box4, max_frame = pixel_panel(row2, "4 - MAX MATRIX", ORANGE)
box4.pack(side="left", fill="both", expand=True, padx=(5, 0))

# ----- main action buttons -----
action_row = tk.Frame(content, bg=NIGHT)
action_row.pack(pady=8)

# ----- [5] optional resource request -----
box5, request_body = pixel_panel(content, "5 - RESOURCE REQUEST (OPTIONAL)", PURPLE)
box5.pack(fill="x", padx=10, pady=5)
small_label(request_body, "PROCESS").pack(side="left", padx=4)
request_process = pixel_spinbox(request_body, values=("P0",), state="readonly")
request_process.pack(side="left", padx=4)
small_label(request_body, "   REQUEST").pack(side="left", padx=4)
request_frame = tk.Frame(request_body, bg=WINDOW)
request_frame.pack(side="left", padx=4)

# ----- RESULTS: the soul stage (Sir Gerald + the party) -----
box6, stage_body = pixel_panel(content, "SOUL STAGE", YELLOW)
box6.pack(fill="x", padx=10, pady=5)
STAGE_W = 1040
STAGE_H = 300
stage = tk.Canvas(stage_body, width=STAGE_W, height=STAGE_H, bg="#140a2b",
                highlightthickness=0)
stage.pack()
stage_controls = tk.Frame(stage_body, bg=WINDOW)
stage_controls.pack(pady=(8, 0))
step_label = tk.Label(stage_controls, text="", bg=WINDOW, fg="#d6b8ff", font=F_SMALL)

# ----- RESULTS: tables -----
box7, tables_body = pixel_panel(content, "SCOREBOARD", BLUE)
box7.pack(fill="x", padx=10, pady=5)
tables_grid = tk.Frame(tables_body, bg=WINDOW)
tables_grid.pack()


def make_table(row, column, title, rowspan=1):
    """A titled table placed in the scoreboard grid."""
    box = tk.Frame(tables_grid, bg=WINDOW)
    box.grid(row=row, column=column, rowspan=rowspan, padx=15, pady=5, sticky="n")
    title_label = tk.Label(box, text=title, bg=WINDOW, fg=YELLOW, font=F_SMALL)
    title_label.pack(pady=(0, 4))
    table = ttk.Treeview(box, show="headings", height=4)
    table.tag_configure("stripe", background=ROW_STRIPE)
    table.pack()
    return table, title_label


available_table, available_title = make_table(0, 0, "AVAILABLE")
need_table, need_title = make_table(1, 0, "NEED = MAX - ALLOCATION")
work_table, work_title = make_table(0, 1, "WORK / FINISH", rowspan=2)
# TOTAL ALLOCATED goes on top, so the tables above move down one row
total_allocated_table, total_allocated_title = make_table(0, 0, "TOTAL ALLOCATED")
available_table.master.grid_configure(row=1)
need_table.master.grid_configure(row=2)
work_table.master.grid_configure(rowspan=3)

# ----- RESULTS: quest log (step-by-step trace) -----
box8, log_body = pixel_panel(content, "QUEST LOG (STEP-BY-STEP TRACE)", GREEN)
box8.pack(fill="x", padx=10, pady=(5, 15))
quest_log = tk.Text(log_body, height=20, font=F_LOG, bg="#0b0618", fg="#c8ffd8",
                    wrap="none", relief="flat", padx=8, pady=6)
quest_log.pack(fill="x")
log_scrollbar = ttk.Scrollbar(log_body, orient="vertical", style="Log.Vertical.TScrollbar")
quest_log.config(yscrollcommand=log_scrollbar.set)
log_scrollbar.config(command=quest_log.yview)
log_scrollbar.pack(side="right", fill="y", before=quest_log)   # the scroll tab on the right
quest_log.tag_configure("yes", foreground=GREEN)
quest_log.tag_configure("no", foreground=RED)
quest_log.tag_configure("title", foreground=YELLOW)
quest_log.tag_configure("current", background=YELLOW, foreground=DARK)   # line being shown


def on_log_wheel(event):
    """Mouse wheel over the quest log scrolls the LOG (3 lines at a time).
    When the log is already at its top or bottom, the page scrolls instead."""
    if event.num == 4:                      # Linux scroll up
        direction = -1
    elif event.num == 5:                    # Linux scroll down
        direction = 1
    else:                                   # Windows / Mac
        direction = -1 if event.delta > 0 else 1
    top, bottom = quest_log.yview()
    if (direction < 0 and top <= 0.0) or (direction > 0 and bottom >= 1.0):
        return                              # nothing left in the log: let the page scroll
    quest_log.yview_scroll(direction * 3, "units")
    return "break"                          # the page does not scroll too


quest_log.bind("<MouseWheel>", on_log_wheel)
quest_log.bind("<Button-4>", on_log_wheel)
quest_log.bind("<Button-5>", on_log_wheel)


# ---------------------------------------------------------------------
#  Input tables (lists of Entry boxes)
# ---------------------------------------------------------------------
total_entries = []        # 1 row of entries
alloc_entries = []        # n rows x m entries
max_entries = []          # n rows x m entries
request_entries = []      # 1 row of entries


def clear_frame(frame):
    for widget in frame.winfo_children():
        widget.destroy()


def build_grid(frame, n, m, with_process_names):
    """Creates an n x m grid of Entry boxes with R0, R1, ... on top."""
    clear_frame(frame)
    for j in range(m):
        small_label(frame, "R" + str(j), YELLOW).grid(row=0, column=j + 1)
    grid = []
    for i in range(n):
        if with_process_names:
            small_label(frame, "P" + str(i)).grid(row=i + 1, column=0, padx=6)
        row = []
        for j in range(m):
            e = pixel_entry(frame)
            e.insert(0, "0")
            e.grid(row=i + 1, column=j + 1, padx=3, pady=3)
            row.append(e)
        grid.append(row)
    return grid


def create_input_tables():
    global total_entries, alloc_entries, max_entries, request_entries
    try:
        n = int(process_spin.get())
        m = int(resource_spin.get())
    except ValueError:
        show_dialog("OOPS!", "Processes and resources must be whole numbers.")
        return
    if n < 1 or n > MAX_PROCESSES or m < 1 or m > MAX_RESOURCES:
        show_dialog("OOPS!", "Use 1 to %d processes and 1 to %d resource types."
                    % (MAX_PROCESSES, MAX_RESOURCES))
        return

    total_entries = build_grid(total_frame, 1, m, False)[0]
    alloc_entries = build_grid(alloc_frame, n, m, True)
    max_entries = build_grid(max_frame, n, m, True)
    request_entries = build_grid(request_frame, 1, m, False)[0]

    names = []
    for i in range(n):
        names.append("P" + str(i))
    request_process.config(values=names)
    clear_output()


def read_number(entry, where):
    """Reads one Entry box. Must be a whole number >= 0 (an empty box counts as 0)."""
    text = entry.get().strip()
    if text == "":
        return 0
    if not text.isdigit():
        mark_bad(entry)
        raise ValueError(where + " must be a whole number 0 or higher (you typed '" + text + "').")
    return int(text)


def read_inputs():
    """Reads all tables, checks them, and returns total, allocation, max."""
    if len(total_entries) == 0:
        raise ValueError("Press CREATE INPUT TABLES first.")

    # start with every border normal again
    for entry in total_entries + request_entries:
        mark_good(entry)
    for row in alloc_entries + max_entries:
        for entry in row:
            mark_good(entry)

    n = len(alloc_entries)
    m = len(total_entries)

    total = []
    for j in range(m):
        total.append(read_number(total_entries[j], "Total R%d" % j))

    allocation = []
    max_matrix = []
    for i in range(n):
        a_row = []
        m_row = []
        for j in range(m):
            a_row.append(read_number(alloc_entries[i][j], "Allocation P%d R%d" % (i, j)))
            m_row.append(read_number(max_entries[i][j], "Max P%d R%d" % (i, j)))
        allocation.append(a_row)
        max_matrix.append(m_row)

    # validation rules
    for i in range(n):
        for j in range(m):
            if allocation[i][j] > max_matrix[i][j]:
                mark_bad(alloc_entries[i][j])
                mark_bad(max_entries[i][j])
                raise ValueError("P%d R%d: Allocation (%d) cannot be bigger than Max (%d)."
                                % (i, j, allocation[i][j], max_matrix[i][j]))
            if max_matrix[i][j] > total[j]:
                mark_bad(max_entries[i][j])
                mark_bad(total_entries[j])
                raise ValueError("P%d R%d: Max (%d) cannot be bigger than Total (%d)."
                                % (i, j, max_matrix[i][j], total[j]))

    available = compute_available(total, allocation)
    for j in range(m):
        if available[j] < 0:
            mark_bad(total_entries[j])
            for i in range(n):
                mark_bad(alloc_entries[i][j])
            raise ValueError("R%d: total allocated is more than the Total (%d)." % (j, total[j]))

    return total, allocation, max_matrix


# ---------------------------------------------------------------------
#  Scoreboard tables + quest log
# ---------------------------------------------------------------------
def fill_table(table, headings, rows):
    table.delete(*table.get_children())
    table["columns"] = headings
    table.column("#0", width=0, stretch=False)       # hide the empty first column
    for h in headings:
        table.heading(h, text=h)
        if h == "Work":
            table.column(h, width=180, anchor="center", stretch=False)
        elif h == "Process" or h == "Finish":
            table.column(h, width=100, anchor="center", stretch=False)
        else:
            table.column(h, width=72, anchor="center", stretch=False)
    table["displaycolumns"] = headings               # makes the table shrink to fit
    table.config(height=max(1, len(rows)))
    for k in range(len(rows)):
        if k % 2 == 1:
            table.insert("", "end", values=rows[k], tags=("stripe",))
        else:
            table.insert("", "end", values=rows[k])


def show_tables(need, available, work_rows, label):
    """label is '' for the normal state or ' (TENTATIVE)' for a request."""
    m = len(available)
    r_names = []
    for j in range(m):
        r_names.append("R" + str(j))

    need_rows = []
    for i in range(len(need)):
        need_rows.append(["P" + str(i)] + need[i])

    fill_table(available_table, r_names, [available])
    fill_table(need_table, ["Process"] + r_names, need_rows)
    fill_table(work_table, ["Step", "Process", "Work", "Finish"], work_rows)
    available_title.config(text="AVAILABLE" + label)
    need_title.config(text="NEED = MAX - ALLOCATION" + label)
    work_title.config(text="WORK / FINISH" + label)


def show_total_allocated(total_allocated, label):
    """Fills the TOTAL ALLOCATED table (column sums of Allocation).
    label is '' for the normal state or ' (TENTATIVE)' for a request."""
    r_names = []
    for j in range(len(total_allocated)):
        r_names.append("R" + str(j))
    fill_table(total_allocated_table, r_names, [total_allocated])
    total_allocated_title.config(text="TOTAL ALLOCATED" + label)


def matrix_text(title, matrix, m):
    """Builds a text table like:   P0    0     1     0"""
    lines = [title]
    header = "        "
    for j in range(m):
        header = header + "R%-5d" % j
    lines.append(header)
    for i in range(len(matrix)):
        line = "  P%-4d " % i
        for x in matrix[i]:
            line = line + "%-6d" % x
        lines.append(line)
    lines.append("")
    return lines


def write_log(lines):
    """Writes the trace in the quest log with colors for YES / NO lines."""
    quest_log.delete("1.0", "end")
    for line in lines:
        if "?  YES" in line:
            quest_log.insert("end", line + "\n", "yes")
        elif "?  NO" in line:
            quest_log.insert("end", line + "\n", "no")
        elif line.startswith("RESULT") or line.startswith("DECISION") or line.startswith("====="):
            quest_log.insert("end", line + "\n", "title")
        else:
            quest_log.insert("end", line + "\n")


def state_log(total, allocation, max_matrix, need, available):
    """The first part of the log: all the input and computed matrices."""
    m = len(total)
    lines = ["===== INPUT AND COMPUTED STATE =====", "",
            "Total      = " + vec(total), ""]
    lines = lines + matrix_text("ALLOCATION", allocation, m)
    lines = lines + matrix_text("MAX", max_matrix, m)
    lines = lines + matrix_text("NEED = MAX - ALLOCATION", need, m)
    lines = lines + trace_total_allocation(total, allocation)
    lines.append("Total Allocated = column sums of Allocation = " + vec(compute_total_allocation(allocation)))
    lines.append("Available  = Total - column sums of Allocation = " + vec(available))
    lines.append("")
    return lines


# ---------------------------------------------------------------------
#  SOUL STAGE ANIMATION
#  Sir Gerald has 1 LIGHT block per process. Each process that can finish
#  (in safe-sequence order) gives him 1 block of light.
#    all processes finish -> SAFE   -> ANGEL form
#    some can never finish -> UNSAFE -> DEVIL form
# ---------------------------------------------------------------------
pending_timers = []      # so we can cancel an old animation if you click again
monster_up = True        # for the bobbing animation
GERALD_X = 135           # where Sir Gerald stands on the stage
TEXT_X = 260             # where the messages start


def cancel_animation():
    for timer in pending_timers:
        root.after_cancel(timer)
    pending_timers.clear()


def draw_light(total_blocks, filled):
    """Sir Gerald's LIGHT meter: one block per process, gold = filled."""
    stage.delete("light")
    stage.create_text(20, 16, text="SIR GERALD'S LIGHT", fill=TEXT, font=F_SMALL,
                    anchor="w", tags="light")
    block = min(18, 200 // total_blocks)
    for k in range(total_blocks):
        x = 20 + k * (block + 3)
        color = YELLOW if k < filled else "#2a2350"
        stage.create_rectangle(x, 28, x + block, 42, fill=color,
                            outline=OUTLINE, width=2, tags="light")


def draw_gerald(form):
    """Draws Sir Gerald in one of his forms: 'fallen', 'angel' or 'devil'."""
    stage.delete("gerald")
    stage.delete("form")
    ground = STAGE_H - 40
    if form == "angel":
        # golden sparkles of light around him
        for k in range(12):
            x = GERALD_X + random.randint(-95, 95)
            y = random.randint(60, ground - 10)
            draw_sparkle(x, y, YELLOW, "gerald")
    if form == "devil":
        # red embers around him
        for k in range(14):
            x = GERALD_X + random.randint(-95, 95)
            y = random.randint(60, ground - 10)
            stage.create_rectangle(x, y, x + 6, y + 6, fill=RED, outline="", tags="gerald")
    draw_gerald_picture(stage, GERALD_X, ground, gerald_forms[form], "gerald", 6)
    stage.create_text(GERALD_X, STAGE_H - 14, text=FORM_NAMES[form],
                    fill=FORM_COLORS[form], font=F_SMALL, tags="form")
    hud_status.config(text="SIR GERALD: " + FORM_NAMES[form], fg=FORM_COLORS[form])


def draw_stage_party(pose):
    """The party stands on the right side of the stage, looking at Sir Gerald.
    pose is "side" (normal), "win" (happy) or "lose" (sad)."""
    stage.delete("party")
    pictures = party_poses[pose]
    for k in range(len(pictures)):
        if pictures[k] is not None:
            stage.create_image(805 + k * 50, STAGE_H - 40, image=pictures[k],
                            anchor="s", tags="party")


def draw_token(slot, name, color):
    """A process 'token' in the sequence row (slot 0, 1, 2 ...)."""
    x = TEXT_X + slot * 72
    y = 115
    stage.create_rectangle(x, y, x + 52, y + 36, fill=OUTLINE, outline="", tags="token")
    stage.create_rectangle(x + 3, y + 3, x + 49, y + 33, fill=color, outline="", tags="token")
    stage.create_text(x + 26, y + 18, text=name, fill=DARK, font=F_NORMAL, tags="token")
    if slot > 0:   # little arrow from the previous token
        stage.create_text(x - 10, y + 18, text="▶", fill=YELLOW, font=F_SMALL, tags="token")


def draw_sparkle(x, y, color, tag):
    """A small pixel sparkle shaped like a plus sign (+)."""
    for dx, dy in ((0, 0), (-4, 0), (4, 0), (0, -4), (0, 4)):
        stage.create_rectangle(x + dx, y + dy, x + dx + 4, y + dy + 4, fill=color,
                            outline="", tags=tag)


def sparkle():
    """A gold sparkle near Sir Gerald that disappears after a moment."""
    x = GERALD_X + random.randint(-80, 80)
    y = random.randint(80, STAGE_H - 80)
    draw_sparkle(x, y, YELLOW, "sparkle")
    pending_timers.append(root.after(300, lambda: stage.delete("sparkle")))


def stage_reset(n, message):
    """Clears the stage: night sky, ground, fallen Sir Gerald, empty light meter."""
    cancel_animation()
    stage.delete("all")
    bands = ["#140a2b", "#1b1035", "#22143f", "#2a194a", "#331e57"]
    for i in range(len(bands)):
        stage.create_rectangle(0, i * 52, STAGE_W, (i + 1) * 52, fill=bands[i], outline="")
    for k in range(15):
        sx = random.randint(720, STAGE_W - 10)
        sy = random.randint(8, 60)
        stage.create_rectangle(sx, sy, sx + 3, sy + 3, fill=CREAM, outline="")
    draw_ground(stage, STAGE_W, STAGE_H - 40, 40)
    draw_light(n, 0)
    draw_stage_party("side")
    draw_gerald("fallen")
    stage.create_text(TEXT_X, 30, text=message, fill=TEXT, font=F_NORMAL,
                    anchor="w", tags="message")


def stage_end(is_safe, finish, sequence, big_word, small_text):
    """The ending: ANGEL form if safe, DEVIL form if not."""
    stage.delete("message")
    stage.delete("status")
    stage.delete("trying")
    if is_safe:
        draw_gerald("angel")
        draw_stage_party("win")
        color = YELLOW
        last_line = "SAFE SEQUENCE: < " + ", ".join(sequence) + " >"
        last_color = GREEN
    else:
        draw_gerald("devil")
        draw_stage_party("lose")
        color = RED
        stuck = []
        for i in range(len(finish)):
            if not finish[i]:
                stuck.append("P" + str(i))
        last_line = "STUCK FOREVER: " + ", ".join(stuck)
        last_color = RED
    draw_pixel_text(stage, TEXT_X, 18, big_word, 6, color, "message")
    stage.create_text(TEXT_X, 78, text=small_text, fill=TEXT, font=F_NORMAL,
                    anchor="w", width=600, tags="message")
    stage.create_text(TEXT_X, 210, text=last_line, fill=last_color, font=F_NORMAL,
                    anchor="nw", width=500, tags="message")


# ---------------------------------------------------------------------
#  PLAYING THE ALGORITHM STEP BY STEP
#  Every "Check Pi: Need <= Work ?" line in the trace is one step.
#    YES -> a green token appears, Sir Gerald gets 1 block of light
#    NO  -> a grey token shows that this process has to wait for now
#  The matching rows in the tables and the line in the quest log turn gold.
#  AUTO mode plays all steps by itself, STEP-BY-STEP mode waits for NEXT STEP.
# ---------------------------------------------------------------------
run_info = None     # everything about the run being shown (or None)


def find_checks(lines):
    """Finds every 'Check Pi: ...' line in the trace.
    Returns a list of [process number, YES?, line number in the quest log, text]."""
    checks = []
    for number in range(len(lines)):
        text = lines[number].strip()
        if text.startswith("Check P"):
            pid = int(text.split(":")[0][7:])          # "Check P3: ..." -> 3
            checks.append([pid, "?  YES" in text, number + 1, text])
    return checks


def highlight_log_line(line_number):
    quest_log.tag_remove("current", "1.0", "end")
    quest_log.tag_add("current", "%d.0" % line_number, "%d.end" % line_number)
    quest_log.tag_raise("current")
    quest_log.see("%d.0" % line_number)


def highlight_table_row(table, row_number):
    rows = table.get_children()
    if 0 <= row_number < len(rows):
        table.selection_set(rows[row_number])
        table.see(rows[row_number])


def start_run(result, lines, words, step_mode):
    """Gets the stage ready to show a run.
    words = (big word if safe, big word if unsafe, text if safe, text if unsafe)"""
    global run_info
    n = len(result[3])                       # number of processes
    run_info = {"result": result, "checks": find_checks(lines), "words": words,
                "next": 0, "finished": 0, "step_mode": step_mode}
    if step_mode:
        stage_reset(n, "STEP-BY-STEP MODE: PRESS NEXT STEP \u25B6")
    else:
        stage_reset(n, "CASTING LIGHT... LOOKING FOR A SAFE SEQUENCE")
    highlight_table_row(work_table, 0)       # the "Init" row
    update_step_label()
    scroll_to(box6)
    if not step_mode:
        pending_timers.append(root.after(400, auto_play))


def total_steps():
    return len(run_info["checks"]) + 1        # every check + the ending


def update_step_label():
    if run_info is None:
        step_label.config(text="")
    else:
        step_label.config(text="STEP %d / %d" % (run_info["next"], total_steps()))


def show_next_step():
    """Shows the next check (or the ending if all checks were shown)."""
    info = run_info
    n = len(info["result"][3])
    if info["next"] < len(info["checks"]):
        pid, ok, line_number, text = info["checks"][info["next"]]
        slot = info["finished"]
        stage.delete("trying")
        stage.delete("status")
        stage.delete("message")
        if ok:
            # this process can finish: green token, 1 more block of light
            draw_token(slot, "P%d" % pid, GREEN)
            info["finished"] = slot + 1
            draw_light(n, info["finished"])
            sparkle()
            new_work = info["result"][2][info["finished"]][2]
            status = text + "\n-> P%d FINISHES. NEW WORK = %s" % (pid, new_work)
            color = GREEN
            highlight_table_row(work_table, info["finished"])
        else:
            # this process has to wait for now: grey token
            x = TEXT_X + slot * 72
            stage.create_rectangle(x, 115, x + 52, 151, fill=OUTLINE, outline="", tags="trying")
            stage.create_rectangle(x + 3, 118, x + 49, 148, fill=GREY, outline="", tags="trying")
            stage.create_text(x + 26, 133, text="P%d" % pid, fill=TEXT, font=F_NORMAL,
                            tags="trying")
            status = text
            color = RED
        status = status.replace(" ?  ", " ?\n")        # answer on its own line
        stage.create_text(TEXT_X, 30, text="CHECKING P%d..." % pid, fill=YELLOW,
                        font=F_BIG, anchor="w", tags="message")
        status_lines = status.split("\n")
        for k in range(len(status_lines)):           # one line at a time, 20 px apart
            stage.create_text(TEXT_X, 165 + k * 20, text=status_lines[k], fill=color,
                            font=F_SMALL, anchor="nw", tags="status")
        highlight_table_row(need_table, pid)
        highlight_log_line(line_number)
    else:
        # all checks shown -> the ending
        is_safe, sequence, work_rows, finish, steps = info["result"]
        big_win, big_lose, text_win, text_lose = info["words"]
        if is_safe:
            stage_end(True, finish, sequence, big_win, text_win)
        else:
            stage_end(False, finish, sequence, big_lose, text_lose)
        need_table.selection_set(())
    info["next"] = info["next"] + 1
    update_step_label()


def auto_play():
    """AUTO mode: shows one step, then waits a little and shows the next."""
    if run_info is None or run_info["next"] >= total_steps():
        return
    show_next_step()
    delay = 350 if len(run_info["checks"]) <= 20 else 180
    pending_timers.append(root.after(delay, auto_play))


def next_step_button():
    if run_info is None or not run_info["step_mode"]:
        show_dialog("NO STEPS YET", "Press STEP-BY-STEP first, then press NEXT STEP "
                    "to go through the algorithm one check at a time.", None, YELLOW)
    elif run_info["next"] >= total_steps():
        show_dialog("ALL DONE!", "Every step was shown. Press STEP-BY-STEP to start again.",
                    None, YELLOW)
    else:
        show_next_step()


def scroll_to(widget):
    """Scrolls the game screen so that the widget is at the top."""
    root.update_idletasks()
    height = content.winfo_height()
    if height > 0:
        scroll_canvas.yview_moveto(widget.winfo_y() / height)


def stage_message(big_word, color, small_text):
    """For a request that stops early (DENIED / WAIT): just a sign, no animation."""
    global run_info
    run_info = None
    stage_reset(len(alloc_entries), "")
    update_step_label()
    scroll_to(box6)
    draw_pixel_text(stage, TEXT_X, 18, big_word, 6, color, "message")
    stage.create_text(TEXT_X, 78, text=small_text, fill=TEXT, font=F_NORMAL,
                    anchor="w", tags="message")


def bob_animation():
    """Moves Sir Gerald and the party up and down forever (like idle sprites)."""
    global monster_up
    step = -4 if monster_up else 4
    monster_up = not monster_up
    title_canvas.move("monster", 0, step)
    title_canvas.move("party", 0, -step)
    stage.move("gerald", 0, step)
    stage.move("party", 0, -step)
    root.after(400, bob_animation)


def twinkle_animation():
    """Makes random stars blink and the PRESS ENTER text flash."""
    for canvas in (title_canvas, party_canvas, howto_canvas):
        for star in canvas.find_withtag("star"):
            canvas.itemconfig(star, fill=random.choice([YELLOW, "#ffffff", "#3c2464"]))
    if title_canvas.itemcget("blink", "fill") == TEXT:
        title_canvas.itemconfig("blink", fill=NIGHT)
    else:
        title_canvas.itemconfig("blink", fill=TEXT)
    root.after(500, twinkle_animation)


def cloud_animation():
    """Clouds drift slowly to the left and come back on the right."""
    title_canvas.move("cloud", -1, 0)
    for cloud in title_canvas.find_withtag("cloud"):
        x1, y1, x2, y2 = title_canvas.coords(cloud)
        if x2 < 0:
            title_canvas.move(cloud, title_canvas.winfo_width() + 140, 0)
    root.after(60, cloud_animation)


# ---------------------------------------------------------------------
#  Button actions
# ---------------------------------------------------------------------
def run_safety(step_mode=False):
    try:
        total, allocation, max_matrix = read_inputs()
    except ValueError as error:
        show_dialog("OOPS!", str(error))
        return

    need = compute_need(max_matrix, allocation)
    available = compute_available(total, allocation)
    result = safety_algorithm(available, allocation, need)
    is_safe, sequence, work_rows, finish, steps = result

    show_tables(need, available, work_rows, "")
    show_total_allocated(compute_total_allocation(allocation), "")

    lines = state_log(total, allocation, max_matrix, need, available)
    lines = lines + ["===== SAFETY ALGORITHM =====", ""] + steps
    if is_safe:
        lines.append("RESULT: SAFE STATE.  Safe sequence = < " + ", ".join(sequence) + " >")
        lines.append("Sir Gerald regained his ANGEL form!")
    else:
        lines.append("RESULT: UNSAFE STATE.  No safe sequence exists.")
        lines.append("Darkness wins... Sir Gerald turned into a DEVIL.")
    write_log(lines)

    start_run(result, lines, ("SAFE STATE", "UNSAFE STATE",
                            "SIR GERALD REGAINED HIS ANGEL FORM!",
                            "DARKNESS WINS... SIR GERALD BECAME A DEVIL!"), step_mode)


def run_step_by_step():
    run_safety(True)


def check_request():
    try:
        total, allocation, max_matrix = read_inputs()
        request = []
        for j in range(len(request_entries)):
            request.append(read_number(request_entries[j], "Request R%d" % j))
    except ValueError as error:
        show_dialog("OOPS!", str(error))
        return

    pid = int(request_process.get()[1:])     # "P2" -> 2
    need = compute_need(max_matrix, allocation)
    available = compute_available(total, allocation)
    decision, request_lines, result, new_available, new_need = \
        resource_request(pid, request, available, allocation, need)

    lines = state_log(total, allocation, max_matrix, need, available)
    lines = lines + ["===== RESOURCE REQUEST =====", ""] + request_lines
    lines = lines + ["", "DECISION:  " + decision]
    write_log(lines)

    if result is None:
        # stopped at step 1 or 2 -> show the current state, no animation
        show_tables(need, available, [["Init", "-", vec(available), "-"]], "")
        show_total_allocated(compute_total_allocation(allocation), "")
        if decision == "DENIED":
            stage_message("DENIED", RED, "P%d ASKED FOR MORE THAN ITS MAX CLAIM!" % pid)
        else:
            stage_message("WAIT", ORANGE, "NOT ENOUGH AVAILABLE RESOURCES. P%d MUST WAIT." % pid)
    else:
        # step 3 reached -> play the stage on the tentative state
        show_tables(new_need, new_available, result[2], " (TENTATIVE)")
        tentative_allocated = []                       # Total Allocated after the request:
        for j in range(len(total)):                    # Total - tentative Available
            tentative_allocated.append(total[j] - new_available[j])
        show_total_allocated(tentative_allocated, " (TENTATIVE)")
        start_run(result, lines, ("GRANT", "WAIT",
                                "IT IS SAFE! P%d GETS ITS RESOURCES." % pid,
                                "GRANTING P%d WOULD TURN HIM INTO A DEVIL!" % pid), False)


def clear_output():
    global run_info
    run_info = None
    for table in (need_table, available_table, work_table):
        table.delete(*table.get_children())
    total_allocated_table.delete(*total_allocated_table.get_children())
    quest_log.delete("1.0", "end")
    quest_log.insert("end", "> Fill in the tables, then press RUN SAFETY ALGORITHM.\n")
    stage_reset(max(1, len(alloc_entries)), "READY? PRESS RUN SAFETY ALGORITHM!")
    update_step_label()


def set_entry(entry, value):
    entry.delete(0, "end")
    entry.insert(0, str(value))


# ---------------------------------------------------------------------
#  SAMPLES: the textbook example (5 processes, 3 resources), set up to show
#  each possible result. Each sample is:
#    (button text, what it shows, Max matrix, requesting process, request,
#     "run" = run the Safety Algorithm / "request" = check the request)
# ---------------------------------------------------------------------
SAMPLE_TOTAL = [10, 5, 7]
SAMPLE_ALLOCATION = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]
SAMPLE_MAX = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]
UNSAFE_MAX = [[7, 5, 3], [3, 5, 2], [9, 0, 2], [2, 4, 2], [4, 3, 3]]   # P1 and P3 need more R1

SAMPLES = [
    ("SAFE STATE", "Safe sequence P1, P3, P4, P0, P2", SAMPLE_MAX, 1, [1, 0, 2], "run"),
    ("UNSAFE STATE", "P0, P1, P2 can never finish", UNSAFE_MAX, 1, [1, 0, 2], "run"),
    ("REQUEST: GRANT", "P1 asks for (1, 0, 2)", SAMPLE_MAX, 1, [1, 0, 2], "request"),
    ("REQUEST: WAIT", "P4 asks for (3, 3, 0): would be unsafe", SAMPLE_MAX, 4, [3, 3, 0], "request"),
    ("REQUEST: WAIT", "P0 asks for (4, 0, 0): not enough free", SAMPLE_MAX, 0, [4, 0, 0], "request"),
    ("REQUEST: DENIED", "P1 asks for (2, 0, 0): more than its need", SAMPLE_MAX, 1, [2, 0, 0], "request"),
]
SAMPLE_COLORS = [GREEN, RED, GREEN, ORANGE, ORANGE, RED]


def show_sample_menu():
    """LOAD SAMPLE: a menu to choose which result you want to see."""
    outer, inner = make_dialog_box("LOAD A SAMPLE", YELLOW)
    tk.Label(inner, text="Pick the result you want to see:", bg=WINDOW, fg=TEXT,
             font=F_SMALL).pack(pady=(0, 12))
    for k in range(len(SAMPLES)):
        name, what, max_matrix, pid, request, action = SAMPLES[k]
        row = tk.Frame(inner, bg=WINDOW)
        row.pack(fill="x", pady=3)
        # k=k keeps the right sample number for each button
        pixel_button(row, name, SAMPLE_COLORS[k], lambda k=k: pick_sample(k), 16).pack(side="left")
        tk.Label(row, text=what, bg=WINDOW, fg="#d6b8ff", font=F_SMALL).pack(side="left", padx=12)
    pixel_button(inner, "CANCEL", BLUE, close_dialog, 10).pack(pady=(14, 0))


def pick_sample(k):
    """Loads sample number k and shows its result right away."""
    close_dialog()
    load_sample(k)
    if SAMPLES[k][5] == "run":
        run_safety()
    else:
        check_request()


def load_sample(k=0):
    """Fills in the input boxes with sample number k (see SAMPLES)."""
    name, what, max_matrix, pid, request, action = SAMPLES[k]
    total = SAMPLE_TOTAL
    allocation = SAMPLE_ALLOCATION

    set_entry(process_spin, 5)
    set_entry(resource_spin, 3)
    create_input_tables()

    for j in range(3):
        set_entry(total_entries[j], total[j])
    for i in range(5):
        for j in range(3):
            set_entry(alloc_entries[i][j], allocation[i][j])
            set_entry(max_entries[i][j], max_matrix[i][j])

    # the sample's request
    request_process.config(state="normal")
    set_entry(request_process, "P%d" % pid)
    request_process.config(state="readonly")
    for j in range(3):
        set_entry(request_entries[j], request[j])


# put the buttons on the screen (now that the functions exist)
pixel_button(setup_body, "CREATE INPUT TABLES", PURPLE, create_input_tables, 20).grid(row=0, column=4, padx=(14, 4))
pixel_button(setup_body, "LOAD SAMPLE", BLUE, show_sample_menu, 12).grid(row=0, column=5, padx=4)
pixel_button(action_row, "\u25B6 RUN SAFETY ALGORITHM", GREEN, run_safety, 24).pack(side="left", padx=8)
pixel_button(action_row, "STEP-BY-STEP", ORANGE, run_step_by_step, 14).pack(side="left", padx=8)
pixel_button(action_row, "CLEAR OUTPUT", PINK, clear_output, 14).pack(side="left", padx=8)
pixel_button(stage_controls, "NEXT STEP \u25B6", ORANGE, next_step_button, 14).pack(side="left", padx=10)
step_label.pack(side="left", padx=10)
pixel_button(request_body, "CHECK REQUEST", BLUE, check_request, 15).pack(side="right", padx=4)


# keyboard shortcuts
def on_enter_key(event):
    if dialog is not None:
        close_dialog()                 # Enter = OK on a dialog box
    elif current_page == title_page:
        show_page(sim_page)
    elif current_page == sim_page:
        run_safety()                   # Enter = RUN SAFETY ALGORITHM


def on_escape_key(event):
    if dialog is not None:
        close_dialog()
    else:
        show_page(title_page)


def on_arrow_key(step):
    if current_page == howto_page:
        turn_page(step)


root.bind("<Return>", on_enter_key)
root.bind("<Escape>", on_escape_key)
root.bind("<Left>", lambda e: on_arrow_key(-1))
root.bind("<Right>", lambda e: on_arrow_key(1))


# =====================================================================
#  START THE GAME  (main.py calls this)
# =====================================================================
def run():
    create_input_tables()       # make the default 3 x 3 tables
    show_page(title_page)
    bob_animation()
    twinkle_animation()
    cloud_animation()
    root.mainloop()
