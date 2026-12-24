# Le Réveil IA — flux RSS

Flux RSS corrigé du balado « Le Réveil IA » (Arthur et Camille), pour Spotify et Apple Podcasts.

- Flux : https://desnouvellesdesara.github.io/le-reveil-ia-feed/feed.xml
- Le script `update_feed.py` relit le flux Muse d'origine, conserve les épisodes tels quels (GUID, fichiers audio, dates) et ajoute les métadonnées exigées par les plateformes (auteur, courriel de vérification, catégorie, pochette).
- GitHub Actions met le flux à jour automatiquement plusieurs fois par jour après la publication de l'épisode de 7 h (heure de Toronto).
