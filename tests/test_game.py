"""Test delle regole. Esegui con:  python tests/test_game.py"""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "server"))
from game import Game


def mosse(ev, g=None):
    return [(e["da"], e["a"], e["perche"]) for e in ev if e["t"] == "mossa" and (g is None or e["g"] == g)]


def test_primo_tiro():
    g = Game(["a", "b"])
    assert mosse(g.tira("a", 6, 3)) == [(0, 26, "primo")]
    assert mosse(g.tira("b", 4, 5)) == [(0, 53, "primo")]
    # un 9 che non e' il primo tiro e' un tiro normale: 26 + 9 = 35
    assert mosse(g.tira("a", 6, 3)) == [(26, 35, "dadi")]


def test_picchio_e_ponte():
    g = Game(["a", "b"])
    assert mosse(g.tira("a", 2, 3)) == [(0, 5, "dadi"), (5, 10, "picchio")]
    assert mosse(g.tira("b", 3, 3)) == [(0, 6, "dadi"), (6, 12, "ponte")]
    # catena di picchi: da 10 con 4 -> 14 (picchio) -> 18 (picchio) -> 22
    assert mosse(g.tira("a", 2, 2)) == [(10, 14, "dadi"), (14, 18, "picchio"), (18, 22, "picchio")]


def test_locanda_salta_un_turno():
    g = Game(["a", "b"])
    g.player("a").pos, g.player("a").ha_tirato = 15, True
    ev = g.tira("a", 2, 2)
    assert any(e["t"] == "effetto" and e["tipo"] == "locanda" for e in ev)
    assert g.di_turno == "b"
    ev = g.tira("b", 1, 2)
    assert any(e["t"] == "salta" and e["g"] == "a" for e in ev)
    assert g.di_turno == "b"          # b gioca due volte di fila
    g.tira("b", 1, 1)
    assert g.di_turno == "a"          # poi a rientra


def test_pozzo_e_liberazione():
    g = Game(["a", "b", "c"])
    for p in g.players:
        p.ha_tirato = True
    g.player("a").pos = 28
    g.player("b").pos = 25
    g.player("c").pos = 2
    g.tira("a", 1, 2)                 # a nel pozzo (31)
    assert g.player("a").bloccato and g.di_turno == "b"
    g.tira("b", 1, 1)                 # b a 27 (picchio) -> 29
    assert g.di_turno == "c"
    g.tira("c", 1, 1)                 # c a 4; a resta bloccato, tocca a b
    assert g.di_turno == "b"
    ev = g.tira("b", 1, 1)            # b 29 -> 31: libera a, che va alla 29
    assert ("liberato" in [m[2] for m in mosse(ev, "a")])
    assert g.player("a").pos == 29 and not g.player("a").bloccato
    assert g.player("b").pos == 31 and g.player("b").bloccato


def test_prigione_labirinto_scheletro():
    g = Game(["a", "b"])
    for p in g.players:
        p.ha_tirato = True
    g.player("a").pos = 40
    assert mosse(g.tira("a", 1, 1)) == [(40, 42, "dadi"), (42, 39, "labirinto")]
    g.player("b").pos = 48
    ev = g.tira("b", 2, 2)
    assert g.player("b").bloccato and any(e.get("tipo") == "prigione" for e in ev)
    g.player("a").pos = 55
    assert mosse(g.tira("a", 1, 2)) == [(55, 58, "dadi"), (58, 1, "scheletro")]


def test_arrivo_esatto_e_rimbalzo():
    g = Game(["a", "b"])
    for p in g.players:
        p.ha_tirato = True
    g.player("a").pos = 60
    ev = g.tira("a", 2, 3)            # 63 e indietro di 2 -> 61
    assert mosse(ev) == [(60, 61, "dadi")]
    assert [e["percorso"] for e in ev if e["t"] == "mossa"][0] == [61, 62, 63, 62, 61]
    g.tira("b", 1, 1)
    ev = g.tira("a", 1, 1)
    assert g.vincitore == "a" and ev[-1]["t"] == "vittoria"
    try:
        g.tira("b", 1, 1)
        assert False
    except ValueError:
        pass


def test_rimbalzo_su_picchio_continua_indietro():
    g = Game(["a", "b"])
    for p in g.players:
        p.ha_tirato = True
    g.player("a").pos = 61
    # 6: 62, 63, poi indietro 62, 61, 60, 59 (picchio) -> ancora indietro di 6 -> 53
    assert mosse(g.tira("a", 3, 3)) == [(61, 59, "dadi"), (59, 53, "picchio")]


def test_scambio_su_casella_occupata():
    g = Game(["a", "b"])
    for p in g.players:
        p.ha_tirato = True
    g.player("a").pos = 20
    g.player("b").pos = 16
    g.turno = 1
    ev = g.tira("b", 1, 3)            # b arriva sulla 20: a va alla 16
    assert g.player("b").pos == 20 and g.player("a").pos == 16
    assert mosse(ev, "a") == [(20, 16, "scambio")]


def test_tutti_bloccati_vengono_liberati():
    g = Game(["a", "b"])
    for p in g.players:
        p.ha_tirato = True
    g.player("a").pos = 28
    g.player("b").pos = 48
    g.tira("a", 1, 2)                 # a nel pozzo
    ev = g.tira("b", 2, 2)            # b in prigione: nessuno puo' giocare
    assert any(e["t"] == "tutti_liberi" for e in ev)
    assert g.di_turno is not None
    assert not g.player("a").bloccato and not g.player("b").bloccato


def test_disconnessione_passa_il_turno():
    g = Game(["a", "b", "c"])
    assert g.di_turno == "a"
    ev = g.imposta_attivo("a", False)
    assert g.di_turno == "b" and ev[-1] == dict(t="turno", g="b")
    g.tira("b", 1, 1)
    assert g.di_turno == "c"
    g.imposta_attivo("a", True)
    g.tira("c", 1, 1)
    assert g.di_turno == "a"


def test_simulazione():
    rnd = random.Random(7)
    lunghezze = []
    for partita in range(4000):
        n = rnd.randint(2, 6)
        ids = [f"g{i}" for i in range(n)]
        g = Game(ids)
        for _ in range(5000):
            if g.vincitore is not None:
                break
            pid = g.di_turno
            assert pid is not None
            ev = g.tira(pid, rnd.randint(1, 6), rnd.randint(1, 6))
            for e in ev:
                if e["t"] == "mossa":
                    assert 0 <= e["a"] <= 63
            occupate = [p.pos for p in g.players if p.pos > 0]
            assert len(occupate) == len(set(occupate)), "due pedine sulla stessa casella"
            assert all(0 <= p.pos <= 63 for p in g.players)
        assert g.vincitore is not None, "partita non terminata"
        lunghezze.append(g.tiri)
    lunghezze.sort()
    print(f"  4000 partite simulate: tiri totali mediana {lunghezze[len(lunghezze)//2]}, "
          f"min {lunghezze[0]}, max {lunghezze[-1]}")


if __name__ == "__main__":
    for nome, f in sorted(globals().items()):
        if nome.startswith("test_"):
            f()
            print("ok ", nome)
