# Veille alternance Finistère – Skilzh

Application web de veille des offres d'alternance, de CDI et de CDD dans le Finistère,
pour l'équipe relations entreprises de Skilzh (Quimper et Brest).

- `docs/` : l'application (publiée avec GitHub Pages). Réglages dans `docs/config.js`.
- `collecte/collect.py` : collecte quotidienne des offres via l'API officielle France Travail.
- `.github/workflows/collecte.yml` : lancement automatique du lundi au vendredi matin.

Les données (offres, contacts, fichier clients) sont stockées dans une base Supabase privée :
elles ne sont visibles qu'après connexion, par les membres autorisés.
