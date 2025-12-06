# ui.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
from pathlib import Path
import os
import uuid


from db import Database
from utils import IMAGES_DIR, save_image_and_create_thumbnail, make_safe_filename, validate_date_iso, export_to_csv


ADMIN_USER = 'elboff'
ADMIN_PASS = '123'


class LoginWindow(tk.Toplevel):
    def __init__(self, master, on_success):
        super().__init__(master)
        self.on_success = on_success
        self.title('Connexion')
        self.resizable(False, False)
        self.geometry('300x150')
        frm = ttk.Frame(self, padding=10)
        frm.pack(expand=True, fill='both')

        ttk.Label(frm, text='Utilisateur:').grid(row=0, column=0, sticky='w')
        self.user_entry = ttk.Entry(frm)
        self.user_entry.grid(row=0, column=1)

        ttk.Label(frm, text='Mot de passe:').grid(row=1, column=0, sticky='w')
        self.pass_entry = ttk.Entry(frm, show='*')
        self.pass_entry.grid(row=1, column=1)

        btn = ttk.Button(frm, text='Se connecter', command=self.try_login)
        btn.grid(row=2, column=0, columnspan=2, pady=10)

        self.user_entry.focus()

    def try_login(self):
            user = self.user_entry.get().strip()
            password = self.pass_entry.get().strip()

            if user == ADMIN_USER and password == ADMIN_PASS:
                self.destroy()
                self.on_success()
            else:
                messagebox.showerror('Erreur', 'Identifiants incorrects')





class MainWindow(tk.Toplevel):
    def __init__(self, master, db):
        super().__init__(master)
        self.db = db
        self.title("Gestion des personnes perdues")
        self.geometry("900x500")
        self.resizable(True, True)

        self.images_cache = {}  # pour stocker les miniatures
        self.create_widgets()   # >>> MÉTHODE EXISTE ICI <<<

    # ---------------------------------------------------------
    #   UI PRINCIPALE
    # ---------------------------------------------------------
    def create_widgets(self):

        top_bar = ttk.Frame(self, padding=10)
        top_bar.pack(fill="x")

        btn_add = ttk.Button(top_bar, text="➕ Ajouter un perdu", command=self.open_add_person_form)
        btn_add.pack(side="left")

        # Champ de recherche
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.refresh_table)

        search_entry = ttk.Entry(top_bar, textvariable=self.search_var, width=40)
        search_entry.pack(side="right")
        ttk.Label(top_bar, text="Recherche :").pack(side="right", padx=5)

        # TABLEAU
        self.tree = ttk.Treeview(
            self,
            columns=("Nom", "Prénom", "Date", "Lieu", "Statut"),
            show="headings",
            height=15
        )

        self.tree.heading("Nom", text="Nom")
        self.tree.heading("Prénom", text="Prénom")
        self.tree.heading("Date", text="Date")
        self.tree.heading("Lieu", text="Lieu")
        self.tree.heading("Statut", text="Statut")

        self.tree.column("Nom", width=150)
        self.tree.column("Prénom", width=150)
        self.tree.column("Date", width=100)
        self.tree.column("Lieu", width=200)
        self.tree.column("Statut", width=100)

        self.tree.pack(fill="both", expand=True)

        self.refresh_table()

    # ---------------------------------------------------------
    #   AFFICHAGE DES DONNÉES
    # ---------------------------------------------------------
    def refresh_table(self, *args):
        for row in self.tree.get_children():
            self.tree.delete(row)

        persons = self.db.list_persons(self.search_var.get().strip())

        for person in persons:
            full_name = (person["last_name"], person["first_name"])
            self.tree.insert("", "end", values=(
                person["last_name"],
                person["first_name"],
                person["date_missing"],
                person["location"],
                person["status"]
            ))

    # ---------------------------------------------------------
    #   OUVERTURE DU FORMULAIRE AJOUT
    # ---------------------------------------------------------
    def open_add_person_form(self):
        AddPersonForm(self, self.db, on_save=self.refresh_table)


# =====================================================================
#   FENÊTRE AJOUT D’UNE PERSONNE PERDUE
# =====================================================================
class AddPersonForm(tk.Toplevel):
    def __init__(self, master, db, on_save):
        super().__init__(master)
        self.db = db
        self.on_save = on_save

        self.title("Ajouter une personne perdue")
        self.geometry("400x400")
        self.resizable(False, False)

        self.photo_path = None

        self.build_form()

    def build_form(self):
        frm = ttk.Frame(self, padding=10)
        frm.pack(fill="both", expand=True)

        # Champs
        labels = ["Nom", "Prénom", "Date disparition", "Lieu", "Contact"]
        self.entries = {}

        for i, label in enumerate(labels):
            ttk.Label(frm, text=label + " :").grid(row=i, column=0, sticky="w", pady=4)
            entry = ttk.Entry(frm)
            entry.grid(row=i, column=1)
            self.entries[label] = entry

        # Photo
        btn_photo = ttk.Button(frm, text="Choisir une photo", command=self.choose_photo)
        btn_photo.grid(row=6, column=0, columnspan=2, pady=10)

        # Enregistrer
        btn_save = ttk.Button(frm, text="Sauvegarder", command=self.save_person)
        btn_save.grid(row=7, column=0, columnspan=2, pady=15)

    def choose_photo(self):
        path = filedialog.askopenfilename(
            title="Choisir une photo",
            filetypes=[("Images", "*.jpg *.png *.jpeg *.gif")]
        )
        if path:
            self.photo_path = path

    def save_person(self):
        try:
            ln = self.entries["Nom"].get().strip()
            fn = self.entries["Prénom"].get().strip()
            dt = self.entries["Date disparition"].get().strip()
            loc = self.entries["Lieu"].get().strip()
            contact = self.entries["Contact"].get().strip()

            if not ln or not fn or not dt:
                messagebox.showerror("Erreur", "Les champs Nom, Prénom et Date sont obligatoires.")
                return

            self.db.add_person(
                first_name=fn,
                last_name=ln,
                date_missing=dt,
                location=loc,
                contact=contact,
                photo_path=self.photo_path
            )

            messagebox.showinfo("OK", "Personne ajoutée avec succès.")
            self.on_save()
            self.destroy()

        except Exception as e:
            messagebox.showerror("Erreur", str(e))
