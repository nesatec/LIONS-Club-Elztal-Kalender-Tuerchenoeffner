import json
import os
import re
import smtplib
from datetime import datetime
from email.message import EmailMessage

import requests
from bs4 import BeautifulSoup


def lade_env_datei(pfad=".env"):
    """Liest Konfigurationswerte aus einer .env-Datei in die Umgebung."""
    if not os.path.isfile(pfad):
        return

    with open(pfad, "r", encoding="utf-8") as f:
        for rohzeile in f:
            zeile = rohzeile.strip()
            if not zeile or zeile.startswith("#"):
                continue

            # Unterstützt sowohl KEY=WERT als auch PowerShell "$env:KEY=WERT"
            treffer = re.match(r'^(?:\$env:)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$', zeile)
            if not treffer:
                continue

            key, wert = treffer.groups()
            wert = wert.strip()
            if len(wert) >= 2 and wert[0] == wert[-1] and wert[0] in ("'", '"'):
                wert = wert[1:-1]
            os.environ.setdefault(key, wert)


lade_env_datei()

# --------------------------------------------------------------------------------------
# Daten konfigurieren:
url = os.getenv(
    "LIONS_URL",
    "https://ak.lionsclub-elztal.de/ak/gewinner.php",
)  # Adresse der Gewinnertabelle
gewinn_number = os.getenv("LIONS_GEWINNNUMMER", "12345")  # Persönliche Gewinnnummer

# E-Mail konfigurieren (Zugangsdaten kommen aus Umgebungsvariablen, nicht aus dem Code):
msg_from = os.getenv("LIONS_MAIL_FROM", "example@mail.com")
msg_to = os.getenv("LIONS_MAIL_TO", "example2@mail.com")
servername = os.getenv("LIONS_SMTP_SERVER", "smtp.example.com")
port = int(os.getenv("LIONS_SMTP_PORT", "465"))
login_mail = os.getenv("LIONS_LOGIN_MAIL", msg_from)
password = os.getenv("LIONS_MAIL_PASSWORD", "ExamplePassword123!")

# --------------------------------------------------------------------------------------
# Email personalisieren (Optional):
subject = "Herzlichen Glückwunsch"
vorwort = """
Hallo,

Sie haben beim LIONS Club Elztal Adventskalender gewonnen! Herzlichen Glückwunsch!
"""
nachwort = """
Viele Grüße,
Die Weihnachtsfrau
"""
# --------------------------------------------------------------------------------------

GEWINNE_DATEI = "gewinne.json"
LOG_DATEI = "log.txt"


def log(nachricht):
    """Schreibt eine Nachricht mit Zeitstempel in log.txt."""
    with open(LOG_DATEI, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now()} - {nachricht}\n")


def gewinne_laden():
    """Liest bereits gemeldete Gewinne aus der JSON-Datei."""
    try:
        with open(GEWINNE_DATEI, "r", encoding="utf-8") as f:
            daten = json.load(f)
        if isinstance(daten, list):
            return daten
        log(f"Ungültiges Format in {GEWINNE_DATEI}; starte mit leerer Liste.")
        return []
    except FileNotFoundError:
        return []
    except (json.JSONDecodeError, OSError) as e:
        log(f"Fehler beim Lesen von {GEWINNE_DATEI}: {e}; starte mit leerer Liste.")
        return []


def gewinne_speichern(gewinne):
    """Speichert gemeldete Gewinne in der JSON-Datei."""
    with open(GEWINNE_DATEI, "w", encoding="utf-8") as f:
        json.dump(gewinne, f, ensure_ascii=False, indent=4)


def email_senden(gewinn):
    """Versendet eine einzelne Gewinn-E-Mail."""
    türchen = gewinn[0] if len(gewinn) > 0 else "?"
    produkt = gewinn[1] if len(gewinn) > 1 else "?"
    spender = gewinn[2] if len(gewinn) > 2 else "?"

    msg = EmailMessage()
    msg["From"] = msg_from
    msg["To"] = msg_to
    msg["Subject"] = subject
    msg.set_content(
        f"""
        {vorwort}

        Im Türchen {türchen} wurde Ihre Nummer gezogen.
        Ihr Gewinn ist der folgende:

            {produkt} von/für {spender}

        {nachwort}
        """
    )

    with smtplib.SMTP_SSL(servername, port) as server:
        server.login(login_mail, password)
        server.send_message(msg)


def main():
    # Daten aus der Website auslesen
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        log(f"Fehler beim Abrufen der Gewinnertabelle: {e}")
        print(f"Fehler beim Abrufen der Gewinnertabelle: {e}")
        return

    soup = BeautifulSoup(response.text, "html.parser")
    table = soup.find("table")
    if table is None:
        log("Keine Tabelle auf der Gewinnertabelle-Website gefunden.")
        print("Keine Tabelle auf der Gewinnertabelle-Website gefunden.")
        return

    daten = []
    for row in table.find_all("tr"):
        zeile = [cell.get_text(strip=True) for cell in row.find_all("td")]
        if zeile:
            daten.append(zeile)

    if len(daten) < 2:
        log("Die Tabelle enthält keine auswertbaren Daten.")
        print("Die Tabelle enthält keine auswertbaren Daten.")
        return

    # Gewinne mit der gesuchten Nummer finden (letzte Spalte)
    gewinnindex = []
    for i in range(1, len(daten)):
        if daten[i][-1] == gewinn_number:
            print(f"Gewinnnummer {gewinn_number} gefunden: {daten[i]}")
            gewinnindex.append(i)

    # Gefundene Gewinne mit alten, schon bearbeiteten Gewinnen vergleichen
    gemeldete_gewinne = gewinne_laden()
    neue_gewinne = []
    for i in gewinnindex:
        gewinn = daten[i]
        if gewinn not in gemeldete_gewinne:
            neue_gewinne.append(i)
            print(f"Neuer Gewinn {gewinn} wird gemeldet.")
        else:
            print(f"Gewinn {gewinn} wurde bereits gemeldet.")

    # Gewinne per E-Mail verschicken und speichern
    for i in neue_gewinne:
        gewinn = daten[i]
        try:
            email_senden(gewinn)
        except smtplib.SMTPException as e:
            log(f"Fehler beim Senden der E-Mail für {gewinn}: {e}")
            print(f"Fehler beim Senden der E-Mail für {gewinn}: {e}")
            continue

        gemeldete_gewinne.append(gewinn)
        gewinne_speichern(gemeldete_gewinne)
        print(f"E-Mail für {gewinn} wurde verschickt.")
        log(f"E-Mail für {gewinn} verschickt.")

    if not neue_gewinne:
        print("Keine neuen Gewinne gefunden.")

    log("Skript erfolgreich ausgeführt")


if __name__ == "__main__":
    main()
