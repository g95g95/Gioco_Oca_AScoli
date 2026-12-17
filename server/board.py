"""Tabellone del Gioco dell'Oca di Ascoli Piceno.

Unica fonte di verita' per le 63 caselle: la usano il server (regole),
lo script Blender (modelli 3D) e il client (tramite /board.json).

Composizione: 40 luoghi + 13 picchi + 10 tradizioni = 63.
"""

# Le caselle che nel gioco classico hanno l'oca (una ogni 9 a partire da 5 e da 9).
# Qui al posto dell'oca c'e' il picchio, l'uccello sacro dei Piceni.
PICCHI = (5, 9, 14, 18, 23, 27, 32, 36, 41, 45, 50, 54, 59)

ARRIVO = 63

# effetto: None | "picchio" | "ponte" | "locanda" | "pozzo" | "prigione"
#          | "labirinto" | "scheletro" | "dadi" | "arrivo"
# (numero, tipo, nome, modello, effetto, testo)
_L, _T = "luogo", "tradizione"
_CASELLE = [
    (1, _L, "Città delle Stelle", "citta_stelle", None,
     "Si parte dal parcheggio di Campolungo: da qui in poi è tutta strada verso il centro."),
    (2, _L, "L'Oasi", "oasi", None,
     "Spesa fatta. Il carrello con la ruota storta, come sempre, è toccato a te."),
    (3, _L, "Monticelli", "monticelli", None,
     "Il quartiere più popoloso della città: palazzi, viali e rotonde."),
    (4, _T, "Olive all'ascolana", "olive", None,
     "Ripiene, impanate e fritte. Una tira l'altra: nessun effetto, solo fame."),
    (6, _L, "Ponte Romano di Solestà", "ponte_solesta", "ponte",
     "Il ponte romano sul Tronto ti porta dritto oltre il fiume: vai alla casella 12."),
    (7, _L, "Castel Folignano", "castel_folignano", None,
     "Il vecchio borgo in collina, con Ascoli tutta sotto gli occhi."),
    (8, _L, "Villa Pigna", "villa_pigna", None,
     "La villa rossa con le colonne bianche che dà il nome alla frazione di Folignano."),
    (10, _L, "Stadio Cino e Lillo Del Duca", "stadio", None,
     "Casa dell'Ascoli. Sciarpa bianconera al collo e si canta."),
    (11, _T, "Cremini fritti", "cremini", None,
     "Cubetti di crema fritta: nel fritto misto all'ascolana fanno coppia con le olive."),
    (12, _L, "Tempietto di Sant'Emidio Rosso", "tempietto_rosso", None,
     "L'ottagono rosso di Borgo Solestà, sul luogo dove la tradizione pone il martirio del patrono."),
    (13, _L, "Porta Maggiore e Ponte Maggiore", "porta_maggiore", None,
     "L'ingresso da est: si passa il Castellano e si entra in città."),
    (15, _L, "Campo Parignano", "campo_parignano", None,
     "Il quartiere oltre il Tronto, a nord del centro storico."),
    (16, _L, "Mozzano", "mozzano", None,
     "Su per la Salaria, dove la valle del Tronto si stringe."),
    (17, _T, "Travertino", "travertino", None,
     "La pietra chiara con cui è costruita mezza Ascoli. Accarezzala, porta bene."),
    (19, _L, "Caffè Meletti", "meletti", "locanda",
     "Un'anisetta con la mosca sotto i portici, e ti dimentichi della partita: fermo un turno."),
    (20, _L, "Castel Trosino", "castel_trosino", None,
     "Il borgo sullo sperone di travertino sopra il Castellano, con la sua necropoli longobarda."),
    (21, _L, "Colle San Marco", "colle_san_marco", None,
     "Il pianoro sopra la città: pini, prati e la memoria della Resistenza ascolana."),
    (22, _L, "Eremo di San Marco", "eremo_san_marco", None,
     "La facciata incastonata nella parete di roccia, a guardare Ascoli dall'alto."),
    (24, _T, "Rosso Piceno", "rosso_piceno", None,
     "Un calice di Rosso Piceno Superiore. Alla salute!"),
    (25, _L, "Ponte di Cecco", "ponte_cecco", None,
     "La leggenda vuole che Cecco d'Ascoli l'abbia costruito in una notte con l'aiuto del diavolo."),
    (26, _L, "Loggia dei Mercanti", "loggia_mercanti", "dadi",
     "Sotto la loggia si facevano affari: qui si arriva subito se il primo tiro è 6 + 3."),
    (28, _L, "Cartiera Papale", "cartiera", None,
     "Mulini e cartiera sul Castellano: qui l'acqua del fiume ha lavorato per secoli."),
    (29, _L, "Porta Tufilla", "porta_tufilla", None,
     "La porta sul Tronto che dà il nome a uno dei sei sestieri."),
    (30, _T, "La Quintana", "quintana", None,
     "Lancia in resta contro il Moro: a luglio e ad agosto la città torna nel Medioevo."),
    (31, _L, "Chiostro Maggiore di San Francesco", "chiostro", "pozzo",
     "Sei finito nel pozzo del chiostro: resti qui finché un altro giocatore non capita sulla casella e prende il tuo posto."),
    (33, _L, "Sant'Emidio alle Grotte", "sant_emidio_grotte", None,
     "La facciata barocca davanti alla grotta dove fu sepolto il patrono."),
    (34, _L, "Porta Gemina", "porta_gemina", None,
     "La porta romana a due fornici: da qui la Salaria entrava in città."),
    (35, _L, "Teatro Romano", "teatro_romano", None,
     "La cavea ai piedi del Colle dell'Annunziata."),
    (37, _T, "Cecco d'Ascoli", "cecco", None,
     "Poeta, medico e astrologo, autore dell'Acerba. Finì sul rogo a Firenze nel 1327."),
    (38, _L, "Fortezza Pia", "fortezza_pia", None,
     "In cima al colle: da quassù si controlla tutta la città."),
    (39, _L, "Colle dell'Annunziata", "annunziata", None,
     "Il parco, l'ex convento e la vista più bella sui tetti di Ascoli."),
    (40, _L, "Torri Gemelle e Sant'Agostino", "torri_gemelle", None,
     "Due torri medievali una accanto all'altra, a due passi da Sant'Agostino."),
    (42, _L, "Rua delle Stelle", "rua_stelle", "labirinto",
     "Ti sei perso tra le rue lungo il Tronto: torni alla casella 39."),
    (43, _T, "Le Cento Torri", "cento_torri", None,
     "Nel Medioevo le torri gentilizie erano così tante da dare il soprannome alla città."),
    (44, _L, "Torre degli Ercolani e Palazzetto Longobardo", "torre_ercolani", None,
     "Una delle torri gentilizie più alte rimaste in piedi, con il suo palazzetto."),
    (46, _L, "Piazza Ventidio Basso", "piazza_ventidio", None,
     "La piazza di Santi Vincenzo e Anastasio, con la facciata a riquadri."),
    (47, _L, "Teatro Ventidio Basso", "teatro_ventidio", None,
     "Il teatro ottocentesco della città: silenzio in sala, si alza il sipario."),
    (48, _T, "Carnevale di Ascoli", "carnevale", None,
     "Macchiette e gruppi mascherati in piazza: oggi si ride di tutti, anche di te."),
    (49, _L, "Piazza Arringo", "piazza_arringo", None,
     "La piazza più antica, con le due fontane e i palazzi del potere civile e religioso."),
    (51, _L, "Cattedrale di Sant'Emidio", "cattedrale", None,
     "Il Duomo: in cripta riposa il patrono, sull'altare il polittico di Carlo Crivelli."),
    (52, _L, "Forte Malatesta", "forte_malatesta", "prigione",
     "Il forte è stato a lungo un carcere, e adesso tocca a te: resti dentro finché un altro giocatore non prende il tuo posto."),
    (53, _L, "Campo Squarcia", "squarcia", "dadi",
     "Il campo dei giochi della Quintana: qui si arriva subito se il primo tiro è 5 + 4."),
    (55, _T, "Sant'Emidio", "sant_emidio", None,
     "Il patrono che protegge dai terremoti. Si festeggia il 5 agosto."),
    (56, _L, "Battistero di San Giovanni", "battistero", None,
     "Base quadrata e tamburo ottagonale, accanto al Duomo."),
    (57, _L, "Palazzo dell'Arengo", "palazzo_arengo", None,
     "Il palazzo comunale, con la Pinacoteca Civica al piano nobile."),
    (58, _L, "Dito del Diavolo", "dito_diavolo", "scheletro",
     "Il pinnacolo di roccia di Colle San Marco porta male: si ricomincia dalla casella 1."),
    (60, _T, "Anisetta", "anisetta", None,
     "Il liquore all'anice di Ascoli. Tradizione vuole che si beva con un chicco di caffè: la mosca."),
    (61, _L, "Chiesa di San Francesco", "san_francesco", None,
     "La grande chiesa gotica che chiude Piazza del Popolo, con le sue torri esagonali."),
    (62, _L, "Palazzo dei Capitani del Popolo", "palazzo_capitani", None,
     "Manca un passo. La torre merlata ti guarda dall'alto."),
    (63, _L, "Piazza del Popolo", "piazza_popolo", "arrivo",
     "Il salotto di Ascoli: sei arrivato, hai vinto!"),
]

_PICCHIO_TXT = ("Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, "
                "fa strada anche a te: avanzi ancora dello stesso tiro.")


def caselle():
    """Lista delle 63 caselle, in ordine, come dizionari."""
    by_n = {}
    for n, tipo, nome, modello, effetto, testo in _CASELLE:
        by_n[n] = dict(n=n, tipo=tipo, nome=nome, modello=modello, effetto=effetto, testo=testo)
    for n in PICCHI:
        assert n not in by_n, n
        by_n[n] = dict(n=n, tipo="picchio", nome="Picchio", modello="picchio", effetto="picchio", testo=_PICCHIO_TXT)
    out = [by_n[n] for n in range(1, ARRIVO + 1)]
    return out


# --------------------------------------------------------------------------
# Geometria del tabellone: spirale rettangolare su griglia 11 x 9.
# Anello esterno = caselle 1-36, secondo anello = 37-62, centro = 63.
# Coordinate "Blender": x verso est, y verso nord, z in alto.
# --------------------------------------------------------------------------
GRID_W, GRID_H = 11, 9
CELL = 2.4


def _spirale(w, h):
    x0, y0, x1, y1 = 0, 0, w - 1, h - 1
    out = []
    while x0 <= x1 and y0 <= y1:
        for x in range(x0, x1 + 1):
            out.append((x, y0))
        for y in range(y0 + 1, y1 + 1):
            out.append((x1, y))
        if y1 > y0:
            for x in range(x1 - 1, x0 - 1, -1):
                out.append((x, y1))
        if x1 > x0:
            for y in range(y1 - 1, y0, -1):
                out.append((x0, y))
        x0, y0, x1, y1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
    return out


def cella_xy(i, j):
    return ((i - (GRID_W - 1) / 2) * CELL, (j - (GRID_H - 1) / 2) * CELL)


def posizioni():
    """Posizione (x, y) Blender del centro di ogni casella, 0 = partenza."""
    sp = _spirale(GRID_W, GRID_H)
    pos = {0: cella_xy(-1, 0)}
    for n in range(1, ARRIVO):
        pos[n] = cella_xy(*sp[n - 1])
    pos[ARRIVO] = (0.0, 0.0)
    return pos


def celle_libere():
    """Celle del secondo anello non usate dal percorso (diventano giardino)."""
    sp = _spirale(GRID_W, GRID_H)
    return [cella_xy(*c) for c in sp[62:64]]


# Sestieri della Quintana: danno nome e colori alle 6 pedine.
# colori = [corpo del picchio, calotta]. Sono i due colori di ogni sestiere, ordinati in modo
# che i sei corpi siano tutti diversi (nero, azzurro, giallo, rosso, bianco, verde).
SESTIERI = [
    dict(nome="Porta Maggiore", colori=["#1b1b1d", "#1f9a48"]),   # nero e verde
    dict(nome="Porta Romana", colori=["#2a7fd6", "#d42a2a"]),     # rosso e azzurro
    dict(nome="Porta Solestà", colori=["#f2c214", "#1f4fb0"]),    # giallo e blu
    dict(nome="Porta Tufilla", colori=["#c81e1e", "#141414"]),    # rosso e nero
    dict(nome="Piazzarola", colori=["#f4f4f0", "#d42a2a"]),       # bianco e rosso
    dict(nome="Sant'Emidio", colori=["#2f9e44", "#d42a2a"]),      # rosso e verde
]


def board_json():
    """Dati per il client. Coordinate three.js: x = x, z = -y."""
    pos = posizioni()
    cas = caselle()
    for c in cas:
        x, y = pos[c["n"]]
        c["x"], c["z"] = round(x, 3), round(-y, 3)
    x0, y0 = pos[0]
    return dict(
        cella=CELL,
        partenza=dict(x=round(x0, 3), z=round(-y0, 3)),
        caselle=cas,
        sestieri=SESTIERI,
    )


if __name__ == "__main__":
    cs = caselle()
    assert len(cs) == 63
    from collections import Counter
    print(Counter(c["tipo"] for c in cs))
    p = posizioni()
    assert len(set(p.values())) == 64
    print("ok")
