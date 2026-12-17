# Il Gioco dell'Oca di Ascoli

Il gioco dell'oca classico (63 caselle, due dadi) ambientato ad Ascoli Piceno: si parte dal parcheggio di
Città delle Stelle e si arriva in Piazza del Popolo. Si gioca online in più persone, ognuno dal suo browser,
con stanze a codice, chat temporanea e un tabellone 3D modellato con la libreria Python di Blender.

**Qui le oche sono picchi.** Al posto dell'oca c'è il picchio, l'uccello sacro dei Piceni: sono picchi le pedine
e sono picchi le tredici caselle che nel gioco classico fanno ripetere il tiro. Le regole restano quelle di sempre.

![Il tabellone](docs/img/tabellone.jpg)

**Si installa e si gioca subito:**

```bash
git clone -b develop https://github.com/g95g95/Gioco_Oca_AScoli.git
cd Gioco_Oca_AScoli
pip install -r requirements.txt
python server/server.py
```

Poi apri **http://127.0.0.1:8080** nel browser. Su Windows, dopo il `git clone`, basta un doppio clic su `avvia.bat`.

---

## Indice

1. [Cosa serve](#1-cosa-serve)
2. [Installazione passo passo](#2-installazione-passo-passo)
3. [Come si gioca](#3-come-si-gioca)
4. [Giocare con gli amici](#4-giocare-con-gli-amici)
5. [Le regole, spiegate](#5-le-regole-spiegate)
6. [Le 63 caselle](#6-le-63-caselle)
7. [Le pedine e i sestieri](#7-le-pedine-e-i-sestieri)
8. [Com'è fatto dentro](#8-comè-fatto-dentro)
9. [Modificare tabellone e modelli 3D](#9-modificare-tabellone-e-modelli-3d)
10. [Test](#10-test)
11. [Problemi comuni](#11-problemi-comuni)
12. [Fonti e licenze](#12-fonti-e-licenze)

---

## 1. Cosa serve

| Cosa | Perché | Note |
|---|---|---|
| **Python 3.9 o successivo** | fa girare il server | controlla con `python --version` |
| **aiohttp** | unica libreria del server | la installa `pip install -r requirements.txt` |
| **Un browser recente** | mostra il gioco in 3D | Chrome, Edge, Firefox o Safari, anche da telefono |

Non servono database, Node.js né passaggi di compilazione. Three.js (la libreria che disegna il 3D nel browser)
è già dentro il progetto, quindi il gioco funziona anche senza internet, sulla sola rete di casa.

Blender **non** serve per giocare: serve solo se vuoi rigenerare i modelli (vedi [sezione 9](#9-modificare-tabellone-e-modelli-3d)).

## 2. Installazione passo passo

### Windows

1. Installa Python da [python.org](https://www.python.org/downloads/). Nella prima schermata dell'installer
   spunta **"Add python.exe to PATH"**, altrimenti il comando `python` non viene trovato.
2. Scarica il progetto: `git clone -b develop https://github.com/g95g95/Gioco_Oca_AScoli.git`
   (oppure dal sito di GitHub: *Code → Download ZIP*, poi estrai la cartella).
3. Entra nella cartella e fai doppio clic su **`avvia.bat`**. La prima volta installa `aiohttp`, poi avvia il server.
4. Lascia aperta la finestra nera e apri **http://127.0.0.1:8080** nel browser.

Per fermare il server chiudi la finestra o premi `Ctrl+C`.

### macOS e Linux

```bash
git clone -b develop https://github.com/g95g95/Gioco_Oca_AScoli.git
cd Gioco_Oca_AScoli
python3 -m pip install -r requirements.txt
python3 server/server.py
```

### Controllare che funzioni

Con il server acceso, **http://127.0.0.1:8080/salute** deve rispondere qualcosa come `{"ok": true, "stanze": 0, "versione": "e01a8fe1"}`.

### Impostazioni

Il server si regola con due variabili d'ambiente:

| Variabile | Valore di partenza | A cosa serve |
|---|---|---|
| `HOST` | `127.0.0.1` | indirizzo su cui ascolta. `127.0.0.1` = solo questo PC; `0.0.0.0` = anche gli altri dispositivi della rete |
| `PORT` | `8080` | porta. Cambiala se la 8080 è già occupata |

Le altre regolazioni (tempo per tirare, durata delle stanze vuote, numero massimo di stanze) sono costanti
in cima a `server/server.py`.

## 3. Come si gioca

### 3.1 Scrivi il tuo nome e crea una stanza

![Schermata d'ingresso](docs/img/ui-ingresso.jpg)

Chi organizza scrive il nome e preme **Crea una stanza**. Gli altri scrivono il nome, inseriscono il
**codice di 4 lettere** e premono **Entra** (oppure aprono direttamente il link d'invito, che il codice lo compila da solo).

### 3.2 Invita gli amici e avvia

![La stanza d'attesa](docs/img/ui-stanza.jpg)

- **Copia il link d'invito** e mandalo a chi deve giocare.
- A ogni giocatore viene assegnato un **sestiere** della Quintana, che dà i colori al suo picchio.
- I giocatori sono **da 2 a 6**. Chi arriva quando i posti sono finiti, o a partita già iniziata, entra come
  **spettatore**: vede tutto e può scrivere in chat.
- Solo chi ha creato la stanza (l'**host**) vede il bottone **Avvia la partita**.
- La chat funziona già in sala d'attesa.

### 3.3 La partita

![Una partita a quattro](docs/img/ui-partita.jpg)

| Dove | Cosa trovi |
|---|---|
| In alto a sinistra | i giocatori, il loro sestiere, la casella su cui si trovano; il bordo dorato segna chi è di turno |
| In basso al centro | i dadi e il bottone **Tira i dadi** (attivo solo quando tocca a te); la barra gialla è il tempo che ti resta |
| In basso a sinistra | la scheda dell'ultima casella toccata: numero, nome e cosa succede |
| A destra | la chat; le righe grigie al centro sono la cronaca della partita. Si può **ridurre** e **spostare** (vedi sotto) |
| Sul tabellone | i picchi-pedina, ognuno con una freccia colorata sopra la testa; l'anello dorato segna chi deve tirare |

**Comandi**

| Azione | Mouse e tastiera | Telefono |
|---|---|---|
| Tirare i dadi | bottone **Tira i dadi** o **barra spaziatrice** | tocca il bottone |
| Ruotare la vista | trascina con il tasto sinistro | trascina con un dito |
| Avvicinare e allontanare | rotella | pizzica con due dita |
| Spostare la vista | trascina con il tasto destro | trascina con due dita |
| Leggere una casella | passaci sopra con il mouse o cliccala | toccala |
| Ridurre la chat a una barra | freccia **▾** sulla barra verde; per riaprirla, clic sulla barra | bottone **Chat** e **×** |
| Spostare la chat | trascina la barra verde; doppio clic per rimetterla al suo posto | — |
| Seguire la pedina che si muove | spunta **segui la pedina** (più sei vicino, più la segue) | — |

**Cose da sapere**

- I dadi li tira il **server**: nessuno può barare dal proprio browser.
- Se la **chat copre il tabellone**, riducila o trascinala dove dà meno fastidio. Da ridotta mostra quanti messaggi
  non hai letto. Posizione e stato restano memorizzati nel browser.
- Se non tiri entro **45 secondi**, il server tira per te. Nel gioco dell'oca non ci sono scelte da fare,
  quindi non perdi nulla: serve solo a non bloccare gli altri.
- Se ti cade la connessione o ricarichi la pagina, **rientri da solo** nella stessa stanza con la tua pedina.
  Nel frattempo il tuo turno viene saltato.
- **Il link d'invito ti riconosce.** Se riapri il link di una stanza in cui sei già entrato (anche in un'altra scheda,
  o dopo aver chiuso il browser), rientri come lo stesso giocatore, con lo stesso nome e la stessa pedina:
  non ti viene chiesto di registrarti di nuovo e non si creano doppioni. Vale per 24 ore, sullo stesso browser.
- **Una pedina, una scheda.** Se apri la stessa stanza in due schede, gioca l'ultima aperta; l'altra mostra
  "Stai giocando in un'altra scheda" con il bottone **Gioca qui** per riprendersi il posto.
- Il bottone **Esci**, in alto, ti fa lasciare la stanza: da quel momento il link ti chiederà di nuovo il nome.
- Per provare **due giocatori dallo stesso PC** usa due browser diversi, oppure una finestra normale e una anonima:
  due schede dello stesso browser sono la stessa persona.
- Se l'host resta scollegato per più di 20 secondi, il ruolo passa a un altro giocatore collegato.

### 3.4 Da telefono

<img src="docs/img/ui-telefono.jpg" width="300" alt="Il gioco su telefono">

Stesso indirizzo, stessa stanza. La lista dei giocatori diventa una striscia in alto e la chat si apre con il bottone **Chat**.

### 3.5 Fine partita

![Vittoria](docs/img/ui-vittoria.jpg)

Vince chi arriva per primo **esattamente** sulla casella 63. L'host può lanciare la **Rivincita**: tutti i presenti
(spettatori compresi, fino a 6) tornano alla partenza. La chat resta finché la stanza è aperta.

## 4. Giocare con gli amici

### 4.1 Sulla stessa rete di casa

Avvia il server in modo che ascolti anche gli altri dispositivi della rete locale:

```bat
:: Windows (Prompt dei comandi)
set HOST=0.0.0.0
python server\server.py
```

```powershell
# Windows (PowerShell)
$env:HOST = "0.0.0.0"; python server\server.py
```

```bash
# macOS / Linux
HOST=0.0.0.0 python3 server/server.py
```

Gli altri aprono `http://INDIRIZZO-DEL-TUO-PC:8080` (l'indirizzo lo trovi con `ipconfig` su Windows, tipo `192.168.1.23`).
Alla prima volta Windows chiede se autorizzare Python sul firewall: rispondi di sì per le reti private.

### 4.2 Da fuori casa, con Cloudflare Tunnel

Cloudflare Tunnel è un programma (`cloudflared`) che collega il tuo PC a un indirizzo pubblico senza aprire porte sul router.
Qui il server può restare su `127.0.0.1`.

**Prova veloce**, senza configurare niente: ti dà un indirizzo temporaneo `https://qualcosa.trycloudflare.com` da mandare agli amici.

```bash
cloudflared tunnel --url http://localhost:8080
```

**Con un tunnel già configurato e un tuo dominio**, aggiungi una regola al file di configurazione di `cloudflared`:

```yaml
ingress:
  - hostname: oca.tuodominio.it
    service: http://localhost:8080
  - service: http_status:404
```

Il gioco parla con il server tramite **WebSocket** (una connessione che resta aperta tra browser e server, sul percorso `/ws`):
Cloudflare Tunnel la inoltra senza impostazioni aggiuntive. Il server manda un segnale ogni 25 secondi per tenerla viva.

Cloudflare, di suo, tiene una copia dei file `.css` e `.js` per alcune ore. Per questo il server risponde sempre
con l'istruzione `Cache-Control: no-cache` (cioè "prima di riusare una copia, chiedimi se è ancora buona") e aggiunge
la versione agli indirizzi dei file (`main.js?v=…`): dopo un `git pull` tutti vedono subito la versione nuova.

### 4.3 Cosa resta sul server

Niente. Stanze, partite e chat vivono **solo in memoria**:

- quando una stanza resta vuota per 10 minuti viene cancellata, chat compresa;
- se riavvii il server sparisce tutto;
- non ci sono account, password o dati salvati su disco. Il browser ricorda solo il tuo nome e, per 24 ore,
  le stanze in cui sei entrato (serve a farti rientrare dal link senza registrarti di nuovo).

## 5. Le regole, spiegate

Sono le regole della versione classica a 63 caselle, controllate su più fonti ([sezione 12](#12-fonti-e-licenze)).
Dove le fonti non sono d'accordo, la scelta fatta è indicata.

### 5.1 Lo scopo e il turno

- Tutti partono **fuori dal tabellone**, accanto alla casella 1.
- A turno si tirano **due dadi** e si avanza della **somma**.
- L'ordine dei turni è quello di ingresso nella stanza.
- Vince chi arriva per primo **esattamente** sulla **63**, Piazza del Popolo.

> **Perché due dadi.** Il gioco è costruito sul numero 9: i picchi (le oche del gioco classico) sono disposti ogni nove caselle e 63 è 7 × 9.
> Con due dadi il 9 esce spesso, e buona parte delle regole speciali serve proprio a gestirlo.

### 5.2 I picchi: si ripete il tiro

<img src="docs/img/caselle/c05.jpg" width="240" alt="Casella del picchio">

Sono le caselle che nel gioco classico hanno l'oca. Qui c'è un **picchio**: secondo la tradizione fu un picchio,
uccello sacro, a guidare la migrazione dei Piceni fino a queste terre, e allo stesso modo fa strada a chi gli capita accanto.

Le caselle sono **5, 9, 14, 18, 23, 27, 32, 36, 41, 45, 50, 54 e 59**. Chi ci arriva **avanza di nuovo
dello stesso numero** appena tirato, senza ritirare i dadi. Se finisce su un altro picchio, ripete ancora.

> **Esempio.** Sei sulla 10 e fai 4: arrivi sulla 14 (picchio), avanzi di altri 4 fino alla 18 (picchio), e di altri 4 fino alla 22.
>
> **Come sono disposti.** Sono due file che avanzano di 9 in 9: una parte dalla 5 (5, 14, 23, 32, 41, 50, 59)
> e una dalla 9 (9, 18, 27, 36, 45, 54).

### 5.3 Il primo tiro da 9

Se il **primo tiro** della partita di un giocatore fa 9:

- con **6 + 3** va subito alla **26** (Loggia dei Mercanti);
- con **5 + 4** va subito alla **53** (Campo Squarcia).

> **Perché esiste.** Senza questa regola, un 9 al primo tiro porterebbe sulla 9, che è un picchio: altri 9 fino alla 18,
> che è un picchio, e così via per 27, 36, 45, 54 fino alla 63. Vittoria immediata al primo lancio.
> Le caselle 26 e 53 sulle tavole antiche sono infatti disegnate con due dadi.
>
> Vale **solo per il primo tiro**. Un 9 più avanti nella partita è un tiro normale.

### 5.4 Le caselle speciali

| | Casella | Nel gioco classico | Qui è | Cosa succede |
|---|---|---|---|---|
| <img src="docs/img/caselle/c06.jpg" width="150"> | **6** | il ponte | Ponte Romano di Solestà | Passi il fiume e vai dritto alla **12**, il Tempietto di Sant'Emidio Rosso, che sta proprio oltre il ponte. |
| <img src="docs/img/caselle/c19.jpg" width="150"> | **19** | la locanda | Caffè Meletti | Ti fermi per un'anisetta: **salti un turno**. |
| <img src="docs/img/caselle/c31.jpg" width="150"> | **31** | il pozzo | Chiostro Maggiore di San Francesco | Cadi nel pozzo del chiostro: **resti fermo** finché un altro giocatore non arriva sulla 31. Lui prende il tuo posto nel pozzo, tu sei libero. |
| <img src="docs/img/caselle/c42.jpg" width="150"> | **42** | il labirinto | Rua delle Stelle | Ti perdi tra le rue: **torni alla 39**. |
| <img src="docs/img/caselle/c52.jpg" width="150"> | **52** | la prigione | Forte Malatesta | Come il pozzo: **resti fermo** finché un altro giocatore non arriva sulla 52 e prende il tuo posto. |
| <img src="docs/img/caselle/c58.jpg" width="150"> | **58** | lo scheletro (la morte) | Dito del Diavolo | La casella più temuta: **torni alla 1** e ricominci. |
| <img src="docs/img/caselle/c26.jpg" width="150"> | **26** e **53** | i dadi | Loggia dei Mercanti e Campo Squarcia | Sono le caselle d'arrivo del primo tiro da 9. Capitarci normalmente non ha effetti. |
| <img src="docs/img/caselle/c63.jpg" width="150"> | **63** | l'arrivo | Piazza del Popolo | Hai vinto. |

> **Pozzo e prigione, in pratica.** Chi è bloccato non tira: il suo turno viene saltato finché qualcuno non lo libera.
> Chi lo libera arriva sulla casella, resta bloccato al suo posto, e il liberato viene spostato sulla casella da cui
> il liberatore era partito in quel turno.

### 5.5 L'arrivo esatto e il rimbalzo

Sulla 63 bisogna arrivare **con il numero esatto**. Se il tiro è troppo alto, arrivi sulla 63 e **torni indietro dei punti in più**.

> **Esempio.** Sei sulla 60 e fai 5: 61, 62, 63, poi indietro 62, 61. Ti fermi sulla 61.

Tornando indietro valgono comunque le caselle speciali:

- se rimbalzi su un **picchio**, continui **all'indietro** dello stesso tiro.
  *Esempio: dalla 61 con un 6 arrivi alla 63, torni indietro fino alla 59 (picchio) e arretri di altri 6, fino alla 53.*
- se rimbalzi sulla **58**, torni alla 1.
  *Esempio: dalla 60 con un 8 arrivi alla 63 e torni indietro di 5, proprio sul Dito del Diavolo.*

> **Perché.** È la regola che tiene aperta la partita fino all'ultimo: chi è a un passo dalla piazza può ancora
> perdere tutto, e chi è indietro può ancora recuperare.

### 5.6 La casella occupata

Su una casella sta **una sola pedina**. Se arrivi su una casella occupata, chi c'era **va sulla casella da cui sei partito tu** in quel turno.

> **Esempio.** Tu sei sulla 16, un altro è sulla 20. Fai 4: tu vai sulla 20, lui finisce sulla 16.
>
> Chi viene spostato non subisce l'effetto della casella in cui finisce. A inizio partita può capitare di essere
> rimandati alla partenza: è la regola classica, ed è cattiva di proposito.

### 5.7 Le caselle senza effetti

Le altre caselle non fanno nulla: sono i **luoghi** di Ascoli e dintorni (fondo chiaro) e le dieci **tradizioni**
(fondo verde): olive all'ascolana, cremini fritti, il travertino, il Rosso Piceno, la Quintana, Cecco d'Ascoli,
le Cento Torri, il Carnevale, Sant'Emidio e l'anisetta. Hanno una scheda da leggere e basta.

### 5.8 I colori delle caselle

| Colore del fondo | Tipo |
|---|---|
| giallo | picchio: ripeti il tiro |
| rosato | casella speciale con un effetto (ponte, locanda, pozzo, labirinto, prigione, scheletro) |
| azzurro | caselle dei dadi (26 e 53) |
| verde chiaro | tradizione, nessun effetto |
| travertino chiaro | luogo, nessun effetto |

### 5.9 Scelte fatte e aggiunte

| Punto | Scelta | Alternative che si trovano in giro |
|---|---|---|
| Locanda | si salta **1** turno | 2 o 3 turni |
| Labirinto | si torna alla **39** | alla 30 |
| Posta in denaro | **non c'è** | nelle versioni antiche ogni casella speciale costa una posta, e chi vince prende il piatto |
| Ordine dei turni | ordine di ingresso nella stanza | chi fa il tiro più alto comincia |
| **Tutti bloccati** (aggiunta) | se tutti i giocatori in grado di giocare sono fermi tra pozzo e prigione, **vengono liberati tutti** | la regola classica non lo prevede: in due, con uno nel pozzo e uno in prigione, la partita non finirebbe mai |
| **Tiro automatico** (aggiunta) | dopo 45 secondi il server tira per chi è di turno | serve solo al gioco online |

### 5.10 Quanto dura una partita

Su 4000 partite simulate con giocatori da 2 a 6 (il test `tests/test_game.py`), la partita tipica finisce in
circa **36 tiri in tutto** (valore mediano). La più corta possibile dura **3 tiri**: primo tiro 5 + 4, si vola alla 53,
e al turno dopo un 10 porta dritti alla 63. La più lunga uscita nella simulazione è durata 269 tiri.

## 6. Le 63 caselle

40 luoghi, 13 picchi e 10 tradizioni. Il percorso è una spirale: le caselle da 1 a 36 fanno il giro esterno,
quelle da 37 a 62 il giro interno, la 63 è la piazza al centro. Si parte dalla periferia e si finisce nel salotto della città.

![L'angolo della partenza](docs/img/dettaglio-partenza.jpg)

<!-- CASELLE:INIZIO -->
| N. | Foto | Casella | Tipo | Effetto | Sulla scheda |
|---|---|---|---|---|---|
| **1** | <img src="docs/img/caselle/c01.jpg" width="130" alt="Città delle Stelle"> | Città delle Stelle | luogo | — | Si parte dal parcheggio di Campolungo: da qui in poi è tutta strada verso il centro. |
| **2** | <img src="docs/img/caselle/c02.jpg" width="130" alt="L'Oasi"> | L'Oasi | luogo | — | Spesa fatta. Il carrello con la ruota storta, come sempre, è toccato a te. |
| **3** | <img src="docs/img/caselle/c03.jpg" width="130" alt="Monticelli"> | Monticelli | luogo | — | Il quartiere più popoloso della città: palazzi, viali e rotonde. |
| **4** | <img src="docs/img/caselle/c04.jpg" width="130" alt="Olive all'ascolana"> | Olive all'ascolana | tradizione | — | Ripiene, impanate e fritte. Una tira l'altra: nessun effetto, solo fame. |
| **5** | <img src="docs/img/caselle/c05.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **6** | <img src="docs/img/caselle/c06.jpg" width="130" alt="Ponte Romano di Solestà"> | Ponte Romano di Solestà | luogo | **vai alla 12** | Il ponte romano sul Tronto ti porta dritto oltre il fiume: vai alla casella 12. |
| **7** | <img src="docs/img/caselle/c07.jpg" width="130" alt="Castel Folignano"> | Castel Folignano | luogo | — | Il vecchio borgo in collina, con Ascoli tutta sotto gli occhi. |
| **8** | <img src="docs/img/caselle/c08.jpg" width="130" alt="Villa Pigna"> | Villa Pigna | luogo | — | La villa rossa con le colonne bianche che dà il nome alla frazione di Folignano. |
| **9** | <img src="docs/img/caselle/c09.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **10** | <img src="docs/img/caselle/c10.jpg" width="130" alt="Stadio Cino e Lillo Del Duca"> | Stadio Cino e Lillo Del Duca | luogo | — | Casa dell'Ascoli. Sciarpa bianconera al collo e si canta. |
| **11** | <img src="docs/img/caselle/c11.jpg" width="130" alt="Cremini fritti"> | Cremini fritti | tradizione | — | Cubetti di crema fritta: nel fritto misto all'ascolana fanno coppia con le olive. |
| **12** | <img src="docs/img/caselle/c12.jpg" width="130" alt="Tempietto di Sant'Emidio Rosso"> | Tempietto di Sant'Emidio Rosso | luogo | — | L'ottagono rosso di Borgo Solestà, sul luogo dove la tradizione pone il martirio del patrono. |
| **13** | <img src="docs/img/caselle/c13.jpg" width="130" alt="Porta Maggiore e Ponte Maggiore"> | Porta Maggiore e Ponte Maggiore | luogo | — | L'ingresso da est: si passa il Castellano e si entra in città. |
| **14** | <img src="docs/img/caselle/c14.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **15** | <img src="docs/img/caselle/c15.jpg" width="130" alt="Campo Parignano"> | Campo Parignano | luogo | — | Il quartiere oltre il Tronto, a nord del centro storico. |
| **16** | <img src="docs/img/caselle/c16.jpg" width="130" alt="Mozzano"> | Mozzano | luogo | — | Su per la Salaria, dove la valle del Tronto si stringe. |
| **17** | <img src="docs/img/caselle/c17.jpg" width="130" alt="Travertino"> | Travertino | tradizione | — | La pietra chiara con cui è costruita mezza Ascoli. Accarezzala, porta bene. |
| **18** | <img src="docs/img/caselle/c18.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **19** | <img src="docs/img/caselle/c19.jpg" width="130" alt="Caffè Meletti"> | Caffè Meletti | luogo | **fermo 1 turno** | Un'anisetta con la mosca sotto i portici, e ti dimentichi della partita: fermo un turno. |
| **20** | <img src="docs/img/caselle/c20.jpg" width="130" alt="Castel Trosino"> | Castel Trosino | luogo | — | Il borgo sullo sperone di travertino sopra il Castellano, con la sua necropoli longobarda. |
| **21** | <img src="docs/img/caselle/c21.jpg" width="130" alt="Colle San Marco"> | Colle San Marco | luogo | — | Il pianoro sopra la città: pini, prati e la memoria della Resistenza ascolana. |
| **22** | <img src="docs/img/caselle/c22.jpg" width="130" alt="Eremo di San Marco"> | Eremo di San Marco | luogo | — | La facciata incastonata nella parete di roccia, a guardare Ascoli dall'alto. |
| **23** | <img src="docs/img/caselle/c23.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **24** | <img src="docs/img/caselle/c24.jpg" width="130" alt="Rosso Piceno"> | Rosso Piceno | tradizione | — | Un calice di Rosso Piceno Superiore. Alla salute! |
| **25** | <img src="docs/img/caselle/c25.jpg" width="130" alt="Ponte di Cecco"> | Ponte di Cecco | luogo | — | La leggenda vuole che Cecco d'Ascoli l'abbia costruito in una notte con l'aiuto del diavolo. |
| **26** | <img src="docs/img/caselle/c26.jpg" width="130" alt="Loggia dei Mercanti"> | Loggia dei Mercanti | luogo | **arrivo del primo tiro 6 + 3** | Sotto la loggia si facevano affari: qui si arriva subito se il primo tiro è 6 + 3. |
| **27** | <img src="docs/img/caselle/c27.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **28** | <img src="docs/img/caselle/c28.jpg" width="130" alt="Cartiera Papale"> | Cartiera Papale | luogo | — | Mulini e cartiera sul Castellano: qui l'acqua del fiume ha lavorato per secoli. |
| **29** | <img src="docs/img/caselle/c29.jpg" width="130" alt="Porta Tufilla"> | Porta Tufilla | luogo | — | La porta sul Tronto che dà il nome a uno dei sei sestieri. |
| **30** | <img src="docs/img/caselle/c30.jpg" width="130" alt="La Quintana"> | La Quintana | tradizione | — | Lancia in resta contro il Moro: a luglio e ad agosto la città torna nel Medioevo. |
| **31** | <img src="docs/img/caselle/c31.jpg" width="130" alt="Chiostro Maggiore di San Francesco"> | Chiostro Maggiore di San Francesco | luogo | **fermo finché arriva un altro** | Sei finito nel pozzo del chiostro: resti qui finché un altro giocatore non capita sulla casella e prende il tuo posto. |
| **32** | <img src="docs/img/caselle/c32.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **33** | <img src="docs/img/caselle/c33.jpg" width="130" alt="Sant'Emidio alle Grotte"> | Sant'Emidio alle Grotte | luogo | — | La facciata barocca davanti alla grotta dove fu sepolto il patrono. |
| **34** | <img src="docs/img/caselle/c34.jpg" width="130" alt="Porta Gemina"> | Porta Gemina | luogo | — | La porta romana a due fornici: da qui la Salaria entrava in città. |
| **35** | <img src="docs/img/caselle/c35.jpg" width="130" alt="Teatro Romano"> | Teatro Romano | luogo | — | La cavea ai piedi del Colle dell'Annunziata. |
| **36** | <img src="docs/img/caselle/c36.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **37** | <img src="docs/img/caselle/c37.jpg" width="130" alt="Cecco d'Ascoli"> | Cecco d'Ascoli | tradizione | — | Poeta, medico e astrologo, autore dell'Acerba. Finì sul rogo a Firenze nel 1327. |
| **38** | <img src="docs/img/caselle/c38.jpg" width="130" alt="Fortezza Pia"> | Fortezza Pia | luogo | — | In cima al colle: da quassù si controlla tutta la città. |
| **39** | <img src="docs/img/caselle/c39.jpg" width="130" alt="Colle dell'Annunziata"> | Colle dell'Annunziata | luogo | — | Il parco, l'ex convento e la vista più bella sui tetti di Ascoli. |
| **40** | <img src="docs/img/caselle/c40.jpg" width="130" alt="Torri Gemelle e Sant'Agostino"> | Torri Gemelle e Sant'Agostino | luogo | — | Due torri medievali una accanto all'altra, a due passi da Sant'Agostino. |
| **41** | <img src="docs/img/caselle/c41.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **42** | <img src="docs/img/caselle/c42.jpg" width="130" alt="Rua delle Stelle"> | Rua delle Stelle | luogo | **torna alla 39** | Ti sei perso tra le rue lungo il Tronto: torni alla casella 39. |
| **43** | <img src="docs/img/caselle/c43.jpg" width="130" alt="Le Cento Torri"> | Le Cento Torri | tradizione | — | Nel Medioevo le torri gentilizie erano così tante da dare il soprannome alla città. |
| **44** | <img src="docs/img/caselle/c44.jpg" width="130" alt="Torre degli Ercolani e Palazzetto Longobardo"> | Torre degli Ercolani e Palazzetto Longobardo | luogo | — | Una delle torri gentilizie più alte rimaste in piedi, con il suo palazzetto. |
| **45** | <img src="docs/img/caselle/c45.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **46** | <img src="docs/img/caselle/c46.jpg" width="130" alt="Piazza Ventidio Basso"> | Piazza Ventidio Basso | luogo | — | La piazza di Santi Vincenzo e Anastasio, con la facciata a riquadri. |
| **47** | <img src="docs/img/caselle/c47.jpg" width="130" alt="Teatro Ventidio Basso"> | Teatro Ventidio Basso | luogo | — | Il teatro ottocentesco della città: silenzio in sala, si alza il sipario. |
| **48** | <img src="docs/img/caselle/c48.jpg" width="130" alt="Carnevale di Ascoli"> | Carnevale di Ascoli | tradizione | — | Macchiette e gruppi mascherati in piazza: oggi si ride di tutti, anche di te. |
| **49** | <img src="docs/img/caselle/c49.jpg" width="130" alt="Piazza Arringo"> | Piazza Arringo | luogo | — | La piazza più antica, con le due fontane e i palazzi del potere civile e religioso. |
| **50** | <img src="docs/img/caselle/c50.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **51** | <img src="docs/img/caselle/c51.jpg" width="130" alt="Cattedrale di Sant'Emidio"> | Cattedrale di Sant'Emidio | luogo | — | Il Duomo: in cripta riposa il patrono, sull'altare il polittico di Carlo Crivelli. |
| **52** | <img src="docs/img/caselle/c52.jpg" width="130" alt="Forte Malatesta"> | Forte Malatesta | luogo | **fermo finché arriva un altro** | Il forte è stato a lungo un carcere, e adesso tocca a te: resti dentro finché un altro giocatore non prende il tuo posto. |
| **53** | <img src="docs/img/caselle/c53.jpg" width="130" alt="Campo Squarcia"> | Campo Squarcia | luogo | **arrivo del primo tiro 5 + 4** | Il campo dei giochi della Quintana: qui si arriva subito se il primo tiro è 5 + 4. |
| **54** | <img src="docs/img/caselle/c54.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **55** | <img src="docs/img/caselle/c55.jpg" width="130" alt="Sant'Emidio"> | Sant'Emidio | tradizione | — | Il patrono che protegge dai terremoti. Si festeggia il 5 agosto. |
| **56** | <img src="docs/img/caselle/c56.jpg" width="130" alt="Battistero di San Giovanni"> | Battistero di San Giovanni | luogo | — | Base quadrata e tamburo ottagonale, accanto al Duomo. |
| **57** | <img src="docs/img/caselle/c57.jpg" width="130" alt="Palazzo dell'Arengo"> | Palazzo dell'Arengo | luogo | — | Il palazzo comunale, con la Pinacoteca Civica al piano nobile. |
| **58** | <img src="docs/img/caselle/c58.jpg" width="130" alt="Dito del Diavolo"> | Dito del Diavolo | luogo | **torna alla 1** | Il pinnacolo di roccia di Colle San Marco porta male: si ricomincia dalla casella 1. |
| **59** | <img src="docs/img/caselle/c59.jpg" width="130" alt="Picchio"> | Picchio | picchio | **ripeti il tiro** | Picchio! L'uccello sacro dei Piceni, che guidò la loro migrazione fin qui, fa strada anche a te: avanzi ancora dello stesso tiro. |
| **60** | <img src="docs/img/caselle/c60.jpg" width="130" alt="Anisetta"> | Anisetta | tradizione | — | Il liquore all'anice di Ascoli. Tradizione vuole che si beva con un chicco di caffè: la mosca. |
| **61** | <img src="docs/img/caselle/c61.jpg" width="130" alt="Chiesa di San Francesco"> | Chiesa di San Francesco | luogo | — | La grande chiesa gotica che chiude Piazza del Popolo, con le sue torri esagonali. |
| **62** | <img src="docs/img/caselle/c62.jpg" width="130" alt="Palazzo dei Capitani del Popolo"> | Palazzo dei Capitani del Popolo | luogo | — | Manca un passo. La torre merlata ti guarda dall'alto. |
| **63** | <img src="docs/img/caselle/c63.jpg" width="130" alt="Piazza del Popolo"> | Piazza del Popolo | luogo | **vittoria** | Il salotto di Ascoli: sei arrivato, hai vinto! |
<!-- CASELLE:FINE -->

![Piazza del Popolo, l'arrivo](docs/img/piazza.jpg)

I modelli sono stilizzazioni riconoscibili in pochi poligoni, non riproduzioni in scala.

## 7. Le pedine e i sestieri

Le pedine sono picchi. Ogni giocatore prende, in ordine di ingresso, uno dei sei sestieri della Quintana:
il primo colore è il corpo del picchio, il secondo la calotta sulla testa e la base.

| Posto | Sestiere | Colori del sestiere | Picchio |
|---|---|---|---|
| 1 | Porta Maggiore | nero e verde | nero, calotta verde |
| 2 | Porta Romana | rosso e azzurro | azzurro, calotta rossa |
| 3 | Porta Solestà | giallo e blu | giallo, calotta blu |
| 4 | Porta Tufilla | rosso e nero | rosso, calotta nera |
| 5 | Piazzarola | bianco e rosso | bianco, calotta rossa |
| 6 | Sant'Emidio | rosso e verde | verde, calotta rossa |

Per distinguere bene le sei pedine sul tabellone, tra i due colori di ogni sestiere è stato scelto come corpo
quello che non è già usato da un altro. I colori si cambiano in `server/board.py` (lista `SESTIERI`).

## 8. Com'è fatto dentro

```mermaid
flowchart LR
    B1[Browser giocatore 1] <-- "WebSocket /ws" --> S
    B2[Browser giocatore 2] <-- "WebSocket /ws" --> S
    B3[Browser spettatore] <-- "WebSocket /ws" --> S
    subgraph PC[Il tuo PC]
      S["server.py<br>stanze, chat, orologio"] --> G["game.py<br>regole"]
      S --> BD["board.py<br>63 caselle"]
    end
    BL["blender/build.py<br>bpy"] -. genera .-> GLB["client/assets/tabellone.glb"]
    BD -. "usato da" .-> BL
    S -- "serve i file" --> GLB
```

### Cartelle

```
server/board.py        le 63 caselle (nome, tipo, effetto, testo), la spirale e i sestieri
server/game.py         le regole, senza rete: riceve i dadi e restituisce gli eventi
server/server.py       server web + WebSocket: stanze, chat, tiri, riconnessioni, tiro automatico
client/index.html      la pagina
client/style.css       lo stile
client/main.js         scena 3D, animazioni, interfaccia, connessione
client/vendor/         Three.js (già incluso, nessuna compilazione)
client/assets/         tabellone.glb, il tabellone 3D esportato da Blender
blender/kit.py         mini kit di modellazione low-poly sopra bpy
blender/models.py      un modello per ogni casella
blender/build.py       costruisce tutto ed esporta .glb e .blend
blender/tabellone.blend  la scena da aprire in Blender
tests/                 test delle regole e partita completa contro il server
tools/foto.py          rigenera le foto di questo README
tools/tabella.py       rigenera la tabella delle caselle di questo README
docs/img/              le foto
```

### Chi decide cosa

Il server è l'unico a conoscere lo stato vero della partita. Il browser manda solo richieste ("tira", "scrivi in chat")
e riceve lo stato aggiornato più la lista degli **eventi** da animare (tiro, mossa casella per casella, effetto, cambio turno).
Così tutti vedono la stessa partita e nessuno può spostarsi la pedina da solo.

### Messaggi tra browser e server

I messaggi sono in JSON (un formato di testo per scambiare dati), sul percorso `/ws`.

| Dal browser | Significato |
|---|---|
| `{"t":"crea","nome":"…"}` | crea una stanza ed entra |
| `{"t":"entra","codice":"ABCD","nome":"…"}` | entra in una stanza esistente |
| `{"t":"riprendi","codice":"ABCD","token":"…"}` | rientra dopo una caduta di connessione |
| `{"t":"avvia"}` | (solo host) avvia la partita o la rivincita |
| `{"t":"tira"}` | tira i dadi, se è il tuo turno |
| `{"t":"chat","testo":"…"}` | manda un messaggio (massimo 300 caratteri) |
| `{"t":"esci"}` | lascia la stanza |

| Dal server | Significato |
|---|---|
| `benvenuto` | il tuo identificativo, il token per rientrare e la chat già scritta |
| `stato` | la stanza (membri, partita, turno, tempo rimasto) più gli `eventi` da animare |
| `chat` | un nuovo messaggio |
| `errore` | qualcosa non va (stanza inesistente, non è il tuo turno…) |
| `sostituito` | la stessa persona ha aperto la stanza in un'altra scheda: questa smette di riconnettersi |

Altri indirizzi utili: `/board.json` (le caselle con le posizioni) e `/salute` (controllo che il server sia vivo, con il numero di stanze aperte e la versione dei file).

### Limiti impostati

6 giocatori e 30 presenti per stanza, 300 stanze aperte, 200 messaggi di chat tenuti per stanza,
non più di 6 messaggi ogni 5 secondi a testa. I testi scritti dagli utenti vengono mostrati come testo semplice, mai come codice.

## 9. Modificare tabellone e modelli 3D

### Cambiare nomi, testi o luoghi

Tutto sta in `server/board.py`. Ogni casella è una riga:

```python
(8, _L, "Villa Pigna", "villa_pigna", None,
 "La villa rossa con le colonne bianche che dà il nome alla frazione di Folignano."),
```

cioè numero, tipo (`_L` luogo, `_T` tradizione), nome, nome del modello 3D, effetto e testo della scheda.
Le posizioni dei picchi e delle caselle speciali sono quelle della regola classica: spostarle cambia il gioco.

Dopo aver cambiato nomi o testi aggiorna anche la tabella di questo README: `python tools/tabella.py`.

### Cambiare i modelli

I modelli sono scritti in Python in `blender/models.py`, uno per casella, con il piccolo kit di `blender/kit.py`
(scatole, cilindri, tetti, archi, merli, alberi…). Per esempio il Tempietto di Sant'Emidio Rosso:

```python
@modello
def tempietto_rosso(b):
    b.cyl(0, 0.1, 0, 0.62, 0.05, "trav", n=8)        # basamento ottagonale
    b.cyl(0, 0.1, 0.05, 0.48, 0.85, "rosso2", n=8)   # il corpo rosso
    b.cono(0, 0.1, 0.96, 0.52, 0.32, "cotto", n=8)   # il tetto
    ...
```

Per rigenerare il tabellone:

```bash
pip install bpy
python blender/build.py
```

`bpy` è Blender distribuito come libreria Python. Ogni versione di `bpy` richiede una versione precisa di Python:
questo tabellone è stato generato con **bpy 5.3.1 su Python 3.13**. Lo script riscrive `client/assets/tabellone.glb`
(il formato glTF binario, lo standard per i modelli 3D sul web) e `blender/tabellone.blend`.

### Ritoccare a mano in Blender

Apri `blender/tabellone.blend` con Blender 5.3 o successivo, modifica, poi *File → Export → glTF 2.0 (.glb)* sopra
`client/assets/tabellone.glb`. Non rinominare gli oggetti: il gioco cerca `c01` … `c63` (le caselle) e `pedina` (il picchio).
Attenzione: rilanciando `build.py` i ritocchi a mano vengono sovrascritti.

### Rifare le foto di questo README

```bash
pip install playwright && python -m playwright install chromium
python tools/foto.py
```

## 10. Test

```bash
python tests/test_game.py      # le regole, caso per caso, più 4000 partite simulate
python tests/test_server.py    # una partita completa via WebSocket contro il server vero
```

Il primo controlla ogni regola della [sezione 5](#5-le-regole-spiegate) con tiri decisi a mano (primo tiro, picchi, ponte,
locanda, pozzo, prigione, labirinto, scheletro, rimbalzo, scambio, tutti bloccati, disconnessione) e poi verifica che
migliaia di partite a caso finiscano sempre, senza mai due pedine sulla stessa casella. Il secondo prova stanze,
chat, permessi dell'host, riconnessione, seconda scheda dello stesso giocatore, rivincita e tiro automatico.

**Stato delle prove.** Oltre a questi test, una partita completa è stata giocata dall'interfaccia in Chrome
(creazione stanza, ingresso, chat, tiri, ricarica della pagina, link d'invito riaperto in un'altra scheda,
spettatore, uscita, vittoria, rivincita) senza errori.
Non è ancora stato provato su Windows, dietro un vero Cloudflare Tunnel e su un telefono fisico.

## 11. Problemi comuni

| Problema | Cosa fare |
|---|---|
| `python` non è riconosciuto | Reinstalla Python spuntando "Add python.exe to PATH", oppure prova `py` al posto di `python` |
| `No module named 'aiohttp'` | `python -m pip install -r requirements.txt` |
| `OSError: [Errno 98]` / `[WinError 10048]` all'avvio | La porta 8080 è occupata. Avvia con un'altra porta: `set PORT=8090` (Windows) o `PORT=8090 python3 server/server.py` |
| La pagina resta su "Carico il tabellone…" | Controlla che esista `client/assets/tabellone.glb` e apri la console del browser (F12) per leggere l'errore |
| Tabellone nero o pagina vuota | Il browser non ha WebGL (la tecnologia che disegna il 3D) attivo: aggiorna il browser o attiva l'accelerazione hardware |
| Gli amici non riescono a entrare dalla rete di casa | Avvia con `HOST=0.0.0.0` e autorizza Python nel firewall di Windows |
| "Connessione persa, riprovo…" continuo dietro un proxy | Il proxy deve lasciar passare le connessioni WebSocket verso `/ws`. Cloudflare Tunnel lo fa da solo |
| Voglio provare due giocatori dallo stesso PC | Usa due browser diversi o una finestra anonima: due schede dello stesso browser sono lo stesso giocatore |
| Dopo un aggiornamento vedo ancora la versione vecchia | Non dovrebbe più succedere: il server mette la versione dei file nei loro indirizzi e chiede a browser e Cloudflare di non riusare copie vecchie. La versione che stai vedendo è scritta in piccolo sotto il bottone **Entra** e su `/salute`. Se serve, ricarica con `Ctrl+F5` |
| "Stanza non trovata" | Il codice è sbagliato, oppure la stanza è rimasta vuota per 10 minuti o il server è stato riavviato |
| `pip install bpy` non trova una versione | La tua versione di Python non è quella richiesta da `bpy`: vedi la [sezione 9](#9-modificare-tabellone-e-modelli-3d). Per giocare non serve |

## 12. Fonti e licenze

**Regole**

- [Game of the Goose](https://en.wikipedia.org/wiki/Game_of_the_Goose), Wikipedia: caselle delle oche (qui i picchi), caselle speciali, primo tiro, casella occupata.
- [The Game of Goose](https://www.tradgames.org.uk/games/game-of-goose.htm), The Online Guide to Traditional Games: elenco delle caselle e regola del primo tiro.
- [Testo d'esame con le regole classiche](https://neverlang.di.unimi.it/didattica/lab_di_informatica_generale/testo-feb2009.pdf), Università di Milano: versione italiana con posta, locanda da tre turni, rimbalzo sull'arrivo.

**Colori dei sestieri**

- [Comune di Ascoli Piceno](https://www.comune.ap.it/flex/cm/pages/ServeBLOB.php/L/EN/IDPagina/213) per Porta Maggiore, Porta Romana e Porta Solestà.

**Software incluso**

- [Three.js](https://threejs.org/) (licenza MIT, testo in `client/vendor/LICENSE-three`).
