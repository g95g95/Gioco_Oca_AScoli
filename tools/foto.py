"""Rigenera le foto del README (docs/img) pilotando un browser vero.

    pip install playwright aiohttp && python -m playwright install chromium
    python tools/foto.py                  # tutte le foto
    python tools/foto.py --solo-caselle   # solo le 63 foto delle caselle

Avvia da solo il server su una porta libera, gioca qualche tiro e scatta.
Da rilanciare dopo aver cambiato i modelli o l'interfaccia.
"""
import asyncio
import os
import shutil
import subprocess
import sys
import time

from playwright.async_api import async_playwright

RADICE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
IMG = os.path.join(RADICE, "docs", "img")
PORTA = "8097"
URL = f"http://127.0.0.1:{PORTA}/"
ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--no-sandbox"]
NASCONDI = "#testata,#giocatori,#plancia,#scheda,#chat,#apri-chat,#velo,#carica{display:none!important}"
NOMI = ["Cecco", "Costanza", "Ventidio", "Emidia"]

SOLO_CASELLA = """(n) => {
  const c = n === 0 ? null : oca.board.caselle[n - 1];
  oca.controls.minDistance = 2;
  oca.scene.traverse((o) => {
    if (o.userData.casella != null) o.visible = n === 0 || o.userData.casella === n;
    if (o.isMesh && o.geometry.type === 'PlaneGeometry')
      o.visible = n === 0 || (Math.abs(o.position.x - (c.x - 0.72)) < 0.1 && Math.abs(o.position.z - (c.z + 0.78)) < 0.1);
  });
  if (n === 63) { oca.camera.position.set(2.5, 12, 15.5); oca.controls.target.set(0, 1.2, 0); }
  else if (n > 0) { oca.camera.position.set(c.x + 1.3, 3.0, c.z + 4.4); oca.controls.target.set(c.x, 0.9, c.z); }
  oca.controls.update(); oca.disegna();
}"""


async def pronta(pg, extra=""):
    await pg.goto(URL + "?fermo" + extra)
    await pg.wait_for_function("window.oca !== undefined", timeout=90000)


async def vista(pg, cam, tgt):
    await pg.evaluate(f"oca.camera.position.set({cam[0]},{cam[1]},{cam[2]}); oca.controls.target.set({tgt[0]},{tgt[1]},{tgt[2]}); oca.controls.update(); oca.disegna()")


async def scatta(pg, nome, **k):
    await pg.screenshot(path=os.path.join(IMG, nome), type="jpeg", quality=84, **k)


async def main():
    os.makedirs(os.path.join(IMG, "caselle"), exist_ok=True)
    async with async_playwright() as p:
        exe = shutil.which("google-chrome") or shutil.which("chromium")
        b = await p.chromium.launch(executable_path=exe, args=ARGS) if exe else await p.chromium.launch(args=ARGS)

        async def pagina(w, h):
            ctx = await b.new_context(viewport={"width": w, "height": h})
            return await ctx.new_page()

        # 1. una foto per casella, isolata sul tavolo
        pg = await pagina(480, 360)
        await pronta(pg)
        await pg.add_style_tag(content=NASCONDI)
        for n in range(1, 64):
            await pg.evaluate(SOLO_CASELLA, n)
            await scatta(pg, f"caselle/c{n:02d}.jpg")
        await pg.close()
        if "--solo-caselle" in sys.argv:
            await b.close()
            return

        # 2. tabellone intero e dettagli, senza interfaccia
        pg = await pagina(1400, 860)
        await pronta(pg)
        await pg.add_style_tag(content=NASCONDI)
        for nome, cam, tgt in [("tabellone.jpg", (0, 26, 27), (0, 0, 1.8)),
                               ("piazza.jpg", (2, 11, 14), (0, 1.2, 0)),
                               ("dettaglio-partenza.jpg", (-7.5, 5.5, 17.5), (-7.5, 0.6, 9.6)),
                               ("dettaglio-est.jpg", (19, 10, -2), (9, 0.5, -8))]:
            await vista(pg, cam, tgt)
            await scatta(pg, nome)
        await pg.close()

        # 3. l'interfaccia: ingresso, stanza, partita, telefono, vittoria
        pgs = [await pagina(1400, 860) for _ in NOMI]
        a = pgs[0]
        await pronta(a)
        await a.fill("#nome", NOMI[0])
        await scatta(a, "ui-ingresso.jpg")
        await a.click("#crea")
        await a.wait_for_selector("#attesa:not([hidden])")
        cod = await a.inner_text("#attesa-codice")
        for pg, nome in zip(pgs[1:], NOMI[1:]):
            await pronta(pg, f"&s={cod}")
            await pg.fill("#nome", nome)
            await pg.click("#entra")
            await pg.wait_for_selector("#attesa:not([hidden])")
        await a.wait_for_function(f"document.querySelectorAll('#lista-attesa li').length === {len(NOMI)}")
        await a.evaluate("oca.disegna()")
        await scatta(a, "ui-stanza.jpg")
        await a.click("#avvia")
        await a.wait_for_selector("#plancia:not([hidden])")
        tiri = 0
        while tiri < 9:
            for pg in pgs:
                await asyncio.sleep(0.12)
                if await pg.evaluate("oca.stanza.stato") == "gioco" and await pg.is_enabled("#tira"):
                    await pg.click("#tira")
                    tiri += 1
        await pgs[1].fill("#testo-chat", "Chi arriva ultimo paga le olive!")
        await pgs[1].press("#testo-chat", "Enter")
        await a.fill("#testo-chat", "Affare fatto.")
        await a.press("#testo-chat", "Enter")
        await asyncio.sleep(0.6)
        await vista(a, (-1.5, 24, 26), (-1.5, 0, 2.5))
        await scatta(a, "ui-partita.jpg")
        tel = await pagina(390, 780)
        await pronta(tel, f"&s={cod}")
        await tel.fill("#nome", "Ospite")
        await tel.click("#entra")
        await tel.wait_for_selector("#plancia:not([hidden])")
        await tel.evaluate("oca.disegna()")
        await scatta(tel, "ui-telefono.jpg")
        for _ in range(4000):
            if await a.evaluate("oca.stanza.stato") != "gioco":
                break
            for pg in pgs:
                if await pg.evaluate("oca.stanza.stato") == "gioco" and await pg.is_enabled("#tira"):
                    await pg.click("#tira")
            await asyncio.sleep(0.05)
        vinc = await a.evaluate("oca.stanza.membri.findIndex(m => m.id === oca.stanza.partita.vincitore)")
        await pgs[vinc].wait_for_selector("#fine:not([hidden])")
        await pgs[vinc].evaluate("oca.camera.position.set(0, 26, 27); oca.controls.target.set(0, 0, 1.8); oca.controls.update(); oca.disegna()")
        await scatta(pgs[vinc], "ui-vittoria.jpg")
        await b.close()


if __name__ == "__main__":
    env = dict(os.environ, PORT=PORTA, PYTHONDONTWRITEBYTECODE="1")
    srv = subprocess.Popen([sys.executable, os.path.join(RADICE, "server", "server.py")], env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1.5)
        asyncio.run(main())
        print("foto scritte in", IMG)
    finally:
        srv.terminate()
