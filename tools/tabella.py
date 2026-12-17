"""Riscrive nel README la tabella delle 63 caselle a partire da server/board.py.

    python tools/tabella.py
"""
import os
import re
import sys

RADICE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(RADICE, "server"))
import board  # noqa: E402

EFFETTI = {
    None: "—",
    "picchio": "ripeti il tiro",
    "ponte": "vai alla 12",
    "locanda": "fermo 1 turno",
    "pozzo": "fermo finché arriva un altro",
    "prigione": "fermo finché arriva un altro",
    "labirinto": "torna alla 39",
    "scheletro": "torna alla 1",
    "arrivo": "vittoria",
}
TIPI = {"luogo": "luogo", "picchio": "picchio", "tradizione": "tradizione"}


def tabella():
    righe = ["| N. | Foto | Casella | Tipo | Effetto | Sulla scheda |", "|---|---|---|---|---|---|"]
    for c in board.caselle():
        n = c["n"]
        effetto = EFFETTI.get(c["effetto"])
        if c["effetto"] == "dadi":
            effetto = "arrivo del primo tiro " + ("6 + 3" if n == 26 else "5 + 4")
        if effetto != "—":
            effetto = f"**{effetto}**"
        righe.append(f'| **{n}** | <img src="docs/img/caselle/c{n:02d}.jpg" width="130" alt="{c["nome"]}"> '
                     f'| {c["nome"]} | {TIPI[c["tipo"]]} | {effetto} | {c["testo"]} |')
    return "\n".join(righe)


if __name__ == "__main__":
    percorso = os.path.join(RADICE, "README.md")
    testo = open(percorso, encoding="utf-8").read()
    nuovo, n = re.subn(r"(<!-- CASELLE:INIZIO -->\n).*?(<!-- CASELLE:FINE -->)",
                       lambda m: m.group(1) + tabella() + "\n" + m.group(2), testo, flags=re.S)
    assert n == 1, "marcatori CASELLE non trovati nel README"
    open(percorso, "w", encoding="utf-8").write(nuovo)
    print("tabella aggiornata:", len(board.caselle()), "caselle")
