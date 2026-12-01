# BR Micro-Avionic (BerryRocket)

Carte RP2040 Zero sous MicroPython, avec capteur BR-MicroSensor (LPS22HB + LSM6DS) ou GY87.
Documentation : https://berryrocket.com/wiki/BR_Micro_Avionic

## Ce que fait le programme de la carte (`main.py` d'origine)

- Mesure toutes les 0,1 s : temps, accélération sur l'axe Y, pression, température.
- Décollage détecté quand |AccY| > 2 g : le buzzer passe d'un bip toutes les 2 s à un bip toutes les 0,5 s.
- À partir du décollage, chaque mesure est ajoutée à `data.txt` sur la carte. Le fichier n'est jamais vidé : les vols s'ajoutent les uns après les autres.
- L'axe Y de la carte doit être aligné avec l'axe de la fusée.
- Une fois le décollage détecté, l'enregistrement ne s'arrête plus jusqu'à la coupure de l'alimentation (pas de détection de l'atterrissage). La mémoire libre (environ 1,3 Mo) tient environ 25 minutes d'enregistrement.

## Procédure de vol

### Avant de partir

1. Branchez la carte en USB, ouvrez l'application, **Connecter**, puis **Réglages > Effacer tous les vols** : le prochain vol sera seul dans la mémoire.
2. Vérifiez que la batterie LiPo est chargée.

### Sur l'aire de lancement

3. Fixez la carte dans la fusée avec son **axe Y parallèle à l'axe de la fusée** (le sens n'a pas d'importance). Elle doit être bien calée : un choc fort sur l'axe Y déclenche l'enregistrement.
4. Mettez la carte sous tension le plus tard possible, juste avant de placer la fusée sur la rampe :
   - 3 bips au démarrage ;
   - puis **un bip toutes les 2 s** : la carte attend le décollage.
5. Si le bip passe à **un bip toutes les 0,5 s avant le lancement**, la carte a détecté un faux décollage (choc en manipulant la fusée). Coupez l'alimentation et rallumez-la : la carte attend à nouveau le décollage. Le faux départ reste dans la mémoire : le vrai vol apparaîtra comme le dernier vol de la liste.

### Lancement et récupération

6. Au décollage, le bip passe à **un bip toutes les 0,5 s** : le vol s'enregistre.
7. Après la récupération de la fusée, **coupez l'alimentation dès que possible** : la carte enregistre tant qu'elle est allumée, y compris posée au sol.
8. Branchez la carte en USB, **Connecter**, onglet **Vols** > **Télécharger**. Le vol est gardé sur la tablette et s'ouvre dans l'onglet **Analyse**.
9. Une fois le vol téléchargé, effacez les vols de la carte avant le vol suivant (étape 1).

## Récupérer les vols avec un script Python

L'application web gère directement la carte (voir la procédure ci-dessus). Le script reste utile sur un PC sans Chrome ou pour garder une copie brute de `data.txt`.

```
pip install pyserial
python telecharger_vols.py
```

Le script détecte la carte, interrompt son programme, copie `data.txt`, puis relance la carte. Il produit :

- une copie brute `br-micro-data-<date>.txt` ;
- un CSV par vol `br-micro-vol<N>-<date>.csv`, à importer dans l'application (onglet **Vols** > Importer un CSV).

L'altitude est calculée à partir de la pression, avec la pression au décollage comme référence du sol.
La carte n'enregistre ni les accélérations X et Z ni le gyroscope : l'application affiche l'accélération sur l'axe Y seulement, et la vue 3D montre la fusée verticale, sans orientation.

Options : `--port COM7`, `--sortie dossier`, `--fichier data.txt` (convertir un fichier déjà copié), `--effacer` (vider `data.txt` sur la carte après le téléchargement).
