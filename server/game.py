"""Regole classiche del gioco dell'oca (63 caselle, due dadi).

Logica pura, senza rete: il server la usa passando i dadi gia' tirati,
cosi' si puo' testare con tiri decisi a mano.

Regole applicate
- Si parte fuori dal tabellone (posizione 0) e si avanza della somma dei dadi.
- Picchi, cioe' le caselle dell'oca del gioco classico (5, 9, 14, 18, 23, 27,
  32, 36, 41, 45, 50, 54, 59): si ripete lo stesso movimento, nella direzione
  in cui si stava andando.
- Primo tiro uguale a 9: con 6+3 si va alla 26, con 5+4 alla 53.
- 6 ponte -> 12; 19 locanda -> fermo 1 turno; 31 pozzo e 52 prigione ->
  fermo finche' un altro giocatore non arriva sulla casella;
  42 labirinto -> 39; 58 scheletro -> 1.
- Arrivo esatto sulla 63: i punti in piu' si fanno all'indietro.
- Casella occupata: chi c'era va nella casella da cui e' partito chi arriva.
- Se tutti i giocatori in grado di giocare sono bloccati in pozzo/prigione,
  vengono liberati (altrimenti la partita non finirebbe mai).
"""

from board import PICCHI, ARRIVO

PONTE, PONTE_A = 6, 12
LOCANDA = 19
POZZO = 31
LABIRINTO, LABIRINTO_A = 42, 39
PRIGIONE = 52
SCHELETRO, SCHELETRO_A = 58, 1
DADI_63, DADI_54 = 26, 53


class Player:
    def __init__(self, pid):
        self.id = pid
        self.pos = 0
        self.salta = 0          # turni da saltare (locanda)
        self.bloccato = False   # pozzo o prigione
        self.ha_tirato = False  # serve per la regola del primo tiro
        self.attivo = True      # False se disconnesso: il turno lo salta

    def to_dict(self):
        return dict(id=self.id, pos=self.pos, salta=self.salta, bloccato=self.bloccato)


class Game:
    def __init__(self, player_ids):
        if not 2 <= len(player_ids) <= 6:
            raise ValueError("servono da 2 a 6 giocatori")
        self.players = [Player(p) for p in player_ids]
        self.turno = 0          # indice in self.players
        self.vincitore = None
        self.tiri = 0

    # -- utilita' ---------------------------------------------------------
    def player(self, pid):
        for p in self.players:
            if p.id == pid:
                return p
        return None

    @property
    def di_turno(self):
        return None if self.vincitore is not None else self.players[self.turno].id

    def to_dict(self):
        return dict(
            giocatori=[p.to_dict() for p in self.players],
            di_turno=self.di_turno,
            vincitore=self.vincitore,
        )

    @staticmethod
    def _cammina(pos, passi, verso):
        """Avanza di `passi` caselle rimbalzando sulla 63. Ritorna (pos, verso, percorso)."""
        percorso = []
        for _ in range(passi):
            if verso == 1 and pos == ARRIVO:
                verso = -1
            if verso == -1 and pos <= 1:
                break
            pos += verso
            percorso.append(pos)
        return pos, verso, percorso

    # -- turno ------------------------------------------------------------
    def tira(self, pid, d1, d2):
        """Applica il tiro (d1, d2) del giocatore di turno. Ritorna la lista di eventi."""
        if self.vincitore is not None:
            raise ValueError("partita finita")
        p = self.players[self.turno]
        if p.id != pid:
            raise ValueError("non è il tuo turno")
        ev = [dict(t="tiro", g=pid, dadi=[d1, d2])]
        self.tiri += 1
        somma = d1 + d2
        partenza = p.pos
        primo = not p.ha_tirato
        p.ha_tirato = True

        if primo and somma == 9:
            dest = DADI_63 if {d1, d2} == {6, 3} else DADI_54
            ev.append(dict(t="mossa", g=pid, da=p.pos, a=dest, perche="primo", percorso=[dest]))
            p.pos = dest
        else:
            pos, verso, percorso = self._cammina(p.pos, somma, 1)
            ev.append(dict(t="mossa", g=pid, da=p.pos, a=pos, perche="dadi", percorso=percorso))
            p.pos = pos
            for _ in range(40):  # limite di sicurezza sulle catene di picchi
                if p.pos == ARRIVO or p.pos not in PICCHI:
                    break
                pos, verso, percorso = self._cammina(p.pos, somma, verso)
                if not percorso:
                    break
                ev.append(dict(t="mossa", g=pid, da=p.pos, a=pos, perche="picchio", percorso=percorso))
                p.pos = pos
            salto = {PONTE: (PONTE_A, "ponte"), LABIRINTO: (LABIRINTO_A, "labirinto"),
                     SCHELETRO: (SCHELETRO_A, "scheletro")}.get(p.pos)
            if salto:
                ev.append(dict(t="mossa", g=pid, da=p.pos, a=salto[0], perche=salto[1], percorso=[salto[0]]))
                p.pos = salto[0]

        if p.pos == ARRIVO:
            self.vincitore = pid
            ev.append(dict(t="vittoria", g=pid))
            return ev

        # casella occupata: chi c'era va da dove e' partito chi arriva
        for q in self.players:
            if q is not p and q.pos == p.pos and p.pos != 0 and p.pos != partenza:
                era_bloccato = q.bloccato
                q.bloccato = False
                q.salta = 0
                ev.append(dict(t="mossa", g=q.id, da=q.pos, a=partenza,
                               perche="liberato" if era_bloccato else "scambio", percorso=[partenza]))
                q.pos = partenza

        if p.pos == LOCANDA:
            p.salta = 1
            ev.append(dict(t="effetto", g=pid, casella=p.pos, tipo="locanda"))
        elif p.pos in (POZZO, PRIGIONE):
            p.bloccato = True
            ev.append(dict(t="effetto", g=pid, casella=p.pos,
                           tipo="pozzo" if p.pos == POZZO else "prigione"))

        ev.extend(self._prossimo())
        return ev

    def _prossimo(self):
        """Passa il turno al prossimo giocatore che puo' giocare."""
        ev = []
        n = len(self.players)
        for _ in range(2 * n + 1):
            self.turno = (self.turno + 1) % n
            q = self.players[self.turno]
            if not q.attivo or q.bloccato:
                continue
            if q.salta > 0:
                q.salta -= 1
                ev.append(dict(t="salta", g=q.id))
                continue
            ev.append(dict(t="turno", g=q.id))
            return ev
        # nessuno puo' giocare: si liberano i bloccati
        liberati = [q for q in self.players if q.bloccato and q.attivo]
        if liberati:
            for q in liberati:
                q.bloccato = False
            ev.append(dict(t="tutti_liberi", g=[q.id for q in liberati]))
            return ev + self._prossimo()
        return ev  # nessun giocatore attivo: la partita resta in attesa

    def imposta_attivo(self, pid, attivo):
        """Segna un giocatore come (dis)connesso. Ritorna eventi se il turno cambia."""
        p = self.player(pid)
        if p is None or self.vincitore is not None:
            return []
        p.attivo = attivo
        cur = self.players[self.turno]
        if not cur.attivo or cur.bloccato:
            return self._prossimo()
        return []
