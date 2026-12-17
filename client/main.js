// Client del Gioco dell'Oca di Ascoli: scena 3D (Three.js) + stanze e chat su WebSocket.
// Il server decide tutto (dadi compresi): qui si anima soltanto quello che arriva.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const $ = (id) => document.getElementById(id);
const parametri = new URLSearchParams(location.search);
const FERMO = parametri.has('fermo');          // per i test: niente ciclo di disegno
// versione dei file, messa dal server nell'indirizzo di questo script: la riuso per gli altri file
const VERSIONE = new URL(import.meta.url).searchParams.get('v') || '';
const conVersione = (u) => (VERSIONE ? `${u}?v=${VERSIONE}` : u);
const TOP = 0.13;                              // quota del piano delle caselle
const attesa = (ms) => new Promise((r) => setTimeout(r, FERMO ? 0 : ms));

// ------------------------------------------------------------------ stato
let board = null;            // /board.json
let caselle = {};            // n -> casella
let stanza = null;           // ultimo stato arrivato dal server
let io = null;               // il mio id
let ws = null;
let coda = Promise.resolve();   // animazioni in fila
let inAnimazione = 0;
const pedine = new Map();    // id giocatore -> { gruppo, pos }
let sessione = null;         // { codice, token } della stanza in cui sono

// Le sessioni stanno nel browser (localStorage), una per stanza: cosi' riaprire il link
// d'invito, anche in un'altra scheda, riporta dentro come lo stesso giocatore.
const GIORNO = 24 * 3600 * 1000;
function sessioniSalvate() {
  try {
    const tutte = JSON.parse(localStorage.getItem('oca-sessioni') || '{}');
    for (const c of Object.keys(tutte)) if (Date.now() - tutte[c].quando > GIORNO) delete tutte[c];
    return tutte;
  } catch { return {}; }
}
function salvaSessione(codice, token) {
  const tutte = sessioniSalvate();
  if (token) tutte[codice] = { token, quando: Date.now() }; else delete tutte[codice];
  try { localStorage.setItem('oca-sessioni', JSON.stringify(tutte)); } catch { /* navigazione privata */ }
}
let ripiego = null;          // cosa mandare se la sessione salvata non vale piu'
let altrove = false;         // questa scheda e' stata sostituita da un'altra

// ---------------------------------------------------------------- scena 3D
const canvas = $('scena');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, 1, 0.5, 300);
camera.position.set(0, 29, 29);
const controls = new OrbitControls(camera, canvas);
controls.target.set(0, 0, 1.5);
controls.enableDamping = true;
controls.maxPolarAngle = Math.PI * 0.46;
controls.minDistance = 7;
controls.maxDistance = 75;
controls.update();

scene.add(new THREE.HemisphereLight(0xfff8ea, 0xb9a98a, 1.15));
const sole = new THREE.DirectionalLight(0xfff1d6, 2.6);
sole.position.set(-16, 30, 18);
sole.castShadow = true;
sole.shadow.mapSize.set(2048, 2048);
Object.assign(sole.shadow.camera, { left: -22, right: 22, top: 20, bottom: -20, near: 5, far: 80 });
sole.shadow.bias = -0.0004;
sole.shadow.normalBias = 0.03;
scene.add(sole);

const anello = new THREE.Mesh(                    // segna la pedina di turno
  new THREE.RingGeometry(0.2, 0.28, 24).rotateX(-Math.PI / 2),
  new THREE.MeshBasicMaterial({ color: 0xd9a520, transparent: true, opacity: 0.9 }));
anello.visible = false;
scene.add(anello);

let modelloPedina = null;
const tasselli = [];                             // gruppi delle caselle, per il puntatore

function ridimensiona() {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.fov = w < h ? 55 : 38;                  // in verticale serve piu' campo
  camera.updateProjectionMatrix();
}
addEventListener('resize', ridimensiona);
ridimensiona();
if (innerWidth < innerHeight) { camera.position.set(0, 50, 46); controls.update(); }   // telefono in verticale: tutto il tabellone in vista

function etichetta(n) {
  const c = document.createElement('canvas');
  c.width = c.height = 96;
  const g = c.getContext('2d');
  g.fillStyle = 'rgba(58,45,34,.82)';
  g.font = '700 58px Georgia, serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillText(String(n), 48, 52);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.62).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false }));
  return m;
}

function postoSuCasella(n, posto = 0) {
  if (n === 0) {                                  // partenza: sei posti in due file
    const p = board.partenza;
    return new THREE.Vector3(p.x - 0.5 + (posto % 3) * 0.5, TOP, p.z - 0.3 + Math.floor(posto / 3) * 0.6);
  }
  const c = caselle[n];
  if (n === 63) return new THREE.Vector3(c.x, TOP, c.z + 0.9);
  return new THREE.Vector3(c.x + 0.3, TOP, c.z + 0.8);
}

async function caricaScena() {
  board = await (await fetch(conVersione('board.json'))).json();
  for (const c of board.caselle) caselle[c.n] = c;
  const gltf = await new GLTFLoader().loadAsync(conVersione('assets/tabellone.glb'));
  gltf.scene.traverse((o) => {
    if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; }
  });
  modelloPedina = gltf.scene.getObjectByName('pedina');
  modelloPedina.removeFromParent();
  scene.add(gltf.scene);
  for (const c of board.caselle) {
    const g = gltf.scene.getObjectByName('c' + String(c.n).padStart(2, '0'));
    if (g) { g.userData.casella = c.n; tasselli.push(g); }
    if (c.n < 63) {
      const e = etichetta(c.n);
      e.position.set(c.x - 0.72, TOP + 0.006, c.z + 0.78);
      scene.add(e);
    }
  }
  $('carica').remove();
}

function creaPedina(posto) {
  const s = board.sestieri[posto] || board.sestieri[0];
  const g = modelloPedina.clone(true);
  g.traverse((o) => {
    if (!o.isMesh) return;
    o.material = o.material.clone();
    if (o.material.name === 'ped_corpo') o.material.color.set(s.colori[0]);
    if (o.material.name === 'ped_banda') o.material.color.set(s.colori[1]);
  });
  g.scale.setScalar(1.8);
  const freccia = new THREE.Mesh(new THREE.ConeGeometry(0.11, 0.2, 4).rotateX(Math.PI),
    new THREE.MeshBasicMaterial({ color: s.colori[0] }));
  const bordo = new THREE.Mesh(new THREE.ConeGeometry(0.15, 0.27, 4).rotateX(Math.PI),
    new THREE.MeshBasicMaterial({ color: s.colori[1], side: THREE.BackSide }));
  freccia.add(bordo);
  freccia.position.y = 0.8;
  freccia.name = 'freccia';
  g.add(freccia);
  scene.add(g);
  return g;
}

// ----------------------------------------------------------- animazioni
const tween = (durata, passo) => new Promise((fine) => {
  if (FERMO) { passo(1); fine(); return; }
  const t0 = performance.now();
  const giro = (t) => {
    const k = Math.min(1, (t - t0) / durata);
    passo(k);
    if (k < 1) requestAnimationFrame(giro); else fine();
  };
  requestAnimationFrame(giro);
});

async function salto(p, verso, durata, altezza) {
  const da = p.gruppo.position.clone();
  const dx = verso.x - da.x, dz = verso.z - da.z;
  if (Math.abs(dx) + Math.abs(dz) > 0.01) p.gruppo.rotation.y = Math.atan2(dx, dz);
  await tween(durata, (k) => {
    p.gruppo.position.lerpVectors(da, verso, k);
    p.gruppo.position.y = TOP + Math.sin(Math.PI * k) * altezza;
  });
  p.gruppo.rotation.y = 0;
}

let daSeguire = null;
function segui() {
  if (!daSeguire || !$('segui').checked) return;
  // da lontano si sposta poco (il tabellone resta in vista), da vicino segue la pedina
  const dist = camera.position.distanceTo(controls.target);
  const k = Math.min(1, Math.max(0.15, (46 - dist) / 26));
  const d = daSeguire.position.clone().multiplyScalar(k).sub(controls.target);
  d.y = 0;
  d.multiplyScalar(0.06);
  controls.target.add(d);
  camera.position.add(d);
}

// ------------------------------------------------------------ interfaccia
const nomeDi = (id) => (stanza?.membri.find((m) => m.id === id)?.nome) || '?';
const membro = (id) => stanza?.membri.find((m) => m.id === id);
const colore = (posto) => (posto == null ? '#b9ad98' : board.sestieri[posto].colori[0]);
const stemma = (posto) => {
  if (posto == null) return '#b9ad98';
  const [a, b] = board.sestieri[posto].colori;
  return `linear-gradient(135deg, ${a} 50%, ${b} 50%)`;
};

function avviso(testo) { $('avviso').textContent = testo; }

function mostraScheda(n) {
  const c = caselle[n];
  if (!c) return;
  $('scheda-num').textContent = n;
  $('scheda-nome').textContent = c.nome;
  $('scheda-testo').textContent = c.testo;
  $('scheda').hidden = false;
}

function facciaDado(el, n) {
  const accesi = { 1: [4], 2: [0, 8], 3: [0, 4, 8], 4: [0, 2, 6, 8], 5: [0, 2, 4, 6, 8], 6: [0, 2, 3, 5, 6, 8] }[n] || [];
  el.replaceChildren(...Array.from({ length: 9 }, (_, i) => {
    const p = document.createElement('i');
    if (accesi.includes(i)) p.className = 'on';
    return p;
  }));
}
facciaDado($('dado1'), 6); facciaDado($('dado2'), 3);

async function animaDadi(d1, d2) {
  if (!FERMO) {
    $('dado1').classList.add('gira'); $('dado2').classList.add('gira');
    for (let i = 0; i < 7; i++) {
      facciaDado($('dado1'), 1 + Math.floor(Math.random() * 6));
      facciaDado($('dado2'), 1 + Math.floor(Math.random() * 6));
      await attesa(90);
    }
    $('dado1').classList.remove('gira'); $('dado2').classList.remove('gira');
  }
  facciaDado($('dado1'), d1); facciaDado($('dado2'), d2);
}

function riga(testo, classe, m) {
  const li = document.createElement('li');
  if (classe === 'sistema') {
    li.className = 'sistema';
    li.textContent = testo;
  } else {
    if (m.da === io) li.className = 'mio';
    const chi = document.createElement('div');
    chi.className = 'chi-scrive';
    const pallino = document.createElement('i');
    pallino.style.background = colore(m.posto);
    chi.append(pallino, m.nome);
    const bolla = document.createElement('div');
    bolla.className = 'bolla';
    bolla.textContent = m.testo;
    li.append(chi, bolla);
  }
  const lista = $('messaggi');
  lista.append(li);
  while (lista.children.length > 250) lista.firstChild.remove();
  lista.scrollTop = lista.scrollHeight;
  if (classe !== 'sistema' && !chatVisibile()) {
    nonLetti++;
    $('non-letti').textContent = $('non-letti-testa').textContent = nonLetti;
    $('non-letti').hidden = false; $('non-letti-testa').hidden = false;
  }
}
let nonLetti = 0;
const telefono = matchMedia('(max-width: 860px)');
const chatVisibile = () => getComputedStyle($('chat')).display !== 'none'
  && (telefono.matches || !$('chat').classList.contains('ridotta'));
function azzeraNonLetti() {
  nonLetti = 0;
  $('non-letti').hidden = true; $('non-letti-testa').hidden = true;
}

// --- chat riducibile e spostabile (su schermi larghi); posizione e stato restano nel browser
const prefChat = (() => { try { return JSON.parse(localStorage.getItem('oca-chat') || '{}'); } catch { return {}; } })();
const salvaPrefChat = () => { try { localStorage.setItem('oca-chat', JSON.stringify(prefChat)); } catch { /* pazienza */ } };
function mettiChat() {
  const c = $('chat');
  c.classList.toggle('ridotta', !!prefChat.ridotta);
  if (prefChat.x == null || telefono.matches) { c.style.left = c.style.top = c.style.right = c.style.bottom = ''; return; }
  const r = c.getBoundingClientRect();           // sempre dentro la finestra, anche dopo un ridimensionamento
  const x = Math.max(4, Math.min(innerWidth - r.width - 4, prefChat.x));
  const y = Math.max(4, Math.min(innerHeight - r.height - 4, prefChat.y));
  Object.assign(c.style, { left: x + 'px', top: y + 'px', right: 'auto', bottom: 'auto' });
}
function riduciChat(ridotta) {
  const c = $('chat');
  const prima = c.getBoundingClientRect();
  prefChat.ridotta = ridotta;
  c.classList.toggle('ridotta', ridotta);
  if (prefChat.x != null) {                       // resta ferma dal lato dello schermo a cui e' piu' vicina
    const dopo = c.getBoundingClientRect();
    const aDestra = prima.left + prima.width / 2 > innerWidth / 2;
    const inBasso = prima.top + prima.height / 2 > innerHeight / 2;
    prefChat.x = aDestra ? prima.right - dopo.width : prima.left;
    prefChat.y = inBasso ? prima.bottom - dopo.height : prima.top;
  }
  mettiChat();
  salvaPrefChat();
  if (!ridotta) { azzeraNonLetti(); $('messaggi').scrollTop = $('messaggi').scrollHeight; }
}
{
  const testa = $('chat-testa');
  let presa = null;
  testa.addEventListener('pointerdown', (e) => {
    if (telefono.matches || e.target.closest('button')) return;
    const r = $('chat').getBoundingClientRect();
    presa = { dx: e.clientX - r.left, dy: e.clientY - r.top, x0: e.clientX, y0: e.clientY, mosso: false };
    testa.setPointerCapture(e.pointerId);
  });
  testa.addEventListener('pointermove', (e) => {
    if (!presa) return;
    if (Math.hypot(e.clientX - presa.x0, e.clientY - presa.y0) > 4) presa.mosso = true;
    if (!presa.mosso) return;
    testa.classList.add('trascino');
    prefChat.x = e.clientX - presa.dx; prefChat.y = e.clientY - presa.dy;
    mettiChat();
  });
  const lascia = () => {
    if (!presa) return;
    const mosso = presa.mosso;
    presa = null;
    testa.classList.remove('trascino');
    if (mosso) {
      const r = $('chat').getBoundingClientRect();
      prefChat.x = r.left; prefChat.y = r.top;
      salvaPrefChat();
    } else if (prefChat.ridotta) riduciChat(false);  // un clic sulla barra ridotta la riapre
  };
  testa.addEventListener('pointerup', lascia);
  testa.addEventListener('pointercancel', lascia);
  testa.addEventListener('dblclick', (e) => {     // doppio clic: torna al suo posto, in basso a destra
    if (e.target.closest('button')) return;
    prefChat.x = prefChat.y = null; mettiChat(); salvaPrefChat();
  });
  $('riduci-chat').onclick = () => riduciChat(!prefChat.ridotta);
  addEventListener('resize', mettiChat);
  mettiChat();
}

function disegnaGiocatori() {
  const ul = $('lista-giocatori');
  ul.replaceChildren();
  if (!stanza?.partita) return;
  for (const g of stanza.partita.giocatori) {
    const m = membro(g.id);
    const p = pedine.get(g.id);
    const li = document.createElement('li');
    if (stanza.partita.di_turno === g.id && stanza.stato === 'gioco') li.classList.add('turno');
    if (!m?.connesso) li.classList.add('assente');
    const s = document.createElement('span');
    s.className = 'stemma';
    s.style.background = stemma(m?.posto);
    const chi = document.createElement('span');
    chi.className = 'chi';
    const b = document.createElement('b');
    b.textContent = (m?.nome || '?') + (g.id === io ? ' (tu)' : '');
    const sm = document.createElement('small');
    const pos = p ? p.pos : g.pos;
    const fermo = pos === g.pos;                 // durante l'animazione lo stato arriva prima della pedina
    sm.textContent = !m?.connesso ? 'scollegato'
      : fermo && g.bloccato ? (g.pos === 31 ? 'nel pozzo' : 'in prigione')
      : fermo && g.salta ? 'fermo un turno'
      : board.sestieri[m.posto]?.nome || '';
    chi.append(b, sm);
    const dove = document.createElement('span');
    dove.className = 'dove';
    dove.textContent = pos || '·';
    li.append(s, chi, dove);
    ul.append(li);
  }
}

function disegnaAttesa() {
  const ul = $('lista-attesa');
  ul.replaceChildren();
  for (const m of stanza.membri) {
    const li = document.createElement('li');
    const s = document.createElement('span');
    s.className = 'stemma';
    s.style.background = stemma(m.posto);
    const n = document.createElement('b');
    n.textContent = m.nome + (m.id === io ? ' (tu)' : '');
    const sm = document.createElement('small');
    sm.textContent = m.posto == null ? 'spettatore' : board.sestieri[m.posto].nome + (m.id === stanza.host ? ' · host' : '');
    if (!m.connesso) sm.textContent = 'scollegato';
    li.append(s, n, sm);
    ul.append(li);
  }
  const seduti = stanza.membri.filter((m) => m.posto != null && m.connesso).length;
  $('avvia').hidden = stanza.host !== io;
  $('avvia').disabled = seduti < 2;
  $('attesa-nota').textContent = stanza.host === io
    ? (seduti < 2 ? 'Servono almeno 2 giocatori.' : `${seduti} giocatori pronti.`)
    : `In attesa che ${nomeDi(stanza.host)} avvii la partita…`;
}

let scadenza = 0;
function aggiornaInterfaccia() {
  if (!stanza || altrove) return;
  const inGioco = stanza.stato !== 'lobby';
  $('codice').textContent = stanza.codice;
  $('attesa-codice').textContent = stanza.codice;
  $('invito').hidden = false;
  $('esci').hidden = false;
  $('ingresso').hidden = true;
  $('rientro').hidden = true;
  $('attesa').hidden = inGioco;
  $('giocatori').hidden = !inGioco;
  $('plancia').hidden = !inGioco;
  if ($('chat').hidden) { $('chat').hidden = false; mettiChat(); }
  $('apri-chat').hidden = false;
  if (!inGioco) disegnaAttesa();
  disegnaGiocatori();
  const mio = stanza.partita?.di_turno === io && stanza.stato === 'gioco';
  $('tira').disabled = !(mio && inAnimazione === 0);
  if (inAnimazione === 0 && stanza.stato === 'gioco') {
    const sonoGiocatore = stanza.partita.giocatori.some((g) => g.id === io);
    avviso(mio ? 'Tocca a te!' : `Tocca a ${nomeDi(stanza.partita.di_turno)}` + (sonoGiocatore ? '' : ' · stai guardando'));
  }
  const fine = stanza.stato === 'finita' && inAnimazione === 0;
  $('fine').hidden = !fine || vistaLibera;
  if (fine) {
    const v = stanza.partita.vincitore;
    $('fine-titolo').textContent = v === io ? 'Hai vinto!' : `Vince ${nomeDi(v)}!`;
    $('fine-sotto').textContent = (v === io ? 'Sei arrivato' : 'È arrivato') + ' per primo in Piazza del Popolo.';
    $('rivincita').hidden = stanza.host !== io;
    avviso(`${nomeDi(v)} ha vinto la partita.`);
  }
  $('velo').classList.toggle('nascosto', inGioco && !(fine && !vistaLibera));
  const p = stanza.partita && pedine.get(stanza.partita.di_turno);
  anello.visible = !!p && stanza.stato === 'gioco' && inAnimazione === 0;
  if (anello.visible) anello.position.set(p.gruppo.position.x, TOP + 0.01, p.gruppo.position.z);
}
let vistaLibera = false;

function allineaPedine() {
  // porta le pedine dove dice il server (dopo le animazioni, o al primo ingresso)
  const vivi = new Set();
  if (stanza?.partita) {
    for (const g of stanza.partita.giocatori) {
      vivi.add(g.id);
      const posto = membro(g.id)?.posto ?? 0;
      let p = pedine.get(g.id);
      if (!p) {
        p = { gruppo: creaPedina(posto), pos: g.pos, posto };
        pedine.set(g.id, p);
      }
      p.pos = g.pos;
      p.gruppo.position.copy(postoSuCasella(g.pos, posto));
    }
  }
  for (const [id, p] of pedine) if (!vivi.has(id)) { scene.remove(p.gruppo); pedine.delete(id); }
}

// ----------------------------------------------------- eventi di partita
async function anima(eventi) {
  let somma = 0;
  for (const e of eventi) {
    const nome = nomeDi(e.g);
    const p = pedine.get(e.g);
    if (e.t === 'inizio') {
      vistaLibera = false;
      for (const [id, q] of pedine) { scene.remove(q.gruppo); pedine.delete(id); }   // rivincita: sestieri nuovi
      allineaPedine();
      riga('Comincia la partita. Buona fortuna!', 'sistema');
    } else if (e.t === 'tiro') {
      somma = e.dadi[0] + e.dadi[1];
      avviso(`${nome} tira i dadi…`);
      await animaDadi(...e.dadi);
      avviso(`${nome} fa ${e.dadi[0]} + ${e.dadi[1]} = ${somma}`);
      riga(`${nome} tira ${e.dadi[0]} + ${e.dadi[1]}` + (e.automatico ? ' (tiro automatico)' : ''), 'sistema');
      await attesa(350);
    } else if (e.t === 'mossa' && p) {
      daSeguire = p.gruppo;
      if (e.perche === 'dadi' || e.perche === 'picchio') {
        if (e.perche === 'picchio') {
          avviso(`Picchio! ${nome} avanza ancora di ${somma}`);
          riga(`Picchio! ${nome} avanza ancora di ${somma}`, 'sistema');
          await attesa(450);
        }
        for (const n of e.percorso) {
          await salto(p, postoSuCasella(n, p.posto), 170, 0.35);
          p.pos = n;
        }
      } else {
        const testi = {
          primo: `Primo tiro da 9: ${nome} vola alla casella ${e.a}`,
          ponte: `${nome} attraversa il ponte: casella ${e.a}`,
          labirinto: `${nome} si perde nelle rue e torna alla ${e.a}`,
          scheletro: `${nome} tocca il Dito del Diavolo: si riparte dalla 1`,
          scambio: `${nome} cede il posto e va alla casella ${e.a || 'di partenza'}`,
          liberato: `${nome} è libero! Va alla casella ${e.a || 'di partenza'}`,
        };
        avviso(testi[e.perche]);
        riga(testi[e.perche], 'sistema');
        await attesa(350);
        await salto(p, postoSuCasella(e.a, p.posto), 900, 3.2);
        p.pos = e.a;
      }
      mostraScheda(p.pos);
      disegnaGiocatori();
      await attesa(e.perche === 'dadi' ? 450 : 300);
    } else if (e.t === 'effetto') {
      const t = { locanda: `${nome} si ferma al Meletti: salta un turno`, pozzo: `${nome} è caduto nel pozzo`,
        prigione: `${nome} finisce in prigione al Forte Malatesta` }[e.tipo];
      avviso(t); riga(t, 'sistema');
      await attesa(900);
    } else if (e.t === 'salta') {
      riga(`${nome} salta il turno`, 'sistema');
    } else if (e.t === 'tutti_liberi') {
      riga('Tutti bloccati: liberi tutti!', 'sistema');
    } else if (e.t === 'vittoria') {
      avviso(`${nome} arriva in Piazza del Popolo!`);
      riga(`${nome} arriva in Piazza del Popolo e vince la partita!`, 'sistema');
      if (p) for (let i = 0; i < 3; i++) await salto(p, p.gruppo.position.clone(), 300, 0.9);
    }
  }
  daSeguire = null;
}

function ricevi(msg) {
  if (msg.t === 'benvenuto') {
    io = msg.tu;
    sessione = { codice: msg.codice, token: msg.token };
    salvaSessione(msg.codice, msg.token);
    ripiego = null; altrove = false;
    stanza = null;
    $('altrove').hidden = true; $('rientro').hidden = true;
    history.replaceState(null, '', '?s=' + msg.codice + (FERMO ? '&fermo' : ''));
    $('messaggi').replaceChildren();
    for (const m of msg.chat) riga('', '', m);
    azzeraNonLetti();
  } else if (msg.t === 'stato') {
    const primo = stanza === null;
    const eventi = msg.eventi || [];
    stanza = msg.stanza;
    scadenza = stanza.scade_tra != null ? performance.now() + stanza.scade_tra * 1000 : 0;
    if (primo || !eventi.length) {
      coda = coda.then(() => { allineaPedine(); aggiornaInterfaccia(); });
    } else {
      inAnimazione++;
      aggiornaInterfaccia();
      coda = coda.then(() => anima(eventi)).catch((e) => console.error(e)).then(() => {
        inAnimazione--;
        if (inAnimazione === 0) allineaPedine();
        aggiornaInterfaccia();
      });
    }
  } else if (msg.t === 'sostituito') {
    altrove = true;                              // la stessa persona ha aperto la stanza in un'altra scheda
    for (const id of ['ingresso', 'attesa', 'fine', 'rientro']) $(id).hidden = true;
    $('altrove').hidden = false;
    $('velo').classList.remove('nascosto');
  } else if (msg.t === 'chat') {
    riga('', '', msg.m);
  } else if (msg.t === 'errore') {
    if (msg.codice === 'sessione') {            // la sessione salvata non vale piu'
      if (sessione) salvaSessione(sessione.codice, null);
      sessione = null; stanza = null; io = null;
      if (ripiego) { manda(ripiego); ripiego = null; return; }   // avevo gia' nome e codice: entro da nuovo
      mostraIngresso();
      return;
    }
    const dove = stanza ? (stanza.stato === 'lobby' ? $('errore-attesa') : null) : $('errore-ingresso');
    if (dove) dove.textContent = msg.testo; else avviso(msg.testo);
  }
}

// ------------------------------------------------------------ connessione
let primoMessaggio = null;
function connetti(primo) {
  primoMessaggio = primo;
  ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws');
  ws.onopen = () => ws.send(JSON.stringify(primoMessaggio));
  ws.onmessage = (e) => ricevi(JSON.parse(e.data));
  ws.onclose = () => {
    if (!sessione || altrove) return;            // mai entrati, oppure si gioca in un'altra scheda
    avviso('Connessione persa, riprovo…');
    setTimeout(() => connetti({ t: 'riprendi', codice: sessione.codice, token: sessione.token }), 2000);
  };
}
const manda = (o) => { if (ws?.readyState === 1) ws.send(JSON.stringify(o)); };

function entra(tipo) {
  const nome = $('nome').value.trim();
  const codice = $('codice-in').value.trim().toUpperCase();
  $('errore-ingresso').textContent = '';
  if (!nome) { $('errore-ingresso').textContent = 'Scrivi il tuo nome.'; $('nome').focus(); return; }
  if (tipo === 'entra' && codice.length !== 4) { $('errore-ingresso').textContent = 'Il codice ha 4 lettere.'; return; }
  localStorage.setItem('oca-nome', nome);
  sessione = null; stanza = null; io = null;
  if (ws) { ws.onclose = null; ws.close(); }
  const salvata = tipo === 'entra' && sessioniSalvate()[codice];
  if (salvata) {                                 // in questa stanza ci sono gia': rientro, non mi riregistro
    sessione = { codice, token: salvata.token };
    ripiego = { t: 'entra', codice, nome };
    connetti({ t: 'riprendi', codice, token: salvata.token });
  } else {
    connetti(tipo === 'crea' ? { t: 'crea', nome } : { t: 'entra', codice, nome });
  }
}

function mostraIngresso() {
  for (const id of ['attesa', 'fine', 'altrove', 'rientro']) $(id).hidden = true;
  for (const id of ['giocatori', 'plancia', 'chat', 'apri-chat', 'invito', 'esci', 'scheda']) $(id).hidden = true;
  $('ingresso').hidden = false;
  $('velo').classList.remove('nascosto');
}

function esci() {
  if (!sessione || !confirm('Vuoi uscire dalla stanza?')) return;
  salvaSessione(sessione.codice, null);
  sessione = null;
  if (ws) { ws.onclose = null; manda({ t: 'esci' }); }
  setTimeout(() => { location.href = location.pathname; }, 150);   // si riparte dalla schermata iniziale
}

const linkInvito = () => location.origin + location.pathname + '?s=' + stanza.codice;
async function copiaLink(bottone) {
  const testo = bottone.textContent;
  try { await navigator.clipboard.writeText(linkInvito()); bottone.textContent = 'Link copiato!'; }
  catch { prompt('Copia il link:', linkInvito()); }
  setTimeout(() => { bottone.textContent = testo; }, 1500);
}

$('crea').onclick = () => entra('crea');
$('entra').onclick = () => entra('entra');
$('codice-in').onkeydown = (e) => { if (e.key === 'Enter') entra('entra'); };
$('nome').onkeydown = (e) => { if (e.key === 'Enter') entra($('codice-in').value ? 'entra' : 'crea'); };
$('copia').onclick = (e) => copiaLink(e.currentTarget);
$('invito').onclick = () => { navigator.clipboard?.writeText(linkInvito()); avviso('Link d\'invito copiato.'); };
$('avvia').onclick = () => manda({ t: 'avvia' });
$('rivincita').onclick = () => manda({ t: 'avvia' });
$('esci').onclick = esci;
$('gioca-qui').onclick = () => {                 // riprendo il posto in questa scheda
  altrove = false;
  $('altrove').hidden = true; $('rientro').hidden = false;
  $('rientro-codice').textContent = sessione.codice;
  connetti({ t: 'riprendi', codice: sessione.codice, token: sessione.token });
};
$('guarda').onclick = () => { vistaLibera = true; aggiornaInterfaccia(); };
$('tira').onclick = () => { $('tira').disabled = true; manda({ t: 'tira' }); };
$('form-chat').onsubmit = (e) => {
  e.preventDefault();
  const t = $('testo-chat').value.trim();
  if (t) manda({ t: 'chat', testo: t });
  $('testo-chat').value = '';
};
$('apri-chat').onclick = () => { $('chat').classList.add('aperta'); azzeraNonLetti(); };
$('chiudi-chat').onclick = () => $('chat').classList.remove('aperta');
addEventListener('keydown', (e) => {
  if (e.code === 'Space' && document.activeElement.tagName !== 'INPUT' && !$('tira').disabled) { e.preventDefault(); $('tira').click(); }
});

// puntatore: scheda della casella sotto il cursore (o toccata)
const raggio = new THREE.Raycaster();
const punta = new THREE.Vector2();
let giu = null;
function casellaSotto(ev) {
  punta.set((ev.clientX / innerWidth) * 2 - 1, -(ev.clientY / innerHeight) * 2 + 1);
  raggio.setFromCamera(punta, camera);
  const colpo = raggio.intersectObjects(tasselli, true)[0];
  let o = colpo?.object;
  while (o && o.userData.casella == null) o = o.parent;
  return o?.userData.casella;
}
canvas.addEventListener('pointerdown', (e) => { giu = [e.clientX, e.clientY]; });
canvas.addEventListener('pointerup', (e) => {
  if (!giu || Math.hypot(e.clientX - giu[0], e.clientY - giu[1]) > 6) return;
  const n = casellaSotto(e);
  if (n) mostraScheda(n);
});
let ultimoHover = 0;
canvas.addEventListener('pointermove', (e) => {
  if (e.pointerType !== 'mouse' || e.buttons || performance.now() - ultimoHover < 80 || inAnimazione) return;
  ultimoHover = performance.now();
  const n = casellaSotto(e);
  if (n) mostraScheda(n);
});

// ----------------------------------------------------------------- avvio
function disegna() {
  segui();
  controls.update();
  const t = performance.now();
  if (anello.visible) anello.scale.setScalar(1.3 + 0.15 * Math.sin(t / 250));
  for (const p of pedine.values()) {
    const f = p.gruppo.getObjectByName('freccia');
    f.position.y = 0.8 + 0.05 * Math.sin(t / 300 + p.posto);
    f.rotation.y = t / 900;
  }
  if (scadenza && stanza?.stato === 'gioco') {
    const resto = Math.max(0, scadenza - performance.now()) / 1000;
    $('tempo').firstElementChild.style.width = Math.min(100, (resto / stanza.tempo_turno) * 100) + '%';
  }
  renderer.render(scene, camera);
}
function ciclo() { disegna(); requestAnimationFrame(ciclo); }

$('nome').value = localStorage.getItem('oca-nome') || '';
$('versione').textContent = VERSIONE ? 'versione ' + VERSIONE : '';
if (parametri.get('s')) $('codice-in').value = parametri.get('s').toUpperCase().slice(0, 4);

caricaScena().then(() => {
  // link d'invito di una stanza in cui questo browser e' gia' entrato: si rientra, senza riregistrarsi
  const codiceLink = (parametri.get('s') || '').toUpperCase().slice(0, 4);
  const salvata = codiceLink && sessioniSalvate()[codiceLink];
  if (salvata) {
    sessione = { codice: codiceLink, token: salvata.token };
    $('ingresso').hidden = true; $('rientro').hidden = false;
    $('rientro-codice').textContent = codiceLink;
    connetti({ t: 'riprendi', codice: codiceLink, token: salvata.token });
  }
  if (FERMO) disegna(); else ciclo();
  window.oca = { disegna, camera, controls, scene, renderer, get board() { return board; }, get stanza() { return stanza; }, get coda() { return coda; } };
}).catch((e) => {
  console.error(e);
  $('carica').textContent = 'Non riesco a caricare il tabellone: ' + e.message;
});
