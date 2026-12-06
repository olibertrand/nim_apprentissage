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

Sur un serveur en ligne, derrière Caddy (voir le README) :

    NIM_CODE=un-code-long python3 serveur.py --hote 127.0.0.1

Le serveur n'écoute alors que sur la machine elle-même : seul Caddy l'atteint.
Le code vient de la variable d'environnement NIM_CODE et n'est jamais affiché.
"""

import argparse
import hashlib
import hmac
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
RECENT = 8            # secondes : un écran qui a donné signe de vie depuis moins longtemps compte comme ouvert
ESSAIS = 5            # codes faux permis par minute et par adresse
TAILLE_MAX = 4096     # octets permis dans une demande de l'enseignant
ECRANS_MAX = 2000     # écrans suivis au plus (protège la mémoire si quelqu'un bombarde le serveur)
LOCALES = ("127.0.0.1", "::1")


class Classe:
    """Ce que toute la classe partage : les pages bloquées et le message affiché."""

    def __init__(self, code):
        self.code = code
        self.verrou = threading.Lock()
        self.bloque = {page: False for page in PAGES}
        self.message = MESSAGE
        self.maj = 0
        self.ecrans = {}    # identifiant d'onglet -> (page affichée, instant du dernier signe de vie)
        self.echecs = {}    # adresse -> instants de ses codes faux

    def signe_de_vie(self, ident, page):
        if not ident or len(ident) > 40 or not ident.isalnum():
            return
        with self.verrou:
            if ident in self.ecrans or len(self.ecrans) < ECRANS_MAX:
                self.ecrans[ident] = (page if page in PAGES else "", time.monotonic())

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
        maintenant = time.monotonic()
        with self.verrou:
            if len(self.echecs) > 1000:
                self.echecs = {a: l for a, l in self.echecs.items() if l and maintenant - l[-1] < 60}
            self.echecs.setdefault(adresse, []).append(maintenant)

    def code_correct(self, code):
        return secrets.compare_digest(code.encode("utf-8"), self.code.encode("utf-8"))

    def jeton(self, jours_avant=0):
        """Le jeton de session du jour, tiré du code : il survit à un redémarrage du serveur,
        change chaque jour et ne vaut plus rien si le code change. Rien n'est écrit sur le disque."""
        jour = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 86400 * jours_avant))
        return hmac.new(self.code.encode("utf-8"), f"nim-session {jour}".encode("utf-8"), hashlib.sha256).hexdigest()[:32]

    def session_valide(self, jeton):
        if not isinstance(jeton, str) or not jeton:
            return False
        return any(secrets.compare_digest(jeton.encode("utf-8"), self.jeton(j).encode("utf-8")) for j in (0, 1))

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
    timeout = 30  # une connexion qui n'envoie pas sa demande en 30 secondes est fermée
    classe = None

    def log_message(self, format, *args):
        pass  # pas de journal : la fenêtre reste lisible

    def adresse(self):
        """L'adresse de l'élève ou de l'enseignant. Derrière Caddy, tout arrive de la machine
        elle-même : l'adresse d'origine est alors la dernière de l'en-tête X-Forwarded-For."""
        adresse = self.client_address[0]
        if adresse in LOCALES:
            relais = (self.headers.get("X-Forwarded-For") or "").split(",")[-1].strip()
            if relais:
                return relais[:64]
        return adresse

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

    def lire_corps(self):
        """Le corps de la demande, annoncé par Content-Length ou envoyé en morceaux (Transfer-Encoding: chunked,
        ce que peut faire un relais comme Caddy). None s'il est trop long ou mal formé."""
        if "chunked" in (self.headers.get("Transfer-Encoding") or "").lower():
            morceaux, total = [], 0
            while True:
                try:
                    taille = int(self.rfile.readline(64).split(b";")[0].strip(), 16)
                except ValueError:
                    return None
                if taille == 0:
                    while self.rfile.readline(1024) not in (b"\r\n", b"\n", b""):
                        pass  # en-têtes de fin éventuels, jusqu'à la ligne vide
                    return b"".join(morceaux)
                total += taille
                if taille < 0 or total > TAILLE_MAX:
                    return None
                morceaux.append(self.rfile.read(taille))
                self.rfile.readline(8)  # le retour à la ligne qui termine chaque morceau
        try:
            taille = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return None
        if not 0 <= taille <= TAILLE_MAX:
            return None
        return self.rfile.read(taille) if taille else b""

    def do_POST(self):
        corps = self.lire_corps()
        if corps is None:
            return self.repondre(413, {"erreur": "demande trop longue ou mal formée"})
        if urlsplit(self.path).path != "/api/etat":
            return self.repondre(404, {"erreur": "introuvable"})
        try:
            demande = json.loads(corps or b"{}")
        except ValueError:
            return self.repondre(400, {"erreur": "demande illisible"})
        if not isinstance(demande, dict):
            return self.repondre(400, {"erreur": "demande illisible"})

        # L'enseignant déjà reconnu envoie son jeton : les codes faux des élèves ne peuvent pas le gêner.
        jeton = demande.get("jeton")
        if not self.classe.session_valide(jeton):
            code = demande.get("code")
            if not isinstance(code, str):
                return self.repondre(403, {"erreur": "session terminée : tapez à nouveau le code"})
            adresse = self.adresse()
            if self.classe.trop_d_essais(adresse):
                return self.repondre(429, {"erreur": "trop d'essais : patientez une minute"})
            if not self.classe.code_correct(code):
                self.classe.echec(adresse)
                return self.repondre(403, {"erreur": "code incorrect"})
        jeton = self.classe.jeton()  # le jeton du jour : celui d'hier est renouvelé au passage

        change = self.classe.modifier(demande)
        etat = self.classe.etat()
        self.repondre(200, {**etat, "jeton": jeton})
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
    parser.add_argument("--code", help="code enseignant (sinon la variable NIM_CODE, sinon 4 chiffres tirés au hasard)")
    parser.add_argument("--hote", default="", help="adresse d'écoute : 127.0.0.1 derrière Caddy (par défaut : tout le réseau)")
    args = parser.parse_args()
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(errors="replace")  # une console qui ignore les accents affiche « ? » au lieu de planter
        except (AttributeError, ValueError):
            pass

    if (args.code or "").strip():
        code, montre = args.code.strip(), True
    elif os.environ.get("NIM_CODE", "").strip():
        code, montre = os.environ["NIM_CODE"].strip(), False
    else:
        code, montre = f"{secrets.randbelow(10000):04d}", True
    if not PAGE.exists():
        quitter(f"Le fichier index.html doit être dans le même dossier que serveur.py ({PAGE.parent}).")
    Gestionnaire.classe = Classe(code)
    try:
        serveur = ThreadingHTTPServer((args.hote, args.port), Gestionnaire)
    except OSError as erreur:
        quitter(f"Impossible d'utiliser le port {args.port} ({erreur.strerror}). Essayez par exemple : python3 serveur.py --port 8080")
    serveur.daemon_threads = True

    port = "" if args.port == 80 else f":{args.port}"
    journal("Le serveur de la classe est lancé.\n")
    if args.hote in ("127.0.0.1", "localhost", "::1"):
        journal(f"  Adresse locale          : http://127.0.0.1:{args.port} (seule cette machine y accède : reliez-la à Caddy)")
    else:
        journal(f"  Adresse pour les élèves : http://{adresse_locale() or '<adresse de cet ordinateur>'}{port}")
        journal(f"  Espace enseignant       : http://localhost{port}/#enseignant")
    journal(f"  Code enseignant         : {code if montre else 'celui de la variable NIM_CODE'}\n")
    journal("Laissez cette fenêtre ouverte pendant la séance. Pour arrêter le serveur : Ctrl+C.")
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        journal("\nServeur arrêté.")
    finally:
        serveur.server_close()


if __name__ == "__main__":
    main()
