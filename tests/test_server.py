"""Partita completa via WebSocket contro il server vero. Esegui con:  python tests/test_server.py"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "server"))
import aiohttp
from aiohttp import web
import server


class Client:
    def __init__(self, session, url):
        self.session, self.url = session, url
        self.stato, self.io, self.token, self.chat, self.errori = None, None, None, [], []
        self.sostituito = False

    async def apri(self, primo):
        self.ws = await self.session.ws_connect(self.url)
        await self.ws.send_json(primo)
        self.task = asyncio.create_task(self._leggi())

    async def _leggi(self):
        async for raw in self.ws:
            m = json.loads(raw.data)
            if m["t"] == "benvenuto":
                self.io, self.token, self.codice = m["tu"], m["token"], m["codice"]
                self.chat = list(m["chat"])
            elif m["t"] == "stato":
                self.stato = m["stanza"]
            elif m["t"] == "chat":
                self.chat.append(m["m"])
            elif m["t"] == "errore":
                self.errori.append(m["testo"])
            elif m["t"] == "sostituito":
                self.sostituito = True

    async def manda(self, **k):
        await self.ws.send_json(k)
        await asyncio.sleep(0.02)


async def main():
    runner = web.AppRunner(server.crea_app())
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 8099)
    await site.start()
    base = "http://127.0.0.1:8099"
    async with aiohttp.ClientSession() as s:
        async with s.get(base + "/board.json") as r:
            b = await r.json()
            assert len(b["caselle"]) == 63 and b["caselle"][0]["nome"] == "Città delle Stelle"
        async with s.get(base + "/") as r:
            html = await r.text()
            v = server.versione()
            assert r.status == 200 and f'main.js?v={v}' in html and f'style.css?v={v}' in html
            assert r.headers["Cache-Control"] == "no-cache"
        async with s.get(base + f"/main.js?v={v}") as r:      # nessuna copia vecchia: si ricontrolla sempre
            assert r.status == 200 and r.headers["Cache-Control"] == "no-cache"
        os.utime(os.path.join(server.CLIENT, "style.css"))    # un file toccato cambia la versione
        assert server.versione() != v
        async with s.get(base + "/assets/tabellone.glb") as r:
            assert r.status == 200

        url = base.replace("http", "ws") + "/ws"
        a, bb, c = Client(s, url), Client(s, url), Client(s, url)
        await a.apri(dict(t="crea", nome="Giulio"))
        await asyncio.sleep(0.1)
        cod = a.codice
        await bb.apri(dict(t="entra", codice=cod.lower(), nome="Arianna<b>"))
        await c.apri(dict(t="entra", codice=cod, nome="Giorgio"))
        await asyncio.sleep(0.1)
        assert [m["posto"] for m in a.stato["membri"]] == [0, 1, 2]
        # stanza inesistente
        x = Client(s, url); await x.apri(dict(t="entra", codice="ZZZZ", nome="x")); await asyncio.sleep(0.1)
        assert x.errori and x.io is None
        # solo l'host avvia
        await bb.manda(t="avvia"); await asyncio.sleep(0.05)
        assert bb.errori and a.stato["stato"] == "lobby"
        await a.manda(t="chat", testo="pao pao")
        await asyncio.sleep(0.05)
        assert c.chat[-1]["testo"] == "pao pao" and c.chat[-1]["nome"] == "Giulio"
        await a.manda(t="avvia"); await asyncio.sleep(0.1)
        assert a.stato["stato"] == "gioco" and a.stato["partita"]["di_turno"] == a.io
        # tirare fuori turno e' rifiutato
        n = len(bb.errori); await bb.manda(t="tira"); await asyncio.sleep(0.05)
        assert len(bb.errori) == n + 1
        # c si scollega e riprende con il token
        await c.ws.close(); await asyncio.sleep(0.1)
        assert [m["connesso"] for m in a.stato["membri"]] == [True, True, False]
        c2 = Client(s, url); await c2.apri(dict(t="riprendi", codice=cod, token=c.token)); await asyncio.sleep(0.1)
        assert c2.io == c.io and c2.chat and all(m["connesso"] for m in a.stato["membri"])
        # stessa persona da una seconda scheda: nessun doppione, la prima scheda viene avvisata e chiusa
        c3 = Client(s, url); await c3.apri(dict(t="riprendi", codice=cod, token=c.token)); await asyncio.sleep(0.15)
        assert c3.io == c.io and c2.sostituito and c2.ws.closed
        assert len(a.stato["membri"]) == 3 and all(m["connesso"] for m in a.stato["membri"])
        c2 = c3
        # token sbagliato: sessione scaduta, nessun ingresso
        y = Client(s, url); await y.apri(dict(t="riprendi", codice=cod, token="inventato")); await asyncio.sleep(0.1)
        assert y.io is None and y.errori and len(a.stato["membri"]) == 3
        await y.ws.close()
        per_id = {a.io: a, bb.io: bb, c2.io: c2}
        tiri = 0
        while a.stato["stato"] == "gioco" and tiri < 3000:
            await per_id[a.stato["partita"]["di_turno"]].manda(t="tira")
            tiri += 1
        assert a.stato["stato"] == "finita", a.stato
        v = a.stato["partita"]["vincitore"]
        pos = {g["id"]: g["pos"] for g in a.stato["partita"]["giocatori"]}
        assert pos[v] == 63
        print(f"partita finita in {tiri} tiri, vince {next(m['nome'] for m in a.stato['membri'] if m['id']==v)}")
        # rivincita
        await a.manda(t="avvia"); await asyncio.sleep(0.1)
        assert a.stato["stato"] == "gioco" and all(g["pos"] == 0 for g in a.stato["partita"]["giocatori"])
        # tiro d'ufficio a tempo scaduto
        st = server.stanze[cod]; st.scadenza = server.ora() - 1
        await asyncio.sleep(1.3)
        assert any(g["pos"] > 0 for g in a.stato["partita"]["giocatori"])
        for k in (a, bb, c2, x):
            await k.ws.close()
        await asyncio.sleep(0.1)
    await runner.cleanup()
    print("ok server")

asyncio.run(main())
