import tkinter as tk
from tkinter import ttk, messagebox

from database import (
    add_question,
    get_questions,
    delete_question,
    get_subjects,
    add_subject,
    save_subject_duration,
    get_exam_duration,
    admin_exists,
    create_admin,
    verify_admin
)


# -------------------------------------------------
# SOFT CLAY THEME
# -------------------------------------------------

BG = "#F5EFE6"
CARD = "#FFFDF9"
TERRACOTTA = "#B86F52"
TERRACOTTA_DARK = "#96543D"
BROWN = "#49372D"
TEXT = "#57483D"
MUTED = "#958477"
OLIVE = "#78836A"
BORDER = "#E8DCCE"
INPUT_BG = "#FAF6F0"
WHITE = "#FFFFFF"
RED = "#B94C42"
GREEN = "#547B59"


def create_button(parent, text, command, color=TERRACOTTA, width=None):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg=WHITE,
        activebackground=TERRACOTTA_DARK,
        activeforeground=WHITE,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        bd=0,
        padx=18,
        pady=10,
        width=width
    )


def create_entry(parent, show=None):
    return tk.Entry(
        parent,
        font=("Segoe UI", 11),
        bg=INPUT_BG,
        fg=TEXT,
        insertbackground=TEXT,
        relief="flat",
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=TERRACOTTA,
        show=show
    )


def create_card(parent):
    return tk.Frame(
        parent,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )


# -------------------------------------------------
# ADMIN LOGIN / FIRST-TIME ADMIN SETUP
# -------------------------------------------------

def open_admin_login(parent):
    login_window = tk.Toplevel(parent)
    login_window.title("Examify | Admin Access")
    login_window.geometry("550x700")
    login_window.resizable(False, False)
    login_window.configure(bg=BG)
    login_window.transient(parent)
    login_window.grab_set()

    header = tk.Frame(login_window, bg=BROWN, height=125)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="EXAMIFY",
        font=("Segoe UI", 25, "bold"),
        bg=BROWN,
        fg="#F6E9D9"
    ).pack(pady=(22, 3))

    tk.Label(
        header,
        text="ADMINISTRATION PORTAL",
        font=("Segoe UI", 9, "bold"),
        bg=BROWN,
        fg="#DCC4AD"
    ).pack()

    card = create_card(login_window)
    card.pack(fill="both", expand=True, padx=30, pady=25)

    first_time = not admin_exists()

    heading = (
        "Create Admin Account"
        if first_time
        else "Welcome Back, Admin"
    )

    description = (
        "Set up your administrator account to get started."
        if first_time
        else "Sign in to manage your examinations."
    )

    tk.Label(
        card,
        text=heading,
        font=("Segoe UI", 19, "bold"),
        bg=CARD,
        fg=BROWN
    ).pack(anchor="w", padx=25, pady=(25, 5))

    tk.Label(
        card,
        text=description,
        font=("Segoe UI", 9),
        bg=CARD,
        fg=MUTED
    ).pack(anchor="w", padx=25, pady=(0, 20))

    form = tk.Frame(card, bg=CARD)
    form.pack(fill="x", padx=25)

    def add_login_field(label, show=None):
        tk.Label(
            form,
            text=label,
            font=("Segoe UI", 10, "bold"),
            bg=CARD,
            fg=TEXT
        ).pack(anchor="w", pady=(8, 5))

        entry = create_entry(form, show=show)
        entry.pack(fill="x", ipady=9)

        return entry

    username_entry = add_login_field("Username")
    password_entry = add_login_field("Password", show="*")

    confirm_entry = None

    if first_time:
        confirm_entry = add_login_field("Confirm Password", show="*")

    status = tk.Label(
        card,
        text="",
        font=("Segoe UI", 9),
        bg=CARD,
        fg=RED,
        wraplength=350
    )
    status.pack(pady=(12, 5))

    def submit_admin():
        username = username_entry.get().strip()
        password = password_entry.get().strip()

        if not username or not password:
            status.config(
                text="Please enter your username and password.",
                fg=RED
            )
            return

        if first_time:
            confirm = confirm_entry.get().strip()

            if len(password) < 6:
                status.config(
                    text="Password must contain at least 6 characters.",
                    fg=RED
                )
                return

            if password != confirm:
                status.config(
                    text="Passwords do not match.",
                    fg=RED
                )
                return

            try:
                create_admin(username, password)

                messagebox.showinfo(
                    "Account Created",
                    "Your Admin account has been created successfully.",
                    parent=login_window
                )

                login_window.destroy()
                open_admin_panel(parent)

            except Exception as error:
                status.config(
                    text=f"Unable to create account: {error}",
                    fg=RED
                )

        else:
            try:
                if verify_admin(username, password):
                    login_window.destroy()
                    open_admin_panel(parent)
                else:
                    status.config(
                        text="Incorrect username or password.",
                        fg=RED
                    )

            except Exception as error:
                status.config(
                    text=f"Login error: {error}",
                    fg=RED
                )

    create_button(
        card,
        "Create Admin Account" if first_time else "Sign In",
        submit_admin
    ).pack(fill="x", padx=25, pady=(10, 22))

    login_window.bind("<Return>", lambda event: submit_admin())
    username_entry.focus_set()


# -------------------------------------------------
# ADMIN DASHBOARD
# -------------------------------------------------

def open_admin_panel(parent):

    window = tk.Toplevel(parent)
    window.title("Examify | Admin Dashboard")
    window.geometry("1150x850")
    window.minsize(900, 700)
    window.configure(bg=BG)

    # Header
    header = tk.Frame(window, bg=BROWN, height=105)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="EXAMIFY",
        font=("Segoe UI", 24, "bold"),
        bg=BROWN,
        fg="#F6E9D9"
    ).pack(side="left", padx=(30, 10), pady=25)

    tk.Label(
        header,
        text="ADMIN DASHBOARD",
        font=("Segoe UI", 10, "bold"),
        bg=BROWN,
        fg="#DCC4AD"
    ).pack(side="left", pady=34)

    tk.Label(
        header,
        text="Manage subjects  •  Questions  •  Examinations",
        font=("Segoe UI", 9),
        bg=BROWN,
        fg="#E8D5C1"
    ).pack(side="right", padx=30)

    # Scrollable content
    container = tk.Frame(window, bg=BG)
    container.pack(fill="both", expand=True)

    canvas = tk.Canvas(container, bg=BG, highlightthickness=0)

    scrollbar = ttk.Scrollbar(
        container,
        orient="vertical",
        command=canvas.yview
    )

    canvas.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    body = tk.Frame(canvas, bg=BG)

    body_window = canvas.create_window(
        (0, 0),
        window=body,
        anchor="nw"
    )

    def update_scroll(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def resize_body(event):
        canvas.itemconfigure(body_window, width=event.width)

    body.bind("<Configure>", update_scroll)
    canvas.bind("<Configure>", resize_body)

    # Welcome section
    tk.Label(
        body,
        text="Good to see you, Admin!",
        font=("Segoe UI", 23, "bold"),
        bg=BG,
        fg=BROWN
    ).pack(anchor="w", padx=30, pady=(25, 3))

    tk.Label(
        body,
        text="Create subjects, prepare question papers and control exam timings.",
        font=("Segoe UI", 10),
        bg=BG,
        fg=MUTED
    ).pack(anchor="w", padx=30, pady=(0, 20))

    # -------------------------------------------------
    # SUBJECT MANAGEMENT
    # -------------------------------------------------

    subject_card = create_card(body)
    subject_card.pack(fill="x", padx=30, pady=(0, 18))

    tk.Label(
        subject_card,
        text="01  |  Manage Subjects",
        font=("Segoe UI", 17, "bold"),
        bg=CARD,
        fg=BROWN
    ).pack(anchor="w", padx=22, pady=(20, 5))

    tk.Label(
        subject_card,
        text="Create subjects for which you want to conduct examinations.",
        font=("Segoe UI", 9),
        bg=CARD,
        fg=MUTED
    ).pack(anchor="w", padx=22)

    subject_form = tk.Frame(subject_card, bg=CARD)
    subject_form.pack(fill="x", padx=22, pady=18)
    subject_form.columnconfigure(0, weight=1)

    subject_entry = create_entry(subject_form)
    subject_entry.grid(
        row=0,
        column=0,
        sticky="ew",
        ipady=9,
        padx=(0, 12)
    )

    subject_entry.insert(0, "")

    subject_status = tk.Label(
        subject_card,
        text="",
        font=("Segoe UI", 9),
        bg=CARD,
        fg=GREEN
    )
    subject_status.pack(anchor="w", padx=22, pady=(0, 10))

    # Subject selection
    selection_frame = tk.Frame(subject_card, bg=CARD)
    selection_frame.pack(fill="x", padx=22, pady=(0, 20))

    tk.Label(
        selection_frame,
        text="Select Subject:",
        font=("Segoe UI", 10, "bold"),
        bg=CARD,
        fg=TEXT
    ).pack(side="left", padx=(0, 12))

    style = ttk.Style()
    style.configure(
        "Clay.TCombobox",
        font=("Segoe UI", 12),
        padding=8
    )

    subject_combo = ttk.Combobox(
        selection_frame,
        state="readonly",
        font=("Segoe UI", 12),
        width=35,
        style="Clay.TCombobox"
    )
    subject_combo.pack(side="left", ipady=5)

    window.option_add("*TCombobox*Listbox.font", ("Segoe UI", 12))
    window.option_add("*TCombobox*Listbox.background", "#FAF6F0")
    window.option_add("*TCombobox*Listbox.foreground", "#57483D")

    # -------------------------------------------------
    # EXAM DURATION
    # -------------------------------------------------

    duration_card = create_card(body)
    duration_card.pack(fill="x", padx=30, pady=(0, 18))

    tk.Label(
        duration_card,
        text="02  |  Examination Duration",
        font=("Segoe UI", 17, "bold"),
        bg=CARD,
        fg=BROWN
    ).pack(anchor="w", padx=22, pady=(20, 5))

    tk.Label(
        duration_card,
        text="Choose a subject and set its exam duration in minutes.",
        font=("Segoe UI", 9),
        bg=CARD,
        fg=MUTED
    ).pack(anchor="w", padx=22)

    duration_frame = tk.Frame(duration_card, bg=CARD)
    duration_frame.pack(fill="x", padx=22, pady=18)

    tk.Label(
        duration_frame,
        text="Duration (minutes)",
        font=("Segoe UI", 10, "bold"),
        bg=CARD,
        fg=TEXT
    ).pack(anchor="w")

    duration_entry = create_entry(duration_frame)
    duration_entry.pack(fill="x", ipady=9, pady=(6, 12))

    duration_status = tk.Label(
        duration_card,
        text="Select a subject to view its current duration.",
        font=("Segoe UI", 9),
        bg=CARD,
        fg=MUTED
    )
    duration_status.pack(anchor="w", padx=22, pady=(0, 5))

    def save_duration():

        selected = subject_combo.get().strip()

        if not selected:
            duration_status.config(
                text="Please select a subject first.",
                fg=RED
            )
            return

        value = duration_entry.get().strip()

        if not value.isdigit() or int(value) <= 0:
            duration_status.config(
                text="Enter a valid positive number of minutes.",
                fg=RED
            )
            return

        try:
            subjects = get_subjects()

            subject = next(
                (s for s in subjects if s[1] == selected),
                None
            )

            if subject is None:
                duration_status.config(
                    text="Selected subject was not found.",
                    fg=RED
                )
                return

            success = save_subject_duration(
                subject[0],
                int(value)
            )

            if success:
                duration_status.config(
                    text=f"Duration saved: {value} minutes for {selected}.",
                    fg=GREEN
                )
            else:
                duration_status.config(
                    text="Could not save the duration.",
                    fg=RED
                )

        except Exception as error:
            duration_status.config(
                text=f"Error: {error}",
                fg=RED
            )

    create_button(
        duration_card,
        "Save Subject Duration",
        save_duration,
        color=OLIVE
    ).pack(anchor="w", padx=22, pady=(10, 22))

    # -------------------------------------------------
    # QUESTION FORM
    # -------------------------------------------------

    question_card = create_card(body)
    question_card.pack(fill="x", padx=30, pady=(0, 18))

    tk.Label(
        question_card,
        text="03  |  Create Question Paper",
        font=("Segoe UI", 17, "bold"),
        bg=CARD,
        fg=BROWN
    ).pack(anchor="w", padx=22, pady=(20, 5))

    tk.Label(
        question_card,
        text="Add questions one by one to the selected subject.",
        font=("Segoe UI", 9),
        bg=CARD,
        fg=MUTED
    ).pack(anchor="w", padx=22, pady=(0, 12))

    selected_label = tk.Label(
        question_card,
        text="Selected Subject: None",
        font=("Segoe UI", 10, "bold"),
        bg=CARD,
        fg=OLIVE
    )
    selected_label.pack(anchor="w", padx=22, pady=(0, 10))

    form = tk.Frame(question_card, bg=CARD)
    form.pack(fill="x", padx=15, pady=5)

    form.columnconfigure(0, weight=1)
    form.columnconfigure(1, weight=1)

    fields = {}

    def create_question_field(label, key, row, column):

        field_frame = tk.Frame(form, bg=CARD)
        field_frame.grid(
            row=row,
            column=column,
            sticky="ew",
            padx=8,
            pady=7
        )

        tk.Label(
            field_frame,
            text=label,
            font=("Segoe UI", 10, "bold"),
            bg=CARD,
            fg=TEXT
        ).pack(anchor="w")

        entry = create_entry(field_frame)
        entry.pack(fill="x", ipady=8, pady=(5, 2))

        error_label = tk.Label(
            field_frame,
            text="",
            font=("Segoe UI", 8),
            bg=CARD,
            fg=RED
        )
        error_label.pack(anchor="w")

        fields[key] = (entry, error_label)

    create_question_field("Question", "question", 0, 0)
    create_question_field("Option A", "a", 0, 1)
    create_question_field("Option B", "b", 1, 0)
    create_question_field("Option C", "c", 1, 1)
    create_question_field("Option D", "d", 2, 0)
    create_question_field("Correct Answer (A/B/C/D)", "answer", 2, 1)
    create_question_field("Marks", "marks", 3, 0)

    fields["marks"][0].insert(0, "1")

    question_status = tk.Label(
        question_card,
        text="",
        font=("Segoe UI", 9),
        bg=CARD,
        fg=GREEN
    )
    question_status.pack(anchor="w", padx=22, pady=(5, 5))

    def clear_question_form():

        for key, (entry, error) in fields.items():
            entry.delete(0, tk.END)
            error.config(text="")

        fields["marks"][0].insert(0, "1")

    def show_field_error(key, message):

        fields[key][1].config(text=message)
        fields[key][0].focus_set()

    def add_new_question():

        for entry, error in fields.values():
            error.config(text="")

        selected = subject_combo.get().strip()

        if not selected:
            question_status.config(
                text="Please add and select a subject first.",
                fg=RED
            )
            return

        values = {
            key: entry.get().strip()
            for key, (entry, error) in fields.items()
        }

        for key, value in values.items():

            if not value:
                show_field_error(key, "This field is required.")
                return

        answer = values["answer"].upper()

        if answer not in ("A", "B", "C", "D"):
            show_field_error("answer", "Enter A, B, C or D.")
            return

        try:
            marks = int(values["marks"])

            if marks <= 0:
                raise ValueError

        except ValueError:
            show_field_error(
                "marks",
                "Marks must be a positive whole number."
            )
            return

        try:
            add_question(
                selected,
                values["question"],
                values["a"],
                values["b"],
                values["c"],
                values["d"],
                answer,
                marks
            )

            question_status.config(
                text=f"Question added successfully to {selected}!",
                fg=GREEN
            )

            clear_question_form()
            refresh_questions()

        except Exception as error:
            question_status.config(
                text=f"Unable to add question: {error}",
                fg=RED
            )

    create_button(
        question_card,
        "＋  Add Question",
        add_new_question
    ).pack(anchor="w", padx=22, pady=(10, 22))

    # -------------------------------------------------
    # EXISTING QUESTIONS
    # -------------------------------------------------

    list_card = create_card(body)
    list_card.pack(fill="both", expand=True, padx=30, pady=(0, 25))

    tk.Label(
        list_card,
        text="04  |  Existing Questions",
        font=("Segoe UI", 17, "bold"),
        bg=CARD,
        fg=BROWN
    ).pack(anchor="w", padx=22, pady=(20, 5))

    tk.Label(
        list_card,
        text="Questions will appear here according to the selected subject.",
        font=("Segoe UI", 9),
        bg=CARD,
        fg=MUTED
    ).pack(anchor="w", padx=22, pady=(0, 15))

    table_frame = tk.Frame(list_card, bg=CARD)
    table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    columns = ("id", "question", "answer", "marks")

    table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        height=9
    )

    table.heading("id", text="ID")
    table.heading("question", text="Question")
    table.heading("answer", text="Correct Answer")
    table.heading("marks", text="Marks")

    table.column("id", width=55, anchor="center")
    table.column("question", width=550, anchor="w")
    table.column("answer", width=130, anchor="center")
    table.column("marks", width=80, anchor="center")

    table_scroll = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=table.yview
    )

    table.configure(yscrollcommand=table_scroll.set)

    table.pack(side="left", fill="both", expand=True)
    table_scroll.pack(side="right", fill="y")

    question_count_label = tk.Label(
        list_card,
        text="Total Questions: 0",
        font=("Segoe UI", 10, "bold"),
        bg=CARD,
        fg=OLIVE
    )
    question_count_label.pack(anchor="w", padx=22, pady=(0, 15))

    def delete_selected_question():

        selected_item = table.selection()

        if not selected_item:
            messagebox.showwarning(
                "No Question Selected",
                "Please select a question you want to delete.",
                parent=window
            )
            return

        question_values = table.item(selected_item[0], "values")
        question_id = question_values[0]

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            "Are you sure you want to delete this question?",
            parent=window
        )

        if not confirm:
            return

        success = delete_question(int(question_id))

        if success:
            messagebox.showinfo(
                "Question Deleted",
                "The question has been deleted successfully.",
                parent=window
            )
            refresh_questions()

        else:
            messagebox.showerror(
                "Deletion Failed",
                "Unable to delete the selected question.",
                parent=window
            )

    # -------------------------------------------------
    # CREATE PAPER
    # -------------------------------------------------

    def create_paper():

        selected = subject_combo.get().strip()

        if not selected:
            messagebox.showwarning(
                "Select Subject",
                "Please select a subject first.",
                parent=window
            )
            return

        questions = get_questions(selected)
        duration = get_exam_duration(selected)

        if not questions:
            messagebox.showwarning(
                "No Questions",
                "Please add questions before creating the paper.",
                parent=window
            )
            return

        if not duration:
            messagebox.showwarning(
                "Duration Not Set",
                "Please set the examination duration first.",
                parent=window
            )
            return

        confirm = messagebox.askyesno(
            "Create Question Paper",
            f"Create the question paper for {selected}?\n\n"
            f"Total Questions: {len(questions)}\n"
            f"Duration: {duration} minutes",
            parent=window
        )

        if confirm:
            messagebox.showinfo(
                "Paper Ready",
                f"The question paper for {selected} is ready!",
                parent=window
            )

    create_button(
        list_card,
        "Delete Selected Question",
        delete_selected_question,
        color="#B94C42"
    ).pack(anchor="w", padx=22, pady=(0, 10))

    create_button(
        list_card,
        "✓  CREATE PAPER",
        create_paper,
        color=OLIVE
    ).pack(anchor="w", padx=22, pady=(0, 20))

    def refresh_questions():

        for item in table.get_children():
            table.delete(item)

        selected = subject_combo.get().strip()

        if not selected:
            question_count_label.config(text="Total Questions: 0")
            return

        try:
            questions = get_questions(selected)

            for question in questions:
                table.insert(
                    "",
                    "end",
                    values=(
                        question[0],
                        question[2],
                        question[7],
                        question[8]
                    )
                )

            question_count_label.config(
                text=f"Total Questions in {selected}: {len(questions)}"
            )

        except Exception as error:
            question_count_label.config(
                text=f"Unable to load questions: {error}"
            )

    # -------------------------------------------------
    # REFRESH SUBJECTS AND HANDLE SELECTION
    # -------------------------------------------------

    def refresh_subjects():

        try:
            subjects = get_subjects()

            # FIXED: Subjects are tuples (id, name, duration)
            names = [subject[1] for subject in subjects]

            subject_combo["values"] = names

            if names:
                if subject_combo.get() not in names:
                    subject_combo.current(0)

                on_subject_selected()

            else:
                subject_combo.set("")
                selected_label.config(text="Selected Subject: None")
                duration_status.config(
                    text="Add a subject to configure its examination.",
                    fg=MUTED
                )
                refresh_questions()

        except Exception as error:
            subject_status.config(
                text=f"Unable to load subjects: {error}",
                fg=RED
            )

    def on_subject_selected(event=None):

        selected = subject_combo.get().strip()

        if not selected:
            return

        selected_label.config(
            text=f"Selected Subject: {selected}"
        )

        try:
            duration = get_exam_duration(selected)

            duration_entry.delete(0, tk.END)

            if duration:
                duration_entry.insert(0, str(duration))
                duration_status.config(
                    text=f"Current duration: {duration} minutes",
                    fg=GREEN
                )
            else:
                duration_status.config(
                    text="No duration configured yet.",
                    fg=MUTED
                )

        except Exception as error:
            duration_status.config(
                text=f"Unable to load duration: {error}",
                fg=RED
            )

        refresh_questions()

    subject_combo.bind(
        "<<ComboboxSelected>>",
        on_subject_selected
    )

    def create_new_subject():

        name = subject_entry.get().strip()

        if not name:
            subject_status.config(
                text="Please enter a subject name.",
                fg=RED
            )
            subject_entry.focus_set()
            return

        try:
            add_subject(name)

            subject_entry.delete(0, tk.END)

            subject_status.config(
                text=f"{name} subject added successfully!",
                fg=GREEN
            )

            refresh_subjects()

            if name in subject_combo["values"]:
                subject_combo.set(name)
                on_subject_selected()

        except Exception as error:
            subject_status.config(
                text=f"Unable to add subject: {error}",
                fg=RED
            )

    create_button(
        subject_form,
        "＋ Add Subject",
        create_new_subject
    ).grid(row=0, column=1)

    # Initial loading
    refresh_subjects()

    # Scroll with mouse wheel
    def mouse_wheel(event):
        canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )

    canvas.bind_all("<MouseWheel>", mouse_wheel)

    def close_admin_panel():
        canvas.unbind_all("<MouseWheel>")
        window.destroy()

    window.protocol("WM_DELETE_WINDOW", close_admin_panel)