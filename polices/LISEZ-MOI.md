# Les polices de la page

`index.html` contient ses deux polices, encodées en base64 dans le bloc `<style id="polices">` en tête de page :
la page ne charge rien depuis l'extérieur, ni police ni script.

| Police | Rôle | Fichier d'origine | Licence |
|---|---|---|---|
| Lexend, graisses 100 à 900 | tout le texte | `lexend-latin-wght-normal.woff2` du paquet npm `@fontsource-variable/lexend` 5.3.1 | SIL Open Font License 1.1 : `Lexend-OFL.txt` |
| Permanent Marker | nom du site, numéros des verres | `permanent-marker-latin-400-normal.woff2` du paquet npm `@fontsource/permanent-marker` 5.3.1 | Apache 2.0 : `PermanentMarker-Apache-2.0.txt` |

- Lexend : Copyright 2019 The Lexend Project Authors (https://github.com/googlefonts/lexend).
- Permanent Marker : Copyright (c) 2010 by Font Diner, Inc.

Les fichiers sont ceux de Fontsource, sans modification : le sous-ensemble « latin » de Google Fonts, qui couvre le
français. Un caractère absent (un prénom en polonais, par exemple) s'affiche dans la police du système.

Pour changer de version : prendre les mêmes fichiers dans le nouveau paquet, les encoder en base64
(`base64 -w0 fichier.woff2`) et remplacer les deux `url(data:font/woff2;base64,…)` du bloc `<style id="polices">`.
