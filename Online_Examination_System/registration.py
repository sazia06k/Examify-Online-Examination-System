
import tkinter as tk
import hashlib
import secrets
import re

from database import register_student, get_student_by_email
from dashboard import show_dashboard


# SOFT CLAY THEME
BG = "#F5EFE6"
CARD = "#FFFDF9"
TERRACOTTA = "#B86F52"
TERRACOTTA_DARK = "#96563F"
BROWN = "#49372D"
TEXT = "#57483D"
MUTED = "#968779"
BORDER = "#E8DED1"
LIGHT = "#EFE4D8"
RED = "#B85C50"


def hash_password(password):
    salt = secrets.token_bytes(16)
    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, 200000
    )
    return salt.hex() + ":" + hashed.hex()


def verify_password(password, stored):
    try:
        salt_hex, hash_hex = stored.split(":")
        salt = bytes.fromhex(salt_hex)

        new_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), salt, 200000
        )

        return secrets.compare_digest(new_hash.hex(), hash_hex)

    except (ValueError, TypeError, AttributeError):
        return False


def show_registration(parent):

    window = tk.Toplevel(parent)
    window.title("Examify | Student Access")
    window.geometry("850x820")
    window.minsize(750, 620)
    window.configure(bg=BG)
    window.transient(parent)

    is_login = tk.BooleanVar(value=True)
    show_password = tk.BooleanVar(value=False)
    fields = {}

    # HEADER
    header = tk.Frame(window, bg=BROWN, height=115)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="✦ EXAMIFY",
        font=("Segoe UI", 27, "bold"),
        bg=BROWN,
        fg=CARD
    ).pack(pady=(24, 5))

    tk.Label(
        header,
        text="Your learning journey starts here",
        font=("Segoe UI", 11),
        bg=BROWN,
        fg="#D9B99F"
    ).pack()

    # MAIN CARD
    card = tk.Frame(
        window,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    card.pack(fill="both", expand=True, padx=115, pady=12)

    tk.Label(
        card,
        text="Welcome to Examify",
        font=("Segoe UI", 23, "bold"),
        bg=CARD,
        fg=BROWN
    ).pack(pady=(18, 4))

    tk.Label(
        card,
        text="Sign in to continue your examination journey",
        font=("Segoe UI", 10),
        bg=CARD,
        fg=MUTED
    ).pack(pady=(0, 14))

    # LOGIN / REGISTER TABS
    switch = tk.Frame(card, bg=LIGHT)
    switch.pack(fill="x", padx=40, pady=(0, 12))

    def make_field(label, key, password=False):

        frame = tk.Frame(card, bg=CARD)
        frame.pack(fill="x", padx=48, pady=4)

        tk.Label(
            frame,
            text=label,
            font=("Segoe UI", 10, "bold"),
            bg=CARD,
            fg=TEXT
        ).pack(anchor="w")

        entry = tk.Entry(
            frame,
            font=("Segoe UI", 11),
            bg="#FBF8F2",
            fg=TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=TERRACOTTA
        )

        if password:
            entry.config(show="*")

        entry.pack(fill="x", ipady=9, pady=(4, 2))

        error = tk.Label(
            frame,
            text="",
            font=("Segoe UI", 9),
            bg=CARD,
            fg=RED
        )
        error.pack(anchor="w")

        fields[key] = (entry, error, frame)

    make_field("Full Name", "name")
    make_field("Email Address", "email")
    make_field("Phone Number", "phone")
    make_field("Password", "password", password=True)

    # SHOW PASSWORD
    password_options = tk.Frame(card, bg=CARD)
    password_options.pack(fill="x", padx=48, pady=(0, 3))

    def toggle_password():

        visible = show_password.get()

        fields["password"][0].config(
            show="" if visible else "*"
        )

    tk.Checkbutton(
        password_options,
        text="Show password",
        variable=show_password,
        command=toggle_password,
        font=("Segoe UI", 9),
        bg=CARD,
        fg=MUTED,
        activebackground=CARD,
        activeforeground=BROWN,
        selectcolor=CARD
    ).pack(anchor="w")

    # BUTTONS
    def clear_fields():

        for entry, error, frame in fields.values():
            entry.delete(0, tk.END)
            error.config(text="")

        show_password.set(False)
        fields["password"][0].config(show="*")

    def set_mode(login):

        is_login.set(login)
        clear_fields()

        # Hide registration-only fields
        fields["name"][2].pack_forget()
        fields["phone"][2].pack_forget()

        if not login:
            fields["name"][2].pack(
                fill="x",
                padx=48,
                pady=4,
                before=fields["email"][2]
            )

            fields["phone"][2].pack(
                fill="x",
                padx=48,
                pady=4,
                before=fields["password"][2]
            )

        login_btn.config(
            bg=TERRACOTTA if login else LIGHT,
            fg=CARD if login else BROWN
        )

        register_btn.config(
            bg=TERRACOTTA if not login else LIGHT,
            fg=CARD if not login else BROWN
        )

        heading.config(
            text="Student Login" if login else "Create Student Account"
        )

        subtitle.config(
            text="Welcome back! Please enter your details."
            if login else "Fill in your details to get started."
        )

        action.config(
            text="LOGIN TO EXAMIFY" if login else "CREATE ACCOUNT"
        )

    login_btn = tk.Button(
        switch,
        text="Login",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        command=lambda: set_mode(True)
    )
    login_btn.pack(side="left", expand=True, fill="x", padx=4, pady=4)

    register_btn = tk.Button(
        switch,
        text="Register",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        command=lambda: set_mode(False)
    )
    register_btn.pack(side="left", expand=True, fill="x", padx=4, pady=4)

    heading = tk.Label(
        card,
        text="Student Login",
        font=("Segoe UI", 15, "bold"),
        bg=CARD,
        fg=BROWN
    )
    heading.pack(pady=(0, 3))

    subtitle = tk.Label(
        card,
        text="Welcome back! Please enter your details.",
        font=("Segoe UI", 9),
        bg=CARD,
        fg=MUTED
    )
    subtitle.pack(pady=(0, 5))

    def show_error(key, message):

        fields[key][1].config(text=message)
        fields[key][0].focus_set()

    # SUBMIT LOGIN OR REGISTRATION
    def submit():

        for entry, error, frame in fields.values():
            error.config(text="")

        email = fields["email"][0].get().strip().lower()
        password = fields["password"][0].get()

        if not email or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", email
        ):
            show_error("email", "Please enter a valid email address.")
            return

        if not password:
            show_error("password", "Please enter your password.")
            return

        if is_login.get():

            student = get_student_by_email(email)

            if not student:
                show_error(
                    "email",
                    "No account found. Please register first."
                )
                return

            if not verify_password(
                password, student["password_hash"]
            ):
                show_error(
                    "password",
                    "Incorrect password. Please try again."
                )
                return

            window.destroy()
            show_dashboard(parent, student)

        else:

            name = fields["name"][0].get().strip()
            phone = fields["phone"][0].get().strip()

            if not re.fullmatch(
                r"[A-Za-z][A-Za-z .'-]*", name
            ):
                show_error("name", "Please enter a valid full name.")
                return

            if not re.fullmatch(r"[0-9]{10}", phone):
                show_error("phone", "Enter a valid 10-digit phone number.")
                return

            if len(password) < 8:
                show_error(
                    "password",
                    "Password must contain at least 8 characters."
                )
                return

            secured = hash_password(password)

            try:

                success = register_student(
                    name, email, phone, secured
                )

                if success:

                    student = get_student_by_email(email)

                    if student:
                        window.destroy()
                        show_dashboard(parent, student)
                    else:
                        messagebox.showerror(
                            "Registration Error",
                            "Account created, but student details could not be loaded.",
                            parent=window
                        )

                else:
                    show_error(
                        "email",
                        "This email is already registered."
                    )

            except Exception as error:

                show_error("email", str(error))

    action = tk.Button(
        card,
        text="LOGIN TO EXAMIFY",
        font=("Segoe UI", 11, "bold"),
        bg=TERRACOTTA,
        fg=CARD,
        activebackground=TERRACOTTA_DARK,
        activeforeground=CARD,
        relief="flat",
        cursor="hand2",
        command=submit
    )
    action.pack(fill="x", padx=48, pady=(10, 18), ipady=11)

    set_mode(True)

    window.grab_set()
