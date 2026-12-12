import requests
from bs4 import BeautifulSoup

import json
import os

import smtplib
from email.message import EmailMessage

from datetime import datetime

# --------------------------------------------------------------------------------------
# Daten konfigurieren:
url = "https://ak.lionsclub-elztal.de/ak/gewinner.php" # Websitenadresse der !Gewinnertabelle! der Lions Club Elztal Website eingeben
gewinn_number = "12345" # Persönliche Gewinnnummer eintragen

# E-Mail erstellen
msg = EmailMessage()
msg["From"] = "example@mail.com" # Absende E-Mail-Adresse konfigurieren
msg["To"] = "example2@mail.com" # Empfänger wählen (Für E-mails an einen selber kann die gleiche Adresse wie bei "From" verwendet werden)
servername = "smtp.example.com" # SMTP-Serveradresse (Adresse des Absende E-Mail-Providers, z.B. smtp.gmail.com(Gmail), smtp.mail.me.com(Icloud))
port = 465 # Absende Port für SMTP-SSL (z.B. 465 für Gmail, 587 für Icloud)
login_mail = "example@mail.com" # Account-Adresse (Email-Adresse)
psw = "ExamplePassword123!" # Email-Account Passwort 
# --------------------------------------------------------------------------------------


# --------------------------------------------------------------------------------------
# Email personalisieren(Optional):
msg["Subject"] = "Herzlichen Glückwunsch" # Betreff (Optional anpassen)
# Nachricht optional anpassen
vorwort = """
Hallo,

Sie haben beim LIONS Club Elztal Adventskalender gewonnen! Herzlichen Glückwunsch!
"""
# Hier wird der Gewinn automatisch eingefügt
nachwort = """
Viele Grüße,
Die Weihnachtsfrau
"""
# --------------------------------------------------------------------------------------


# Daten aus der Website auslesen
response = requests.get(url)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")
table = soup.find("table")

daten = []
gewinnindex = []
for row in table.find_all("tr"):
    zeile = []
    for cell in row.find_all("td"):
        zeile.append(cell.get_text(strip=True))
    daten.append(zeile)

for i in range(1,len(daten)):
    if len(daten[i]) >= 4 and daten[i][-1] == gewinn_number:
        print(f"Gewinnnummer {gewinn_number} gefunden: {daten[i]}")
        gewinnindex.append(i)


# Gefundene Gewinne mit alten, schon bearbeiteten Gewinnen vergleichen
datei = "gewinne.json"
neue_gewinne = []


try:
    with open(datei, "r", encoding="utf-8") as f:
        gemeldete_gewinne = json.load(f)
except (json.JSONDecodeError, FileNotFoundError):
    gemeldete_gewinne = []

for i in gewinnindex:
    gewinn = daten[i]

    # Prüfen, ob Gewinn bereits gemeldet wurde
    if gewinn not in gemeldete_gewinne:
        
        neue_gewinne.append(i)
        print(f"Neue Gewinnnummer {gewinn} gemeldet!")

    else:
        print(f"Gewinnnummer {gewinn} wurde bereits gemeldet.")



# Gewinn per E-Mail verschicken
for i in neue_gewinne:
    gewinn = daten[i]
    türchen = gewinn[0]
    produkt = gewinn[1]
    spender = gewinn[2]

    msg.set_content(f"""
        {vorwort}

        Im Türchen {türchen} wurde Ihre nummer gezogen.
        Ihr Gewinn ist der folgende: 

            {produkt} von/für {spender}

        {nachwort}
        """)
    
    # E-Mail verschicken
    with smtplib.SMTP_SSL(servername, port) as server:
        server.login(login_mail, psw)
        server.send_message(msg)

    print("E-Mail wurde verschickt!")

    # Speichern
    gemeldete_gewinne.append(gewinn)
    with open(datei, "w", encoding="utf-8") as f:
        json.dump(gemeldete_gewinne, f, ensure_ascii=False, indent=4)
    
if not neue_gewinne:
    print("Keine neuen Gewinne gefunden.")

# log report, um den Verlauf nachzuvollziehen
with open("log.txt", "a", encoding="utf-8") as f:
    f.write(f"{datetime.now()} - Skript erfolgreich ausgeführt\n")
