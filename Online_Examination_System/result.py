
import tkinter as tk
from tkinter import ttk, messagebox

from database import get_student_results


# SOFT CLAY THEME
BG = "#F5EFE6"
CARD = "#FFFDF9"
TERRACOTTA = "#B86F52"
TERRACOTTA_DARK = "#96563F"
BROWN = "#49372D"
TEXT = "#57483D"
MUTED = "#968779"
OLIVE = "#78836A"
BORDER = "#E8DED1"
GREEN = "#637B58"
RED = "#B85C50"


def show_results(parent, student):

    window = tk.Toplevel(parent)
    window.title("Examify | My Results")
    window.geometry("1050x680")
    window.minsize(850, 550)
    window.configure(bg=BG)

    # HEADER
    header = tk.Frame(window, bg=BROWN, height=90)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="MY EXAMINATION RESULTS",
        font=("Segoe UI", 21, "bold"),
        bg=BROWN,
        fg="#FFFDF9"
    ).pack(side="left", padx=30, pady=25)

    tk.Label(
        header,
        text="EXAMIFY",
        font=("Segoe UI", 12, "bold"),
        bg=BROWN,
        fg="#D9B99F"
    ).pack(side="right", padx=30)

    content = tk.Frame(window, bg=BG)
    content.pack(fill="both", expand=True, padx=30, pady=22)

    tk.Label(
        content,
        text=f"Hello, {student['full_name']}",
        font=("Segoe UI", 20, "bold"),
        bg=BG,
        fg=BROWN
    ).pack(anchor="w")

    tk.Label(
        content,
        text="Track your performance across all examination subjects.",
        font=("Segoe UI", 10),
        bg=BG,
        fg=MUTED
    ).pack(anchor="w", pady=(4, 18))

    results = get_student_results(student["id"])

    # CALCULATE SUMMARY
    total_exams = len(results)

    percentages = []
    passed = 0

    for result in results:
        score = result[2]
        total = result[3]

        percentage = (
            (score / total) * 100
            if total and total > 0 else 0
        )

        percentages.append(percentage)

        if percentage >= 40:
            passed += 1

    average = (
        sum(percentages) / len(percentages)
        if percentages else 0
    )

    # SUMMARY CARDS
    summary = tk.Frame(content, bg=BG)
    summary.pack(fill="x", pady=(0, 18))

    def summary_card(title, value, color):
        card = tk.Frame(
            summary,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=1
        )
        card.pack(side="left", fill="both", expand=True, padx=(0, 12))

        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg=MUTED
        ).pack(anchor="w", padx=18, pady=(13, 3))

        tk.Label(
            card,
            text=value,
            font=("Segoe UI", 22, "bold"),
            bg=CARD,
            fg=color
        ).pack(anchor="w", padx=18, pady=(0, 13))

    summary_card("TOTAL EXAMS", str(total_exams), BROWN)
    summary_card("AVERAGE SCORE", f"{average:.1f}%", TERRACOTTA)
    summary_card("EXAMS PASSED", str(passed), GREEN)

    # RESULTS TABLE CARD
    table_card = tk.Frame(
        content,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    table_card.pack(fill="both", expand=True)

    tk.Label(
        table_card,
        text="Subject-wise Performance",
        font=("Segoe UI", 15, "bold"),
        bg=CARD,
        fg=BROWN
    ).pack(anchor="w", padx=20, pady=(17, 4))

    tk.Label(
        table_card,
        text="Every completed examination is listed separately.",
        font=("Segoe UI", 9),
        bg=CARD,
        fg=MUTED
    ).pack(anchor="w", padx=20, pady=(0, 12))

    # TABLE STYLE
    style = ttk.Style()
    style.theme_use("clam")

    style.configure(
        "Clay.Treeview",
        font=("Segoe UI", 10),
        rowheight=38,
        background=CARD,
        fieldbackground=CARD,
        foreground=TEXT,
        borderwidth=0
    )

    style.configure(
        "Clay.Treeview.Heading",
        font=("Segoe UI", 10, "bold"),
        background="#EFE4D8",
        foreground=BROWN,
        relief="flat"
    )

    style.map(
        "Clay.Treeview",
        background=[("selected", "#EAD4C4")],
        foreground=[("selected", BROWN)]
    )

    table_frame = tk.Frame(table_card, bg=CARD)
    table_frame.pack(fill="both", expand=True, padx=18, pady=(0, 10))

    columns = (
        "id",
        "subject",
        "score",
        "total",
        "percentage",
        "status",
        "date"
    )

    table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        style="Clay.Treeview",
        selectmode="browse"
    )

    headings = {
        "id": "Result ID",
        "subject": "Subject",
        "score": "Marks",
        "total": "Total",
        "percentage": "Percentage",
        "status": "Status",
        "date": "Exam Date"
    }

    widths = {
        "id": 75,
        "subject": 145,
        "score": 85,
        "total": 85,
        "percentage": 105,
        "status": 95,
        "date": 145
    }

    for col in columns:
        table.heading(col, text=headings[col])
        table.column(
            col,
            anchor="center",
            width=widths[col],
            minwidth=65
        )

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=table.yview
    )

    table.configure(yscrollcommand=scrollbar.set)

    table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    table.tag_configure("pass", foreground=GREEN)
    table.tag_configure("fail", foreground=RED)

    # STORE DETAILS FOR SELECTED RESULTS
    result_details = {}

    if not results:

        tk.Label(
            table_card,
            text="No examination results available yet.\nComplete an examination to see your results here.",
            font=("Segoe UI", 12),
            bg=CARD,
            fg=MUTED,
            justify="center"
        ).pack(pady=30)

    else:

        for result in results:

            result_id = result[0]
            score = result[2]
            total = result[3]
            exam_date = result[5]
            subject = result[6] if len(result) > 6 and result[6] else "General"

            percentage = (
                (score / total) * 100
                if total and total > 0 else 0
            )

            status = "PASS" if percentage >= 40 else "FAIL"

            tag = "pass" if status == "PASS" else "fail"

            table.insert(
                "",
                "end",
                iid=str(result_id),
                values=(
                    result_id,
                    subject,
                    f"{score}",
                    f"{total}",
                    f"{percentage:.2f}%",
                    status,
                    exam_date
                ),
                tags=(tag,)
            )

            result_details[str(result_id)] = {
                "subject": subject,
                "score": score,
                "total": total,
                "percentage": percentage,
                "status": status,
                "date": exam_date
            }

    # VIEW SELECTED RESULT
    def view_details():

        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Result",
                "Please select an examination result first.",
                parent=window
            )
            return

        details = result_details[selected[0]]

        detail_window = tk.Toplevel(window)
        detail_window.title("Examination Details")
        detail_window.geometry("430x460")
        detail_window.configure(bg=BG)
        detail_window.resizable(False, False)

        tk.Label(
            detail_window,
            text="EXAMINATION DETAILS",
            font=("Segoe UI", 18, "bold"),
            bg=BROWN,
            fg=CARD,
            pady=18
        ).pack(fill="x")

        details_card = tk.Frame(
            detail_window,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=1
        )
        details_card.pack(fill="both", expand=True, padx=25, pady=25)

        tk.Label(
            details_card,
            text=details["subject"],
            font=("Segoe UI", 22, "bold"),
            bg=CARD,
            fg=TERRACOTTA
        ).pack(pady=(22, 15))

        information = [
            ("Marks Obtained", f"{details['score']} / {details['total']}"),
            ("Percentage", f"{details['percentage']:.2f}%"),
            ("Examination Date", str(details["date"])),
            ("Result Status", details["status"])
        ]

        for label, value in information:

            row = tk.Frame(details_card, bg=CARD)
            row.pack(fill="x", padx=22, pady=10)

            tk.Label(
                row,
                text=label,
                font=("Segoe UI", 10),
                bg=CARD,
                fg=MUTED
            ).pack(side="left")

            value_color = (
                GREEN if value == "PASS"
                else RED if value == "FAIL"
                else BROWN
            )

            tk.Label(
                row,
                text=value,
                font=("Segoe UI", 10, "bold"),
                bg=CARD,
                fg=value_color
            ).pack(side="right")

        tk.Button(
            details_card,
            text="CLOSE",
            font=("Segoe UI", 10, "bold"),
            bg=TERRACOTTA,
            fg="white",
            activebackground=TERRACOTTA_DARK,
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=detail_window.destroy,
            padx=25,
            pady=9
        ).pack(pady=18)

    # BOTTOM BUTTON
    bottom = tk.Frame(content, bg=BG)
    bottom.pack(fill="x", pady=(12, 0))

    tk.Button(
        bottom,
        text="VIEW SELECTED RESULT",
        font=("Segoe UI", 10, "bold"),
        bg=TERRACOTTA,
        fg="white",
        activebackground=TERRACOTTA_DARK,
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        command=view_details,
        padx=18,
        pady=10
    ).pack(side="left")

    tk.Button(
        bottom,
        text="CLOSE",
        font=("Segoe UI", 10, "bold"),
        bg="#E9DED2",
        fg=BROWN,
        activebackground="#DCCBBB",
        relief="flat",
        cursor="hand2",
        command=window.destroy,
        padx=22,
        pady=10
    ).pack(side="right")
