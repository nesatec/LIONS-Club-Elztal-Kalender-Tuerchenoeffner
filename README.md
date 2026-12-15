# LIONS-Club-Elztal-Kalender-Türchenöffner

Dies ist ein Python-Skript, um die Gewinner im LIONS-Club-Elztal-Adventskalender automatisch mit der eigenen Losnummer zu überprüfen und per E-Mail zu benachrichtigen.

## Setup

1. ZIP-Datei herunterladen und alles in den gleichen Ordner entpacken.
2. Im gleichen ordner die Datei `.env` erstellen und die eigenen Werte eintragen:
   - `LIONS_MAIL_FROM`: Absender-E-Mail-Adresse
   - `LIONS_MAIL_TO`: Empfänger-E-Mail-Adresse (für E-Mails an sich selbst identisch mit `From`)
   - `LIONS_SMTP_SERVER`: SMTP-Server des E-Mail-Providers (z. B. `smtp.gmail.com`)
   - `LIONS_SMTP_PORT`: SMTP-SSL-Port (z. B. `465`)
   - `LIONS_LOGIN_MAIL`: E-Mail-Adresse für den SMTP-Login
   - `LIONS_MAIL_PASSWORD`: Passwort bzw. App-Passwort des E-Mail-Kontos
   - `LIONS_GEWINNNUMMER`: persönliche Losnummer
3. Das Skript ausführen: `python Türchen-Öffner.py`
4. (Optional) Aufgabenplanung einrichten, um das Skript einmal täglich laufen zu lassen.

## Hinweise

- Die `.env` wird automatisch vom Skript gelesen. Werte, die bereits als Umgebungsvariable gesetzt sind, haben Vorrang.
- Die `.env` enthält sensible Zugangsdaten und ist daher in `.gitignore` eingetragen. Nicht weitergeben oder committen.
- Für viele Provider (z. B. Gmail) muss ein App-Passwort statt des normalen Kontopassworts verwendet werden.

## Dokumentation

- Jeder Durchlauf des Skripts wird in `log.txt` festgehalten.
- Bereits benachrichtigte Gewinne werden in `gewinne.json` gespeichert, damit keine doppelten E-Mails verschickt werden.
