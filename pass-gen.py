
import random
import sqlite3
from tkinter import *
from tkinter import messagebox


BG_MAIN      = "#0F0F1A"
BG_CARD      = "#1A1A2E"
BG_ENTRY     = "#16213E"
ACCENT       = "#00D4FF"
ACCENT2      = "#FF6B6B"
BTN_GENERATE = "#00D4FF"
BTN_ACCEPT   = "#00C896"
BTN_RESET    = "#FF6B6B"
BTN_COPY     = "#A78BFA"
TEXT_MAIN    = "#E2E8F0"
TEXT_DIM     = "#64748B"
TEXT_PASS    = "#00FF88"
BORDER       = "#2D3748"

FONT_TITLE   = ("Courier New", 22, "bold")
FONT_SUB     = ("Courier New", 9)
FONT_LABEL   = ("Segoe UI", 11, "bold")
FONT_ENTRY   = ("Courier New", 13)
FONT_BTN     = ("Segoe UI", 11, "bold")
FONT_PASS    = ("Courier New", 14, "bold")


def init_db():
    with sqlite3.connect("users.db") as db:
        db.cursor().execute(
            "CREATE TABLE IF NOT EXISTS users "
            "(Username TEXT NOT NULL, GeneratedPassword TEXT NOT NULL);"
        )
        db.commit()


def hover(btn, normal, dark):
    btn.bind("<Enter>", lambda e: btn.config(bg=dark, cursor="hand2"))
    btn.bind("<Leave>", lambda e: btn.config(bg=normal))


def get_strength(length):
    if length < 8:
        return "WEAK", "#FF4444"
    elif length < 12:
        return "MEDIUM", "#FFB347"
    elif length < 16:
        return "STRONG", "#00C896"
    else:
        return "VERY STRONG", "#00FF88"


class PasswordGeneratorApp:
    def __init__(self, master):
        self.master = master
        self.n_username         = StringVar()
        self.n_passwordlen      = StringVar()
        self.n_generatedpassword = StringVar()

        master.title("🔐 Password Generator")
        master.geometry("560x610")
        master.resizable(False, False)
        master.configure(bg=BG_MAIN)

        self._build_ui()

   
    def _build_ui(self):
        
        header = Frame(self.master, bg=BG_CARD, pady=22)
        header.pack(fill="x")
        Label(header, text="🔐  PASSWORD GENERATOR",
              font=FONT_TITLE, bg=BG_CARD, fg=ACCENT).pack()
        Label(header, text="Generate strong, secure passwords instantly",
              font=FONT_SUB, bg=BG_CARD, fg=TEXT_DIM).pack(pady=(4, 0))

        Frame(self.master, bg=ACCENT, height=2).pack(fill="x")

        
        card = Frame(self.master, bg=BG_CARD, padx=36, pady=26)
        card.pack(fill="both", expand=True, padx=20, pady=16)
        card.columnconfigure(0, weight=1)

        
        self._label(card, "👤  Username", row=0)
        self.textfield = self._entry(card, self.n_username, row=1)
        self.textfield.focus_set()

        
        self._label(card, "🔢  Password Length  (minimum: 6)", row=2, pt=14)
        self.length_field = self._entry(card, self.n_passwordlen, row=3)
        self.length_field.bind("<KeyRelease>", self._update_strength)

        
        self.strength_lbl = Label(card, text="", font=("Segoe UI", 9, "bold"),
                                  bg=BG_CARD, fg=TEXT_DIM)
        self.strength_lbl.grid(row=4, column=0, sticky="e", pady=(2, 0))

        
        self._label(card, "🔑  Generated Password", row=5, pt=14)
        pf = Frame(card, bg=BORDER, padx=1, pady=1)
        pf.grid(row=6, column=0, sticky="ew", pady=(4, 0))
        self.pass_field = Entry(pf, textvariable=self.n_generatedpassword,
                                font=FONT_PASS, fg=TEXT_PASS, bg=BG_ENTRY,
                                insertbackground=ACCENT, relief="flat", width=36)
        self.pass_field.pack(ipady=10, ipadx=8)

       
        copy_btn = Button(card, text="📋  Copy Password",
                          font=("Segoe UI", 9, "bold"), bg=BTN_COPY,
                          fg="white", relief="flat", cursor="hand2",
                          padx=12, pady=5, command=self._copy_password)
        copy_btn.grid(row=7, column=0, sticky="e", pady=(7, 0))
        hover(copy_btn, BTN_COPY, "#7C3AED")

        Frame(card, bg=BG_CARD, height=10).grid(row=8, column=0)

        
        gen_btn = Button(card, text="⚡   GENERATE PASSWORD",
                         font=FONT_BTN, bg=BTN_GENERATE, fg=BG_MAIN,
                         relief="flat", cursor="hand2", pady=11,
                         command=self._generate_pass)
        gen_btn.grid(row=9, column=0, sticky="ew")
        hover(gen_btn, BTN_GENERATE, "#009DBF")

        Frame(card, bg=BG_CARD, height=8).grid(row=10, column=0)

   
        row_frame = Frame(card, bg=BG_CARD)
        row_frame.grid(row=11, column=0, sticky="ew")
        row_frame.columnconfigure(0, weight=1)
        row_frame.columnconfigure(1, weight=1)

        save_btn = Button(row_frame, text="💾   SAVE",
                          font=FONT_BTN, bg=BTN_ACCEPT, fg="white",
                          relief="flat", cursor="hand2", pady=10,
                          command=self._accept_fields)
        save_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        hover(save_btn, BTN_ACCEPT, "#009970")

        rst_btn = Button(row_frame, text="🔄   RESET",
                         font=FONT_BTN, bg=BTN_RESET, fg="white",
                         relief="flat", cursor="hand2", pady=10,
                         command=self._reset_fields)
        rst_btn.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        hover(rst_btn, BTN_RESET, "#CC4444")

      
        self.status = Label(card,
                            text="💡  Enter a username and length, then click Generate.",
                            font=("Segoe UI", 9, "italic"), bg=BG_CARD,
                            fg=TEXT_DIM, anchor="w", wraplength=460)
        self.status.grid(row=12, column=0, sticky="w", pady=(16, 0))

    
    def _label(self, parent, text, row, pt=0):
        Label(parent, text=text, font=FONT_LABEL, bg=BG_CARD,
              fg=TEXT_DIM, anchor="w").grid(
              row=row, column=0, sticky="w", pady=(pt, 4))

    def _entry(self, parent, var, row):
        f = Frame(parent, bg=BORDER, padx=1, pady=1)
        f.grid(row=row, column=0, sticky="ew", pady=(0, 2))
        e = Entry(f, textvariable=var, font=FONT_ENTRY, fg=TEXT_MAIN,
                  bg=BG_ENTRY, insertbackground=ACCENT, relief="flat", width=44)
        e.pack(ipady=9, ipadx=6)
        return e

    def _update_strength(self, event=None):
        try:
            length = int(self.n_passwordlen.get())
            lbl, color = get_strength(length)
            self.strength_lbl.config(text=f"Strength: {lbl}", fg=color)
        except ValueError:
            self.strength_lbl.config(text="")

    def _copy_password(self):
        pwd = self.n_generatedpassword.get()
        if pwd:
            self.master.clipboard_clear()
            self.master.clipboard_append(pwd)
            self.status.config(text="📋  Password copied to clipboard!", fg=BTN_COPY)
        else:
            self.status.config(text="⚠️  No password yet. Click Generate first.", fg=ACCENT2)

   
    def _generate_pass(self):
        name = self.n_username.get().strip()
        leng = self.n_passwordlen.get().strip()

        if not name:
            messagebox.showerror("Error", "Username cannot be empty!")
            return
        if not name.isalpha():
            messagebox.showerror("Error", "Username must contain letters only.")
            self.textfield.delete(0, END)
            return
        try:
            length = int(leng)
        except ValueError:
            messagebox.showerror("Error", "Password length must be a valid number.")
            return
        if length < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters.")
            return

        upper   = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        lower   = list("abcdefghijklmnopqrstuvwxyz")
        special = list("@#%&()\"?!$^*")
        numbers = list("1234567890")

        u = random.randint(1, max(1, length - 3))
        l = random.randint(1, max(1, length - 2 - u))
        c = random.randint(1, max(1, length - 1 - u - l))
        n = max(1, length - u - l - c)

        password = (
            random.sample(upper,   min(u, len(upper)))   +
            random.sample(lower,   min(l, len(lower)))   +
            random.sample(special, min(c, len(special))) +
            random.sample(numbers, min(n, len(numbers)))
        )
        random.shuffle(password)
        gen_pwd = "".join(password[:length])

        self.n_generatedpassword.set(gen_pwd)
        lbl, color = get_strength(length)
        self.status.config(text=f"⚡  Password generated!   Strength: {lbl}", fg=color)

    def _accept_fields(self):
        username = self.n_username.get().strip()
        password = self.n_generatedpassword.get().strip()

        if not username or not password:
            messagebox.showwarning("Missing Info", "Please generate a password first.")
            return

        with sqlite3.connect("users.db") as db:
            cur = db.cursor()
            cur.execute("SELECT * FROM users WHERE Username = ?", (username,))
            if cur.fetchall():
                messagebox.showerror("Already Exists",
                                     "Username already saved. Use a different username.")
            else:
                cur.execute(
                    "INSERT INTO users(Username, GeneratedPassword) VALUES(?, ?)",
                    (username, password)
                )
                db.commit()
                messagebox.showinfo("✅ Saved!",
                                    f'Password for "{username}" saved successfully!')
                self.status.config(text=f"✅  Saved password for: {username}",
                                   fg=BTN_ACCEPT)

    def _reset_fields(self):
        self.n_username.set("")
        self.n_passwordlen.set("")
        self.n_generatedpassword.set("")
        self.strength_lbl.config(text="")
        self.status.config(text="🔄  Fields cleared. Ready for a new password.",
                           fg=TEXT_DIM)


if __name__ == "__main__":
    init_db()
    root = Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()