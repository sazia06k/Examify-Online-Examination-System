
import tkinter as tk
from tkinter import messagebox
import time

from database import get_questions, save_result, get_exam_duration


# SOFT CLAY COLOURS
BG = "#F5EFE6"
CARD = "#FFFDF9"
TERRACOTTA = "#B86F52"
TERRACOTTA_DARK = "#96563F"
BROWN = "#49372D"
TEXT = "#57483D"
MUTED = "#968779"
OLIVE = "#78836A"
LIGHT = "#EAE1D5"
GREEN = "#66805C"
RED = "#B94C42"
WHITE = "#FFFFFF"


def start_examination(parent, student, subject):

    # Load questions only for the selected subject
    questions = get_questions(subject)

    if not questions:
        messagebox.showinfo(
            "No Questions Available",
            f"No questions have been added for {subject} yet.",
            parent=parent
        )
        return

    # Get the duration configured for this subject
    duration_minutes = get_exam_duration(subject)

    if duration_minutes is None or int(duration_minutes) <= 0:
        messagebox.showwarning(
            "Exam Not Configured",
            f"The examination duration for {subject} has not been configured.",
            parent=parent
        )
        return

    duration_minutes = int(duration_minutes)

    window = tk.Toplevel(parent)
    window.title(f"Examify | {subject} Examination")
    window.geometry("1050x750")
    window.minsize(800, 600)
    window.configure(bg=BG)

    answers = {}
    current = [0]
    submitted = [False]
    timer_id = [None]

    deadline = time.monotonic() + duration_minutes * 60

    total_marks = sum(int(q[8]) for q in questions)

    # ---------------- HEADER ----------------

    header = tk.Frame(window, bg=BROWN, height=85)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="EXAMIFY",
        font=("Segoe UI", 21, "bold"),
        bg=BROWN,
        fg=WHITE
    ).pack(side="left", padx=28, pady=20)

    tk.Label(
        header,
        text=f"{subject.upper()} EXAMINATION",
        font=("Segoe UI", 12, "bold"),
        bg=BROWN,
        fg="#E8C9B7"
    ).pack(side="left", padx=10)

    timer_label = tk.Label(
        header,
        text="",
        font=("Segoe UI", 21, "bold"),
        bg=BROWN,
        fg=WHITE
    )
    timer_label.pack(side="right", padx=30)

    # ---------------- MAIN CONTENT ----------------

    content = tk.Frame(window, bg=BG)
    content.pack(fill="both", expand=True, padx=35, pady=25)

    tk.Label(
        content,
        text=f"Good luck, {student['full_name']}!",
        font=("Segoe UI", 21, "bold"),
        bg=BG,
        fg=BROWN
    ).pack(anchor="w")

    tk.Label(
        content,
        text=f"Subject: {subject}     |     Duration: {duration_minutes} minutes     |     Total Marks: {total_marks}",
        font=("Segoe UI", 10, "bold"),
        bg=BG,
        fg=MUTED
    ).pack(anchor="w", pady=(7, 20))

    progress_label = tk.Label(
        content,
        text="",
        font=("Segoe UI", 10, "bold"),
        bg=BG,
        fg=OLIVE
    )
    progress_label.pack(anchor="w", pady=(0, 12))

    question_card = tk.Frame(
        content,
        bg=CARD,
        highlightbackground=LIGHT,
        highlightthickness=1
    )
    question_card.pack(fill="both", expand=True)

    question_area = tk.Frame(question_card, bg=CARD)
    question_area.pack(fill="both", expand=True, padx=30, pady=28)

    selected = tk.StringVar(value="")

    # ---------------- SAVE ANSWER ----------------

    def save_answer(index):
        if selected.get():
            answers[index] = selected.get()

    # ---------------- DISPLAY QUESTION ----------------

    def display_question():

        if submitted[0]:
            return

        for widget in question_area.winfo_children():
            widget.destroy()

        index = current[0]
        question = questions[index]

        selected.set(answers.get(index, ""))

        progress_label.config(
            text=f"QUESTION {index + 1} OF {len(questions)}"
        )

        tk.Label(
            question_area,
            text=f"QUESTION {index + 1}",
            font=("Segoe UI", 10, "bold"),
            bg=CARD,
            fg=TERRACOTTA
        ).pack(anchor="w", pady=(0, 12))

        tk.Label(
            question_area,
            text=question[2],
            font=("Segoe UI", 16, "bold"),
            bg=CARD,
            fg=BROWN,
            wraplength=820,
            justify="left"
        ).pack(anchor="w", pady=(0, 25))

        options = [
            ("A", question[3]),
            ("B", question[4]),
            ("C", question[5]),
            ("D", question[6])
        ]

        for letter, option_text in options:

            rb = tk.Radiobutton(
                question_area,
                text=f"{letter}.   {option_text}",
                variable=selected,
                value=letter,
                command=lambda i=index: save_answer(i),
                font=("Segoe UI", 12),
                bg=CARD,
                fg=TEXT,
                activebackground=CARD,
                activeforeground=BROWN,
                selectcolor="#E8D9C9",
                indicatoron=0,
                relief="flat",
                anchor="w",
                padx=18,
                pady=14,
                wraplength=780
            )

            rb.pack(fill="x", pady=6)

        navigation = tk.Frame(question_area, bg=CARD)
        navigation.pack(fill="x", side="bottom", pady=(25, 0))

        if index > 0:
            tk.Button(
                navigation,
                text="← Previous",
                font=("Segoe UI", 10, "bold"),
                bg=LIGHT,
                fg=BROWN,
                relief="flat",
                cursor="hand2",
                command=previous_question
            ).pack(side="left", ipadx=18, ipady=10)

        if index < len(questions) - 1:
            tk.Button(
                navigation,
                text="Next →",
                font=("Segoe UI", 10, "bold"),
                bg=TERRACOTTA,
                fg=WHITE,
                activebackground=TERRACOTTA_DARK,
                activeforeground=WHITE,
                relief="flat",
                cursor="hand2",
                command=next_question
            ).pack(side="right", ipadx=22, ipady=10)

        tk.Button(
            navigation,
            text="Submit Examination",
            font=("Segoe UI", 10, "bold"),
            bg=OLIVE,
            fg=WHITE,
            activebackground=GREEN,
            activeforeground=WHITE,
            relief="flat",
            cursor="hand2",
            command=finish_exam
        ).pack(side="right", padx=12, ipadx=15, ipady=10)

    # ---------------- NAVIGATION ----------------

    def previous_question():

        if submitted[0]:
            return

        save_answer(current[0])
        current[0] -= 1
        display_question()

    def next_question():

        if submitted[0]:
            return

        save_answer(current[0])
        current[0] += 1
        display_question()

    # ---------------- TIMER ----------------

    def update_timer():

        if submitted[0] or not window.winfo_exists():
            return

        remaining = max(
            0,
            int(deadline - time.monotonic() + 0.999)
        )

        minutes = remaining // 60
        seconds = remaining % 60

        timer_label.config(
            text=f"{minutes:02d}:{seconds:02d}"
        )

        if remaining <= 60:
            timer_label.config(fg="#FF9B83")
        else:
            timer_label.config(fg=WHITE)

        if remaining <= 0:
            finish_exam(auto_submit=True)
            return

        timer_id[0] = window.after(250, update_timer)

    # ---------------- FINISH EXAM ----------------

    def finish_exam(auto_submit=False):

        if submitted[0]:
            return

        save_answer(current[0])

        if not auto_submit:

            confirm = messagebox.askyesno(
                "Submit Examination",
                "Are you sure you want to submit your examination?",
                parent=window
            )

            if not confirm:
                return

        submitted[0] = True

        if timer_id[0] is not None:
            try:
                window.after_cancel(timer_id[0])
            except tk.TclError:
                pass

        # Calculate score
        score = 0

        for index, question in enumerate(questions):

            correct = str(question[7]).strip().upper()
            chosen = answers.get(index, "").strip().upper()

            if chosen == correct:
                score += int(question[8])

        percentage = (
            (score / total_marks) * 100
            if total_marks > 0 else 0
        )

        # Save result along with subject name
        save_result(
            student["id"],
            score,
            total_marks,
            subject
        )

        # Clear examination screen
        for widget in window.winfo_children():
            widget.destroy()

        window.protocol("WM_DELETE_WINDOW", window.destroy)

        # ---------------- RESULT SCREEN ----------------

        result_frame = tk.Frame(window, bg=BG)
        result_frame.pack(fill="both", expand=True)

        tk.Label(
            result_frame,
            text="EXAMINATION COMPLETED",
            font=("Segoe UI", 24, "bold"),
            bg=BG,
            fg=BROWN
        ).pack(pady=(95, 15))

        tk.Label(
            result_frame,
            text=subject,
            font=("Segoe UI", 15, "bold"),
            bg=BG,
            fg=TERRACOTTA
        ).pack(pady=8)

        tk.Label(
            result_frame,
            text="Your Final Score",
            font=("Segoe UI", 13),
            bg=BG,
            fg=MUTED
        ).pack(pady=8)

        tk.Label(
            result_frame,
            text=f"{score} / {total_marks}",
            font=("Segoe UI", 42, "bold"),
            bg=BG,
            fg=OLIVE
        ).pack(pady=10)

        tk.Label(
            result_frame,
            text=f"Percentage: {percentage:.2f}%",
            font=("Segoe UI", 19, "bold"),
            bg=BG,
            fg=TERRACOTTA
        ).pack(pady=10)

        if percentage >= 40:
            status = "Congratulations! You passed."
            status_color = GREEN
        else:
            status = "Keep practising. You can improve!"
            status_color = RED

        tk.Label(
            result_frame,
            text=status,
            font=("Segoe UI", 13, "bold"),
            bg=BG,
            fg=status_color
        ).pack(pady=10)

        if auto_submit:
            message = (
                "Your time is over. Your examination "
                "was submitted automatically."
            )
        else:
            message = (
                "Your examination has been submitted successfully."
            )

        tk.Label(
            result_frame,
            text=message,
            font=("Segoe UI", 10),
            bg=BG,
            fg=MUTED
        ).pack(pady=15)

        tk.Button(
            result_frame,
            text="Close",
            font=("Segoe UI", 11, "bold"),
            bg=TERRACOTTA,
            fg=WHITE,
            activebackground=TERRACOTTA_DARK,
            activeforeground=WHITE,
            relief="flat",
            cursor="hand2",
            command=window.destroy
        ).pack(pady=15, ipadx=35, ipady=10)

    # ---------------- CLOSE EXAMINATION ----------------

    def close_exam():

        if submitted[0]:
            window.destroy()
            return

        confirm = messagebox.askyesno(
            "Exit Examination",
            "Are you sure you want to close the examination?",
            parent=window
        )

        if confirm:

            if timer_id[0] is not None:
                try:
                    window.after_cancel(timer_id[0])
                except tk.TclError:
                    pass

            window.destroy()

    window.protocol("WM_DELETE_WINDOW", close_exam)

    # Start the examination timer and first question
    display_question()
    update_timer()
