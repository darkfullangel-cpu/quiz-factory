# QUIZ FACTORY — moteur de production vidéo 3D

Transforme un fichier de quiz (JSON) en vidéo verticale MP4 1080×1920 :
- plateau télé néon en 3D, avec un décor qui change selon le thème (par exemple ballon, trophée, but et terrain pour le foot) ;
- présentateur 3D cartoon animé : jambes, pas, sauts, gestes, synchro labiale ;
- panneaux de questions animés, compte à rebours, révélation de la réponse ;
- musique et effets sonores synthétisés (originaux, libres de droits).

## Lancer une production
```
pip install -r requirements.txt        # + FFmpeg installé sur la machine
python make_video.py quiz_foot.json --out sortie/foot.mp4      # avec voix (MP3 dans le dossier indiqué par le JSON)
python make_video.py quiz_foot.json --out sortie/foot.mp4 --no-voice
python make_video.py quiz_foot.json --stills 3 12 20            # images de contrôle
python remix.py quiz_foot.json sortie/foot.mp4 sortie/foot_remix.mp4   # refait seulement le son (voix changée)
```
Le rendu se fait sur processeur, avec OpenGL logiciel : compter environ 0,5 s par image.

## Organisation
- `quiz_*.json` : un fichier par quiz. Il contient les questions, les 4 choix, `answer` (0=A … 3=D), les palettes, l'accroche et les répliques de la voix. Les durées et les mots de chaque réplique pilotent le rythme et la bouche du présentateur.
- `voice*/` : les MP3 de la voix de chaque quiz.
- `engine/` :
  - `character.py` : présentateur, squelette, jambes ;
  - `timeline.py` : réalisation et variantes d'animation ;
  - `render.py` : rendu OpenGL ;
  - `ui.py` : textes ;
  - `props.py` : décors par thème ;
  - `audio.py` : musique, effets et mixage.
- `cache/` : maillages déjà calculés. Ils sont régénérés automatiquement s'ils sont supprimés.
- `assets/fonts/` : police Montserrat (licence SIL OFL, voir OFL.txt).
- `jobs/fetch/` : demandes de téléchargement traitées par GitHub Actions (voir plus bas).

## Récupérer automatiquement les MP3 ElevenLabs
L'espace de travail de Claude n'a pas accès aux serveurs d'ElevenLabs, alors que GitHub Actions y a accès.

1. Claude ajoute un fichier `jobs/fetch/<nom>.json` :
   ```json
   {"out_dir": "voice_xxx", "files": [{"name": "00_intro.mp3", "url": "https://..."}]}
   ```
2. Le workflow `.github/workflows/fetch-audio.yml` télécharge chaque fichier et l'enregistre dans `out_dir`.
3. Claude récupère le résultat avec `git pull`.

Le rapport de chaque demande est écrit dans `jobs/done/<nom>.txt`.

## Voix et licence
Tant que la chaîne utilise le forfait gratuit d'ElevenLabs, les vidéos ne sont pas commerciales. Il faut indiquer « Voix : elevenlabs.io » dans la description ou la légende.
