"""Server del Gioco dell'Oca di Ascoli: un solo file, una sola dipendenza (aiohttp).

    pip install aiohttp
    python server/server.py            # http://127.0.0.1:8080

Fa tre cose: serve i file del client, espone /board.json e gestisce le stanze
su WebSocket (/ws). Tutto lo stato (stanze, partite, chat) vive in memoria:
quando una stanza si svuota sparisce, chat compresa. Niente database.

Variabili d'ambiente: HOST (default 127.0.0.1), PORT (default 8080).
"""
import asyncio
import hashlib
import json
import os
import secrets
import time

from aiohttp import web, WSMsgType

import board
from game import Game

QUI = os.path.dirname(os.path.abspath(__file__))
CLIENT = os.path.join(QUI, "..", "client")

ALFABETO = "ABCDEFGHJKLMNPQRSTUVWXYZ"   # senza I e O, che si confondono
MAX_POSTI = 6
MAX_MEMBRI = 30
MAX_STANZE = 300
MAX_CHAT = 200
TEMPO_TURNO = 45        # secondi, poi il server tira al posto del giocatore
PAUSA_ANIMAZIONE = 4    # secondi lasciati al client per animare la mossa
VITA_STANZA_VUOTA = 600  # secondi
VITA_ASSENTE_LOBBY = 90
ATTESA_HOST = 20         # secondi prima di passare il ruolo di host a un altro

stanze = {}


def ora():
    return time.time()


def pulisci(testo, n):
    testo = "".join(ch for ch in str(testo) if ch.isprintable()).strip()
    return testo[:n]


class Membro:
    def __init__(self, nome):
        self.id = secrets.token_hex(4)
        self.token = secrets.token_urlsafe(16)
        self.nome = nome
        self.ws = None
        self.posto = None            # 0-5 = giocatore (sestiere), None = spettatore
        self.visto = ora()
        self.ultimi_msg = []

    @property
    def connesso(self):
        return self.ws is not None and not self.ws.closed

    def pubblico(self):
        return dict(id=self.id, nome=self.nome, posto=self.posto, connesso=self.connesso)


class Stanza:
    def __init__(self, codice):
        self.codice = codice
        self.membri = {}             # id -> Membro, in ordine di arrivo
        self.host = None
        self.partita = None
        self.stato = "lobby"         # lobby | gioco | finita
        self.chat = []
        self.scadenza = None         # quando il server tira d'ufficio
        self.attiva = ora()

    # -- membri -------------------------------------------------------------
    def posto_libero(self):
        presi = {m.posto for m in self.membri.values()}
        for i in range(MAX_POSTI):
            if i not in presi:
                return i
        return None

    def seduti(self, solo_connessi=False):
        ms = [m for m in self.membri.values() if m.posto is not None and (m.connesso or not solo_connessi)]
        return sorted(ms, key=lambda m: m.posto)

    def aggiungi(self, m):
        self.membri[m.id] = m
        if self.stato == "lobby":
            m.posto = self.posto_libero()
        if self.host is None:
            self.host = m.id

    def rimuovi(self, m):
        self.membri.pop(m.id, None)
        if self.host == m.id:
            self.passa_host()

    def passa_host(self):
        conn = [x for x in self.membri.values() if x.connesso]
        self.host = conn[0].id if conn else (next(iter(self.membri), None))

    # -- stato pubblico -----------------------------------------------------
    def pubblico(self):
        return dict(
            codice=self.codice, stato=self.stato, host=self.host,
            membri=[m.pubblico() for m in self.membri.values()],
            partita=self.partita.to_dict() if self.partita else None,
            scade_tra=max(0, round(self.scadenza - ora())) if self.scadenza else None,
            tempo_turno=TEMPO_TURNO,
        )

    async def invia_a_tutti(self, msg):
        dati = json.dumps(msg, ensure_ascii=False)
        for m in list(self.membri.values()):
            if m.connesso:
                try:
                    await m.ws.send_str(dati)
                except Exception:
                    pass

    async def aggiorna(self, eventi=None):
        self.attiva = ora()
        await self.invia_a_tutti(dict(t="stato", stanza=self.pubblico(), eventi=eventi or []))

    # -- partita ------------------------------------------------------------
    def avvia(self):
        if self.stato != "lobby":           # rivincita: si rimettono a sedere i presenti
            for m in [m for m in self.membri.values() if not m.connesso]:
                self.membri.pop(m.id)
            for m in self.membri.values():
                m.posto = None
            for m in self.membri.values():
                if m.connesso:
                    m.posto = self.posto_libero()
        else:
            for m in self.membri.values():
                if not m.connesso:
                    m.posto = None
        giocatori = self.seduti(solo_connessi=True)
        if len(giocatori) < 2:
            raise ValueError("Servono almeno 2 giocatori collegati.")
        self.partita = Game([m.id for m in giocatori])
        self.stato = "gioco"
        self.scadenza = ora() + TEMPO_TURNO
        return [dict(t="inizio"), dict(t="turno", g=self.partita.di_turno)]

    def tira(self, pid, automatico=False):
        if self.stato != "gioco" or self.partita.di_turno != pid:
            raise ValueError("Non è il tuo turno.")
        d1, d2 = secrets.randbelow(6) + 1, secrets.randbelow(6) + 1
        ev = self.partita.tira(pid, d1, d2)
        if automatico:
            ev[0]["automatico"] = True
        self._dopo_mossa()
        return ev

    def _dopo_mossa(self):
        if self.partita.vincitore is not None:
            self.stato = "finita"
            self.scadenza = None
        elif self.partita.di_turno is None or not any(m.connesso for m in self.seduti()):
            self.scadenza = None
        else:
            self.scadenza = ora() + TEMPO_TURNO + PAUSA_ANIMAZIONE

    def presenza(self, m, attivo):
        """Un giocatore si scollega o torna: aggiorna la partita in corso."""
        if self.stato != "gioco" or m.posto is None or self.partita.player(m.id) is None:
            return []
        prima = self.partita.di_turno
        ev = self.partita.imposta_attivo(m.id, attivo)
        if self.partita.di_turno != prima or self.scadenza is None:
            self._dopo_mossa()
        return ev


def nuova_stanza():
    if len(stanze) >= MAX_STANZE:
        raise ValueError("Troppe stanze aperte, riprova più tardi.")
    while True:
        codice = "".join(secrets.choice(ALFABETO) for _ in range(4))
        if codice not in stanze:
            stanze[codice] = Stanza(codice)
            return stanze[codice]


# ---------------------------------------------------------------- websocket
async def ws_handler(request):
    ws = web.WebSocketResponse(heartbeat=25, max_msg_size=4096)
    await ws.prepare(request)
    stanza, io = None, None
    uscita_esplicita = False

    async def errore(testo, codice=None):
        await ws.send_str(json.dumps(dict(t="errore", testo=testo, codice=codice), ensure_ascii=False))

    async def benvenuto():
        await ws.send_str(json.dumps(dict(t="benvenuto", tu=io.id, token=io.token, codice=stanza.codice,
                                          chat=stanza.chat), ensure_ascii=False))

    try:
        async for raw in ws:
            if raw.type != WSMsgType.TEXT:
                continue
            try:
                msg = json.loads(raw.data)
                t = msg.get("t")
            except Exception:
                continue

            try:
                if t in ("crea", "entra") and io is None:
                    nome = pulisci(msg.get("nome", ""), 16) or "Ospite"
                    if t == "crea":
                        stanza = nuova_stanza()
                    else:
                        stanza = stanze.get(pulisci(msg.get("codice", ""), 4).upper())
                        if stanza is None:
                            await errore("Stanza non trovata: controlla il codice.", "stanza")
                            continue
                        if len(stanza.membri) >= MAX_MEMBRI:
                            stanza = None
                            await errore("La stanza è piena.")
                            continue
                    io = Membro(nome)
                    io.ws = ws
                    stanza.aggiungi(io)
                    await benvenuto()
                    await stanza.aggiorna()

                elif t == "riprendi" and io is None:
                    s = stanze.get(pulisci(msg.get("codice", ""), 4).upper())
                    m = next((x for x in s.membri.values() if x.token == msg.get("token")), None) if s else None
                    if m is None:
                        await errore("Sessione scaduta.", "sessione")
                        continue
                    if m.connesso and m.ws is not ws:
                        # stessa persona da un'altra scheda: la vecchia viene avvisata e chiusa,
                        # cosi' non prova a riconnettersi rubando di nuovo il posto
                        vecchia = m.ws
                        try:
                            await vecchia.send_str(json.dumps(dict(t="sostituito")))
                        except Exception:
                            pass
                        await vecchia.close()
                    stanza, io = s, m
                    io.ws = ws
                    await benvenuto()
                    await stanza.aggiorna(stanza.presenza(io, True))

                elif io is None:
                    await errore("Entra prima in una stanza.")

                elif t == "avvia":
                    if io.id != stanza.host:
                        raise ValueError("Solo chi ha creato la stanza può avviare la partita.")
                    if stanza.stato == "gioco":
                        raise ValueError("La partita è già in corso.")
                    await stanza.aggiorna(stanza.avvia())

                elif t == "tira":
                    await stanza.aggiorna(stanza.tira(io.id))

                elif t == "chat":
                    testo = pulisci(msg.get("testo", ""), 300)
                    adesso = ora()
                    io.ultimi_msg = [x for x in io.ultimi_msg if adesso - x < 5] + [adesso]
                    if not testo or len(io.ultimi_msg) > 6:
                        continue
                    m = dict(da=io.id, nome=io.nome, posto=io.posto, testo=testo, ora=int(adesso * 1000))
                    stanza.chat.append(m)
                    del stanza.chat[:-MAX_CHAT]
                    stanza.attiva = adesso
                    await stanza.invia_a_tutti(dict(t="chat", m=m))

                elif t == "esci":
                    uscita_esplicita = True
                    break
            except ValueError as e:
                await errore(str(e))
    finally:
        if stanza is not None and io is not None and io.ws is ws:
            io.ws = None
            io.visto = ora()
            ev = stanza.presenza(io, False)
            in_partita = stanza.partita is not None and stanza.partita.player(io.id) is not None
            if uscita_esplicita and not in_partita:
                stanza.rimuovi(io)          # chi ha una pedina in gioco resta in elenco, scollegato
            elif uscita_esplicita and stanza.host == io.id:
                stanza.passa_host()
            # se cade solo la connessione l'host resta suo per un po': vedi orologio()
            await stanza.aggiorna(ev)
        if not ws.closed:
            await ws.close()
    return ws


# ---------------------------------------------------------------- orologio
async def orologio(app):
    """Ogni secondo: tiri d'ufficio a tempo scaduto e pulizia delle stanze vuote."""
    while True:
        await asyncio.sleep(1)
        adesso = ora()
        for codice, s in list(stanze.items()):
            try:
                if s.stato == "gioco" and s.scadenza and adesso >= s.scadenza and s.partita.di_turno:
                    await s.aggiorna(s.tira(s.partita.di_turno, automatico=True))
                h = s.membri.get(s.host)
                if (h is None or (not h.connesso and adesso - h.visto > ATTESA_HOST)) \
                        and any(m.connesso for m in s.membri.values()):
                    s.passa_host()
                    await s.aggiorna()
                if s.stato == "lobby":
                    via = [m for m in s.membri.values() if not m.connesso and adesso - m.visto > VITA_ASSENTE_LOBBY]
                    for m in via:
                        s.rimuovi(m)
                    if via:
                        await s.aggiorna()
                if not any(m.connesso for m in s.membri.values()):
                    ultimo = max([m.visto for m in s.membri.values()] + [s.attiva])
                    if adesso - ultimo > VITA_STANZA_VUOTA or not s.membri:
                        del stanze[codice]
            except Exception as e:      # una stanza rotta non deve fermare le altre
                print("orologio:", codice, repr(e))


async def avvio(app):
    app["orologio"] = asyncio.create_task(orologio(app))


async def chiusura(app):
    app["orologio"].cancel()


# -------------------------------------------------------------------- http
def versione():
    """Impronta dei file del client: cambia appena cambia un file.

    Finisce negli indirizzi di stile e script (style.css?v=...), cosi' dopo un aggiornamento
    ne' il browser ne' Cloudflare possono servire una copia vecchia.
    """
    h = hashlib.sha1()
    for cartella, sotto, files in os.walk(CLIENT):
        sotto.sort()
        for f in sorted(files):
            st = os.stat(os.path.join(cartella, f))
            h.update(f"{os.path.relpath(os.path.join(cartella, f), CLIENT)}:{st.st_size}:{st.st_mtime_ns}".encode())
    return h.hexdigest()[:8]


async def index(request):
    v = versione()
    with open(os.path.join(CLIENT, "index.html"), encoding="utf-8") as f:
        html = f.read()
    html = (html.replace('href="style.css"', f'href="style.css?v={v}"')
                .replace('src="main.js"', f'src="main.js?v={v}"')
                .replace("</head>", f'<meta name="versione" content="{v}">\n</head>'))
    return web.Response(text=html, content_type="text/html", headers={"Cache-Control": "no-cache"})


@web.middleware
async def niente_copie_vecchie(request, handler):
    """Ogni risposta dice a browser e proxy di ricontrollare col server prima di riusare una copia."""
    risposta = await handler(request)
    if not isinstance(risposta, web.WebSocketResponse) and "Cache-Control" not in risposta.headers:
        risposta.headers["Cache-Control"] = "no-cache"
    return risposta


async def board_json(request):
    return web.json_response(board.board_json(), dumps=lambda o: json.dumps(o, ensure_ascii=False))


async def salute(request):
    return web.json_response(dict(ok=True, stanze=len(stanze), versione=versione()))


def crea_app():
    app = web.Application(middlewares=[niente_copie_vecchie])
    app.router.add_get("/", index)
    app.router.add_get("/board.json", board_json)
    app.router.add_get("/salute", salute)
    app.router.add_get("/ws", ws_handler)
    app.router.add_static("/", CLIENT)
    app.on_startup.append(avvio)
    app.on_cleanup.append(chiusura)
    return app


if __name__ == "__main__":
    web.run_app(crea_app(), host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "8080")))
