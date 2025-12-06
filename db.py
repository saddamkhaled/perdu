# db.py
import sqlite3
from pathlib import Path
from typing import Optional, List

DB_FILE = Path(__file__).parent / "missing.db"

class Database:
    def __init__(self, db_path: Path = DB_FILE):
        self.db_path = db_path
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self._create_tables()  # IMPORTANT : doit exister dans la classe

    # --- ICI : la méthode est bien indentée dans la classe ---
    def _create_tables(self):
        sql = """
        CREATE TABLE IF NOT EXISTS persons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            date_missing TEXT NOT NULL,
            location TEXT,
            status TEXT DEFAULT 'Disparu',
            contact TEXT,
            notes TEXT,
            photo_path TEXT
        );
        """
        self.conn.execute(sql)
        self.conn.commit()

    # Ajouter une personne
    def add_person(self, first_name, last_name, date_missing,
                   location="", status="Disparu", contact="", notes="", photo_path=None):

        sql = """
        INSERT INTO persons 
        (first_name, last_name, date_missing, location, status, contact, notes, photo_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        cur = self.conn.execute(sql, (first_name, last_name, date_missing,
                                      location, status, contact, notes, photo_path))
        self.conn.commit()
        return cur.lastrowid

    # Mettre à jour une personne
    def update_person(self, person_id: int, **fields):
        keys = [f"{k} = ?" for k in fields.keys()]
        values = list(fields.values())
        sql = f"UPDATE persons SET {', '.join(keys)} WHERE id = ?"
        self.conn.execute(sql, (*values, person_id))
        self.conn.commit()

    # Supprimer une entrée
    def delete_person(self, person_id: int):
        sql = "DELETE FROM persons WHERE id = ?"
        self.conn.execute(sql, (person_id,))
        self.conn.commit()

    # Récupérer une personne
    def get_person(self, person_id: int):
        sql = "SELECT * FROM persons WHERE id = ?"
        cur = self.conn.execute(sql, (person_id,))
        return cur.fetchone()

    # Liste
    def list_persons(self, filter_text: str = None):
        if filter_text:
            like = f"%{filter_text}%"
            sql = """SELECT * FROM persons 
                     WHERE first_name LIKE ? OR last_name LIKE ? OR location LIKE ?
                     ORDER BY date_missing DESC"""
            cur = self.conn.execute(sql, (like, like, like))
        else:
            sql = "SELECT * FROM persons ORDER BY date_missing DESC"
            cur = self.conn.execute(sql)
        return cur.fetchall()

    def close(self):
        self.conn.close()
