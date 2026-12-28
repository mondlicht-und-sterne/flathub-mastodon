#!/usr/bin/env python3
"""Sucht Mastodon-Accounts: erst in den Flathub-Daten, dann auf den Webseiten der Apps."""
import csv
import gzip
import html
import re
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

# Schon vorhandene Eintraege lesen, die brauchen wir nicht nochmal
vorhanden = set()
vorhandene_ids = set()
for datei in ("mastodon.csv", "ignorierliste.csv"):
    try:
        with open(datei, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if not row.get("app_id") or not row.get("mastodon"):
                    continue
                app_id = row["app_id"].removesuffix(".desktop")
                vorhanden.add((app_id, row["mastodon"].lower()))
                if datei == "mastodon.csv":
                    vorhandene_ids.add(app_id)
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

# Diese Seiten sind kein Mastodon, auch wenn da /@name steht
kein_mastodon = ("github.", "gitlab.", "codeberg.", "youtube.", "youtu.be",
                 "twitter.", "x.com", "facebook.", "instagram.", "reddit.",
                 "t.me", "discord.", "flathub.org", "wikipedia.",
                 "google.", "apple.", "microsoft.", "threads.net",
                 "threads.com", "tiktok.com", "unsplash.com", "odysee.com",
                 "unpkg.com", "figma.com", "replit.com", "repl.it",
                 "afdian.com", "tiltify.com", "uxplanet.org",
                 "bsky.app", "medium.com", "patreon.", "opencollective.")

# Diese Accounts stehen in Fusszeilen von Plattformen, nicht bei den Apps
blockierte_accounts = {
    "@codeberg@social.anoxinon.de",
    "@sourceforge@fosstodon.org",
    "@sourceforgestatus@fosstodon.org",
    "@kde@floss.social",
    "@kde@mastodon.technology",
}

def sicherheit(app_id, app_name, account):
    nutzer = re.sub(r"[^a-z0-9]", "", account.split("@")[1].lower())
    name = re.sub(r"[^a-z0-9]", "", app_name.lower())
    if len(nutzer) >= 3 and (nutzer in name or name in nutzer):
        return "sicher"
    for teil in app_id.lower().split("."):
        teil = re.sub(r"[^a-z0-9]", "", teil)
        if len(teil) >= 4 and (teil in nutzer or nutzer in teil):
            return "sicher"
    return "prüfen"

def typ_bestimmen(app_id, app_name, account):
    nutzer = re.sub(r"[^a-z0-9]", "", account.split("@")[1].lower())
    name = re.sub(r"[^a-z0-9]", "", app_name.lower())
    if len(nutzer) >= 3 and (nutzer in name or name in nutzer):
        return "App"
    return "Entwickler"

def accounts_aus_text(text, nur_bekannte_server):
    gefunden = set()
    for server, nutzer in url_muster.findall(text):
        server = server.lower()
        if any(s in server for s in kein_mastodon):
            continue
        if f"@{nutzer}@{server}".lower() in blockierte_accounts:
            continue
        if nur_bekannte_server and not any(h in server for h in server_hinweise):
            continue
        gefunden.add(f"@{nutzer}@{server}")
    if nur_bekannte_server:
        for nutzer, server in adresse_muster.findall(text):
            server = server.lower()
            if any(h in server for h in server_hinweise):
                gefunden.add(f"@{nutzer}@{server}")
    return gefunden

def englischer_name(comp):
    namen = comp.findall("name")
    for el in namen:
        lang = el.get("{http://www.w3.org/XML/1998/namespace}lang")
        if lang is None or lang.startswith("en"):
            return el.text.strip()
    return namen[0].text.strip()

treffer = []
webseiten = []  # Apps ohne Treffer, deren Homepage wir noch besuchen
apps_gesamt = 0

for comp in root.iter("component"):
    if comp.get("type") not in (None, "desktop-application", "desktop"):
        continue
    id_el = comp.find("id")
    if id_el is None or comp.find("name") is None:
        continue
    app_id = id_el.text.strip().removesuffix(".desktop")
    app_name = englischer_name(comp)
    apps_gesamt += 1

    texte = [el.text for el in comp.iter() if el.text]
    gefunden = accounts_aus_text(" ".join(texte), nur_bekannte_server=True)

    for account in sorted(gefunden):
        if (app_id, account.lower()) in vorhanden:
            continue
        treffer.append({
            "app_id": app_id, "app_name": app_name, "typ": "App",
            "mastodon": account, "quelle": "Flathub-Daten",
        })

    # Stufe 2 vormerken: kein Treffer, noch nicht in der Liste, Homepage vorhanden
    if not gefunden and app_id not in vorhandene_ids:
        for url_el in comp.findall("url"):
            if url_el.get("type") == "homepage" and url_el.text:
                homepage = url_el.text.strip()
                if homepage.startswith("http"):
                    webseiten.append((app_id, app_name, homepage))
                break

print(f"{apps_gesamt} Apps durchsucht, {len(treffer)} Treffer in den Flathub-Daten.")
print(f"Besuche jetzt {len(webseiten)} Webseiten, das dauert ein paar Minuten...")

def besuche(eintrag):
    app_id, app_name, homepage = eintrag
    try:
        anfrage = urllib.request.Request(
            homepage, headers={"User-Agent": "flathub-mastodon-suche"})
        with urllib.request.urlopen(anfrage, timeout=10) as antwort:
            seite = antwort.read(600_000).decode("utf-8", errors="ignore")
    except Exception:
        return []
    accounts = accounts_aus_text(html.unescape(seite), nur_bekannte_server=False)
    return [{
        "app_id": app_id, "app_name": app_name, "typ": "App",
      "mastodon": account, "quelle": "Webseite",
    "sicherheit": sicherheit(app_id, app_name, account),
    } for account in sorted(accounts)
        if (app_id, account.lower()) not in vorhanden]

fertig = 0
with ThreadPoolExecutor(max_workers=20) as pool:
    for ergebnisse in pool.map(besuche, webseiten):
        treffer.extend(ergebnisse)
        fertig += 1
        if fertig % 200 == 0:
            print(f"  {fertig} von {len(webseiten)} Webseiten besucht...")

# Dubletten innerhalb eines Laufs entfernen, Typ und Sicherheit nachtragen
einmalig = {}
for t in treffer:
    if not t.get("sicherheit"):
        t["sicherheit"] = sicherheit(t["app_id"], t["app_name"], t["mastodon"])
    t["typ"] = typ_bestimmen(t["app_id"], t["app_name"], t["mastodon"])
    einmalig.setdefault((t["app_id"], t["mastodon"].lower()), t)
treffer = list(einmalig.values())

sichere = [t for t in treffer if t["sicherheit"] == "sicher"]
pruefen = [t for t in treffer if t["sicherheit"] != "sicher"]

with open("mastodon.csv", "a", newline="", encoding="utf-8") as datei:
    schreiber = csv.DictWriter(
        datei,
        fieldnames=["app_id", "app_name", "typ", "mastodon"],
        extrasaction="ignore",
    )
    schreiber.writerows(sichere)

with open("vorschlaege.csv", "w", newline="", encoding="utf-8") as datei:
    schreiber = csv.DictWriter(
        datei,
        fieldnames=["app_id", "app_name", "typ", "mastodon", "quelle", "sicherheit"],
    )
    schreiber.writeheader()
    schreiber.writerows(pruefen)

print(f"{len(sichere)} sichere in mastodon.csv übernommen, "
      f"{len(pruefen)} in vorschlaege.csv zum Prüfen.")
