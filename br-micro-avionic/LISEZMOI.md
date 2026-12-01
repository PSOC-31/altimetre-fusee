# BR Micro-Avionic (BerryRocket)

Carte RP2040 Zero sous MicroPython, avec capteur BR-MicroSensor (LPS22HB + LSM6DS) ou GY87.
Documentation : https://berryrocket.com/wiki/BR_Micro_Avionic

## Ce que fait le programme de la carte (`main.py` d'origine)

- Mesure toutes les 0,1 s : temps, accélération sur l'axe Y, pression, température.
- Décollage détecté quand |AccY| > 2 g : le buzzer passe d'un bip toutes les 2 s à un bip toutes les 0,5 s.
- À partir du décollage, chaque mesure est ajoutée à `data.txt` sur la carte. Le fichier n'est jamais vidé : les vols s'ajoutent les uns après les autres.
- L'axe Y de la carte doit être aligné avec l'axe de la fusée.

## Récupérer les vols

L'application web gère directement la carte (Connecter, puis onglet **Vols**). Le script ci-dessous reste utile sur un PC sans Chrome ou pour garder une copie brute de `data.txt`.

```
pip install pyserial
python telecharger_vols.py
```

Le script détecte la carte, interrompt son programme, copie `data.txt`, puis relance la carte. Il produit :

- une copie brute `br-micro-data-<date>.txt` ;
- un CSV par vol `br-micro-vol<N>-<date>.csv`, à importer dans l'application (onglet **Vols** > Importer un CSV).

L'altitude est calculée à partir de la pression, avec la pression au décollage comme référence du sol.
La carte n'enregistre ni les accélérations X et Z ni le gyroscope : l'application n'affiche donc ni courbe d'accélération ni vue 3D pour ces vols.

Options : `--port COM7`, `--sortie dossier`, `--fichier data.txt` (convertir un fichier déjà copié), `--effacer` (vider `data.txt` sur la carte après le téléchargement).
