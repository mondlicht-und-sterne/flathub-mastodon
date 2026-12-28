# flathub-mastodon

**Welche Flathub-Apps haben einen Mastodon-Account?**

Diese Liste sammelt Mastodon-Accounts von Apps aus dem
[Flathub-Katalog](https://flathub.org) und von ihren Entwicklerinnen
und Entwicklern. So kannst du deinen Lieblings-Apps folgen und
bekommst Neuigkeiten direkt in deine Timeline, ohne Newsletter
und ohne Algorithmus.

👉 **Zur Webseite:** https://mondlicht-und-sterne.github.io/flathub-mastodon/

## So funktioniert es

Flathub ist ein Katalog, wie F-Droid, nur für Linux-Apps.
Darum gibt es eine große Datei mit allen Apps darin.
Unser Script liest diese Datei und vergleicht sie mit unserer
handgepflegten Liste.

| Datei | Was drinsteht |
| --- | --- |
| `mastodon.csv` | Alle gefundenen Mastodon-Accounts |
| `ignorierliste.csv` | Apps, die schon geprüft wurden und keinen Account haben |
| `aktualisieren.py` | Baut aus der CSV automatisch die Webseite |
| `index.html` | Die fertige Webseite in dunkel, blau-lila |

## App oder Entwickler?

In der Liste steht bei jedem Account dabei, was er ist:

- **App** – der offizielle Account der App selbst, zum Beispiel `@gajim@fosstodon.org`
- **Entwickler** – der persönliche Account der Person, die die App macht

## Mitmachen

Du kennst einen Account, der hier fehlt? Dann trag ihn in die
`mastodon.csv` ein, eine Zeile pro Account:

```csv
app_id,app_name,typ,mastodon
org.gajim.Gajim,Gajim,App,@gajim@fosstodon.org
```

# flathub-mastodon

Kdenlive wird nochmal auftauchen, weil ich die ID korrigiert habe, von org.kde.kdenlive.desktop zu org.kde.kdenlive. Für den Helfer sieht das wie eine neue App aus. Das reparieren wir im Helfer noch, zusammen mit den arabischen Namen.
