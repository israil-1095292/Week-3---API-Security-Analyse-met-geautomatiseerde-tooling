import sqlite3
import os

db_path = "database.db"

if os.path.exists("database.sql"):
    os.remove("database.sql")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()



cursor.execute('''
CREATE TABLE IF NOT EXISTS Ervaringsdeskundigen(
    ervaringsdeskundige_id INTEGER PRIMARY KEY AUTOINCREMENT,
    voornaam TEXT NOT NULL,
    achternaam TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    wachtwoord TEXT NOT NULL,
    geboortedatum DATE NOT NULL,
    status TEXT CHECK(status IN ('nieuw', 'goedgekeurd', 'afgekeurd', 'gesloten')) NOT NULL,
    akkoord_met_voorwaarden BOOLEAN DEFAULT 0,
    toezichthouder BOOLEAN DEFAULT 0,
    naam_voogd TEXT,
    email_voogd TEXT,
    telefoon_voogd TEXT
);
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS Beheerders(
    beheerders_id INTEGER PRIMARY KEY AUTOINCREMENT,
    voornaam TEXT NOT NULL,
    achternaam TEXT NOT NULL,
    email TEXT NOT NULL,
    wachtwoord TEXT NOT NULL
);
''')

# Tabel voor beperkingen (standaardlijst)
cursor.execute('''
CREATE TABLE IF NOT EXISTS Beperkingen (
    beperking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    naam TEXT UNIQUE NOT NULL
);
''')

# Tabel voor gebruikte hulpmiddelen (standaardlijst)
cursor.execute('''
CREATE TABLE IF NOT EXISTS Hulpmiddelen (
    hulpmiddel_id INTEGER PRIMARY KEY AUTOINCREMENT,
    naam TEXT UNIQUE NOT NULL
);
''')

# relatie tussen Ervaringsdeskundigen en Beperkingen
cursor.execute('''
CREATE TABLE IF NOT EXISTS Ervaringsdeskundigen_Beperkingen (
    ervaringsdeskundige_id INTEGER,
    beperking_id INTEGER,
    PRIMARY KEY (ervaringsdeskundige_id, beperking_id),
    FOREIGN KEY (ervaringsdeskundige_id) REFERENCES Ervaringsdeskundigen(ervaringsdeskundige_id),
    FOREIGN KEY (beperking_id) REFERENCES Beperkingen(beperking_id)
);
''')

# relatie tussen Ervaringsdeskundigen en Hulpmiddelen
cursor.execute('''
CREATE TABLE IF NOT EXISTS Ervaringsdeskundigen_Hulpmiddelen (
    ervaringsdeskundige_id INTEGER,
    hulpmiddel_id INTEGER,
    PRIMARY KEY (ervaringsdeskundige_id, hulpmiddel_id),
    FOREIGN KEY (ervaringsdeskundige_id) REFERENCES Ervaringsdeskundigen(ervaringsdeskundige_id),
    FOREIGN KEY (hulpmiddel_id) REFERENCES Hulpmiddelen(hulpmiddel_id)
);
''')

# Tabel voor organisaties
cursor.execute('''
CREATE TABLE IF NOT EXISTS Organisaties (
    organisatie_id INTEGER PRIMARY KEY AUTOINCREMENT,
    naam TEXT NOT NULL,
    type TEXT CHECK(type IN ('commercieel', 'non-profit')) NOT NULL,
    website TEXT,
    contactpersoon TEXT,
    email TEXT UNIQUE NOT NULL,
    telefoonnummer TEXT,
    api_key TEXT UNIQUE
);
''')

# Tabel voor onderzoeken
cursor.execute('''
CREATE TABLE IF NOT EXISTS Onderzoeken (
    onderzoek_id INTEGER PRIMARY KEY AUTOINCREMENT,
    organisatie_id INTEGER,
    titel TEXT NOT NULL,
    status TEXT CHECK(status IN ('nieuw', 'goedgekeurd', 'afgekeurd', 'gesloten')) NOT NULL,
    beschrijving TEXT,
    datum_vanaf DATE NOT NULL,
    datum_tot DATE NOT NULL,
    beloning TEXT,
    FOREIGN KEY (organisatie_id) REFERENCES Organisaties(organisatie_id)
);
''')

# relatie tussen Onderzoeken en Ervaringsdeskundigen (inschrijvingen)
cursor.execute('''
CREATE TABLE IF NOT EXISTS Onderzoeken_Inschrijvingen (
    onderzoek_id INTEGER,
    ervaringsdeskundige_id INTEGER,
    goedgekeurd BOOLEAN DEFAULT 0,
    PRIMARY KEY (onderzoek_id, ervaringsdeskundige_id),
    FOREIGN KEY (onderzoek_id) REFERENCES Onderzoeken(onderzoek_id),
    FOREIGN KEY (ervaringsdeskundige_id) REFERENCES Ervaringsdeskundigen(ervaringsdeskundige_id)
);
''')

# cursor.execute('''
#     ALTER TABLE Organisaties
#     ADD COLUMN status TEXT CHECK(status IN ('nieuw', 'goedgekeurd', 'afgekeurd', 'gesloten')) NOT NULL DEFAULT 'nieuw'
# ''')

# cursor.execute('''
#     ALTER TABLE Onderzoeken ADD COLUMN type_onderzoek TEXT DEFAULT 'Onbekend';
# ''')

# cursor.execute('''
#     ALTER TABLE Onderzoeken ADD COLUMN doelgroep TEXT DEFAULT 'Algemeen';
# ''')

# cursor.execute('''
#     ALTER TABLE Onderzoeken ADD COLUMN beperkingen TEXT;
# ''')

cursor.execute('''
    ALTER TABLE Ervaringsdeskundigen ADD COLUMN beperkingen TEXT;
''')

# Update bestaande 'nieuw' statussen naar 'pending'
cursor.execute('''
    UPDATE Ervaringsdeskundigen SET status = 'pending' WHERE status = 'nieuw';
''')

# Commit en sluit de databaseverbinding
conn.commit()
conn.close()
