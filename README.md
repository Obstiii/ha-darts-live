# Darts Live · WM 2026/27

Version 0.3.4 · Mit simulierten Daten geprüft.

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

## Version 0.3.4

Der Sensor `sensor.dartswm_rankings` zeigt das Datum der [PDC Order of Merit](https://dartsapi.com/documentation/endpoints/oom-table). Sein Attribut `rows` enthält Spieler-ID, Name und Platz. Die Integration lädt im Live-Modus den neuesten verfügbaren Stand, im Free-Modus den UTC-Vortag. Sie fragt die Tabelle einmal je lokalem Kalendertag bis einschließlich 04.01.2027 ab. Bei einem Fehler bleibt die letzte verfügbare Tabelle erhalten. Der nächste Versuch erfolgt am Folgetag. Der lokale Cache wird ab dem 16. Januar zusammen mit dem Archiv gelöscht. Der Demomodus fragt keine Rangliste ab.

Beide Komponenten aus main aktualisieren, Home Assistant neu starten und das Dashboard neu laden. Die vorhandene Konfiguration bleibt gültig.

## Version 0.3.3

Zehn neue Sensoren liefern die zusätzlichen Matchstatistiken aus der bestehenden Live-Abfrage. Für Spieler 1 und 2 gilt jeweils der Suffix _1 oder _2.

- `sensor.dartswm_scores_140_plus_1` und `sensor.dartswm_scores_140_plus_2`
- `sensor.dartswm_scores_100_plus_1` und `sensor.dartswm_scores_100_plus_2`
- `sensor.dartswm_checkout_hits_1` und `sensor.dartswm_checkout_hits_2`
- `sensor.dartswm_checkout_attempts_1` und `sensor.dartswm_checkout_attempts_2`
- `sensor.dartswm_checkouts_100_plus_1` und `sensor.dartswm_checkouts_100_plus_2`

Beide Komponenten aus main aktualisieren, Home Assistant neu starten und das Dashboard neu laden. Die vorhandene Konfiguration bleibt gültig.

## Version 0.3.2

Die Sensoren sensor.dartswm_highest_checkout_1 und sensor.dartswm_highest_checkout_2 liefern das höchste erfolgreiche Finish je Spieler im aktuellen Match aus statistics.highest_checkout. Kein zusätzlicher API-Aufruf.

## Version 0.3.1

DartsAPI Live liefert maximums und checkout_percent als Wertepaare. Die Zuordnung und der Wurfindex wurden korrigiert. Die Uhrzeit der letzten Statistik und optionale Restpunkte stehen als Attribute an sensor.dartswm_status bereit.

Die Restanzeige erscheint in der Demo und bei zwei expliziten Restwerten zwischen 0 und 501. Für [DartsAPI Live](https://dartsapi.com/documentation/endpoints/live) ist derzeit kein Restpunktefeld dokumentiert. Bei fehlenden Werten bleibt das Attribut remaining_points leer. Es erfolgt keine Hochrechnung. Die Wurfmarkierung verschwindet zwischen den Legs. Die Zeit der letzten Statistik kann von der letzten Abfrage abweichen.

## Version 0.3.0

DartsAPI Free für Ergebnisse von gestern (UTC), Statusmeldungen und Archiv. Die Demo liefert jetzt auch Satzverlauf, Wurfmarkierung und den nächsten Spieltag.

In HACS beide Komponenten aus main aktualisieren und Home Assistant neu starten. Browser neu laden. Unter Geräte & Dienste → Darts Live → Konfigurieren die Datenquelle DartsAPI Free wählen, eigenen Schlüssel lokal eingeben und speichern. Die Live-Optionen bleiben im Free-Modus unberücksichtigt. Keine Schlüssel in YAML, Screenshots oder GitHub posten.

Free fragt [Ergebnisse](https://dartsapi.com/documentation/endpoints/results) beim Start und alle vier Stunden ab. Der Anbieter liefert ausschließlich den UTC-Vortag. Frühere Lücken werden nicht rückwirkend gefüllt. Es gibt keine Live-Anzeige und keinen kommenden Spielplan im kostenlosen Modus. Der Sensor sensor.dartswm_status zeigt bei Erfolg DartsAPI Free. Seine Attribute source_day, received und matched enthalten Datum, Anzahl der gelesenen PDC-Ergebnisse und der zugeordneten WM-Spiele. Nur geänderte Ergebnisse werden archiviert. Kein Abruf mehr nach dem 4. Januar 2027 (UTC).

Die Übersicht kann auf den Turnierbaum umgeschaltet werden. Mit layout: bracket startet die Karte dort. Nur erfasste WM-Ergebnisse mit passenden Namen werden zugeordnet. „Aus“ basiert auf einer gespeicherten Niederlage bei eindeutigem Namen. Fehlende Markierung bedeutet keinen sicheren Verbleib im Turnier. Demo-Ergebnisse bleiben vom echten Turnierbaum getrennt. Das Zielscheibensymbol bedeutet „am Wurf“, nicht automatisch den ersten Wurf eines Legs.

[Offizielle Auslosung und Rundenformate](https://images.gc.pdcservices.co.uk/b45ec910-edaa-11f1-98e0-078e6c18a398.pdf) · [Paarungen](https://darts-wm.org/wp-content/uploads/2026/11/darts-wm-2027-turnierbaum.pdf) · [Tarifumfang](https://dartsapi.com/free-api-key)

## Version 0.2.0

Startzeiten, Favoriten, Länder und Zeitpunkt der Abfrage als Attribute. Die Demo wechselt nach 90 Sekunden Spiel und 30 Sekunden Pause zwischen zwei Paarungen.

Beide Komponenten aus main aktualisieren, Home Assistant neu starten und das Dashboard neu laden. Die bisherige Kartenkonfiguration bleibt gültig. Die Live-API ist experimentell.

Die bisherigen 19 Entitäten bleiben erhalten. sensor.dartswm_status liefert favorites, updated_at und countries. sensor.dartswm_schedule liefert zusätzlich fixtures mit name und at (Unix-Sekunden oder null). Die Recorder-Ausnahmen gelten weiter.
