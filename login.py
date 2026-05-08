import customtkinter as ctk
import auth

class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Khoroch Koto — Login")
        self.geometry("460x600")
        self.resizable(False, False)
        self.configure(fg_color="#0a1a12")
        self.logged_in_user = None
        auth.create_auth_table()
        self._mode = "login"
        self._build()

    def _build(self):
        # logo
        ctk.CTkLabel(self, text="খরচ কতো",
                     font=("Segoe UI", 32, "bold"),
                     text_color="#00c896").pack(pady=(40, 4))
        ctk.CTkLabel(self, text="Khoroch Koto",
                     font=("Segoe UI", 14),
                     text_color="#3d9970").pack()
        ctk.CTkLabel(self, text="Personal Finance Tracker",
                     font=("Segoe UI", 11),
                     text_color="#2a5a38").pack(pady=(0, 24))

        # card
        card = ctk.CTkFrame(self, fg_color="#0d1f1a",
                            corner_radius=16,
                            border_width=1,
                            border_color="#1a3a2a")
        card.pack(padx=40, fill="x")

        # tab row
        tab_row = ctk.CTkFrame(card, fg_color="#0a2a1e",
                               corner_radius=10)
        tab_row.pack(fill="x", padx=16, pady=(16, 12))

        self._login_tab = ctk.CTkButton(
            tab_row, text="Login",
            width=150, height=36, corner_radius=8,
            font=("Segoe UI", 13, "bold"),
            fg_color="#00c896", hover_color="#00a87a",
            text_color="#0a1a12",
            command=self._switch_login)
        self._login_tab.pack(side="left", padx=4, pady=4)

        self._reg_tab = ctk.CTkButton(
            tab_row, text="Register",
            width=150, height=36, corner_radius=8,
            font=("Segoe UI", 13),
            fg_color="transparent",
            hover_color="#0f2e20",
            text_color="#7abf9a",
            command=self._switch_register)
        self._reg_tab.pack(side="left", padx=4, pady=4)

        # username
        ctk.CTkLabel(card, text="Username",
                     font=("Segoe UI", 12),
                     text_color="#3d9970").pack(
            anchor="w", padx=20, pady=(4, 0))
        self._e_user = ctk.CTkEntry(
            card, placeholder_text="Enter username",
            height=42, corner_radius=8,
            font=("Segoe UI", 13),
            fg_color="#0f2e20", border_color="#1a5a38",
            text_color="#d4f5e2",
            placeholder_text_color="#3d7a58")
        self._e_user.pack(fill="x", padx=20, pady=6)

        # password
        ctk.CTkLabel(card, text="Password",
                     font=("Segoe UI", 12),
                     text_color="#3d9970").pack(
            anchor="w", padx=20, pady=(4, 0))
        self._e_pass = ctk.CTkEntry(
            card, placeholder_text="Enter password",
            show="●", height=42, corner_radius=8,
            font=("Segoe UI", 13),
            fg_color="#0f2e20", border_color="#1a5a38",
            text_color="#d4f5e2",
            placeholder_text_color="#3d7a58")
        self._e_pass.pack(fill="x", padx=20, pady=6)

        # confirm password — always in layout, just hidden
        self._confirm_label = ctk.CTkLabel(
            card, text="Confirm Password",
            font=("Segoe UI", 12),
            text_color="#3d9970")
        self._e_confirm = ctk.CTkEntry(
            card, placeholder_text="Re-enter password",
            show="●", height=42, corner_radius=8,
            font=("Segoe UI", 13),
            fg_color="#0f2e20", border_color="#1a5a38",
            text_color="#d4f5e2",
            placeholder_text_color="#3d7a58")

        # pack them but immediately hide
        self._confirm_label.pack(
            anchor="w", padx=20, pady=(4, 0))
        self._e_confirm.pack(fill="x", padx=20, pady=6)
        self._confirm_label.pack_forget()
        self._e_confirm.pack_forget()

        # action button
        self._action_btn = ctk.CTkButton(
            card, text="Login",
            height=46, corner_radius=10,
            font=("Segoe UI", 14, "bold"),
            fg_color="#00c896", hover_color="#00a87a",
            text_color="#0a1a12",
            command=self._handle_action)
        self._action_btn.pack(fill="x", padx=20, pady=(16, 8))

        self._msg = ctk.CTkLabel(
            card, text="",
            font=("Segoe UI", 12),
            wraplength=340)
        self._msg.pack(pady=(0, 16))

        self.bind("<Return>", lambda e: self._handle_action())

    def _switch_login(self):
        self._mode = "login"
        self._login_tab.configure(
            fg_color="#00c896", text_color="#0a1a12")
        self._reg_tab.configure(
            fg_color="transparent", text_color="#7abf9a")
        self._confirm_label.pack_forget()
        self._e_confirm.pack_forget()
        self._action_btn.configure(text="Login")
        self._msg.configure(text="")
        self._e_confirm.delete(0, "end")

    def _switch_register(self):
        self._mode = "register"
        self._reg_tab.configure(
            fg_color="#00c896", text_color="#0a1a12")
        self._login_tab.configure(
            fg_color="transparent", text_color="#7abf9a")
        # insert before the action button
        self._confirm_label.pack(
            anchor="w", padx=20, pady=(4, 0),
            before=self._action_btn)
        self._e_confirm.pack(
            fill="x", padx=20, pady=6,
            before=self._action_btn)
        self._action_btn.configure(text="Create Account")
        self._msg.configure(text="")

    def _handle_action(self):
        username = self._e_user.get().strip()
        password = self._e_pass.get().strip()

        if not username or not password:
            self._msg.configure(
                text="⚠ Please fill all fields.",
                text_color="#ef5350")
            return

        if self._mode == "register":
            confirm = self._e_confirm.get().strip()
            if len(password) < 6:
                self._msg.configure(
                    text="⚠ Password must be at least "
                         "6 characters.",
                    text_color="#ef5350")
                return
            if password != confirm:
                self._msg.configure(
                    text="⚠ Passwords do not match.",
                    text_color="#ef5350")
                return
            ok, msg = auth.register_user(username, password)
            if ok:
                self._msg.configure(
                    text="✅ " + msg + " Please login.",
                    text_color="#00c896")
                self._switch_login()
            else:
                self._msg.configure(
                    text="⚠ " + msg,
                    text_color="#ef5350")
        else:
            ok, msg = auth.login_user(username, password)
            if ok:
                self.logged_in_user = username
                self.destroy()
            else:
                self._msg.configure(
                    text="⚠ " + msg,
                    text_color="#ef5350")