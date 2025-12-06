# utils.py
import os
from pathlib import Path
from PIL import Image
import csv
from datetime import datetime


IMAGES_DIR = Path(__file__).parent / 'images'
IMAGES_DIR.mkdir(exist_ok=True)




def save_image_and_create_thumbnail(src_path: str, dest_filename: str, thumb_size=(64, 64)) -> str:
    """Copie l'image source dans images/ et crée une miniature. Retourne le chemin relatif sauvegardé."""
    dest_path = IMAGES_DIR / dest_filename
    # ouvrir et sauvegarder en JPEG/PNG selon extension
    img = Image.open(src_path)
    # for safety convert to RGB if image has alpha
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
        img.save(dest_path)
    # créer miniature (option: sauvegarder séparément si besoin)
    thumb = img.copy()
    thumb.thumbnail(thumb_size)
    thumb_path = IMAGES_DIR / f"thumb_{dest_filename}"
    thumb.save(thumb_path)
    return str(dest_path)




def make_safe_filename(name: str) -> str:
# simple sanitize
    keep = ("._-() " )
    return ''.join(c for c in name if c.isalnum() or c in keep).rstrip()




def validate_date_iso(date_text: str) -> bool:
    try:
        datetime.strptime(date_text, '%Y-%m-%d')
        return True
    except ValueError:
        return False




def export_to_csv(rows, filepath: str):
    """rows: iterable of sqlite3.Row or dict-like. Exporte en CSV."""
    if not rows:
        return False
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
    # header
    header = ['id', 'first_name', 'last_name', 'date_missing', 'location', 'status', 'contact', 'notes', 'photo_path']
    writer.writerow(header)
    for r in rows:
        writer.writerow([r['id'], r['first_name'], r['last_name'], r['date_missing'], r['location'], r['status'], r['contact'], r['notes'], r['photo_path']])
        return True