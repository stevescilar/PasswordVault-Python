import customtkinter as ctk
import sqlite3
import os
import base64
import pyperclip
from datetime import datetime
from PIL import Image
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.fernet import Fernet, InvalidToken
from tkinter import messagebox

# --- Logic Layer ---
class TitanLogic:
    def __init__(self, master_pwd):
        self.salt_file = "salt.bin"
        self.db_file = "vault.db"
        self.salt = self._get_salt()
        self.key = self._derive_key(master_pwd)
        self.fernet = Fernet(self.key)
        self._init_db()

    def _get_salt(self):
        if not os.path.exists(self.salt_file):
            salt = os.urandom(16)
            with open(self.salt_file, "wb") as f: f.write(salt)
            return salt
        return open(self.salt_file, "rb").read()

    def _derive_key(self, pwd):
        kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=self.salt, iterations=480000)
        return base64.urlsafe_b64encode(kdf.derive(pwd.encode()))

    def _init_db(self):
        with sqlite3.connect(self.db_file) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS vault (service TEXT, pwd TEXT, added TEXT)")

    def add_entry(self, service, pwd):
        ts = datetime.now().strftime("%d %b %Y, %H:%M")
        enc = self.fernet.encrypt(pwd.encode()).decode()
        with sqlite3.connect(self.db_file) as conn:
            conn.execute("INSERT INTO vault VALUES (?, ?, ?)", (service, enc, ts))

    def fetch_all(self):
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.execute("SELECT * FROM vault ORDER BY added DESC")
            return [(r[0], self.fernet.decrypt(r[1].encode()).decode(), r[2]) for r in cursor]

    def wipe_data(self):
        if os.path.exists(self.db_file): os.remove(self.db_file)
        if os.path.exists(self.salt_file): os.remove(self.salt_file)

# --- UI Layer ---
class TitanVaultPro(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Titan Vault Pro v2.0")
        self.geometry("480x680")
        self.failed_attempts = 0
        
        # Load the Interlocking Guardian Logo
        try:
            self.logo = ctk.CTkImage(Image.open("logo.png"), size=(100, 100))
            self.logo_label = ctk.CTkLabel(self, image=self.logo, text="")
            self.logo_label.pack(pady=(20, 0))
        except: pass

        self.show_login()

    def show_login(self):
        self.login_frame = ctk.CTkFrame(self, fg_color="#1e2e1e") # Forest Green Dark
        self.login_frame.pack(pady=30, padx=40, fill="both", expand=True)
        ctk.CTkLabel(self.login_frame, text="Secure Access", font=("Helvetica", 22, "bold"), text_color="#cd7f32").pack(pady=20) # Bronze color
        self.pwd_entry = ctk.CTkEntry(self.login_frame, placeholder_text="Master Password", show="*", height=40)
        self.pwd_entry.pack(pady=10, padx=30, fill="x")
        ctk.CTkButton(self.login_frame, text="Unlock", fg_color="#cd7f32", hover_color="#8b4513", command=self.unlock).pack(pady=20)

    def unlock(self):
        try:
            self.logic = TitanLogic(self.pwd_entry.get())
            self.logic.fetch_all() # Check password
            self.login_frame.destroy()
            self.show_vault()
        except:
            self.failed_attempts += 1
            if self.failed_attempts >= 5:
                TitanLogic("").wipe_data()
                messagebox.showerror("SECURITY WIPE", "Data destroyed due to too many failed attempts.")
                self.quit()
            else:
                messagebox.showerror("Access Denied", f"Incorrect Password. Attempt {self.failed_attempts}/5")

    def show_vault(self):
        self.v_frame = ctk.CTkFrame(self)
        self.v_frame.pack(pady=10, padx=20, fill="both", expand=True)

        self.serv_in = ctk.CTkEntry(self.v_frame, placeholder_text="Service (e.g. GitHub)")
        self.serv_in.pack(pady=5, padx=20, fill="x")
        self.pwd_in = ctk.CTkEntry(self.v_frame, placeholder_text="Password", show="*")
        self.pwd_in.pack(pady=5, padx=20, fill="x")
        ctk.CTkButton(self.v_frame, text="Store Encrypted", fg_color="#1e2e1e", border_color="#cd7f32", border_width=1, command=self.save).pack(pady=10)

        self.scroll = ctk.CTkScrollableFrame(self.v_frame, label_text="Your Protected Secrets")
        self.scroll.pack(pady=10, padx=10, fill="both", expand=True)
        self.refresh()

    def save(self):
        if self.serv_in.get() and self.pwd_in.get():
            self.logic.add_entry(self.serv_in.get(), self.pwd_in.get())
            self.serv_in.delete(0, 'end'); self.pwd_in.delete(0, 'end')
            self.refresh()

    def refresh(self):
        for w in self.scroll.winfo_children(): w.destroy()
        for s, p, t in self.logic.fetch_all():
            row = ctk.CTkFrame(self.scroll, fg_color="transparent")
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=f"{s}\n{t}", font=("Helvetica", 11), justify="left").pack(side="left", padx=10)
            ctk.CTkButton(row, text="Copy", width=60, command=lambda v=p: pyperclip.copy(v)).pack(side="right", padx=10)

if __name__ == "__main__":
    app = TitanVaultPro()
    app.mainloop()