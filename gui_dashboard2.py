import customtkinter as ctk
from tkinter import messagebox
from tkinter import ttk
from tkinter.simpledialog import askstring
from mongo_conn import users, clients, cameras, camera_logs, user_login_logs
from auth2 import hash_password
from bson.objectid import ObjectId

class DashboardPage(ctk.CTk):
    def __init__(self, username):
        super().__init__()
        self.title("Dashboard Cameras")
        self.geometry("900x620")

        self.current_page = 0
        self.items_per_page = 10

        self.filter_type = ctk.StringVar(value="model")
        self.filter_value = ctk.StringVar()

        self.label = ctk.CTkLabel(self, text="Lista Camerelor", font=("Arial", 20))
        self.label.pack(pady=10)

        filter_frame = ctk.CTkFrame(self)
        filter_frame.pack(pady=5)

        self.combo_filter = ttk.Combobox(filter_frame, values=["model", "client_id"])
        self.combo_filter.set("model")
        self.combo_filter.bind("<<ComboboxSelected>>", self.on_filter_type_change)
        self.combo_filter.pack(side="left", padx=5)

        self.entry_filter = ctk.CTkEntry(filter_frame, textvariable=self.filter_value, placeholder_text="Valoare filtru")
        self.entry_filter.pack(side="left", padx=5)

        self.btn_filter = ctk.CTkButton(filter_frame, text="Aplică Filtru", command=self.apply_filter)
        self.btn_filter.pack(side="left", padx=5)

        self.btn_refresh = ctk.CTkButton(filter_frame, text="Resetare/Refresh", command=self.reset_filters)
        self.btn_refresh.pack(side="left", padx=5)

        self.textbox = ctk.CTkTextbox(self, width=850, height=320)
        self.textbox.pack(pady=10)

        frame_buttons = ctk.CTkFrame(self)
        frame_buttons.pack(pady=5)

        self.btn_prev = ctk.CTkButton(frame_buttons, text="Pagina anterioară", command=self.prev_page)
        self.btn_prev.grid(row=0, column=0, padx=5)

        self.btn_next = ctk.CTkButton(frame_buttons, text="Pagina următoare", command=self.next_page)
        self.btn_next.grid(row=0, column=1, padx=5)

        self.btn_add = ctk.CTkButton(frame_buttons, text="Adaugă cameră", command=self.open_add_camera_window)
        self.btn_add.grid(row=0, column=2, padx=5)

        self.btn_edit = ctk.CTkButton(frame_buttons, text="Editează cameră", command=self.open_edit_camera_window)
        self.btn_edit.grid(row=0, column=3, padx=5)

        self.btn_delete = ctk.CTkButton(frame_buttons, text="Șterge cameră", command=self.delete_camera)
        self.btn_delete.grid(row=0, column=4, padx=5)

        self.btn_count_logs_for_client = ctk.CTkButton(
            frame_buttons,
            text="Numără loguri client",
            command=self.count_logs_for_client
        )
        self.btn_count_logs_for_client.grid(row=0, column=5, padx=5)

        self.btn_users = ctk.CTkButton(frame_buttons, text="Gestionare Utilizatori", command=self.open_users_page)
        self.btn_users.grid(row=0, column=6, padx=5)

        self.load_cameras()

    def on_filter_type_change(self, event):
        self.filter_type.set(self.combo_filter.get())

    def apply_filter(self):
        self.current_page = 0
        self.load_cameras()

    def reset_filters(self):
        self.filter_value.set("")
        self.combo_filter.set("model")
        self.current_page = 0
        self.load_cameras()

    def load_cameras(self):
        self.textbox.delete("0.0", "end")
        try:
            filter_col = self.combo_filter.get()
            filter_val = self.filter_value.get().strip()

            query = {}
            if filter_val:
                if filter_col == "client_id":
                    try:
                        query["client_id"] = int(filter_val)
                    except ValueError:
                        query["client_id"] = -1
                else:
                    query[filter_col] = {"$regex": filter_val, "$options": "i"}

            skip = self.current_page * self.items_per_page
            result = cameras.find(query).sort("_id", 1).skip(skip).limit(self.items_per_page)
            cam_list = list(result)

            self.textbox.insert("end", f"{'ID':<8} {'Location':<25} {'Model':<15} {'Status':<10} {'Client ID':<10}\n")
            self.textbox.insert("end", "-"*80 + "\n")
            for cam in cam_list:
                status = cam.get("status", "offline").capitalize()
                self.textbox.insert(
                    "end",
                    f"{str(cam.get('id', cam.get('_id'))):<8} {cam.get('location',''):<25} {cam.get('model',''):<15} {status:<10} {cam.get('client_id','')}\n"
                )

        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea camerelor: {e}")

    def next_page(self):
        self.current_page += 1
        self.load_cameras()

    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.load_cameras()

    def open_add_camera_window(self):
        CameraEditWindow(self, "add")

    def open_edit_camera_window(self):
        selected_id = self.ask_for_id("Editează cameră")
        if selected_id is not None:
            CameraEditWindow(self, "edit", selected_id)

    def delete_camera(self):
        selected_id = self.ask_for_id("Șterge cameră")
        if not selected_id:
            return
        confirm = messagebox.askyesno("Confirmare", f"Sigur ștergi camera cu ID {selected_id}?")
        if confirm:
            try:
                cameras.delete_one({"id": selected_id})
                camera_logs.delete_many({"camera_id": selected_id})
                messagebox.showinfo("Succes", "Camera și logurile ei au fost șterse!")
                self.load_cameras()
            except Exception as e:
                messagebox.showerror("Eroare", f"Eroare la ștergerea camerei: {e}")

    def ask_for_id(self, title):
        id_str = askstring(title, "Introdu ID-ul:")
        if id_str and id_str.isdigit():
            return int(id_str)
        else:
            messagebox.showwarning("Atenție", "ID invalid!")
            return None

    def count_logs_for_client(self):
        client_id = self.ask_for_id("Numără loguri pentru client")
        if not client_id:
            return
        try:
            camera_ids = [cam["id"] for cam in cameras.find({"client_id": client_id})]
            log_count = camera_logs.count_documents({"camera_id": {"$in": camera_ids}})
            messagebox.showinfo("Număr loguri", f"Clientul cu ID {client_id} are {log_count} loguri.")
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la numărarea logurilor pentru client: {e}")

    def open_users_page(self):
        UsersPage()


class CameraEditWindow(ctk.CTkToplevel):
    def __init__(self, parent, mode, camera_id=None):
        super().__init__(parent)
        self.parent = parent
        self.mode = mode
        self.camera_id = camera_id
        self.geometry("400x350")
        self.title("Adaugă cameră" if mode == "add" else "Editează cameră")

        self.label_location = ctk.CTkLabel(self, text="Location:")
        self.label_location.pack(pady=5)
        self.entry_location = ctk.CTkEntry(self)
        self.entry_location.pack(pady=5)

        self.label_model = ctk.CTkLabel(self, text="Model:")
        self.label_model.pack(pady=5)
        self.entry_model = ctk.CTkEntry(self)
        self.entry_model.pack(pady=5)

        self.label_client_id = ctk.CTkLabel(self, text="Client ID:")
        self.label_client_id.pack(pady=5)
        self.entry_client_id = ctk.CTkEntry(self)
        self.entry_client_id.pack(pady=5)

        self.status_var = ctk.BooleanVar(value=True)
        self.checkbox_status = ctk.CTkCheckBox(self, text="Online", variable=self.status_var)
        self.checkbox_status.pack(pady=10)

        self.btn_save = ctk.CTkButton(self, text="Salvează", command=self.save_camera)
        self.btn_save.pack(pady=10)

        if mode == "edit" and camera_id:
            self.load_camera()

    def load_camera(self):
        try:
            cam = cameras.find_one({"id": self.camera_id})
            if cam:
                self.entry_location.insert(0, cam.get("location", ""))
                self.entry_model.insert(0, cam.get("model", ""))
                self.status_var.set(cam.get("status", "online") == "online")
                self.entry_client_id.insert(0, cam.get("client_id", ""))
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea camerei: {e}")

    def save_camera(self):
        location = self.entry_location.get().strip()
        model = self.entry_model.get().strip()
        client_id = self.entry_client_id.get().strip()
        status = 'online' if self.status_var.get() else 'offline'

        if not location or not model or not client_id.isdigit():
            messagebox.showwarning("Atenție", "Toate câmpurile trebuie completate corect!")
            return

        try:
            if self.mode == "add":
                last = cameras.find_one(sort=[("id", -1)])
                new_id = 1 if not last else last["id"] + 1

                cameras.insert_one({
                    "id": new_id,
                    "location": location,
                    "model": model,
                    "status": status,
                    "client_id": int(client_id)
                })
                camera_logs.insert_one({
                    "camera_id": new_id,
                    "event_type": "info",
                    "description": "Camera adăugată în sistem"
                })

            else:
                cameras.update_one(
                    {"id": self.camera_id},
                    {"$set": {
                        "location": location,
                        "model": model,
                        "status": status,
                        "client_id": int(client_id)
                    }}
                )
            self.parent.load_cameras()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la salvarea camerei: {e}")

class UsersPage(ctk.CTkToplevel):
    def __init__(self):
        super().__init__()
        self.title("Gestionare Utilizatori")
        self.geometry("700x500")

        self.label = ctk.CTkLabel(self, text="Lista Utilizatorilor", font=("Arial", 20))
        self.label.pack(pady=10)

        self.textbox = ctk.CTkTextbox(self, width=650, height=300)
        self.textbox.pack(pady=10)

        frame_buttons = ctk.CTkFrame(self)
        frame_buttons.pack(pady=5)

        self.btn_load_users = ctk.CTkButton(frame_buttons, text="Încarcă utilizatori", command=self.load_users)
        self.btn_load_users.grid(row=0, column=0, padx=5)

        self.btn_check_user_exists = ctk.CTkButton(frame_buttons, text="Verifică existența utilizator", command=self.check_user_exists)
        self.btn_check_user_exists.grid(row=0, column=1, padx=5)

        self.btn_update_password = ctk.CTkButton(frame_buttons, text="Actualizează parola", command=self.update_password)
        self.btn_update_password.grid(row=0, column=2, padx=5)

        self.btn_delete_user_if_no_cameras = ctk.CTkButton(frame_buttons, text="Șterge utilizator fără camere", command=self.delete_user_if_no_cameras)
        self.btn_delete_user_if_no_cameras.grid(row=0, column=3, padx=5)

        self.load_users()

    def load_users(self):
        self.textbox.delete("0.0", "end")
        try:
            pipeline = [
                {
                    "$lookup": {
                        "from": "clients",
                        "localField": "id",
                        "foreignField": "user_id",
                        "as": "client_info"
                    }
                }
            ]
            user_list = list(users.aggregate(pipeline))
            self.textbox.insert("end", f"{'UserID':<8}{'Username':<20}{'ClientID':<10}{'Company':<20}\n")
            self.textbox.insert("end", "-"*60 + "\n")
            for user in user_list:
                client = user.get("client_info", [{}])[0] if user.get("client_info") else {}
                self.textbox.insert(
                    "end",
                    f"{user.get('id','-'):<8}{user.get('username','-'):<20}{str(client.get('id','-')):<10}{client.get('company_name','-'):<20}\n"
                )
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea utilizatorilor: {e}")

    def check_user_exists(self):
        username = askstring("Verificare utilizator", "Introdu username:")
        if not username:
            return
        try:
            user = users.find_one({"username": username})
            exists = bool(user)
            messagebox.showinfo("Rezultat", f"Utilizatorul '{username}' există: {'Da' if exists else 'Nu'}")
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la verificarea utilizatorului: {e}")

    def update_password(self):
        username = askstring("Actualizare parolă", "Introdu username:")
        if not username:
            return
        new_password = askstring("Actualizare parolă", "Introdu noua parolă:")
        if not new_password:
            return
        hashed_password = hash_password(new_password)
        try:
            users.update_one(
                {"username": username},
                {"$set": {"password_hash": hashed_password}}
            )
            messagebox.showinfo("Succes", f"Parola pentru '{username}' a fost actualizată.")
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la actualizarea parolei: {e}")

    def delete_user_if_no_cameras(self):
        client_id = askstring("Șterge client", "Introdu ID-ul clientului:")
        if not client_id or not client_id.isdigit():
            messagebox.showwarning("Atenție", "ID invalid!")
            return
        try:
            client = clients.find_one({"id": int(client_id)})
            if not client:
                messagebox.showinfo("Rezultat", "Client inexistent!")
                return
            cam_count = cameras.count_documents({"client_id": int(client_id)})
            if cam_count > 0:
                msg = "Clientul are camere, nu se poate șterge!"
            else:
                clients.delete_one({"id": int(client_id)})
                msg = "Clientul a fost șters!"
            messagebox.showinfo("Rezultat", msg)
            self.load_users()
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la ștergerea clientului: {e}")

def open_dashboard(username):
    app = DashboardPage(username)
    app.mainloop()