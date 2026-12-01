"""Télécharge les vols d'un altimètre BerryRocket BR Micro-Avionic (RP2040 + MicroPython)
et les convertit en CSV importables dans l'application Altimètre fusée (onglet Vols).

La carte enregistre, après détection du décollage, des lignes de la forme :
    Takeoff detected, start recording...
    Time: 22.42 s | AccY: -0.26 g | Baro: 1010.91 mBar | Temperature: 28.33 dC
dans le fichier /data.txt. Chaque vol commence par la ligne « Takeoff detected ».

Usage :
    python telecharger_vols.py                 # détecte le port, télécharge, convertit
    python telecharger_vols.py --port COM7
    python telecharger_vols.py --fichier data.txt   # convertit un data.txt déjà copié
    python telecharger_vols.py --effacer       # efface data.txt sur la carte après téléchargement

Nécessite pyserial (pip install pyserial) pour la liaison USB.
"""
import argparse
import os
import re
import sys
import time
from datetime import datetime

VID_RP2040 = 0x2E8A
FICHIER_CARTE = "data.txt"

LIGNE = re.compile(
    r"Time:\s*(?P<t>-?[\d.]+)\s*s\s*\|\s*AccY:\s*(?P<ay>-?[\d.]+)\s*g\s*\|\s*"
    r"Baro:\s*(?P<p>-?[\d.]+)\s*mBar\s*\|\s*Temperature:\s*(?P<temp>-?[\d.]+)"
)
DEBUT_VOL = "Takeoff detected"

ENTETE = "temps_s;altitude_m;vitesse_m_s;acceleration_g;ax_g;ay_g;az_g;temperature_C;pression_Pa;q0;q1;q2;q3"


# ---------------------------------------------------------------- liaison USB
def trouver_port():
    from serial.tools import list_ports
    ports = [p.device for p in list_ports.comports() if p.vid == VID_RP2040]
    if not ports:
        sys.exit("Aucune carte RP2040 détectée en USB. Vérifiez le câble (données, pas seulement charge).")
    if len(ports) > 1:
        sys.exit(f"Plusieurs cartes RP2040 détectées ({', '.join(ports)}) : précisez --port.")
    return ports[0]


class RawRepl:
    """Accès minimal au REPL « raw » de MicroPython (comme mpremote)."""

    def __init__(self, port):
        import serial
        self.s = serial.Serial(port, 115200, timeout=1)

    def __enter__(self):
        s = self.s
        s.write(b"\r\x03\x03")          # Ctrl-C : interrompt main.py
        time.sleep(0.3)
        s.reset_input_buffer()
        s.write(b"\r\x01")              # Ctrl-A : passe en raw REPL
        if not self._lire_jusqua(b"raw REPL; CTRL-B to exit\r\n>", 3):
            raise RuntimeError("La carte ne répond pas en mode raw REPL.")
        return self

    def _lire_jusqua(self, fin, delai):
        buf = b""
        t = time.time()
        while time.time() - t < delai:
            buf += self.s.read(self.s.in_waiting or 1)
            if buf.endswith(fin):
                return buf
        return None

    def executer(self, code, delai=60):
        self.s.write(code.encode() + b"\x04")
        if self.s.read(2) != b"OK":
            raise RuntimeError("Commande refusée par la carte.")
        rep = self._lire_jusqua(b"\x04>", delai)
        if rep is None:
            raise RuntimeError("Délai dépassé en lisant la réponse de la carte.")
        sortie, erreur = rep[:-2].split(b"\x04", 1)
        if erreur.strip():
            raise RuntimeError(erreur.decode(errors="replace").strip())
        return sortie

    def __exit__(self, *exc):
        self.s.write(b"\x02")           # Ctrl-B : quitte le raw REPL
        time.sleep(0.2)
        self.s.write(b"\x04")           # Ctrl-D : redémarrage logiciel, relance main.py
        time.sleep(0.2)
        self.s.close()


def telecharger(port, effacer):
    with RawRepl(port) as repl:
        present = repl.executer(
            f"import os\nprint('{FICHIER_CARTE}' in os.listdir('/'))").strip() == b"True"
        if not present:
            print("Aucun vol enregistré sur la carte (pas de fichier data.txt).")
            return None
        # Lecture par blocs, renvoyée en hexadécimal pour éviter tout souci d'échappement.
        contenu = repl.executer(
            "import ubinascii\n"
            f"with open('{FICHIER_CARTE}','rb') as f:\n"
            " while True:\n"
            "  b=f.read(512)\n"
            "  if not b: break\n"
            "  print(ubinascii.hexlify(b).decode())\n",
            delai=300)
        donnees = bytes.fromhex(contenu.decode().replace("\r", "").replace("\n", ""))
        if effacer:
            repl.executer(f"import os\nos.remove('{FICHIER_CARTE}')")
            print("data.txt effacé sur la carte.")
    return donnees.decode(errors="replace")


# ---------------------------------------------------------------- conversion
def decouper_vols(texte):
    vols, vol = [], None
    for ligne in texte.splitlines():
        if DEBUT_VOL in ligne:
            vol = []
            vols.append(vol)
        m = LIGNE.search(ligne)
        if m:
            if vol is None:             # données sans en-tête de décollage
                vol = []
                vols.append(vol)
            vol.append({k: float(v) for k, v in m.groupdict().items()})
    return [v for v in vols if v]


def altitude(p_hpa, p0_hpa):
    """Formule du nivellement barométrique (atmosphère standard)."""
    return 44330.0 * (1.0 - (p_hpa / p0_hpa) ** (1 / 5.255))


def vol_en_csv(points):
    p0 = points[0]["p"]  # pression au décollage = référence du sol
    t0 = points[0]["t"]
    lignes = [ENTETE]
    for pt in points:
        champs = [
            f"{pt['t'] - t0:.3f}",
            f"{altitude(pt['p'], p0):.1f}",
            "", "",                       # vitesse et accélération : calculées par l'application
            "", f"{pt['ay']:.2f}", "",    # seule l'accélération Y est enregistrée par la carte
            f"{pt['temp']:.2f}",
            f"{pt['p'] * 100:.0f}",       # hPa -> Pa
            "", "", "", "",
        ]
        lignes.append(";".join(champs).replace(".", ","))
    return "\ufeff" + "\r\n".join(lignes) + "\r\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port", help="port série de la carte (détecté automatiquement sinon)")
    ap.add_argument("--fichier", help="convertir un data.txt local au lieu de lire la carte")
    ap.add_argument("--sortie", default=".", help="dossier où écrire les CSV (défaut : dossier courant)")
    ap.add_argument("--effacer", action="store_true", help="effacer data.txt sur la carte après téléchargement")
    args = ap.parse_args()

    if args.fichier:
        with open(args.fichier, encoding="utf-8", errors="replace") as f:
            texte = f.read()
    else:
        port = args.port or trouver_port()
        print(f"Carte sur {port}, lecture de {FICHIER_CARTE}...")
        texte = telecharger(port, args.effacer)
        if texte is None:
            return
        os.makedirs(args.sortie, exist_ok=True)
        brut = os.path.join(args.sortie, f"br-micro-data-{datetime.now():%Y%m%d-%H%M%S}.txt")
        with open(brut, "w", encoding="utf-8", newline="") as f:
            f.write(texte)
        print(f"Copie brute : {brut}")

    vols = decouper_vols(texte)
    if not vols:
        print("Aucune mesure reconnue dans le fichier.")
        return
    os.makedirs(args.sortie, exist_ok=True)
    horodatage = datetime.now().strftime("%Y%m%d-%H%M%S")
    for i, points in enumerate(vols, 1):
        nom = os.path.join(args.sortie, f"br-micro-vol{i}-{horodatage}.csv")
        with open(nom, "w", encoding="utf-8", newline="") as f:
            f.write(vol_en_csv(points))
        apogee = max(altitude(p["p"], points[0]["p"]) for p in points)
        duree = points[-1]["t"] - points[0]["t"]
        print(f"Vol {i} : {len(points)} mesures, {duree:.1f} s, apogée ~ {apogee:.0f} m -> {nom}")


if __name__ == "__main__":
    main()
