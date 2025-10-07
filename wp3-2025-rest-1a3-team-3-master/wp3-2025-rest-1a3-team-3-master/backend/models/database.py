import sqlite3


# Database model
class Database:
    def __init__(self, db_name):
        self.db_name = db_name

    def get_db_connection(self):
        # Establishes a connection to the SQLite database
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn


    def execute_query(self, query, params=()):
        # Voert een SQL-query uit en commit de wijzigingen
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        conn.close()

    def fetch_query(self, query, params=()):
        # Voert een SELECT-query uit en retourneert de resultaten
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return rows

