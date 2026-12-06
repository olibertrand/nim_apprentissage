# Le jeu de Nim : la machine qui apprend, et de quoi jouer en classe

Simulation, dans le navigateur, de l'atelier d'informatique débranchée décrit par Olivier Druet dans
[« Intelligence artificielle et jeu de Nim (1/2) : fonctionnement de l'apprentissage par renforcement »](https://culturesciencesphysique.ens-lyon.fr/ressource/IA-Nim-1.xml)
(CultureSciences-Physique, ENS de Lyon, 2023 ; atelier imaginé par Éric Duchêne et Aline Parreau).
Plus besoin de gobelets ni de billes : la machine est dessinée à l'écran.

## Les quatre pages

Tout tient dans `index.html`. On passe d'une page à l'autre par les onglets en haut, ou par un lien direct :

| Page | Lien direct | Pour quoi faire |
|---|---|---|
| La machine qui apprend | `index.html#machine` | La machine de gobelets et de billes, avec punition et récompense. |
| À deux | `index.html#a-deux` | Deux élèves face à face sur le même écran. |
| Contre l'ordinateur | `index.html#contre-ordinateur` | Un élève seul contre un ordinateur qui joue comme un élève. C'est la page d'accueil. |
| Espace enseignant | `index.html#enseignant` | Bloquer les trois autres pages pour toute la classe. |

L'adresse seule, sans `#` (par exemple `https://nim.exemple.org`), ouvre la page « Contre l'ordinateur », tout comme
un clic sur le nom du site. L'espace enseignant n'a pas d'onglet : on l'ouvre par son lien direct ou par le lien en
bas de page.

## Utilisation

- **Seul, sans blocage** : ouvrir `index.html` dans un navigateur. Il n'y a rien à installer et la page marche
  hors ligne : elle ne charge rien depuis l'extérieur, ses polices sont intégrées.
- **En classe, avec blocage** : lancer le serveur de la classe (voir plus bas). Les élèves ouvrent la page depuis
  ce serveur, et l'enseignant les bloque depuis son espace.
- **En ligne, avec blocage** : installer le serveur de la classe sur un serveur web, derrière Caddy (voir plus bas).
  Les élèves ouvrent simplement une adresse comme `https://nim.exemple.org`.

Chaque page enregistre sa progression dans le navigateur (`localStorage`) : on la retrouve en rouvrant la page.

## La machine qui apprend

- **Le jeu** : 8 allumettes. Chacun son tour, on en prend 1 ou 2. Celui ou celle qui prend la dernière a gagné.
  La machine commence.
- **La machine** : 8 verres numérotés de 1 à 8, un petit gobelet devant chaque verre. Les verres 2 à 8 contiennent
  2 billes jaunes (prendre 1 allumette) et 2 rouges (prendre 2 allumettes) ; le verre 1 contient seulement 2 jaunes.
- **Un coup de la machine** : on tire une bille au hasard dans le verre dont le numéro est le nombre d'allumettes
  restantes, et on la pose dans le petit gobelet devant lui.
- **Fin de partie** :
  - si la machine a perdu, bouton « Jeter toutes les billes jouées » (punition) ;
  - si elle a gagné, bouton « Doubler les coups gagnants » (récompense) : chaque bille jouée revient dans son verre
    avec une deuxième bille de la même couleur.
- Si un verre se vide, on y remet 2 billes de chaque couleur.

Remarque : l'article dit de mettre deux billes de chaque couleur « dans les verres 2 à 7 ». La machine tire pourtant
dans le verre 8 dès le premier coup, et la photo de l'article montre ce verre rempli. La simulation remplit donc
les verres 2 à 8.

Ce que propose la page :

- Le code couleur est rappelé partout : légende au-dessus de la machine, chiffre écrit sur les billes, effet et
  chances de chaque couleur au moment du tirage, puis « La machine a tiré une bille jaune… elle a pris 1 allumette ».
- On joue avec les boutons, en cliquant sur les allumettes ou avec les touches 1 et 2 du clavier. On peut annuler son
  dernier coup ou recommencer la partie. La machine peut tirer sa bille toute seule.
- Les résultats : un graphique de la part des victoires de la machine sur les 10 dernières parties, et une case par partie.
- L'entraînement rapide joue 10 à 200 parties instantanées contre un joueur expert, contre l'élève virtuel
  (niveau moyen) ou contre un joueur qui joue au hasard.
- Réglages : nombre d'allumettes (4 à 12), coups permis (1 ou 2 ; 1, 2 ou 3 ; 1, 3 ou 4 avec des billes bleues,
  la variante de l'article), nombre de billes de chaque couleur au départ, qui commence.
- Pour l'enseignant : les positions perdantes, le bon coup pour chaque verre et la probabilité actuelle que la
  machine le joue.

Une sauvegarde faite avec l'ancienne page (deux versions) est reprise : la machine « punition et récompense » est gardée.

## À deux

Deux élèves sur le même écran. Chacun écrit son prénom et a sa couleur (bleu et orange) ; sous chaque allumette prise,
un point de couleur dit qui l'a prise. Les scores s'additionnent d'une partie à l'autre et chaque
partie terminée est gardée avec tous ses coups, pour chercher ensemble la stratégie gagnante.
Réglages : 4 à 20 allumettes, coups permis, qui commence (à tour de rôle par défaut).

## Contre l'ordinateur et l'élève virtuel

L'ordinateur remplace le deuxième élève. Il ne joue ni au hasard ni en expert : il regarde quelques coups à l'avance,
comme un élève, et le nombre de coups qu'il regarde est tiré au hasard à chaque fois. Il prend donc toujours la ou les
dernières allumettes quand il le peut, mais il se trompe d'autant plus que la fin de partie est loin.
Il « réfléchit » un instant avant de jouer et dit un mot à la fin de chaque partie.

Trois niveaux (8 allumettes, 1 ou 2 par coup ; 20 000 parties simulées par mesure) :

| Niveau | Coups regardés à l'avance | Bon premier coup à 8 allumettes | Victoires quand il commence contre un expert |
|---|---|---:|---:|
| Débutant | 1 ou 2 | 50 % | 32 % |
| Moyen (par défaut) | 2, 3 ou 5 | 57 % | 50 % |
| Confirmé | 3 ou 5 | 77 % | 78 % |

Un expert qui commence gagne à tous les coups : la dernière colonne mesure donc la part des parties que
l'ordinateur joue sans aucune erreur.

## Espace enseignant : « quand je dis stop, c'est stop »

Un clic sur **Tout bloquer** affiche sur les écrans des élèves un grand panneau STOP avec un message
(« On arrête de jouer et on écoute. » par défaut, ou un message choisi). Pendant le blocage :

- les élèves ne peuvent plus jouer, ni à la souris ni au clavier ; l'ordinateur ne joue pas non plus ;
- la page se débloque toute seule quand l'enseignant clique sur **Tout débloquer** ;
- l'enseignant peut aussi bloquer une seule page ; le panneau propose alors des liens vers les pages restées ouvertes ;
- l'espace enseignant indique combien d'écrans sont ouverts sur chaque page.

Les pages des élèves interrogent le serveur toutes les 2 secondes : le panneau apparaît en 2 secondes environ
(un onglet caché attend un peu plus, et se met à jour dès qu'on y revient).

### Le serveur de la classe

Le blocage passe par `serveur.py`, un petit serveur à lancer sur l'ordinateur de l'enseignant. Il n'utilise que
Python 3 (version 3.8 ou plus récente) : il n'y a rien d'autre à installer.

1. Installer Python 3 ([python.org](https://www.python.org/downloads/)) si l'ordinateur ne l'a pas déjà.
2. Placer `index.html` et `serveur.py` dans un même dossier.
3. Lancer `serveur.py` : double-clic sous Windows, ou dans un terminal :

   ```bash
   python3 serveur.py
   ```

4. La fenêtre du serveur affiche l'adresse à donner aux élèves (par exemple `http://192.168.1.23:8000`) et le code
   enseignant, 4 chiffres tirés au hasard à chaque lancement.
5. Ouvrir l'espace enseignant à l'adresse `http://localhost:8000/#enseignant` et taper le code.

Options : `--port 8080` pour un autre port, `--code 2468` pour choisir le code (on peut aussi le donner dans la
variable d'environnement `NIM_CODE` : il n'est alors jamais affiché), `--hote 127.0.0.1` pour n'écouter que sur la
machine elle-même (derrière Caddy).

Les ordinateurs des élèves doivent être sur le même réseau que celui de l'enseignant. Si Windows le demande, autoriser
Python à communiquer sur le réseau privé. Laisser la fenêtre du serveur ouverte pendant la séance ; Ctrl+C l'arrête.
Si le serveur s'arrête, les pages gardent leur dernier état et l'indiquent en bas de page.

Le serveur ne donne que `index.html` : ni `serveur.py`, ni le reste du dossier. Il garde l'état en mémoire, sans
fichier : s'il redémarre, toutes les pages sont débloquées.

Le code n'est tapé qu'une fois : l'espace enseignant reste ensuite reconnu jusqu'au lendemain, même si le serveur
redémarre (tant que le code ne change pas). Après 5 codes faux en une minute, un ordinateur doit attendre avant de
réessayer ; cela ne gêne jamais un enseignant déjà reconnu, même s'il partage l'adresse internet des élèves.

### Sur un serveur en ligne, derrière Caddy

Le dossier `deploy/` contient de quoi installer le jeu sur un serveur Ubuntu ou Debian où
[Caddy](https://caddyserver.com) sert déjà d'autres sites (un fichier par site, importé dans `/etc/caddy/Caddyfile`) :

- `deploy/nim.service` : le service systemd qui lance `serveur.py` sur `127.0.0.1:8010`, sous un utilisateur sans
  droits créé à chaque démarrage ;
- `deploy/nim.caddy` : le site pour Caddy (HTTPS automatique, compression, aucun journal des visites des élèves) ;
- `deploy/mettre_a_jour.sh` : la mise à jour (`git pull`, puis redémarrage du service).

Dans les commandes ci-dessous, remplacer `nim.exemple.org` par le nom choisi et `ADRESSE_DU_DEPOT` par l'adresse de
ce dépôt Git. Si le port 8010 est déjà pris (`ss -ltn | grep 8010`), en choisir un autre dans `nim.service` et
dans `nim.caddy`.

1. **DNS** : un enregistrement A (et AAAA s'il y a une adresse IPv6) pour `nim.exemple.org`, vers l'adresse du serveur.
2. **Les fichiers** :

   ```bash
   sudo git clone -b main ADRESSE_DU_DEPOT /opt/nim
   ```

3. **Le code enseignant**, dans un fichier lisible par root seulement (au moins 10 caractères ; ne pas le taper sur
   la ligne de commande, il resterait dans l'historique) :

   ```bash
   sudo install -m 600 /dev/null /etc/nim.env
   ```

   ```bash
   sudo nano /etc/nim.env
   ```

   Y écrire une seule ligne : `NIM_CODE=` suivi du code.
4. **Le service** :

   ```bash
   sudo cp /opt/nim/deploy/nim.service /etc/systemd/system/nim.service
   ```

   ```bash
   sudo systemctl daemon-reload
   ```

   ```bash
   sudo systemctl enable --now nim
   ```

5. **Le site dans Caddy** :

   ```bash
   sed 's/^DOMAINE/nim.exemple.org/' /opt/nim/deploy/nim.caddy | sudo tee /etc/caddy/nim.caddy
   ```

   Ajouter la ligne `import /etc/caddy/nim.caddy` dans `/etc/caddy/Caddyfile`, à côté des autres `import`, puis :

   ```bash
   sudo caddy validate --config /etc/caddy/Caddyfile
   ```

   ```bash
   sudo systemctl reload caddy
   ```

6. **Vérifier** : `curl -sI https://nim.exemple.org | head -3` doit répondre `HTTP/2 200`, et
   `curl -s https://nim.exemple.org/api/etat` doit renvoyer l'état des pages. Puis ouvrir
   `https://nim.exemple.org/#enseignant`, taper le code et essayer le bouton STOP avec un téléphone.

Mise à jour : `sudo sh /opt/nim/deploy/mettre_a_jour.sh`, en dehors des cours (le redémarrage débloque les pages ;
l'enseignant reste connecté). Caddy n'a pas besoin d'être touché.

Un seul état pour tout le site : tous ceux qui utilisent la même adresse au même moment partagent le même bouton STOP.

### Sur claude.ai

La page publiée sur claude.ai sait aussi bloquer les pages : son propriétaire pilote le blocage depuis l'espace
enseignant, sans code. Mais le blocage ne touche que les visiteurs connectés à un compte claude.ai, et ces comptes
sont réservés aux adultes : pour une classe, utiliser le serveur de la classe.

### Ce que le blocage n'est pas

Le panneau STOP est un outil de gestion de classe, pas une sécurité : un élève qui ouvre une copie de `index.html`
enregistrée sur son ordinateur, ou qui modifie la page avec les outils de développement du navigateur, peut le
contourner. C'est le même contrat qu'une consigne donnée à voix haute.

## Ordres de grandeur

Résultats de 400 machines simulées (punition et récompense), chacune pendant 30 parties où la machine commence.
Les nombres donnent le pourcentage de parties gagnées par la machine :

| Adversaire | Parties 1 à 10 | 11 à 20 | 21 à 30 |
|---|---:|---:|---:|
| Expert | 36 % | 81 % | 95 % |
| Élève virtuel (moyen) | 44 % | 79 % | 91 % |
| Au hasard | 66 % | 80 % | 86 % |

Ces chiffres rejoignent l'article : la machine devient assez bonne en 10 à 15 parties et excellente vers 20,
surtout contre un adversaire qui connaît la stratégie gagnante.

## Fichiers

- `index.html` : les quatre pages (HTML, CSS et JavaScript dans un seul fichier).
- `serveur.py` : le serveur de la classe, pour le blocage.
- `deploy/` : les modèles pour installer le jeu sur un serveur en ligne, derrière Caddy.
- `polices/` : l'origine et les licences des deux polices intégrées à la page (Lexend et Permanent Marker).
