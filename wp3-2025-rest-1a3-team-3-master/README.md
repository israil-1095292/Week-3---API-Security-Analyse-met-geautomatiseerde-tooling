# Werkplaats 3 Accessibility Hub

# Inleiding
Dit platform is ontwikkeld voor Stichting Accessibility en biedt organisaties, beheerders en ervaringsdeskundigen de mogelijkheid om onderzoeken uit te voeren en te beheren. Het doel is om een inclusieve samenleving te bevorderen door producten en diensten toegankelijk te maken voor iedereen.

Organisaties kunnen zich registreren, onderzoeken starten en ervaringsdeskundigen uitnodigen.

Beheerders kunnen organisaties goedkeuren, gebruikers beheren, onderzoeken keuren en het platform onderhouden.

Ervaringsdeskundigen kunnen een profiel aanmaken en beperkingen instellen en deelnemen aan onderzoeken.

Omdat het om een kwetsbare doelgroep gaat, speelt informatiebeveiliging een belangrijke rol. Stichting Accessibility is als poortwachter en zorgt voor een zorgvuldige selectie van onderzoeken en ervaringsdeskundigen.

## Functionaliteiten
1. Organisaties kunnen zich registreren en een profiel aanmaken
2. Beheerders kunnen organisaties goedkeuren en beheren
3. Organisaties kunnen onderzoeken aanmaken
4. Ervaringsdeskundigen kunnen zich inschrijven en uitschrijven voor onderzoeken
5. Beheerder kan inschrijvingen inzien en goedkeuren
6. Filters voor onderzoeken optype beperking
7. Organisaties kunnen status en inschrijvingen van hun onderzoek inzien

## Technische Requirements
1. WCAG 2.2 - AA = contrast en voorgelezen
2. Python
3. SCL database
4. HTML/CSS
5. Javascript & AJAX
6. REST API
7. JSON

## Functionele requirements
1. Portal ervaringsdeskundigen
2. Portal beheerders
3. API voor organisaties

## Installatie vereisten
- Python 3.10+
- Flask
- SQLite
- Virtuele omgeving (`venv`)
- Bootstrap
`<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">`
`<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>`
`<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH" crossorigin="anonymous">`
`<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz" crossorigin="anonymous"></script>`
`<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH" crossorigin="anonymous">`
- JQuery
`<script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>`

### Stappen om de applicatie in te stellen **

1. Installeer de benodigde bibliotheken
Installeer de benodigde bibliotheken door de volgende pakketten te installeren:
- Flask
- SQLite (Gebruik pip install flask sqlite of controleer de benodigde pakketten in de code en installeer ze handmatig.)

2. Opzetten van de database: **
Voordat je de applicatie kunt gebruiken, moet de database ingesteld worden. Gebruik het volgende commando om de database en de benodigde tabellen te genereren:

3. Start de applicatie
**

De applicatie draait nu lokaal en is toegankelijk via de browser op het adres: http://localhost:5001
Opmerking: Zorg ervoor dat je alle bovengenoemde stappen hebt voltooid voordat je begint met het testen van de applicatie.

## AI

- Ik heb bij de laatste pagina het laatste half uurtje voor het inleveren ervoor gekozen om AI te gebruiken
- Dat is bij de pagina Onderzoeken.html en onderzoek_bewerken.html in de templates folder 
- Ik heb dit gedaan omdat iemand uit mijn groepje het toen zelf niet had gedaan en het niet aan mij door had gegeven 
- Ik had bijna het hele project zelf gemaakt dus ik dacht de laatste pagina kon geen kwaad omdat ik dat zelf ook makkelijk had kunnen doen alleen er was geen tijd meer dus vandaar dat ik de laatste pagina snel met AI had gemaakt
- Ik heb helaas geen prompt meer om te laten zien omdat ik die ben kwijt geraakt 

## API'S
- De Flask-route /api/onderzoek/<int:onderzoek_id>/status haalt de status op van een specifiek onderzoek via het onderzoek_id.
Werking:

Databaseverbinding: Maakt verbinding met de database om de status van het onderzoek op te halen.

Foutafhandeling: Als het onderzoek niet wordt gevonden, retourneert het een 404-status met een foutmelding.
Bij andere fouten (bijv. database problemen) retourneert het een 500-status met fout details.

Resultaat: Retourneert de status van het onderzoek als JSON.

- Deze flask-route @app.route('/api/beperkingen-hulpmiddelen', methods=['GET']) haalt de lijst van beperkingen en hulpmiddelen op uit de database en retourneert ze als JSON. De gegevens bevatten voor elk item de ID en naam
Werking:

Databaseverbinding: De verbinding wordt geopend met de database via get_db_connection().

Beperkingen ophalen: Voert een SQL-query uit om de beperking_id en naam van alle beperkingen op te halen en zet de resultaten om in een lijst van dictionaries.

Hulpmiddelen ophalen: Voert een SQL-query uit om de hulpmiddel_id en naam van alle hulpmiddelen op te halen en zet de resultaten om in een lijst van dictionaries.

JSON-resultaat: Retourneert de opgehaalde beperkingen en hulpmiddelen als JSON-object.

Foutafhandeling: Bij een fout (bijvoorbeeld een databaseprobleem) wordt een 500-statuscode geretourneerd met fout details.

- Deze flask-route @app.route('/api/login', methods=['POST']) behandelt de POST-aanvraag voor gebruikers inloggen. Gebruikers moeten hun e-mail en wachtwoord geven, en het systeem valideert deze gegevens.
Werking:
Data validatie: Controleert of de gegevens aanwezig zijn. Bij ontbrekende data wordt een foutmelding (400 Bad Request) geretourneerd.

Admin verificatie: Zoekt de gebruiker als admin. Als het wachtwoord klopt, wordt succes geretourneerd, anders een foutmelding (401 Unauthorized).

Ervaringsdeskundige verificatie: Zoekt de gebruiker als ervaringsdeskundige. Als de account niet goedgekeurd is, komt een foutmelding (403 Forbidden). Bij een incorrect wachtwoord, een foutmelding (401 Unauthorized).

Geen gebruiker: Als er geen overeenkomende gebruiker wordt gevonden, wordt een foutmelding (404 Not Found) geretourneerd.

Foutcodes:
400: Ontbrekende gegevens.
401: Ongeldig wachtwoord.
403: Account niet goedgekeurd.
404: Geen gebruiker gevonden.

- Deze flask-route /api/organisaties haalt de gegevens van alle organisaties op uit de database, inclusief het aantal onderzoeken en inschrijvingen per organisatie. Alleen gebruikers met de rol admin kunnen toegang krijgen tot deze route.
Werking:
Verbinding met de database: De route maakt verbinding met de database via get_db_connection().

SQL-query: Voert een SQL-query uit die de organisatiegegevens ophaalt, samen met het aantal onderzoeken en inschrijvingen (via LEFT JOINs en aggregatiefuncties).

Gegevensverwerking: De resultaten van de query worden omgezet in een lijst van dictionaries met de gegevens van elke organisatie, inclusief:
organisatie_id: Het ID van de organisatie.
naam: De naam van de organisatie.
email: Het e-mailadres van de organisatie.
status: De status van de organisatie (bijv. actief, inactief).
aantal_onderzoeken: Het aantal onderzoeken gerelateerd aan de organisatie.
aantal_inschrijvingen: Het aantal inschrijvingen in onderzoeken van de organisatie.

JSON-respons: Retourneert een JSON-object met de lijst van organisaties en hun bijbehorende gegevens.

Toegang:
Alleen toegankelijk voor admin-gebruikers via de @login_required('admin') decorator.

Foutafhandeling:
Er wordt geen foutmelding voor databasefouten of andere uitzonderingen weergegeven, maar als er een fout optreedt in de query of de verwerking, zou dit resulteren in een interne serverfout (500).

- Deze flask-route /api/gebruikers haalt de gegevens op van ervaringsdeskundigen, inclusief hun beperkingen en hulpmiddelen. De gegevens worden gepresenteerd in een lijst met de relevante velden voor elke ervaringsdeskundige. Alleen gebruikers met de rol admin kunnen toegang krijgen tot deze route.
Werking:

Verbinding met de database: De route maakt verbinding met de database via get_db_connection().

SQL-query: Voert een SQL-query uit die de ervaringsdeskundige-gegevens ophaalt, samen met de bijbehorende beperkingen en hulpmiddelen (via LEFT JOINs).

Gegevensverwerking: De resultaten van de query worden omgezet in een lijst van dictionaries, waarin per ervaringsdeskundige de volgende gegevens worden opgenomen:
ervaringsdeskundige_id: Het ID van de ervaringsdeskundige.
voornaam: De voornaam van de ervaringsdeskundige.
achternaam: De achternaam van de ervaringsdeskundige.
email: Het e-mailadres van de ervaringsdeskundige.
geboortedatum: De geboortedatum van de ervaringsdeskundige.
status: De goedkeuringsstatus van de ervaringsdeskundige (bijv. goedgekeurd, afgewezen).
beperkingen: Lijst van beperkingen die aan de ervaringsdeskundige zijn gekoppeld.
hulpmiddelen: Lijst van hulpmiddelen die aan de ervaringsdeskundige zijn gekoppeld.

JSON-respons: Retourneert een JSON-object met een lijst van ervaringsdeskundigen en hun bijbehorende gegevens.

Toegang:
Alleen toegankelijk voor admin-gebruikers via de @login_required('admin') decorator.

Foutafhandeling:
Bij een fout in de database of de verwerking van de gegevens, kan een interne serverfout (500) optreden.

## Bronnenvermelding
Voor de opmaak heb ik bootstrap gebruikt - Nandini
https://getbootstrap.com/docs/4.0/components/card/

Dit heb ik gebruikt voor de kleuren en de buttons - Nandini
https://getbootstrap.com/docs/4.0/components/buttons/

Om te oefenen hoe ik een API request kan doen - Nandini
https://www.youtube.com/watch?v=bKCORrHbutQ

Kennismaken met AJAX - Nandini
https://www.w3schools.com/Xml/ajax_intro.asp



## Inloggen
- Elk beheerder kan inloggen met de meegegeven inloggegevens. Na het inloggen krijg je een dashboard met alle inschrijvingen.
- Elk ervaringsdeskundige kan inloggen (na goedkeuring van de beheerder) kan je je inschrijven voor onderzoeken die horen bij jouw beperkingen
- Elk organisatie kan zich aanmelden en een onderzoek aanmaken (na goedkeuring)
- Ook kan er bij het inloggen worden voorgelezen mocht dat je wens zijn

## Registreren
- Als je geen account heb als ervaringsdeskundige kan je je registreren en je beperkingen aanvinken. Onder de 18 heb je de gegevens nodig va een voogd
- Ook kan er bij het registreren worden voorgelezen mocht dat je wens zijn

## De workflow
- Bij goedkeuring van de beheerder kan je als ervaringsdeskundige inloggen en inschrijven voor onderzoeken die passen bij jouw beperkingen

- Je onderzoek moet eerst goedgekeurd worden bij een beheerder 
- Bij goedkeuring van beheerder kan je een onderzoek aanmaken en de status van je onderzoek zien door middel van een API-sleutel

## Stijl en opmaak
**

## Afspraken binnen het team
- Tijdige aanwezigheid: Iedereen zorgt ervoor dat ze op tijd aanwezig zijn bij vergaderingen. Als iemand niet kan komen, laat dit dan tijdig weten via Microsoft Teams.
- Communicatie: We zorgen ervoor dat we voldoende met elkaar communiceren, zodat het project goed blijft verlopen.
- Verantwoordelijkheid: Ieder teamlid is verantwoordelijk voor het naleven van de afgesproken taken en het bijdragen aan de gezamenlijke doelen.
- Samenwerken: We werken goed samen en delen ideeën om het project en elkaar verder te brengen.

## Azure Devops
https://dev.azure.com/RACSoftwareDevelopment/Werkplaatsen_jaar1/_boards/board/t/1A3/Backlog%20items

## Teamleden
❥ No'Railly
❥ Nandini
❥ Lars
❥ Israil

## Inleverdatum
21 maart 2025, 23:59