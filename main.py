# main.py
import tkinter as tk
from db import Database
from ui import LoginWindow, MainWindow


def main():
    """
    Point d'entrée de l'application :
    - Crée la fenêtre principale Tk.
    - Ouvre la fenêtre de connexion.
    - Si connexion OK → affiche l'interface principale.
    """
    root = tk.Tk()
    root.title("Recherche personnes perdues")
    root.geometry("900x600")

    # Initialisation de la base
    db = Database()

    def on_login_success():
        """
        Cette fonction est appelée lorsque l'utilisateur s’est connecté avec succès.
        Elle remplace la fenêtre de login par la fenêtre principale.
        """
        # On détruit tous les widgets existants (fenêtre login)
        for widget in root.winfo_children():
            widget.destroy()

        # Chargement de la fenêtre principale
        MainWindow(root, db)

    # Ouvrir la fenêtre de login en mode modal
    login_window = LoginWindow(root, on_success=on_login_success)
    root.wait_window(login_window)  # Empêche l'accès à l'app tant que la connexion n’est pas validée

    # Boucle principale Tkinter
    root.mainloop()


if __name__ == "__main__":
    main()
