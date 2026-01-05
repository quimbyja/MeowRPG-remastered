import sqlite3

class CharacterDB:
    def __init__(self, db_path="game.db"):
        self.conn = sqlite3.connect(db_path)
        self._create_table()


    def _create_table(self):
        self.conn.execute("""CREATE TABLE IF NOT EXISTS character (
                          id INTEGER PRIMARY KEY,
                          name TEXT UNIQUE,
                          breed TEXT,
                          class TEXT
                          )
                          """)
        self.conn.commit()

    def save_character(self, name, breed, class_):
        self.conn.execute(
            "INSERT OR REPLACE INTO character (name, breed, class_) VALUES (?, ?, ?)",
            (name, breed, class_)
        )
        self.conn.commit()

    def load_character(self, name):
        row = self.conn.execute(
            "SELECT name, breed, class_ FROM character WHERE name = ?", (name,)
        ).fetchone()
        return row if row else None
