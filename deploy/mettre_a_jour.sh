#!/bin/sh
# Met à jour le jeu de Nim sur le serveur : sudo sh /opt/nim/deploy/mettre_a_jour.sh
# Le redémarrage débloque les pages : à faire en dehors des cours. L'enseignant reste connecté.
set -e
cd /opt/nim
git pull --ff-only
systemctl restart nim
systemctl is-active nim
