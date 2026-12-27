#!/usr/bin/env python3
"""Sucht in den Flathub-Daten nach Mastodon-Accounts."""
import csv
import gzip
import re
import urllib.request
import xml.etree.ElementTree as ET

# Schon vorhandene Eintraege lesen, die brauchen wir nicht nochmal
vorhanden = set()
try:
    with open("mastodon.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            vorhanden.add((row["app_id"], row["mastodon"].lower()))
except FileNotFoundError:
    pass

print("Lade Flathub-Liste herunter...")
url = "https://dl.flathub.org/repo/appstream/x86_64/appstream.xml.gz"
daten = urllib.request.urlopen(url).read()
root = ET.fromstring(gzip.decompress(daten))

# Muster: https://fosstodon.org/@zettlr  oder  @zettlr@fosstodon.org
url_muster = re.compile(r"https?://([\w.-]+\.[a-z]{2,})/@([\w.-]+)")
adresse_muster = re.compile(r"@([\w.-]+)@([\w.-]+\.[a-z]{2,})")

# Bekannte Mastodon-Server, damit wir keine E-Mail-Adressen einsammeln
server_hinweise = ("mastodon", "fosstodon", "floss.social", "linuxrocks",
                   "social.linux", "hachyderm", "techhub.social",
                   "mstdn", "mas.to", "chaos.social", "gnome.org")

treffer = []
apps_gesamt = 0

for comp in root.iter("component"):
    if comp.get("type") not in (None, "desktop-application", "desktop"):
        continue
    id_el = comp.find("id")
    name_el = comp.find("name")
    if id_el is None or name_el is None:
        continue
    app_id = id_el.text.strip()
    app_name = name_el.text.strip()
    apps_gesamt += 1

    # Alle Texte der App einsammeln: Links, Beschreibung, Entwickler
    texte = []
    for el in comp.iter():
        if el.text:
            texte.append(el.text)
    alles = " ".join(texte)

    gefunden = set()
    for server, nutzer in url_muster.findall(alles):
        if any(h in server for h in server_hinweise):
            gefunden.add(f"@{nutzer}@{server}")
    for nutzer, server in adresse_muster.findall(alles):
        if any(h in server for h in server_hinweise):
            gefunden.add(f"@{nutzer}@{server}")

    for account in sorted(gefunden):
        if (app_id, account.lower()) in vorhanden:
            continue
        treffer.append({
            "app_id": app_id,
            "app_name": app_name,
            "typ": "App",
            "mastodon": account,
            "quelle": "Flathub-Daten",
        })

with open("vorschlaege.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["app_id", "app_name", "typ", "mastodon", "quelle"])
    w.writeheader()
    w.writerows(treffer)

print(f"{apps_gesamt} Apps durchsucht, {len(treffer)} Vorschlaege gefunden.")
