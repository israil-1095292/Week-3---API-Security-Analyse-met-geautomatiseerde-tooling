import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'database', 'database.db')

def add_voorbeeldgebruikers():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    voorbeeld_ervaringsdeskundigen = [
        (100, 'Jan', 'Jansen', 'janjansen1@email.com', '12345', '1968-01-27'),
        (101, 'Piet', 'Pietersen', 'pietpietersen1@email.com', '54321', '1968-01-27'),
        (102, 'Anna', 'Van Dijk', 'annavandijk1@email.com', '67890','1968-01-27'),
        (103, 'Eva', 'Kramer', 'evakramer1@email.com', '09876', '1968-01-27')
    ]

    for gebruiker in voorbeeld_ervaringsdeskundigen:
        cursor.execute('''INSERT INTO Ervaringsdeskundigen (ervaringsdeskundige_id, voornaam, achternaam, email, wachtwoord, geboortedatum) VALUES (?, ?, ?, ?, ?, ?)''', gebruiker)

    conn.commit()
    cursor.close()
    conn.close()

    print("Voorbeeld toegevoegd")


add_voorbeeldgebruikers()
