# Darts Live · WM 2026/27

Testversion 0.1.0. Noch nicht in Home Assistant oder mit authentifizierten Live-Daten getestet.

In HACS als benutzerdefiniertes Repository vom Typ Integration hinzufügen und herunterladen. Home Assistant neu starten. Unter Geräte & Dienste Darts Live hinzufügen und Demo auswählen. [Dashboard installieren](https://github.com/Obstiii/darts-live-card).

Für den Ausschluss vom Recorder diese Einträge in die bestehende Konfiguration einfügen. Bestehende Schlüssel nicht doppelt anlegen.

```yaml
recorder:
  exclude:
    entity_globs:
      - "sensor.dartswm_*"
      - "binary_sensor.dartswm_*"
```

DartsAPI Live ist experimentell und erfordert einen kostenpflichtigen Schlüssel. Nur lokal im Dialog eintragen. Ohne Wettbewerbs-ID keine Beschränkung auf die WM. Live bis 03.01.2027, Ergebnisse bis 04.01.2027. Das lokale Ergebnisarchiv wird ab 16.01.2027 beim nächsten Lauf oder beim Entfernen der Integration gelöscht. Auch der Demo-Betrieb endet dann. Sicherungen und Abos separat verwalten.
