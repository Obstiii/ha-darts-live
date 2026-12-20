# 0.3.4

Der Sensor `sensor.dartswm_rankings` zeigt das Datum der [PDC Order of Merit](https://dartsapi.com/documentation/endpoints/oom-table). Sein Attribut `rows` enthält Spieler-ID, Name und Platz. Die Integration lädt im Live-Modus den neuesten verfügbaren Stand, im Free-Modus den UTC-Vortag. Sie fragt die Tabelle einmal je lokalem Kalendertag bis einschließlich 04.01.2027 ab. Bei einem Fehler bleibt die letzte verfügbare Tabelle erhalten. Der nächste Versuch erfolgt am Folgetag. Der lokale Cache wird ab dem 16. Januar zusammen mit dem Archiv gelöscht. Der Demomodus fragt keine Rangliste ab.

# 0.3.3

Zehn neue Sensoren liefern die zusätzlichen Matchstatistiken aus der bestehenden Live-Abfrage. Für Spieler 1 und 2 gilt jeweils der Suffix _1 oder _2.

- `sensor.dartswm_scores_140_plus_1` und `sensor.dartswm_scores_140_plus_2`
- `sensor.dartswm_scores_100_plus_1` und `sensor.dartswm_scores_100_plus_2`
- `sensor.dartswm_checkout_hits_1` und `sensor.dartswm_checkout_hits_2`
- `sensor.dartswm_checkout_attempts_1` und `sensor.dartswm_checkout_attempts_2`
- `sensor.dartswm_checkouts_100_plus_1` und `sensor.dartswm_checkouts_100_plus_2`

# 0.3.2

Die Sensoren sensor.dartswm_highest_checkout_1 und sensor.dartswm_highest_checkout_2 liefern das höchste erfolgreiche Finish je Spieler im aktuellen Match aus statistics.highest_checkout. Kein zusätzlicher API-Aufruf.

# 0.3.1

DartsAPI Live liefert maximums und checkout_percent als Wertepaare. Die Zuordnung und der Wurfindex wurden korrigiert. Die Uhrzeit der letzten Statistik und optionale Restpunkte stehen als Attribute an sensor.dartswm_status bereit.

# 0.3.0

DartsAPI Free für Ergebnisse von gestern (UTC), Statusmeldungen und Archiv. Die Demo liefert jetzt auch Satzverlauf, Wurfmarkierung und den nächsten Spieltag.

# 0.2.0

Startzeiten, Favoriten, Länder und Zeitpunkt der Abfrage als Attribute. Die Demo wechselt nach 90 Sekunden Spiel und 30 Sekunden Pause zwischen zwei Paarungen.

# 0.1.0

Erste Testversion für die WM 2026/27.
