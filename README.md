# La machine qui apprend le jeu de Nim

Simulation, dans le navigateur, de l'atelier d'informatique débranchée décrit par Olivier Druet dans
[« Intelligence artificielle et jeu de Nim (1/2) : fonctionnement de l'apprentissage par renforcement »](https://culturesciencesphysique.ens-lyon.fr/ressource/IA-Nim-1.xml)
(CultureSciences-Physique, ENS de Lyon, 2023 ; atelier imaginé par Éric Duchêne et Aline Parreau).
Plus besoin de gobelets ni de billes : la machine est dessinée à l'écran.

## Utilisation

Ouvrir `index.html` dans un navigateur. Il n'y a rien à installer. La page marche hors ligne ; seules les polices
de caractères viennent de Google Fonts (sans connexion, des polices standard les remplacent).

## L'expérience simulée

- **Le jeu** : 8 allumettes. Chacun son tour, on en prend 1 ou 2. Celui ou celle qui prend la dernière a gagné.
  La machine commence.
- **La machine** : 8 verres numérotés de 1 à 8, un petit gobelet devant chaque verre. Les verres 2 à 8 contiennent
  2 billes jaunes (prendre 1 allumette) et 2 rouges (prendre 2 allumettes) ; le verre 1 contient seulement 2 jaunes.
- **Un coup de la machine** : on tire une bille au hasard dans le verre dont le numéro est le nombre d'allumettes
  restantes, et on la pose dans le petit gobelet devant lui.
- **Fin de partie**, deux versions dans deux onglets :
  - **Version 1 (punition seule)** : si la machine a perdu, bouton « Jeter toutes les billes jouées » ;
    si elle a gagné, bouton « Remettre les billes dans leurs verres ».
  - **Version 2 (punition et récompense)** : même punition ; si elle a gagné, bouton « Doubler les coups gagnants »,
    qui remet chaque bille jouée dans son verre avec une deuxième bille de la même couleur.
- Si un verre se vide, on y remet 2 billes de chaque couleur.

Remarque : l'article dit de mettre deux billes de chaque couleur « dans les verres 2 à 7 ». La machine tire pourtant
dans le verre 8 dès le premier coup, et la photo de l'article montre ce verre rempli. La simulation remplit donc
les verres 2 à 8.

## Ce que propose la page

- Les deux versions sont deux machines indépendantes. On peut les comparer et y accéder par un lien direct
  (`index.html#version-1`, `index.html#version-2`).
- Le code couleur est rappelé partout : légende en haut de la machine, chiffre écrit sur les billes quand elles
  sont assez grandes, effet et chances de chaque couleur au moment du tirage, puis « La machine a tiré une bille
  jaune… elle a pris 1 allumette » après son coup.
- On joue avec les boutons, en cliquant sur les allumettes, ou avec les touches 1 et 2 du clavier.
  On peut aussi annuler son dernier coup ou recommencer la partie.
- Un tirage automatique est possible : la machine pioche toute seule.
- Le panneau des résultats contient un graphique avec la part des victoires de la machine sur les 10 dernières
  parties, et une case par partie.
- L'entraînement rapide fait jouer 10 à 200 parties instantanées contre un joueur expert ou contre un joueur
  qui joue au hasard.
- Réglages : nombre d'allumettes (4 à 12), coups permis (1 ou 2 ; 1, 2 ou 3 ; 1, 3 ou 4 avec des billes bleues,
  la variante de l'article), nombre de billes de chaque couleur au départ, qui commence.
- Pour l'enseignant : les positions perdantes, le bon coup pour chaque verre et la probabilité actuelle que la
  machine le joue.

La progression est enregistrée dans le navigateur (`localStorage`) : on la retrouve en rouvrant la page.

## Ordres de grandeur

Résultats de 200 machines simulées, chacune pendant 30 parties où la machine commence. Les nombres donnent
le pourcentage de parties gagnées par la machine :

| Adversaire | Version | Parties 1 à 10 | 11 à 20 | 21 à 30 |
|---|---|---:|---:|---:|
| Expert | 1 (punition) | 27 % | 52 % | 76 % |
| Expert | 2 (punition et récompense) | 37 % | 80 % | 95 % |
| Au hasard | 1 (punition) | 62 % | 80 % | 87 % |
| Au hasard | 2 (punition et récompense) | 65 % | 79 % | 85 % |

Ces chiffres rejoignent l'article : la machine devient assez bonne en 10 à 15 parties et excellente vers 20,
surtout contre un adversaire qui connaît la stratégie gagnante.
