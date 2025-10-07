import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'database', 'database.db')

def add_voorbeeldorganisaties():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    voorbeeld_organisaties = [
        (9, 'Organisatie A', 'commercieel', 'www.orgaA.com', 'Jan Jansen', 'janjansena@orgaA.com', '06112345678',
         'APIKEY323A', 'nieuw'),
        (10, 'Organisatie B', 'non-profit', 'www.orgb.com', 'Piet Pietersen', 'pietpietersena@orgb.com', '06187654321',
         'APIKEY456B', 'nieuw'),
        (11, 'Organisatie C', 'commercieel', 'www.orgc.com', 'Karel Karelsen', 'karelkarelsena@orgc.com', '06213456789',
         'APIKEY589C', 'nieuw'),
        (12, 'Organisatie D', 'non-profit', 'www.orgd.com', 'Lisa de Vries', 'lisadevriesa@orgd.com', '06981765432',
         'APIKEY621D', 'nieuw'),
    ]
    for organisatie in voorbeeld_organisaties:
        cursor.execute('''INSERT INTO Organisaties 
                          (organisatie_id, naam, type, website, contactpersoon, email, telefoonnummer, api_key, status) 
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', organisatie)

    conn.commit()
    cursor.close()
    conn.close()

    print("Voorbeeldorganisaties toegevoegd")

add_voorbeeldorganisaties()
