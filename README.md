# Altimètre fusée – Planète Sciences Occitanie

Application web pour utiliser les altimètres de fusées miniatures en **USB**, depuis une **tablette Android** ou un **PC**, sans rien installer.

**Ouvrir l'application :** https://psoc-31.github.io/altimetre-fusee/

## Ce qu'elle fait

- **Altimètre** : modèle, version du firmware, nombre de vols ; mesure en direct (altitude, apogée, accélération, température).
- **Vols** : téléchargement des vols enregistrés dans l'altimètre, conservés sur la tablette ; import / export CSV.
- **Analyse** : apogée, temps jusqu'à l'apogée, vitesse maximale, vitesse de descente, accélération maximale ; courbes d'altitude, de vitesse et d'accélération ; **vue 3D** du vol avec l'orientation de la fusée (rejeu, rotation au doigt).
- **Réglages** : configuration du vol (altitude de déclenchement, durée maximale, détection de l'apogée, arrêt quand la fusée est posée), calibration de l'accéléromètre, effacement des vols, **mise à jour du firmware** (UltimateAltimeter et TTGO T-QT Pro N8, carte en mode bootloader ; écriture vérifiée par MD5, vols et réglages conservés).

L'application fonctionne **hors ligne** une fois ouverte une première fois (elle peut être ajoutée à l'écran d'accueil).

## Matériel pris en charge

| Altimètre | Carte | Remarques |
|---|---|---|
| UltimateAltimeter | TS-ESP32-S3 (type Adafruit Feather ESP32-S3 TFT) | Toutes les fonctions avec le firmware « 0.8 by PSOC » ; lecture des vols et télémétrie avec le firmware d'origine |
| TTGOMiniBearAltimeter | LilyGO T-QT Pro | Nécessite un capteur de pression externe |
| BR Micro-Avionic (BerryRocket) | RP2040 Zero sous MicroPython | Lecture et effacement des vols, mesure en direct ; décollage détecté au-delà de 2 g sur l'axe Y (pas de réglage), accélération sur l'axe Y seulement |

Firmwares d'origine : [bdureau/UltimateAltimeter](https://github.com/bdureau/UltimateAltimeter) et [bdureau/TTGOMiniBearAltimeter](https://github.com/bdureau/TTGOMiniBearAltimeter), par Boris du Reau.

## Utilisation

- **Tablette Android** : Chrome + adaptateur USB-C OTG. L'accès USB passe par WebUSB.
- **PC** : Chrome ou Edge. L'accès USB passe par Web Serial.
- Les navigateurs exigent une page en **https** pour accéder à l'USB : c'est le cas sur GitHub Pages.

## Fichiers

| Fichier | Rôle |
|---|---|
| `altimetre.html` | l'application (un seul fichier, sans dépendance) |
| `index.html` | redirige vers l'application |
| `manifest.webmanifest`, `sw.js`, `icons/` | installation sur l'écran d'accueil et fonctionnement hors ligne |
| `test-usb-altimetre.html` | page de diagnostic de la liaison USB |
| `vol-simule.csv` | vol de démonstration, à importer dans l'onglet Vols |
| `firmwares/` | dernières versions des firmwares PSOC proposées par l'application (`firmwares.json` : versions, adresses, MD5) |
| `br-micro-avionic/` | script Python pour récupérer les vols d'une BR Micro-Avionic (BerryRocket) en CSV importable |

## Mettre à jour

Modifier `altimetre.html`, puis incrémenter `VERSION` dans `sw.js` pour que les tablettes récupèrent la nouvelle version.

Nouveau firmware : remplacer les `.bin` dans `firmwares/<carte>/`, mettre à jour `firmwares/firmwares.json` (version, date, tailles, MD5), puis incrémenter `VERSION` dans `sw.js`.
