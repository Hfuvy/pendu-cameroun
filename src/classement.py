import sqlite3
from datetime import datetime

DB_NAME = "scores.db"

def migrer_table():
    """Ajoute les colonnes manquantes si la table existe déjà."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("PRAGMA table_info(scores)")
    columns = [row[1] for row in c.fetchall()]
    if "essais_restants" not in columns:
        c.execute("ALTER TABLE scores ADD COLUMN essais_restants INTEGER DEFAULT 0")
    if "mot" not in columns:
        c.execute("ALTER TABLE scores ADD COLUMN mot TEXT DEFAULT ''")
    if "gagne" not in columns:
        c.execute("ALTER TABLE scores ADD COLUMN gagne INTEGER DEFAULT 0")
    conn.commit()
    conn.close()

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pseudo TEXT,
            difficulte TEXT,
            essais_restants INTEGER,
            mot TEXT,
            gagne INTEGER,   -- 1 si gagné, 0 si perdu
            date TEXT
        )
    """)
    conn.commit()
    conn.close()
    migrer_table()  # Migration automatique

def sauvegarder_score(pseudo, difficulte, essais_restants, mot, gagne):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO scores (pseudo, difficulte, essais_restants, mot, gagne, date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (pseudo, difficulte, essais_restants, mot, 1 if gagne else 0, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_meilleurs_scores(difficulte=None, limit=10):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    query = """
        SELECT pseudo, difficulte, essais_restants, mot, gagne, date
        FROM scores
        WHERE gagne = 1
    """
    params = []
    if difficulte:
        query += " AND difficulte = ?"
        params.append(difficulte)
    query += " ORDER BY essais_restants DESC, date ASC LIMIT ?"
    params.append(limit)
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    return rows

def get_stats_pseudo(pseudo):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        SELECT COUNT(*), SUM(gagne) FROM scores WHERE pseudo = ?
    """, (pseudo,))
    total, gagnes = c.fetchone()
    conn.close()
    return total or 0, gagnes or 0