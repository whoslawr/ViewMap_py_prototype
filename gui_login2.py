import customtkinter as ctk
from tkinter import messagebox
from auth2 import verify_credentials 

class LoginPage(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.authenticated = False
        self.username = None
        self.title("Autentificare Utilizator")
        self.geometry("400x400")
        self.resizable(False, False)
        self.configure(fg_color="#2b2b2b")

        self.label_title = ctk.CTkLabel(self, text="Bine ai venit pe ViewMap!", font=ctk.CTkFont(size=24, weight="bold"), text_color="#00bfff")
        self.label_title.pack(pady=(40, 10))

        self.label_subtitle = ctk.CTkLabel(self, text="Te rugăm să te autentifici pentru a continua", font=ctk.CTkFont(size=14), text_color="#d0d0d0")
        self.label_subtitle.pack(pady=(0, 30))

        self.entry_username = ctk.CTkEntry(self, placeholder_text="Nume utilizator")
        self.entry_username.pack(pady=10, ipady=8, padx=40)

        self.entry_password = ctk.CTkEntry(self, placeholder_text="Parolă", show="*")
        self.entry_password.pack(pady=10, ipady=8, padx=40)

        self.btn_login = ctk.CTkButton(self, text="Autentificare", command=self.login, fg_color="#00bfff", hover_color="#009acd")
        self.btn_login.pack(pady=25, ipadx=10, ipady=8)

    def login(self):
        username = self.entry_username.get().strip()
        password = self.entry_password.get().strip()
        if not username or not password:
            messagebox.showwarning("Atenție", "Completează toate câmpurile.")
            return

        try:
            if verify_credentials(username, password):
                messagebox.showinfo("Succes", f"Bine ai venit, {username}!")
                self.authenticated = True
                self.username = username
                self.destroy()
            else:
                messagebox.showerror("Eroare", "Nume utilizator sau parolă incorecte!")
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la autentificare: {e}")

if __name__ == "__main__":
    app = LoginPage()
    app.mainloop()