#!/usr/bin/env python3
"""Serveur de la classe pour « Le jeu de Nim ».

Ce petit serveur envoie la page index.html aux ordinateurs des élèves et retient,
pour toute la classe, les pages que l'enseignant a bloquées depuis l'espace
enseignant. Il n'utilise que Python 3 (version 3.8 ou plus récente) : il n'y a
rien d'autre à installer.

Lancement, dans le dossier qui contient index.html et ce fichier :

    python3 serveur.py                (port 8000, code enseignant tiré au hasard)
    python3 serveur.py --port 8080    (un autre port)
    python3 serveur.py --code 2468    (un code enseignant choisi)

La fenêtre affiche l'adresse à donner aux élèves et le code enseignant.
Laissez-la ouverte pendant la séance ; Ctrl+C arrête le serveur.
"""

import argparse
import json
import os
import secrets
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

PAGES = ("machine", "a-deux", "contre-ordinateur")
MESSAGE = "On arrête de jouer et on écoute."
PAGE = Path(__file__).resolve().with_name("index.html")
RECENT = 8        # secondes : un écran qui a donné signe de vie depuis moins longtemps compte comme ouvert
ESSAIS = 5        # codes faux permis par minute et par ordinateur
TAILLE_MAX = 4096  # octets permis dans une demande de l'enseignant


class Classe:
    """Ce que toute la classe partage : les pages bloquées et le message affiché."""

    def __init__(self, code):
        self.code = code
        self.verrou = threading.Lock()
        self.bloque = {page: False for page in PAGES}
        self.message = MESSAGE
        self.maj = 0
        self.ecrans = {}   # identifiant d'onglet -> (page affichée, instant du dernier signe de vie)
        self.echecs = {}   # adresse d'un ordinateur -> instants de ses codes faux

    def signe_de_vie(self, ident, page):
        if not ident or len(ident) > 40 or not ident.isalnum():
            return
        with self.verrou:
            self.ecrans[ident] = (page, time.monotonic())

    def etat(self):
        maintenant = time.monotonic()
        with self.verrou:
            for ident in [i for i, (_, t) in self.ecrans.items() if maintenant - t > 60]:
                del self.ecrans[ident]
            ouverts = {page: 0 for page in PAGES}
            for page, t in self.ecrans.values():
                if page in ouverts and maintenant - t <= RECENT:
                    ouverts[page] += 1
            return {"bloque": dict(self.bloque), "message": self.message, "maj": self.maj, "connectes": ouverts}

    def trop_d_essais(self, adresse):
        maintenant = time.monotonic()
        with self.verrou:
            recents = [t for t in self.echecs.get(adresse, []) if maintenant - t < 60]
            self.echecs[adresse] = recents
            return len(recents) >= ESSAIS

    def echec(self, adresse):
        with self.verrou:
            self.echecs.setdefault(adresse, []).append(time.monotonic())

    def code_correct(self, code):
        return secrets.compare_digest(str(code).encode("utf-8"), self.code.encode("utf-8"))

    def modifier(self, demande):
        with self.verrou:
            change = False
            bloque = demande.get("bloque")
            if isinstance(bloque, dict):
                for page in PAGES:
                    if isinstance(bloque.get(page), bool) and bloque[page] != self.bloque[page]:
                        self.bloque[page] = bloque[page]
                        change = True
            message = demande.get("message")
            if isinstance(message, str):
                message = " ".join(message.split())[:140] or MESSAGE
                if message != self.message:
                    self.message = message
                    change = True
            if change:
                self.maj = int(time.time() * 1000)
            return change


class Gestionnaire(BaseHTTPRequestHandler):
    server_version = "NimClasse/1.0"
    protocol_version = "HTTP/1.1"  # connexions gardées ouvertes : les pages demandent l'état toutes les 2 secondes
    timeout = 60                   # une connexion restée muette une minute est fermée
    classe = None

    def log_message(self, format, *args):
        pass  # pas de journal : la fenêtre reste lisible

    def repondre(self, statut, corps, type_contenu="application/json; charset=utf-8"):
        if not isinstance(corps, bytes):
            corps = json.dumps(corps, ensure_ascii=False).encode("utf-8")
        self.send_response(statut)
        self.send_header("Content-Type", type_contenu)
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(corps)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path in ("/", "/index.html"):
            try:
                page = PAGE.read_bytes()
            except OSError:
                return self.repondre(500, "index.html est introuvable à côté de serveur.py.".encode("utf-8"), "text/plain; charset=utf-8")
            return self.repondre(200, page, "text/html; charset=utf-8")
        if url.path == "/api/etat":
            q = parse_qs(url.query)
            self.classe.signe_de_vie(q.get("id", [""])[0], q.get("vue", [""])[0])
            return self.repondre(200, self.classe.etat())
        self.repondre(404, {"erreur": "introuvable"})

    do_HEAD = do_GET

    def do_POST(self):
        if self.headers.get("Transfer-Encoding"):
            self.close_connection = True
            return self.repondre(411, {"erreur": "longueur de la demande manquante"})
        try:
            taille = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            taille = -1
        if not 0 <= taille <= TAILLE_MAX:
            self.close_connection = True
            return self.repondre(413, {"erreur": "demande trop longue"})
        corps = self.rfile.read(taille) if taille else b""
        if urlsplit(self.path).path != "/api/etat":
            return self.repondre(404, {"erreur": "introuvable"})
        adresse = self.client_address[0]
        if self.classe.trop_d_essais(adresse):
            return self.repondre(429, {"erreur": "trop d'essais : patientez une minute"})
        try:
            demande = json.loads(corps or b"{}")
        except ValueError:
            return self.repondre(400, {"erreur": "demande illisible"})
        if not isinstance(demande, dict):
            return self.repondre(400, {"erreur": "demande illisible"})
        if not self.classe.code_correct(demande.get("code", "")):
            self.classe.echec(adresse)
            return self.repondre(403, {"erreur": "code incorrect"})
        change = self.classe.modifier(demande)
        etat = self.classe.etat()
        self.repondre(200, etat)
        if change:
            bloquees = [page for page in PAGES if etat["bloque"][page]]
            journal(time.strftime("%H:%M:%S"), "Pages bloquées :", ", ".join(bloquees) if bloquees else "aucune")


def journal(*morceaux):
    """Écrit une ligne dans la fenêtre du serveur, sans jamais faire échouer une réponse."""
    try:
        print(*morceaux, flush=True)
    except (OSError, ValueError):
        pass  # fenêtre fermée ou caractère impossible à afficher : tant pis pour le journal


def adresse_locale():
    """L'adresse de cet ordinateur sur le réseau de la classe (aucun paquet n'est envoyé)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
    except OSError:
        return None


def quitter(message):
    try:
        print(message, file=sys.stderr)
    except (OSError, ValueError):
        pass
    if os.name == "nt" and sys.stdin and sys.stdin.isatty():
        input("Appuyez sur Entrée pour fermer cette fenêtre.")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Serveur de la classe pour le jeu de Nim.")
    parser.add_argument("--port", type=int, default=8000, help="port à utiliser (8000 par défaut)")
    parser.add_argument("--code", help="code enseignant (par défaut : 4 chiffres tirés au hasard)")
    args = parser.parse_args()
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(errors="replace")  # une console qui ignore les accents affiche « ? » au lieu de planter
        except (AttributeError, ValueError):
            pass

    code = (args.code or "").strip() or f"{secrets.randbelow(10000):04d}"
    if not PAGE.exists():
        quitter(f"Le fichier index.html doit être dans le même dossier que serveur.py ({PAGE.parent}).")
    Gestionnaire.classe = Classe(code)
    try:
        serveur = ThreadingHTTPServer(("", args.port), Gestionnaire)
    except OSError as erreur:
        quitter(f"Impossible d'utiliser le port {args.port} ({erreur.strerror}). Essayez par exemple : python3 serveur.py --port 8080")
    serveur.daemon_threads = True

    ip = adresse_locale()
    port = "" if args.port == 80 else f":{args.port}"
    journal("Le serveur de la classe est lancé.\n")
    journal(f"  Adresse pour les élèves : http://{ip or '<adresse de cet ordinateur>'}{port}")
    journal(f"  Espace enseignant       : http://localhost{port}/#enseignant")
    journal(f"  Code enseignant         : {code}\n")
    journal("Laissez cette fenêtre ouverte pendant la séance. Pour arrêter le serveur : Ctrl+C.")
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        journal("\nServeur arrêté.")
    finally:
        serveur.server_close()


if __name__ == "__main__":
    main()
