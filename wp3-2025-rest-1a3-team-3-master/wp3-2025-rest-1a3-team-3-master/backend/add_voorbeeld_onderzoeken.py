import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'database', 'database.db')

def add_voorbeeldvragen():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    voorbeeld_vragen = [
        (1, 'Onderzoek naar gedrag', 'nieuw', 'Onderzoek naar het koopgedrag van mensen', '2025-01-23', '2025-01-25', 50),
        (2, 'Onderzoek naar gedrag', 'nieuw', 'Onderzoek naar het koopgedrag van mensen', '2025-01-23', '2025-01-25', 100),
        (3, 'Onderzoek naar gedrag', 'nieuw', 'Onderzoek naar het koopgedrag van mensen', '2025-01-23', '2025-01-25', 150),
        (4, 'Onderzoek naar gedrag', 'nieuw', 'Onderzoek naar het koopgedrag van mensen', '2025-01-23', '2025-01-25', 200),
    ]

    for onderzoek in voorbeeld_vragen:
        cursor.execute('''INSERT INTO Onderzoeken (organisatie_id, titel, status, beschrijving, datum_vanaf, datum_tot, beloning) VALUES (?, ?, ?, ?, ?, ?, ?)''', onderzoek)

    conn.commit()
    cursor.close()
    conn.close()

    print("Voorbeeldvragen toegevoegd")

add_voorbeeldvragen()