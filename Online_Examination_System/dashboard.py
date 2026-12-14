
import tkinter as tk
from tkinter import messagebox

from database import get_student_results, get_subjects
from examination import start_examination
from result import show_results


# ---------------- SOFT CLAY COLOUR THEME ----------------

BG = "#F5EFE6"
CARD = "#FFFDF9"
TERRACOTTA = "#B86F52"
TERRACOTTA_DARK = "#96563F"
BROWN = "#49372D"
TEXT = "#57483D"
MUTED = "#968779"
OLIVE = "#78836A"
LIGHT = "#EAE1D5"
WHITE = "#FFFFFF"


def show_dashboard(parent, student):

    window = tk.Toplevel(parent)
    window.title("Examify | Student Dashboard")
    window.geometry("1200x780")
    window.minsize(950, 650)
    window.configure(bg=BG)

    window.grid_columnconfigure(1, weight=1)
    window.grid_rowconfigure(0, weight=1)

    student_name = student["full_name"]
    student_email = student["email"]

    # ---------------- SIDEBAR ----------------

    sidebar = tk.Frame(window, bg=BROWN, width=245)
    sidebar.grid(row=0, column=0, sticky="ns")
    sidebar.grid_propagate(False)

    tk.Label(
        sidebar,
        text="✦ EXAMIFY",
        font=("Segoe UI", 23, "bold"),
        bg=BROWN,
        fg=WHITE
    ).pack(pady=(35, 5))

    tk.Label(
        sidebar,
        text="STUDENT PORTAL",
        font=("Segoe UI", 9, "bold"),
        bg=BROWN,
        fg="#D9BBAA"
    ).pack(pady=(0, 35))

    # Student information in sidebar

    student_box = tk.Frame(sidebar, bg="#5B473B")
    student_box.pack(fill="x", padx=17, pady=(0, 30))

    tk.Label(
        student_box,
        text="YOUR ACCOUNT",
        font=("Segoe UI", 8, "bold"),
        bg="#5B473B",
        fg="#D9BBAA"
    ).pack(anchor="w", padx=15, pady=(13, 5))

    tk.Label(
        student_box,
        text=student_name,
        font=("Segoe UI", 11, "bold"),
        bg="#5B473B",
        fg=WHITE,
        wraplength=185
    ).pack(anchor="w", padx=15, pady=(0, 13))

    # ---------------- MAIN AREA ----------------

    main = tk.Frame(window, bg=BG)
    main.grid(row=0, column=1, sticky="nsew", padx=32, pady=25)

    main.grid_columnconfigure(0, weight=1)
    main.grid_rowconfigure(1, weight=1)

    # ---------------- TOP BAR ----------------

    topbar = tk.Frame(main, bg=BG)
    topbar.grid(row=0, column=0, sticky="ew")

    topbar.grid_columnconfigure(0, weight=1)

    tk.Label(
        topbar,
        text="STUDENT WORKSPACE",
        font=("Segoe UI", 10, "bold"),
        bg=BG,
        fg=MUTED
    ).grid(row=0, column=0, sticky="w")

    tk.Label(
        topbar,
        text=student_name,
        font=("Segoe UI", 11, "bold"),
        bg=BG,
        fg=BROWN
    ).grid(row=0, column=1, sticky="e")

    # ---------------- CONTENT AREA ----------------
    # ---------------- SIDEBAR HIGHLIGHT ----------------

    nav_buttons = {}

    def set_active_nav(selected_page):
        for page, button in nav_buttons.items():
            if page == selected_page:
                button.config(
                    bg=TERRACOTTA,
                    activebackground=TERRACOTTA_DARK
                )
            else:
                button.config(
                    bg=BROWN,
                    activebackground=TERRACOTTA_DARK
                )
    content = tk.Frame(main, bg=BG)
    content.grid(row=1, column=0, sticky="nsew", pady=(20, 0))

    def clear_main():

        for widget in content.winfo_children():
            widget.destroy()

    def make_button(parent, text, command, color=TERRACOTTA):

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold"),
            bg=color,
            fg=WHITE,
            activebackground=TERRACOTTA_DARK,
            activeforeground=WHITE,
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=11
        )

    def make_card(parent):

        return tk.Frame(
            parent,
            bg=CARD,
            highlightbackground=LIGHT,
            highlightthickness=1
        )

    # ---------------- DASHBOARD HOME ----------------

    def show_home():

        clear_main()
        set_active_nav("Dashboard")

        tk.Label(
            content,
            text=f"Welcome back, {student_name}!",
            font=("Segoe UI", 26, "bold"),
            bg=BG,
            fg=BROWN
        ).pack(anchor="w", pady=(5, 5))

        tk.Label(
            content,
            text="Your learning journey continues here.",
            font=("Segoe UI", 11),
            bg=BG,
            fg=MUTED
        ).pack(anchor="w", pady=(0, 25))

        try:
            results = get_student_results(student["id"])
            total_exams = len(results)
        except Exception:
            total_exams = 0

        try:
            subjects = get_subjects()
            total_subjects = len(subjects)
        except Exception:
            total_subjects = 0

        # Statistics cards

        stats = tk.Frame(content, bg=BG)
        stats.pack(fill="x")

        stats.grid_columnconfigure(0, weight=1)
        stats.grid_columnconfigure(1, weight=1)

        def stat_card(title, value, column, accent):

            card = make_card(stats)
            card.grid(
                row=0,
                column=column,
                sticky="ew",
                padx=(0, 10) if column == 0 else (10, 0)
            )

            tk.Label(
                card,
                text=title.upper(),
                font=("Segoe UI", 9, "bold"),
                bg=CARD,
                fg=MUTED
            ).pack(anchor="w", padx=20, pady=(18, 5))

            tk.Label(
                card,
                text=str(value),
                font=("Segoe UI", 28, "bold"),
                bg=CARD,
                fg=accent
            ).pack(anchor="w", padx=20, pady=(0, 18))

        stat_card(
            "Examinations Completed",
            total_exams,
            0,
            TERRACOTTA
        )

        stat_card(
            "Available Subjects",
            total_subjects,
            1,
            OLIVE
        )

        # Welcome card

        welcome = make_card(content)
        welcome.pack(fill="x", pady=25)

        tk.Label(
            welcome,
            text="Ready to test your knowledge?",
            font=("Segoe UI", 19, "bold"),
            bg=CARD,
            fg=BROWN
        ).pack(anchor="w", padx=25, pady=(25, 8))

        tk.Label(
            welcome,
            text=(
                "Explore your available subjects, read the examination "
                "instructions and begin when you are ready."
            ),
            font=("Segoe UI", 11),
            bg=CARD,
            fg=MUTED,
            wraplength=750,
            justify="left"
        ).pack(anchor="w", padx=25)

        make_button(
            welcome,
            "Explore Examinations  →",
            show_examinations
        ).pack(anchor="w", padx=25, pady=22)

        # Recent results

        recent = make_card(content)
        recent.pack(fill="x")

        tk.Label(
            recent,
            text="Your Examination Activity",
            font=("Segoe UI", 15, "bold"),
            bg=CARD,
            fg=BROWN
        ).pack(anchor="w", padx=22, pady=(18, 8))

        if results:

            latest = results[-1]

            try:
                subject_name = latest[6]
                score = latest[2]
                total = latest[3]
                activity_text = (
                    f"Latest examination: {subject_name}  |  "
                    f"Score: {score}/{total}"
                )
            except (IndexError, TypeError):
                activity_text = "You have completed examinations."

        else:
            activity_text = "You haven't completed any examinations yet."

        tk.Label(
            recent,
            text=activity_text,
            font=("Segoe UI", 10),
            bg=CARD,
            fg=MUTED,
            wraplength=750
        ).pack(anchor="w", padx=22, pady=(0, 20))

    # ---------------- MY EXAMINATIONS ----------------

    def show_examinations():

        set_active_nav("My Examinations")

        clear_main()

        tk.Label(
            content,
            text="My Examinations",
            font=("Segoe UI", 25, "bold"),
            bg=BG,
            fg=BROWN
        ).pack(anchor="w")

        tk.Label(
            content,
            text="Choose a subject to view its examination details.",
            font=("Segoe UI", 11),
            bg=BG,
            fg=MUTED
        ).pack(anchor="w", pady=(5, 22))

        try:
            subjects = get_subjects()
        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Unable to load subjects:\n{error}",
                parent=window
            )
            return

        if not subjects:

            empty = make_card(content)
            empty.pack(fill="x", pady=15)

            tk.Label(
                empty,
                text="No subjects are available yet.",
                font=("Segoe UI", 15, "bold"),
                bg=CARD,
                fg=BROWN
            ).pack(pady=(25, 8))

            tk.Label(
                empty,
                text="Please check again after the Admin adds subjects.",
                font=("Segoe UI", 10),
                bg=CARD,
                fg=MUTED
            ).pack(pady=(0, 25))

            return

        # Scrollable subject list

        holder = tk.Frame(content, bg=BG)
        holder.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            holder,
            bg=BG,
            highlightthickness=0
        )

        scrollbar = tk.Scrollbar(
            holder,
            orient="vertical",
            command=canvas.yview
        )

        subject_area = tk.Frame(canvas, bg=BG)

        subject_area.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.create_window(
            (0, 0),
            window=subject_area,
            anchor="nw",
            width=canvas.winfo_width()
        )

        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                canvas.find_all()[0],
                width=event.width
            )
        )

        for index, subject in enumerate(subjects):

            subject_id = subject[0]
            subject_name = subject[1]

            duration = subject[2] if len(subject) > 2 else 30

            card = make_card(subject_area)
            card.pack(fill="x", pady=8, padx=5)

            tk.Label(
                card,
                text=f"0{index + 1}",
                font=("Segoe UI", 19, "bold"),
                bg=CARD,
                fg=TERRACOTTA
            ).pack(side="left", padx=22, pady=22)

            details = tk.Frame(card, bg=CARD)
            details.pack(side="left", fill="x", expand=True, pady=17)

            tk.Label(
                details,
                text=subject_name,
                font=("Segoe UI", 15, "bold"),
                bg=CARD,
                fg=BROWN
            ).pack(anchor="w")

            tk.Label(
                details,
                text=f"Examination duration: {duration} minutes",
                font=("Segoe UI", 10),
                bg=CARD,
                fg=MUTED
            ).pack(anchor="w", pady=(5, 0))

            make_button(
                card,
                "View Details  →",
                lambda name=subject_name, sid=subject_id,
                       dur=duration: show_subject_details(name, sid, dur),
                color=OLIVE
            ).pack(side="right", padx=20, pady=20)

    # ---------------- SUBJECT DETAILS ----------------

    def show_subject_details(subject_name, subject_id, duration):

        clear_main()
        set_active_nav("My Examinations")

        tk.Label(
            content,
            text="Examination Details",
            font=("Segoe UI", 24, "bold"),
            bg=BG,
            fg=BROWN
        ).pack(anchor="w")

        tk.Label(
            content,
            text="Review the details before starting your examination.",
            font=("Segoe UI", 11),
            bg=BG,
            fg=MUTED
        ).pack(anchor="w", pady=(5, 22))

        details_card = make_card(content)
        details_card.pack(fill="x", pady=8)

        tk.Label(
            details_card,
            text=subject_name,
            font=("Segoe UI", 23, "bold"),
            bg=CARD,
            fg=TERRACOTTA
        ).pack(anchor="w", padx=28, pady=(25, 5))

        tk.Label(
            details_card,
            text="SUBJECT EXAMINATION",
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg=MUTED
        ).pack(anchor="w", padx=28, pady=(0, 22))

        info = tk.Frame(details_card, bg=LIGHT)
        info.pack(fill="x", padx=25, pady=(0, 22))

        tk.Label(
            info,
            text=f"Duration: {duration} minutes",
            font=("Segoe UI", 11, "bold"),
            bg=LIGHT,
            fg=BROWN
        ).pack(anchor="w", padx=18, pady=12)

        # Instructions

        instruction_card = make_card(content)
        instruction_card.pack(fill="x", pady=15)

        tk.Label(
            instruction_card,
            text="Before You Begin",
            font=("Segoe UI", 16, "bold"),
            bg=CARD,
            fg=BROWN
        ).pack(anchor="w", padx=25, pady=(22, 12))

        instructions = [
            "1. Read each question carefully.",
            "2. Select one correct option for each question.",
            "3. Use Previous and Next to navigate between questions.",
            "4. Keep an eye on the examination countdown timer.",
            "5. Submit your examination before the timer expires.",
            "6. Your result will be displayed after submission."
        ]

        for instruction in instructions:

            tk.Label(
                instruction_card,
                text=instruction,
                font=("Segoe UI", 10),
                bg=CARD,
                fg=TEXT
            ).pack(anchor="w", padx=27, pady=5)

        tk.Label(
            instruction_card,
            text="Please make sure you are ready before continuing.",
            font=("Segoe UI", 10, "italic"),
            bg=CARD,
            fg=MUTED
        ).pack(anchor="w", padx=27, pady=(12, 20))

        buttons = tk.Frame(content, bg=BG)
        buttons.pack(fill="x", pady=10)

        tk.Button(
            buttons,
            text="← Back to Subjects",
            font=("Segoe UI", 10, "bold"),
            bg=LIGHT,
            fg=BROWN,
            relief="flat",
            cursor="hand2",
            command=show_examinations,
            padx=18,
            pady=12
        ).pack(side="left")

        make_button(
            buttons,
            "Get Started  →",
            lambda: confirm_start(subject_name)
        ).pack(side="right")

    # ---------------- CONFIRM BEFORE STARTING ----------------

    def confirm_start(subject_name):

        confirm = messagebox.askyesno(
            "Start Examination",
            (
                f"Are you ready to start the {subject_name} examination?\n\n"
                "The examination timer will begin immediately."
            ),
            parent=window
        )

        if confirm:
            start_examination(window, student, subject_name)

    # ---------------- MY RESULTS ----------------

    def open_results():
            set_active_nav("My Results")
            show_results(window, student)

    # ---------------- MY PROFILE ----------------

    def open_profile():

        clear_main()
        set_active_nav("My Profile")

        tk.Label(
            content,
            text="My Profile",
            font=("Segoe UI", 25, "bold"),
            bg=BG,
            fg=BROWN
        ).pack(anchor="w")

        tk.Label(
            content,
            text="Your personal student account information.",
            font=("Segoe UI", 11),
            bg=BG,
            fg=MUTED
        ).pack(anchor="w", pady=(5, 22))

        profile = make_card(content)
        profile.pack(fill="x", pady=8)

        tk.Label(
            profile,
            text="STUDENT ACCOUNT",
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg=TERRACOTTA
        ).pack(anchor="w", padx=25, pady=(25, 12))

        profile_items = [
            ("Full Name", student_name),
            ("Email Address", student_email),
            ("Student ID", student["id"]),
            ("Account Status", "Active")
        ]

        for label, value in profile_items:

            item = tk.Frame(profile, bg=CARD)
            item.pack(fill="x", padx=25, pady=10)

            tk.Label(
                item,
                text=label.upper(),
                font=("Segoe UI", 9, "bold"),
                bg=CARD,
                fg=MUTED
            ).pack(anchor="w")

            tk.Label(
                item,
                text=str(value),
                font=("Segoe UI", 12, "bold"),
                bg=CARD,
                fg=BROWN
            ).pack(anchor="w", pady=(4, 0))

            tk.Frame(
                profile,
                bg=LIGHT,
                height=1
            ).pack(fill="x", padx=25, pady=5)

        tk.Label(
            profile,
            text="Your account information is managed securely by Examify.",
            font=("Segoe UI", 9),
            bg=CARD,
            fg=MUTED
        ).pack(anchor="w", padx=25, pady=(10, 23))

    # ---------------- LOGOUT ----------------

    def logout():

        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?",
            parent=window
        )

        if confirm:

            window.destroy()

            from registration import show_registration
            show_registration(parent)

    # ---------------- NAVIGATION BUTTONS ----------------

    def nav_button(text, command, active=False):

        button = tk.Button(
            sidebar,
            text=text,
            font=("Segoe UI", 11, "bold"),
            bg=TERRACOTTA if active else BROWN,
            fg=WHITE,
            activebackground=TERRACOTTA_DARK,
            activeforeground=WHITE,
            relief="flat",
            anchor="w",
            padx=23,
            cursor="hand2",
            command=command
        )

        button.pack(fill="x", padx=12, pady=5, ipady=12)

        return button

    nav_buttons["Dashboard"] = nav_button(
        "⌂   Dashboard", show_home, True
    )

    nav_buttons["My Examinations"] = nav_button(
        "▤   My Examinations", show_examinations
    )

    nav_buttons["My Results"] = nav_button(
        "▥   My Results", open_results
    )

    nav_buttons["My Profile"] = nav_button(
        "♙   My Profile", open_profile
    )

    tk.Frame(
        sidebar,
        bg="#806B5C",
        height=1
    ).pack(fill="x", padx=18, pady=20)

    tk.Button(
        sidebar,
        text="↪   Logout",
        font=("Segoe UI", 11, "bold"),
        bg="#5B473B",
        fg=WHITE,
        activebackground=TERRACOTTA_DARK,
        activeforeground=WHITE,
        relief="flat",
        anchor="w",
        padx=23,
        cursor="hand2",
        command=logout
    ).pack(side="bottom", fill="x", padx=12, pady=20, ipady=12)

    # Open dashboard initially
    show_home()
