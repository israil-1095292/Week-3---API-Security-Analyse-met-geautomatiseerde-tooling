import json
import sqlite3
import traceback
import os
import datetime
import re
import secrets
import string
from flask import Flask, render_template, request, redirect, url_for, flash, session, make_response, jsonify
from werkzeug.security import check_password_hash, generate_password_hash
from models.database import Database
from functools import wraps

def generate_api_key(length=32):
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

app = Flask(__name__, template_folder=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "templates")))
app.secret_key = 'supersecretkey'

app.config["GPT_MODEL"] = "presentatie"
db_path = os.path.join(os.path.dirname(__file__), "database", "database.db")
db = Database(db_name=db_path)

def get_db_connection():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn



def login_required(role):
    def wrapper(fn):
        @wraps(fn)
        def decorated_view(*args, **kwargs):
            if 'user_role' not in session:
                flash("Je moet inloggen om deze pagina te bekijken.", "warning")
                return redirect(url_for('login'))
            elif session['user_role'] != role:
                flash("Je hebt geen toegang tot deze pagina.", "danger")
                return redirect(url_for('home_page'))
            return fn(*args, **kwargs)
        return decorated_view
    return wrapper


@app.route('/')
def home_page():
    if 'user_id' in session:
        conn = get_db_connection()

        if session['user_role'] == 'admin':
            # Tel het aantal openstaande inschrijvingen
            aantal_openstaand = conn.execute(
                "SELECT COUNT(*) as count FROM Onderzoeken_Inschrijvingen WHERE goedgekeurd == '0'"
            ).fetchone()['count']

            # Tel het aantal actieve onderzoeken
            aantal_actief = conn.execute(
                "SELECT COUNT(*) as count FROM Onderzoeken WHERE status = 'goedgekeurd'"
            ).fetchone()['count']

            # Tel het aantal nieuwe gebruikers (status = 'nieuw')
            aantal_nieuw = conn.execute(
                "SELECT COUNT(*) as count FROM Ervaringsdeskundigen WHERE status = 'nieuw'"
            ).fetchone()['count']

            # Haal recente inschrijvingen op
            recente_inschrijvingen = conn.execute("""
                SELECT oi.*, o.titel as onderzoek_titel, e.voornaam, e.achternaam
                FROM Onderzoeken_Inschrijvingen oi
                JOIN Onderzoeken o ON oi.onderzoek_id = o.onderzoek_id
                JOIN Ervaringsdeskundigen e ON oi.ervaringsdeskundige_id = e.ervaringsdeskundige_id
                WHERE oi.goedgekeurd IS NULL
                ORDER BY oi.onderzoek_id DESC LIMIT 5
            """).fetchall()

            conn.close()
            return render_template('homepage.html', 
                                rol='admin',
                                aantal_openstaand=aantal_openstaand,
                                aantal_actief=aantal_actief,
                                aantal_nieuw=aantal_nieuw,
                                recente_inschrijvingen=recente_inschrijvingen)

        elif session['user_role'] == 'ervaringsdeskundige':
            ervaringsdeskundige_id = session['user_id']
            beschikbare_onderzoeken = conn.execute(
                "SELECT * FROM Onderzoeken WHERE status = 'goedgekeurd'"
            ).fetchall()

            # Haal ingeschreven onderzoeken op met hun status
            ingeschreven_onderzoeken = conn.execute("""
                SELECT o.*, oi.goedgekeurd 
                FROM Onderzoeken o
                JOIN Onderzoeken_Inschrijvingen oi ON o.onderzoek_id = oi.onderzoek_id
                WHERE oi.ervaringsdeskundige_id = ?
            """, (ervaringsdeskundige_id,)).fetchall()

            conn.close()
            return render_template(
                'homepage.html',
                rol='ervaringsdeskundige',
                onderzoeken=beschikbare_onderzoeken,
                ingeschreven_onderzoeken=ingeschreven_onderzoeken
            )

        else:
            conn.close()
            return render_template('homepage.html', rol='onbekend')

    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        admin = db.fetch_query("SELECT * FROM Beheerders WHERE email = ?", (email,))
        if admin:
            if check_password_hash(admin[0]['wachtwoord'], password):# Simpele wachtwoord check
                session['user_role'] = 'admin'
                session['user_id'] = admin[0]['beheerders_id']
                session.modified = True
                flash('Succesvol ingelogd als beheerder!', 'success')
                return redirect(url_for('openstaande_vragen_overview'))
            else:
                flash('Ongeldig wachtwoord.', 'danger')

        user = db.fetch_query("SELECT * FROM Ervaringsdeskundigen WHERE email = ?", (email,))
        if user:
            status = user[0]['status']

            if status != 'goedgekeurd':
                flash('Je account moet eerst goedgekeurd worden door een beheerder.', 'warning')
                return redirect(url_for('login'))

            if check_password_hash(user[0]['wachtwoord'], password):  # Simpele wachtwoord check
                session['user_role'] = 'ervaringsdeskundige'
                session['user_id'] = user[0]['ervaringsdeskundige_id']
                session.modified = True
                flash('Succesvol ingelogd als ervaringsdeskundige!', 'success')
                return redirect(url_for('home_page'))
            else:
                flash('Ongeldig wachtwoord.', 'danger')

        flash('Geen gebruiker gevonden met dit e-mailadres.', 'danger')

    return render_template('login.html')



@app.route("/register", methods=["GET", "POST"])
def register():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT beperking_id, naam FROM Beperkingen")
    beperkingen = [{"beperking_id": row[0], "naam": row[1]} for row in cursor.fetchall()]

    cursor.execute("SELECT hulpmiddel_id, naam FROM Hulpmiddelen")
    hulpmiddelen = [{"hulpmiddel_id": row[0], "naam": row[1]} for row in cursor.fetchall()]

    if request.method == "POST":
        naam = request.form.get("naam", "")
        achternaam = request.form.get("achternaam", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        geboortedatum = request.form.get("geboortedatum", "")
        voogd_naam = request.form.get("voogd_naam", "")
        voogd_email = request.form.get("voogd_email", "")
        akkoord_met_voorwaarden = request.form.get("akkoord_met_voorwaarden", False)
        geselecteerde_beperkingen = request.form.getlist("beperkingen[]")
        geselecteerde_hulpmiddelen = request.form.getlist("hulpmiddelen[]")

        if not naam or not email or not password or not geboortedatum:
            flash("Vul alle verplichte velden in!", "danger")
            return redirect(url_for("register"))

        geboortedatum_dt = datetime.datetime.strptime(geboortedatum, "%Y-%m-%d")
        leeftijd = (datetime.datetime.today() - geboortedatum_dt).days // 365

        if leeftijd < 18 and (not voogd_naam or not voogd_email):
            flash("Voor minderjarigen is een voogd verplicht!", "danger")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        try:
            cursor.execute(
                """
                INSERT INTO Ervaringsdeskundigen (voornaam, achternaam, email, wachtwoord, geboortedatum, naam_voogd, email_voogd, akkoord_met_voorwaarden, beperkingen, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (naam, achternaam, email, hashed_password, geboortedatum, 
                 voogd_naam if leeftijd < 18 else None, 
                 voogd_email if leeftijd < 18 else None, 
                 akkoord_met_voorwaarden, 
                 None,  # beperkingen
                 "nieuw")  # status
            )
            gebruiker_id = cursor.lastrowid

            for beperking_id in geselecteerde_beperkingen:
                cursor.execute(
                    "INSERT INTO Ervaringsdeskundigen_Beperkingen (ervaringsdeskundige_id, beperking_id) VALUES (?, ?)",
                    (gebruiker_id, beperking_id)
                )

            for hulpmiddel_id in geselecteerde_hulpmiddelen:
                cursor.execute(
                    "INSERT INTO Ervaringsdeskundigen_Hulpmiddelen (ervaringsdeskundige_id, hulpmiddel_id) VALUES (?, ?)",
                    (gebruiker_id, hulpmiddel_id)
                )

            conn.commit()
            flash("Registratie succesvol! Log nu in.", "success")
            return redirect(url_for("login"))

        except Exception as e:
            flash(f"Fout bij registratie: {str(e)}", "danger")
            print(f"Database fout: {str(e)}")
            conn.rollback()

        finally:
            conn.close()

    return render_template("register.html", beperkingen=beperkingen, hulpmiddelen=hulpmiddelen)




@app.route('/approve_user/<int:user_id>', methods=['GET'])
def approve_user(user_id):
    db.execute_query("UPDATE users SET approved = 1 WHERE id = ?", (user_id,))
    flash('Gebruiker goedgekeurd.', 'success')
    return redirect(url_for('home_page'))

@app.route('/beheerder-dashboard')
@login_required('admin')
def openstaande_vragen_overview():
    conn = get_db_connection()
    onderzoeken = conn.execute("SELECT * FROM Onderzoeken WHERE status = 'nieuw'").fetchall()
    gebruikers = conn.execute("SELECT * FROM Ervaringsdeskundigen WHERE status = 'nieuw'").fetchall()
    organisaties = conn.execute("SELECT * FROM Organisaties WHERE status = 'nieuw'").fetchall()
    inschrijvingen = conn.execute("""
        SELECT I.onderzoek_id, I.ervaringsdeskundige_id, 
               O.titel AS onderzoek_naam, 
               ED.voornaam, ED.achternaam, ED.email, ED.geboortedatum, 
               I.goedgekeurd, O.status as onderzoek_status
        FROM Onderzoeken_Inschrijvingen I
        JOIN Onderzoeken O ON I.onderzoek_id = O.onderzoek_id
        JOIN Ervaringsdeskundigen ED ON I.ervaringsdeskundige_id = ED.ervaringsdeskundige_id
        WHERE I.goedgekeurd IS NULL OR I.goedgekeurd = 0
    """).fetchall()

    return render_template(
        'openstaande_vragen.html',
        onderzoeken=onderzoeken,
        gebruikers=gebruikers,
        organisaties=organisaties,
        inschrijvingen=inschrijvingen
    )

@app.route('/inschrijving-goedkeuren/<int:onderzoek_id>/<int:ervaringsdeskundige_id>', methods=['POST'])
def inschrijving_goedkeuren(onderzoek_id, ervaringsdeskundige_id):
    conn = get_db_connection()
    try:
        # Update de inschrijving status
        conn.execute('UPDATE Onderzoeken_Inschrijvingen SET goedgekeurd = 1 WHERE onderzoek_id = ? AND ervaringsdeskundige_id = ?',
                     (onderzoek_id, ervaringsdeskundige_id))
        
        # Haal de huidige status op van het onderzoek
        onderzoek = conn.execute('SELECT status FROM Onderzoeken WHERE onderzoek_id = ?', (onderzoek_id,)).fetchone()
        
        # Als het onderzoek nog niet goedgekeurd is, update dan de status
        if onderzoek and onderzoek['status'] == 'nieuw':
            conn.execute('UPDATE Onderzoeken SET status = ? WHERE onderzoek_id = ?',
                        ('goedgekeurd', onderzoek_id))
        
        conn.commit()
        return jsonify({"status": "success", "message": "Inschrijving goedgekeurd"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        conn.close()

@app.route('/inschrijving-afkeuren/<int:onderzoek_id>/<int:ervaringsdeskundige_id>', methods=['POST'])
def inschrijving_afkeuren(onderzoek_id, ervaringsdeskundige_id):
    conn = get_db_connection()
    try:
        # Verwijder de inschrijving
        conn.execute('DELETE FROM Onderzoeken_Inschrijvingen WHERE onderzoek_id = ? AND ervaringsdeskundige_id = ?',
                     (onderzoek_id, ervaringsdeskundige_id))
        
        # Check of er nog andere inschrijvingen zijn voor dit onderzoek
        resterende_inschrijvingen = conn.execute(
            'SELECT COUNT(*) as aantal FROM Onderzoeken_Inschrijvingen WHERE onderzoek_id = ?',
            (onderzoek_id,)
        ).fetchone()
        
        # Als er geen inschrijvingen meer zijn, zet het onderzoek terug naar 'nieuw'
        if resterende_inschrijvingen['aantal'] == 0:
            conn.execute('UPDATE Onderzoeken SET status = ? WHERE onderzoek_id = ?',
                        ('nieuw', onderzoek_id))
        
        conn.commit()
        return jsonify({"status": "success", "message": "Inschrijving afgekeurd en verwijderd"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        conn.close()

@app.route('/goedkeuren/<int:onderzoek_id>', methods=['POST'])
def goedkeuren(onderzoek_id):
    datum_vanaf = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    conn = get_db_connection()
    conn.execute('''UPDATE Onderzoeken SET status = ?, datum_vanaf = ? WHERE onderzoek_id = ?''',
                 ('goedgekeurd', datum_vanaf, onderzoek_id))
    conn.commit()
    conn.close()

    return jsonify({"status": "success", "message": "Onderzoek goedgekeurd"}), 200


@app.route('/afkeuren/<int:onderzoek_id>', methods=['POST'])
def afkeuren(onderzoek_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Onderzoeken WHERE onderzoek_id = ?', (onderzoek_id,))
    conn.commit()
    conn.close()

    return jsonify({"status": "success", "message": "Onderzoek afgekeurd en verwijderd"}), 200


@app.route('/onderzoek/<int:onderzoek_id>/inschrijven', methods=['POST'])
def inschrijven_onderzoek(onderzoek_id):
    if 'user_id' not in session or session.get('user_role') != 'ervaringsdeskundige':
        flash("Je moet ingelogd zijn als ervaringsdeskundige om je in te schrijven.", "warning")
        return redirect(url_for('onderzoek_details', onderzoek_id=onderzoek_id))

    ervaringsdeskundige_id = session.get('user_id')
    conn = get_db_connection()
    
    try:
        # Check of het onderzoek bestaat en beschikbaar is
        onderzoek = conn.execute(
            "SELECT status FROM Onderzoeken WHERE onderzoek_id = ?",
            (onderzoek_id,)
        ).fetchone()
        
        if not onderzoek:
            flash("Dit onderzoek bestaat niet.", "danger")
            return redirect(url_for('home_page'))
            
        if onderzoek['status'] != 'goedgekeurd':
            flash("Dit onderzoek is niet beschikbaar voor inschrijving.", "warning")
            return redirect(url_for('onderzoek_details', onderzoek_id=onderzoek_id))

        # Check of de gebruiker al is ingeschreven
        existing = conn.execute(
            "SELECT * FROM Onderzoeken_Inschrijvingen WHERE onderzoek_id = ? AND ervaringsdeskundige_id = ?",
            (onderzoek_id, ervaringsdeskundige_id)
        ).fetchone()

        if existing:
            flash("Je bent al ingeschreven voor dit onderzoek.", "info")
        else:
            # Voeg de inschrijving toe
            conn.execute(
                "INSERT INTO Onderzoeken_Inschrijvingen (onderzoek_id, ervaringsdeskundige_id) VALUES (?, ?)",
                (onderzoek_id, ervaringsdeskundige_id)
            )
            conn.commit()
            flash("Je inschrijving is succesvol!", "success")

    except Exception as e:
        conn.rollback()
        flash("Er is een fout opgetreden bij het inschrijven.", "danger")
        print(f"Database fout: {str(e)}")
    finally:
        conn.close()
        
    return redirect(url_for('onderzoek_details', onderzoek_id=onderzoek_id))


def query_db(query, args=(), one=False):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(query, args)
    column_names = [desc[0] for desc in cur.description]
    rows = cur.fetchall()
    conn.close()

    result = [dict(zip(column_names, row)) for row in rows]

    if one:
        return result[0] if result else None
    return result


@app.route('/onderzoek/<int:onderzoek_id>')
def onderzoek_details(onderzoek_id):
    conn = get_db_connection()
    try:
        # Haal onderzoek details op
        onderzoek = conn.execute("SELECT * FROM Onderzoeken WHERE onderzoek_id = ?", (onderzoek_id,)).fetchone()

        if not onderzoek:
            flash("Dit onderzoek bestaat niet.", "danger")
            return redirect(url_for('home_page'))

        # Check inschrijvingsstatus voor ervaringsdeskundige
        inschrijvingsstatus = None
        if 'user_id' in session and session['user_role'] == 'ervaringsdeskundige':
            ervaringsdeskundige_id = session['user_id']
            inschrijving = conn.execute(
                "SELECT goedgekeurd FROM Onderzoeken_Inschrijvingen WHERE onderzoek_id = ? AND ervaringsdeskundige_id = ?",
                (onderzoek_id, ervaringsdeskundige_id)
            ).fetchone()
            
            if inschrijving:
                inschrijvingsstatus = {
                    'ingeschreven': True,
                    'goedgekeurd': bool(inschrijving['goedgekeurd'])
                }
            else:
                inschrijvingsstatus = {
                    'ingeschreven': False,
                    'goedgekeurd': False
                }

        return render_template(
            'onderzoek_details.html',
            onderzoek=onderzoek,
            inschrijvingsstatus=inschrijvingsstatus
        )

    except Exception as e:
        flash("Er is een fout opgetreden bij het ophalen van de onderzoek details.", "danger")
        print(f"Database fout: {str(e)}")
        return redirect(url_for('home_page'))
    finally:
        conn.close()


@app.route('/gebruiker_detail', methods=['GET', 'POST'])
def gebruiker_detail():
    if request.method == 'POST':
        try:
            conn = get_db_connection()
            
            # Basis gegevens updaten
            conn.execute('''
                UPDATE Ervaringsdeskundigen 
                SET voornaam = ?, achternaam = ?, email = ?
                WHERE ervaringsdeskundige_id = ?
            ''', (
                request.form['voornaam'],
                request.form['achternaam'],
                request.form['email'],
                session['user_id']
            ))
            
            # Beperkingen updaten
            conn.execute('DELETE FROM Ervaringsdeskundigen_Beperkingen WHERE ervaringsdeskundige_id = ?', (session['user_id'],))
            beperkingen = request.form.getlist('beperkingen[]')
            for beperking in beperkingen:
                conn.execute('''
                    INSERT INTO Ervaringsdeskundigen_Beperkingen (ervaringsdeskundige_id, beperking_id)
                    VALUES (?, ?)
                ''', (session['user_id'], beperking))
            
            # Hulpmiddelen updaten
            conn.execute('DELETE FROM Ervaringsdeskundigen_Hulpmiddelen WHERE ervaringsdeskundige_id = ?', (session['user_id'],))
            hulpmiddelen = request.form.getlist('hulpmiddelen[]')
            for hulpmiddel in hulpmiddelen:
                conn.execute('''
                    INSERT INTO Ervaringsdeskundigen_Hulpmiddelen (ervaringsdeskundige_id, hulpmiddel_id)
                    VALUES (?, ?)
                ''', (session['user_id'], hulpmiddel))
            
            conn.commit()
            conn.close()
            
            flash('Profiel succesvol bijgewerkt!', 'success')
            return redirect(url_for('gebruiker_detail'))
            
        except Exception as e:
            print(f"Error updating profile: {str(e)}")
            flash('Er is een fout opgetreden bij het bijwerken van je profiel.', 'error')
            return redirect(url_for('gebruiker_detail'))
    
    try:
        conn = get_db_connection()
        
        # Haal gebruiker gegevens op
        gebruiker = conn.execute('''
            SELECT * FROM Ervaringsdeskundigen 
            WHERE ervaringsdeskundige_id = ?
        ''', (session['user_id'],)).fetchone()
        
        # Haal beperkingen op
        beperkingen = conn.execute('''
            SELECT b.* FROM Beperkingen b
            JOIN Ervaringsdeskundigen_Beperkingen eb ON b.beperking_id = eb.beperking_id
            WHERE eb.ervaringsdeskundige_id = ?
        ''', (session['user_id'],)).fetchall()
        
        # Haal alle beschikbare beperkingen op
        alle_beperkingen = conn.execute('SELECT * FROM Beperkingen').fetchall()
        
        # Haal hulpmiddelen op
        hulpmiddelen = conn.execute('''
            SELECT h.* FROM Hulpmiddelen h
            JOIN Ervaringsdeskundigen_Hulpmiddelen eh ON h.hulpmiddel_id = eh.hulpmiddel_id
            WHERE eh.ervaringsdeskundige_id = ?
        ''', (session['user_id'],)).fetchall()
        
        # Haal alle beschikbare hulpmiddelen op
        alle_hulpmiddelen = conn.execute('SELECT * FROM Hulpmiddelen').fetchall()
        
        conn.close()
        
        return render_template('gebruiker_detail.html',
                             gebruiker=gebruiker,
                             beperkingen=beperkingen,
                             alle_beperkingen=alle_beperkingen,
                             hulpmiddelen=hulpmiddelen,
                             alle_hulpmiddelen=alle_hulpmiddelen)
                             
    except Exception as e:
        print(f"Error in gebruiker_detail: {str(e)}")
        flash('Er is een fout opgetreden bij het laden van je profiel.', 'error')
        return redirect(url_for('home_page'))

@app.route('/gebruiker-afkeuren/<int:gebruiker_id>', methods=['POST'])
def gebruiker_afkeuren(gebruiker_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Ervaringsdeskundigen WHERE ervaringsdeskundige_id = ?', (gebruiker_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "success", "message": "Gebruiker afgekeurd en verwijderd"}), 200

@app.route('/organisatie-goedkeuren/<int:organisatie_id>', methods=['POST'])
def organisatie_goedkeuren(organisatie_id):
    conn = get_db_connection()
    conn.execute('UPDATE Organisaties SET status = ? WHERE organisatie_id = ?', ("goedgekeurd", organisatie_id))
    conn.commit()
    conn.close()
    return jsonify({"status": "success", "message": "Organisatie goedgekeurd"}), 200

@app.route('/organisatie-afkeuren/<int:organisatie_id>', methods=['POST'])
def organisatie_afkeuren(organisatie_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Organisaties WHERE organisatie_id = ?', (organisatie_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "success", "message": "Organisatie afgekeurd"}), 200


@app.route('/onderzoek-aanmaken', methods=['GET'])
def onderzoek_formulier():
    return render_template('onderzoek_aanmaken_orga.html')


@app.route('/onderzoek-aanmaken', methods=['POST'])
def onderzoek_aanmaken():
    organisatie_id = request.form["organisatie_id"]
    titel = request.form["titel"]
    beschrijving = request.form["beschrijving"]
    type_onderzoek = request.form["type_onderzoek"]
    doelgroep = request.form["doelgroep"]
    datum_vanaf = request.form["datum_vanaf"]
    datum_tot = request.form["datum_tot"]
    beloning = request.form["beloning"]
    aantal_deelnemers = request.form["aantal_deelnemers"]
    locatie = request.form["locatie"]
    link = request.form["link"]

    beperkingen = request.form.getlist("beperkingen")  # Haalt alle geselecteerde beperkingen op
    beperkingen_str = ", ".join(beperkingen)

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            '''INSERT INTO Onderzoeken (organisatie_id, titel, status, beschrijving, datum_vanaf, datum_tot, beloning, type_onderzoek, doelgroep, beperkingen) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (organisatie_id, titel, "nieuw", beschrijving, datum_vanaf, datum_tot, beloning, type_onderzoek, doelgroep,
             beperkingen_str))

        conn.commit()
        conn.close()

        flash("Onderzoek succesvol aangemaakt!", "success")
        return redirect(url_for('onderzoek_formulier'))

    except Exception as e:
        flash(f"Fout bij het aanmaken: {str(e)}", "danger")
        return redirect(url_for('onderzoek_formulier'))
@app.route('/api/onderzoek-aanmaken', methods=['POST'])
def api_onderzoek_aanmaken():
    api_key = request.headers.get('X-API-Key') or request.args.get('api_key')
    if not api_key:
        return jsonify({'error': 'API Key vereist'}), 403

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT organisatie_id FROM organisaties WHERE api_key = ?", (api_key,))
    organisatie = cur.fetchone()

    if not organisatie:
        conn.close()
        return jsonify({'error': 'Ongeldige API Key'}), 403

    organisatie_id = organisatie["organisatie_id"]
    data = request.get_json()
    if not data:
        return jsonify({"error": "Ongeldige of ontbrekende JSON-data"}), 400

    verplichte_velden = ["titel", "beschrijving", "datum_vanaf", "datum_tot", "beloning", "type_onderzoek", "doelgroep"]
    for veld in verplichte_velden:
        if veld not in data:
            return jsonify({"error": f"Veld '{veld}' ontbreekt"}), 400

    beperkingen = ", ".join(data.get("beperkingen", []))

    cur.execute('''INSERT INTO Onderzoeken 
                  (organisatie_id, titel, status, beschrijving, datum_vanaf, datum_tot, beloning, type_onderzoek, doelgroep, beperkingen) 
                  VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (organisatie_id, data["titel"], "nieuw", data["beschrijving"], data["datum_vanaf"],
                 data["datum_tot"], data["beloning"], data["type_onderzoek"], data["doelgroep"], beperkingen))

    conn.commit()
    conn.close()

    return jsonify({"status": "success", "message": "Onderzoek succesvol aangemaakt"}), 201
@app.route('/api/status', methods=['GET'])
def get_status():
    api_key = request.headers.get('X-API-Key') or request.args.get('api_key')

    if not api_key:
        return jsonify({'error': 'API Key vereist'}), 403

    organisatie = query_db("SELECT organisatie_id FROM Organisaties WHERE api_key = ?", (api_key,), one=True)

    if not organisatie:
        return jsonify({'error': 'Ongeldige API Key'}), 403

    organisatie_id = organisatie["organisatie_id"]  # Gebruik dictionary-toegang

    onderzoeken = query_db("SELECT onderzoek_id, titel, status FROM Onderzoeken WHERE organisatie_id = ?",
                           (organisatie_id,))

    return jsonify([
        {"id": o["onderzoek_id"], "naam": o["titel"], "status": o["status"]}
        for o in onderzoeken
    ])

@app.route('/onderzoek-status')
def onderzoek_status():
    return render_template('onderzoek_status.html')

@app.route("/api/inschrijvingen", methods=["GET"])
def get_inschrijvingen():
    # Haal de API key op uit de query parameter
    api_key = request.headers.get("X-API-Key") or request.args.get("api_key")

    if not api_key:
        return jsonify({"error": "API-sleutel is vereist"}), 401

    # Verbind met de database en haal de organisatie_id op via de API key
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT organisatie_id FROM Organisaties WHERE api_key = ?", (api_key,))
    org = cur.fetchone()

    if not org:
        conn.close()
        return jsonify({"error": "Ongeldige API-sleutel"}), 403

    organisatie_id = org["organisatie_id"]

    # Haal alle inschrijvingen op voor de organisatie, inclusief geboortedatum en goedgekeurd status
    inschrijvingen = query_db(""" 
        SELECT O.onderzoek_id, O.titel AS onderzoek_naam, ED.ervaringsdeskundige_id, 
               ED.voornaam, ED.achternaam AS ervaringsdeskundige_naam, ED.email, ED.geboortedatum, OI.goedgekeurd
        FROM Onderzoeken_Inschrijvingen OI
        JOIN Onderzoeken O ON OI.onderzoek_id = O.onderzoek_id
        JOIN Ervaringsdeskundigen ED ON OI.ervaringsdeskundige_id = ED.ervaringsdeskundige_id
        WHERE O.organisatie_id = ?
    """, (organisatie_id,))

    conn.close()

    # Check of er inschrijvingen zijn
    if not inschrijvingen:
        return jsonify([]), 200

    resultaat = []
    for inschrijving in inschrijvingen:
        resultaat.append({
            "onderzoek_id": inschrijving["onderzoek_id"],
            "onderzoek_naam": inschrijving["onderzoek_naam"],
            "ervaringsdeskundige_id": inschrijving["ervaringsdeskundige_id"],
            "ervaringsdeskundige_naam": f"{inschrijving['voornaam']} {inschrijving['ervaringsdeskundige_naam']}",
            "email": inschrijving["email"],
            "geboortedatum": inschrijving["geboortedatum"],  # Voeg de geboortedatum toe
            "goedgekeurd": bool(inschrijving["goedgekeurd"])  # Zorg ervoor dat goedgekeurd als boolean wordt weergegeven
        })

    return jsonify(resultaat), 200


@app.route('/onderzoek-inschrijvingen')
def onderzoek_inschrijvingen():
    return render_template('onderzoek_inschrijvingen.html')
@app.route('/organisatie-dashboard')
@login_required('admin')
def organisatie_dashboard():
    conn = get_db_connection()
    organisaties = conn.execute('SELECT * FROM Organisaties ORDER BY naam').fetchall()
    conn.close()
    return render_template('organisatie-dashboard.html', organisaties=organisaties)

@app.route('/organisatie/<int:organisatie_id>')
@login_required('admin')
def organisatie_details(organisatie_id):
    conn = get_db_connection()
    organisatie = conn.execute('SELECT * FROM Organisaties WHERE organisatie_id = ?', (organisatie_id,)).fetchone()
    
    # Aangepaste query om onderzoeken op te halen met inschrijvingsstatistieken
    onderzoeken = conn.execute('''
        SELECT 
            o.*,
            COALESCE(COUNT(DISTINCT oi.ervaringsdeskundige_id), 0) as aantal_inschrijvingen,
            COALESCE(COUNT(CASE WHEN oi.goedgekeurd = 1 THEN 1 END), 0) as aantal_goedgekeurd,
            COALESCE(COUNT(CASE WHEN oi.goedgekeurd = 0 THEN 1 END), 0) as aantal_afgekeurd
        FROM Onderzoeken o
        LEFT JOIN Onderzoeken_Inschrijvingen oi ON o.onderzoek_id = oi.onderzoek_id
        WHERE o.organisatie_id = ?
        GROUP BY o.onderzoek_id, o.titel, o.status, o.beschrijving, o.datum_vanaf, o.datum_tot, 
                 o.beloning, o.type_onderzoek, o.doelgroep, o.beperkingen
    ''', (organisatie_id,)).fetchall()
    
    conn.close()
    
    if not organisatie:
        flash('Organisatie niet gevonden.', 'danger')
        return redirect(url_for('organisatie_dashboard'))
        
    return render_template('organisatie_details.html', organisatie=organisatie, onderzoeken=onderzoeken)

@app.route('/user_dashboard')
def user_dashboard():
    try:
        conn = get_db_connection()
        
        # Haal alle ervaringsdeskundigen op
        ervaringsdeskundigen = conn.execute('''
            SELECT e.*, 
                   GROUP_CONCAT(DISTINCT b.naam) as beperkingen,
                   GROUP_CONCAT(DISTINCT h.naam) as hulpmiddelen
            FROM Ervaringsdeskundigen e
            LEFT JOIN Ervaringsdeskundigen_Beperkingen eb ON e.ervaringsdeskundige_id = eb.ervaringsdeskundige_id
            LEFT JOIN Beperkingen b ON eb.beperking_id = b.beperking_id
            LEFT JOIN Ervaringsdeskundigen_Hulpmiddelen eh ON e.ervaringsdeskundige_id = eh.ervaringsdeskundige_id
            LEFT JOIN Hulpmiddelen h ON eh.hulpmiddel_id = h.hulpmiddel_id
            GROUP BY e.ervaringsdeskundige_id
        ''').fetchall()
        
        # Haal alle beheerders op
        beheerders = conn.execute('SELECT * FROM Beheerders').fetchall()
        
        conn.close()
        
        return render_template('user-dashboard.html', 
                             ervaringsdeskundigen=ervaringsdeskundigen,
                             beheerders=beheerders)
                             
    except Exception as e:
        print(f"Error in user_dashboard: {str(e)}")
        traceback.print_exc()
        flash('Er is een fout opgetreden bij het laden van het dashboard', 'error')
        return redirect(url_for('login'))

@app.route('/delete_admin/<int:admin_id>', methods=['POST'])
def delete_admin(admin_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Beheerders WHERE beheerders_id = ?', (admin_id,))
    conn.commit()
    conn.close()
    flash("Beheerder succesvol verwijderd.", "success")
    return redirect(url_for('user_dashboard'))

@app.route("/logout")
def logout():
    session.clear()
    flash("Je bent succesvol uitgelogd.", "info")
    return redirect(url_for("login"))

@app.route('/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Ervaringsdeskundigen WHERE ervaringsdeskundige_id = ?', (user_id,))
    conn.commit()
    conn.close()
    flash("Ervaringsdeskundige succesvol verwijderd.", "success")
    return redirect(url_for('user_dashboard'))

@app.route('/edit_user', methods=['POST'])
@login_required('admin')
def edit_user():
    user_id = request.form['user_id']
    voornaam = request.form['voornaam']
    achternaam = request.form['achternaam']
    email = request.form['email']
    status = request.form['status']

    # Verbinding maken met de database
    conn = get_db_connection()
    conn.execute('UPDATE Ervaringsdeskundigen SET voornaam = ?, achternaam = ?, email = ?, status = ? WHERE ervaringsdeskundige_id = ?',
                 (voornaam, achternaam, email, status, user_id))
    conn.commit()
    conn.close()

    flash('Ervaringsdeskundige succesvol bijgewerkt!', 'success')
    return redirect(url_for('user_dashboard'))

@app.route('/edit_admin', methods=['POST'])
@login_required('admin')
def edit_admin():
    admin_id = request.form['admin_id']
    voornaam = request.form['voornaam']
    achternaam = request.form['achternaam']
    email = request.form['email']

    conn = get_db_connection()
    conn.execute('UPDATE Beheerders SET voornaam = ?, achternaam = ?, email = ? WHERE beheerders_id = ?',
                 (voornaam, achternaam, email, admin_id))
    conn.commit()
    conn.close()

    flash('Beheerder succesvol bijgewerkt!', 'success')
    return redirect(url_for('user_dashboard'))

@app.route('/api/onderzoeken', methods=['GET'])
def get_onderzoeken():
    conn = get_db_connection()
    onderzoeken = conn.execute("SELECT * FROM Onderzoeken").fetchall()
    conn.close()
    
    onderzoeken_list = []
    for onderzoek in onderzoeken:
        onderzoeken_list.append({
            'onderzoek_id': onderzoek['onderzoek_id'],
            'titel': onderzoek['titel'],
            'beschrijving': onderzoek['beschrijving'],
            'status': onderzoek['status'],
            'datum_vanaf': onderzoek['datum_vanaf'],
            'datum_tot': onderzoek['datum_tot'],
            'beloning': onderzoek['beloning'],
            'type_onderzoek': onderzoek['type_onderzoek'],
            'doelgroep': onderzoek['doelgroep'],
            'beperkingen': onderzoek['beperkingen']
        })
    
    return jsonify(onderzoeken_list)

@app.route('/api/gebruikers', methods=['GET'])
@login_required('admin')
def get_gebruikers():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    gebruikers = cursor.execute("""
        SELECT e.*, 
               GROUP_CONCAT(DISTINCT b.naam) as beperkingen,
               GROUP_CONCAT(DISTINCT h.naam) as hulpmiddelen
        FROM Ervaringsdeskundigen e
        LEFT JOIN Ervaringsdeskundigen_Beperkingen eb ON e.ervaringsdeskundige_id = eb.ervaringsdeskundige_id
        LEFT JOIN Beperkingen b ON eb.beperking_id = b.beperking_id
        LEFT JOIN Ervaringsdeskundigen_Hulpmiddelen eh ON e.ervaringsdeskundige_id = eh.ervaringsdeskundige_id
        LEFT JOIN Hulpmiddelen h ON eh.hulpmiddel_id = h.hulpmiddel_id
        GROUP BY e.ervaringsdeskundige_id
    """).fetchall()
    
    conn.close()
    
    gebruikers_list = []
    for gebruiker in gebruikers:
        gebruikers_list.append({
            'ervaringsdeskundige_id': gebruiker['ervaringsdeskundige_id'],
            'voornaam': gebruiker['voornaam'],
            'achternaam': gebruiker['achternaam'],
            'email': gebruiker['email'],
            'geboortedatum': gebruiker['geboortedatum'],
            'status': gebruiker['status'],
            'beperkingen': gebruiker['beperkingen'].split(',') if gebruiker['beperkingen'] else [],
            'hulpmiddelen': gebruiker['hulpmiddelen'].split(',') if gebruiker['hulpmiddelen'] else []
        })
    
    return jsonify(gebruikers_list)

@app.route('/api/organisaties', methods=['GET'])
@login_required('admin')
def get_organisaties():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    organisaties = cursor.execute("""
        SELECT o.*, 
               COUNT(DISTINCT onderzoek.onderzoek_id) as aantal_onderzoeken,
               COUNT(DISTINCT inschrijving.ervaringsdeskundige_id) as aantal_inschrijvingen
        FROM Organisaties o
        LEFT JOIN Onderzoeken onderzoek ON o.organisatie_id = onderzoek.organisatie_id
        LEFT JOIN Onderzoeken_Inschrijvingen inschrijving ON onderzoek.onderzoek_id = inschrijving.onderzoek_id
        GROUP BY o.organisatie_id
    """).fetchall()
    
    conn.close()
    
    organisaties_list = []
    for organisatie in organisaties:
        organisaties_list.append({
            'organisatie_id': organisatie['organisatie_id'],
            'naam': organisatie['naam'],
            'email': organisatie['email'],
            'status': organisatie['status'],
            'aantal_onderzoeken': organisatie['aantal_onderzoeken'],
            'aantal_inschrijvingen': organisatie['aantal_inschrijvingen']
        })
    
    return jsonify(organisaties_list)

@app.route('/api/onderzoek/<int:onderzoek_id>/status', methods=['GET'])
def get_onderzoek_status(onderzoek_id):
    conn = None
    try:
        conn = get_db_connection()
        onderzoek = conn.execute("SELECT status FROM Onderzoeken WHERE onderzoek_id = ?", (onderzoek_id,)).fetchone()

        if onderzoek is None:
            return jsonify({"Onderzoek niet gevonden"}), 404

        return jsonify({
            "onderzoek_id": onderzoek_id,
            "status": onderzoek['status'],
        })

    except Exception as e:
        return jsonify({"error": "Er is een fout opgetreden", "details": str(e)}), 500

    finally:
        if conn:
            conn.close()

@app.route('/api/beperkingen-hulpmiddelen', methods=['GET'])
def get_beperkingen_hulpmiddelen():
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT beperking_id, naam FROM Beperkingen")
            beperkingen = [{"beperking_id": row[0], "naam": row[1]} for row in cursor.fetchall()]

            cursor.execute("SELECT hulpmiddel_id, naam FROM Hulpmiddelen")
            hulpmiddelen = [{"hulpmiddel_id": row[0], "naam": row[1]} for row in cursor.fetchall()]

        return jsonify({
            "beperkingen": beperkingen,
            "hulpmiddelen": hulpmiddelen
        })

    except Exception as e:
        return jsonify({"error": "Er is een fout opgetreden", "details": str(e)}), 500

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Geen data ontvangen"}), 400
        
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({"error": "Email en wachtwoord zijn verplicht"}), 400

    admin = db.fetch_query("SELECT * FROM Beheerders WHERE email = ?", (email,))
    if admin:
        db_password = admin[0]['wachtwoord']
        if check_password_hash(db_password, password):
            return jsonify({
                "status": "success",
                "role": "admin",
                "user_id": admin[0]['beheerders_id']
            })
        else:
            return jsonify({"error": "Ongeldig wachtwoord"}), 401

    user = db.fetch_query("SELECT * FROM Ervaringsdeskundigen WHERE email = ?", (email,))
    if user:
        db_password = user[0]['wachtwoord']
        status = user[0]['status']
        
        if status != 'goedgekeurd':
            return jsonify({"error": "Account moet eerst goedgekeurd worden"}), 403
            
        if check_password_hash(db_password, password):
            return jsonify({
                "status": "success",
                "role": "ervaringsdeskundige",
                "user_id": user[0]['ervaringsdeskundige_id']
            })
        else:
            return jsonify({"error": "Ongeldig wachtwoord"}), 401

    return jsonify({"error": "Geen gebruiker gevonden"}), 404

@app.route("/onderzoeken")
def onderzoeken_overview():
    conn = get_db_connection()
    onderzoeken = conn.execute("SELECT * FROM Onderzoeken").fetchall()
    conn.close()
    return render_template("onderzoeken.html", onderzoeken=onderzoeken)

@app.route("/onderzoek/bewerken/<int:id>", methods=["GET", "POST"])
def onderzoek_bewerken(id):

    conn = get_db_connection()
    onderzoek = conn.execute("SELECT * FROM Onderzoeken WHERE onderzoek_id = ?", (id,)).fetchone()

    if not onderzoek:
        flash("Onderzoek niet gevonden!", "danger")
        return redirect(url_for("onderzoeken_overview"))

    if request.method == "POST":
        titel = request.form["titel"]
        status = request.form["status"]

        conn.execute("UPDATE Onderzoeken SET titel = ?, status = ? WHERE onderzoek_id = ?", (titel, status, id))
        conn.commit()
        conn.close()

        flash("Onderzoek bijgewerkt!", "success")
        return redirect(url_for("onderzoeken_overview"))

    conn.close()
    return render_template("onderzoek_bewerken.html", onderzoek=onderzoek)

@app.route("/onderzoek/verwijderen/<int:id>", methods=["POST"])
def onderzoek_verwijderen(id):
    """Verwijdert een onderzoek."""
    conn = get_db_connection()
    conn.execute("DELETE FROM Onderzoeken WHERE onderzoek_id = ?", (id,))
    conn.commit()
    conn.close()

    flash("Onderzoek verwijderd!", "success")
    return redirect(url_for("onderzoeken_overview"))


@app.route('/organisatie-aanmaken', methods=['GET', 'POST'])
@login_required('admin')
def organisatie_aanmaken():
    if request.method == 'POST':
        naam = request.form.get('naam')
        type_org = request.form.get('type')
        website = request.form.get('website')
        contactpersoon = request.form.get('contactpersoon')
        email = request.form.get('email')
        telefoonnummer = request.form.get('telefoonnummer')

        # Validatie
        if not all([naam, type_org, contactpersoon, email, telefoonnummer]):
            flash('Vul alle verplichte velden in.', 'danger')
            return redirect(url_for('organisatie_aanmaken'))

        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash('Vul een geldig e-mailadres in.', 'danger')
            return redirect(url_for('organisatie_aanmaken'))

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            # Genereer unieke API key
            api_key = generate_api_key()
            
            # Controleer of de API key al bestaat
            while cursor.execute('SELECT 1 FROM Organisaties WHERE api_key = ?', (api_key,)).fetchone():
                api_key = generate_api_key()

            # Voeg organisatie toe
            cursor.execute('''
                INSERT INTO Organisaties (naam, type, website, contactpersoon, email, telefoonnummer, api_key, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (naam, type_org, website, contactpersoon, email, telefoonnummer, api_key, 'nieuw'))

            conn.commit()
            flash('Organisatie succesvol geregistreerd! De API key is: ' + api_key, 'success')
            return redirect(url_for('organisatie_dashboard'))

        except Exception as e:
            conn.rollback()
            flash(f'Er is een fout opgetreden: {str(e)}', 'danger')
            return redirect(url_for('organisatie_aanmaken'))

        finally:
            conn.close()

    return render_template('organisatie_aanmaken.html')

@app.route('/api/kleurvoorkeur', methods=['GET'])
def get_kleurvoorkeur():
    if 'user_id' not in session or session.get('user_role') != 'ervaringsdeskundige':
        return jsonify({"error": "Niet ingelogd als ervaringsdeskundige"}), 401
        
    conn = get_db_connection()
    try:
        # Debug: Print de user_id die we gebruiken
        print(f"Zoeken naar kleurvoorkeur voor user_id: {session['user_id']}")
        
        # Haal de kleur op
        kleur = conn.execute(
            "SELECT kleurvoorkeur FROM Ervaringsdeskundigen WHERE ervaringsdeskundige_id = ?",
            (session['user_id'],)
        ).fetchone()
        
        # Debug: Print wat we hebben gevonden
        print(f"Gevonden kleur: {kleur}")
        
        if kleur and kleur['kleurvoorkeur']:
            return jsonify({"kleur": kleur['kleurvoorkeur']})
        return jsonify({"kleur": "#ffffff"})  # Default kleur
    except Exception as e:
        print(f"Database error: {str(e)}")
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()

@app.route('/api/kleurvoorkeur', methods=['POST'])
def update_kleurvoorkeur():
    if 'user_id' not in session or session.get('user_role') != 'ervaringsdeskundige':
        return jsonify({"error": "Niet ingelogd als ervaringsdeskundige"}), 401
        
    data = request.get_json()
    if not data or 'kleur' not in data:
        return jsonify({"error": "Geen kleur opgegeven"}), 400
        
    conn = get_db_connection()
    try:
        # Debug: Print wat we gaan updaten
        print(f"Updaten kleurvoorkeur voor user_id: {session['user_id']} naar kleur: {data['kleur']}")
        
        # Update de kleur
        conn.execute(
            "UPDATE Ervaringsdeskundigen SET kleurvoorkeur = ? WHERE ervaringsdeskundige_id = ?",
            (data['kleur'], session['user_id'])
        )
        conn.commit()
        
        # Debug: Controleer of de update is gelukt
        updated = conn.execute(
            "SELECT kleurvoorkeur FROM Ervaringsdeskundigen WHERE ervaringsdeskundige_id = ?",
            (session['user_id'],)
        ).fetchone()
        print(f"Kleur na update: {updated}")
        
        return jsonify({"status": "success"})
    except Exception as e:
        print(f"Database error: {str(e)}")
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()

if __name__ == '__main__':
    app.run(debug=True, port=5001)

