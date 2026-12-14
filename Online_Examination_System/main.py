
import tkinter as tk
from tkinter import messagebox

from registration import show_registration
from database import initialize_database
from admin import open_admin_login


# ---------------- SOFT CLAY THEME ----------------

BG = "#F5EFE6"
CREAM = "#FFF9F1"
TERRACOTTA = "#C77D5B"
DARK_BROWN = "#563F35"
CLAY = "#E9C9B5"
SAND = "#E8DCCB"
MUTED = "#917F72"
OLIVE = "#899078"
WHITE = "#FFFFFF"


# ---------------- INITIALIZE DATABASE ----------------

initialize_database()


# ---------------- MAIN WINDOW ----------------

root = tk.Tk()
root.title("Examify | Online Examination System")
root.geometry("1150x760")
root.minsize(950, 680)
root.configure(bg=BG)


# ---------------- HEADER ----------------

header = tk.Frame(root, bg=CREAM, height=82)
header.pack(fill="x")
header.pack_propagate(False)

logo = tk.Label(
    header,
    text="✦",
    font=("Segoe UI", 30, "bold"),
    bg=CREAM,
    fg=TERRACOTTA
)
logo.pack(side="left", padx=(45, 12))

brand = tk.Label(
    header,
    text="examify",
    font=("Segoe UI", 24, "bold"),
    bg=CREAM,
    fg=DARK_BROWN
)
brand.pack(side="left")

subtitle = tk.Label(
    header,
    text="  |  ONLINE EXAMINATION SYSTEM",
    font=("Segoe UI", 9, "bold"),
    bg=CREAM,
    fg=MUTED
)
subtitle.pack(side="left", padx=10)


# ---------------- MAIN CONTENT ----------------

main = tk.Frame(root, bg=BG)
main.pack(fill="both", expand=True, padx=65, pady=35)


# ---------------- WELCOME SECTION ----------------

welcome = tk.Frame(main, bg=BG)
welcome.pack(fill="x", pady=(5, 25))

tk.Label(
    welcome,
    text="A little preparation goes a long way.",
    font=("Georgia", 28, "bold"),
    bg=BG,
    fg=DARK_BROWN
).pack(anchor="w")

tk.Label(
    welcome,
    text="Welcome to Examify — your space to learn, practice and grow.",
    font=("Segoe UI", 11),
    bg=BG,
    fg=MUTED
).pack(anchor="w", pady=(10, 0))


# ---------------- HERO CARD ----------------

hero = tk.Frame(
    main,
    bg=CLAY,
    height=155,
    highlightbackground="#DDB69F",
    highlightthickness=1
)
hero.pack(fill="x", pady=(0, 32))
hero.pack_propagate(False)

hero_left = tk.Frame(hero, bg=CLAY)
hero_left.pack(side="left", padx=35, pady=28)

tk.Label(
    hero_left,
    text="Learn. Practice. Achieve.",
    font=("Georgia", 23, "bold"),
    bg=CLAY,
    fg=DARK_BROWN
).pack(anchor="w")

tk.Label(
    hero_left,
    text="Every examination is another opportunity to improve.",
    font=("Segoe UI", 11),
    bg=CLAY,
    fg=DARK_BROWN
).pack(anchor="w", pady=(10, 0))

tk.Label(
    hero,
    text="✎",
    font=("Georgia", 75, "bold"),
    bg=CLAY,
    fg=TERRACOTTA
).pack(side="right", padx=65)


# ---------------- PORTAL HEADING ----------------

tk.Label(
    main,
    text="Choose your portal",
    font=("Georgia", 19, "bold"),
    bg=BG,
    fg=DARK_BROWN
).pack(anchor="w", pady=(0, 17))


# ---------------- PORTAL CARDS ----------------

portal_frame = tk.Frame(main, bg=BG)
portal_frame.pack(fill="x")

portal_frame.grid_columnconfigure(0, weight=1)
portal_frame.grid_columnconfigure(1, weight=1)


def create_portal(parent, title, description, icon,
                  button_text, button_color, command, column):

    card = tk.Frame(
        parent,
        bg=CREAM,
        highlightbackground="#E5D6C7",
        highlightthickness=1
    )

    card.grid(
        row=0,
        column=column,
        sticky="nsew",
        padx=(0, 12) if column == 0 else (12, 0),
        ipady=15
    )

    tk.Label(
        card,
        text=icon,
        font=("Segoe UI Emoji", 36),
        bg=CREAM,
        fg=button_color
    ).pack(pady=(22, 10))

    tk.Label(
        card,
        text=title,
        font=("Georgia", 18, "bold"),
        bg=CREAM,
        fg=DARK_BROWN
    ).pack()

    tk.Label(
        card,
        text=description,
        font=("Segoe UI", 10),
        bg=CREAM,
        fg=MUTED,
        wraplength=350,
        justify="center"
    ).pack(pady=13)

    button = tk.Button(
        card,
        text=button_text,
        font=("Segoe UI", 11, "bold"),
        bg=button_color,
        fg=WHITE,
        activebackground=DARK_BROWN,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        command=command,
        bd=0
    )

    button.pack(fill="x", padx=35, pady=(8, 22), ipady=12)

    button.bind(
        "<Enter>",
        lambda event: button.config(bg=DARK_BROWN)
    )

    button.bind(
        "<Leave>",
        lambda event: button.config(bg=button_color)
    )


# Student portal

create_portal(
    portal_frame,
    "Student Portal",
    "Create your account, choose a subject, take examinations and view your results.",
    "🎓",
    "Student Registration  →",
    TERRACOTTA,
    lambda: show_registration(root),
    0
)


# Admin portal

create_portal(
    portal_frame,
    "Admin Portal",
    "Securely log in to manage subjects, create question papers and set exam durations.",
    "📋",
    "Admin Login  →",
    OLIVE,
    lambda: open_admin_login(root),
    1
)


# ---------------- FEATURES ----------------

features = tk.Frame(main, bg=BG)
features.pack(fill="x", pady=(32, 10))

tk.Label(
    features,
    text="A better examination experience",
    font=("Georgia", 16, "bold"),
    bg=BG,
    fg=DARK_BROWN
).pack(anchor="w", pady=(0, 14))

feature_row = tk.Frame(features, bg=BG)
feature_row.pack(fill="x")

feature_data = [
    ("✓", "Subject-wise Exams"),
    ("◷", "Flexible Timers"),
    ("★", "Instant Results")
]

for icon, feature_text in feature_data:

    item = tk.Frame(
        feature_row,
        bg=CREAM,
        padx=15,
        pady=15,
        highlightbackground="#E5D6C7",
        highlightthickness=1
    )

    item.pack(side="left", expand=True, fill="x", padx=5)

    tk.Label(
        item,
        text=icon,
        font=("Segoe UI", 17, "bold"),
        bg=CREAM,
        fg=TERRACOTTA
    ).pack(side="left", padx=(0, 9))

    tk.Label(
        item,
        text=feature_text,
        font=("Segoe UI", 9, "bold"),
        bg=CREAM,
        fg=DARK_BROWN
    ).pack(side="left")


# ---------------- FOOTER ----------------

footer = tk.Frame(root, bg=CREAM, height=43)
footer.pack(side="bottom", fill="x")
footer.pack_propagate(False)

tk.Label(
    footer,
    text="© 2026 EXAMIFY  |  Learn • Practice • Achieve",
    font=("Segoe UI", 9),
    bg=CREAM,
    fg=MUTED
).pack(pady=13)


# ---------------- RUN APPLICATION ----------------

root.mainloop()
