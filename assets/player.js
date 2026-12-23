// Liga a página ao player: escolha de objetivo e duração, <audio>, tempo restante, Media Session e partículas.
// A lógica (estados e efeitos) vive em logic.js e é testada com node; aqui só há DOM.
import {
  formatRemaining, remainingSeconds, initialState, reduce, createWatchdog, durationItems,
} from './logic.js';
import { startField } from './field.js';

const $ = (id) => document.getElementById(id);
const audio = $('audio');
const player = $('player');
const playBtn = $('play');
const remainingEl = $('remaining');
const volume = $('volume');
const statusEl = $('status');
const durationsEl = $('durations');
const goalsEl = $('goals');
const phones = $('phones');
const ytText = $('yt-text');
const ytLink = $('yt-link');
const canvas = $('field');

const sessions = JSON.parse($('sessions-data').textContent);
const ui = JSON.parse($('ui-text').textContent);
const goalButtons = [...goalsEl.querySelectorAll('button.goal')];
const goalName = (goal) => goalButtons.find((b) => b.dataset.goal === goal)?.querySelector('.g-name')?.textContent || '';
const WATCHDOG_MS = 12000;

let state = initialState(sessions);

// ---- visual -----------------------------------------------------------------------------------
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const readPalette = () => {
  const cs = getComputedStyle(document.body);
  const v = (k) => cs.getPropertyValue(`--${k}`).trim();
  return { wave: v('wave'), glow: v('glow'), top: v('top') };
};
let analyser = null;
let levelBuf = null;
const getLevel = () => {
  if (!analyser || state.status !== 'playing') return state.status === 'playing' ? null : 0.2;
  analyser.getByteFrequencyData(levelBuf);
  let sum = 0;
  for (let i = 0; i < levelBuf.length; i += 1) sum += levelBuf[i];
  return Math.min(1, (sum / levelBuf.length / 255) * 2.2);
};
const field = canvas ? startField(canvas, { palette: readPalette(), getLevel, reducedMotion }) : null;

// O analisador só existe em telas com mouse (desktop): em celular e tablet o som segue direto pelo <audio>,
// que continua tocando com a tela bloqueada (importante para dormir). Se o AudioContext não subir,
// o <audio> NÃO é roteado e o som continua normalmente.
let audioContext = null;
let analyserTried = false;
async function attachAnalyser() {
  if (analyserTried || !window.matchMedia('(pointer: fine)').matches) return;
  analyserTried = true;
  try {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    const c = new AC();
    await c.resume();
    if (c.state !== 'running') {
      c.close();
      return;
    }
    const src = c.createMediaElementSource(audio);
    const an = c.createAnalyser();
    an.fftSize = 256;
    an.smoothingTimeConstant = 0.85;
    src.connect(an);
    an.connect(c.destination);
    audioContext = c;
    analyser = an;
    levelBuf = new Uint8Array(an.frequencyBinCount);
  } catch (e) {
    analyser = null;      // o <audio> segue tocando direto
  }
}

// ---- efeitos ----------------------------------------------------------------------------------
// Um carregamento que não termina, ou uma reprodução que trava no meio (rede caiu), vira erro visível.
const watchdog = createWatchdog({
  ms: WATCHDOG_MS,
  onFire: () => {
    if (state.status === 'loading' || state.status === 'playing') {
      audio.pause();
      dispatch({ type: 'error' });
    }
  },
});

function setMediaSession() {
  if (!('mediaSession' in navigator) || typeof MediaMetadata === 'undefined') return;
  const s = sessions.find((x) => x.id === state.sessionId);
  if (!s) return;
  navigator.mediaSession.metadata = new MediaMetadata({
    title: `${goalName(s.goal)} · ${ui.minutes.replace('{n}', s.minutes)}`, artist: ui.title,
  });
}

function run(effect) {
  if (effect.type === 'start') {
    audio.src = effect.file;
    audio.play().catch(() => dispatch({ type: 'error' }));     // no mesmo gesto do clique
    watchdog.arm();
    setMediaSession();
    attachAnalyser();
  } else if (effect.type === 'stop') {
    watchdog.clear();
    audio.pause();
    audio.removeAttribute('src');
    audio.load();
  } else if (effect.type === 'pause') {
    audio.pause();
  } else if (effect.type === 'resume') {
    if (audioContext && audioContext.state === 'suspended') audioContext.resume();
    audio.play().catch(() => dispatch({ type: 'error' }));
  }
}

function dispatch(event) {
  const r = reduce(state, event);
  state = r.state;
  r.effects.forEach(run);
  render();
}

// ---- tela -------------------------------------------------------------------------------------
function currentSession() {
  return sessions.find((s) => s.id === state.sessionId) || null;
}

// Só recria os botões quando o objetivo muda; senão atualiza aria-pressed no lugar (o foco do teclado fica).
function renderDurations() {
  const items = durationItems(state, (m) => ui.minutes.replace('{n}', m));
  const current = [...durationsEl.children];
  const same = current.length === items.length && current.every((b, i) => b.dataset.id === items[i].id);
  if (same) {
    items.forEach((it, i) => current[i].setAttribute('aria-pressed', String(it.pressed)));
    return;
  }
  durationsEl.replaceChildren(...items.map((it) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'dur';
    b.dataset.id = it.id;
    b.textContent = it.label;
    b.setAttribute('aria-pressed', String(it.pressed));
    return b;
  }));
}

function renderTime() {
  const s = currentSession();
  if (!s) {
    remainingEl.textContent = '--:--';
    player.style.setProperty('--progress', '0');
    return;
  }
  const total = Number.isFinite(audio.duration) && audio.duration > 0 && state.status !== 'idle'
    ? audio.duration : s.minutes * 60;
  const left = state.status === 'idle' || state.status === 'loading' ? total
    : remainingSeconds(total, audio.currentTime);
  remainingEl.textContent = formatRemaining(state.status === 'ended' ? 0 : left);
  const done = state.status === 'idle' || state.status === 'loading' ? 0 : 1 - left / total;
  player.style.setProperty('--progress', String(Math.max(0, Math.min(1, state.status === 'ended' ? 1 : done))));
}

function render() {
  player.dataset.state = state.status;
  if (state.goal) document.body.dataset.goal = state.goal;
  else document.body.removeAttribute('data-goal');
  goalButtons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.goal === state.goal)));
  renderDurations();
  const active = goalButtons.find((b) => b.dataset.goal === state.goal);
  phones.hidden = !(active && active.dataset.binaural === 'true');
  const playing = state.status === 'playing';
  playBtn.setAttribute('aria-label', playing ? ui.pause : ui.play);
  playBtn.disabled = state.status === 'soon';
  const message = state.status === 'idle' && !state.sessionId ? ui.pick_goal : ui.status[state.status];
  statusEl.textContent = message;
  if (ui.yt && ytText && ytLink) {          // página antiga em cache pode não ter o convite
    const yt = ui.yt[state.goal || ''] || ui.yt[''];
    ytText.textContent = state.status === 'ended' ? yt.ended : yt.text;
    ytLink.href = yt.href;
  }
  renderTime();
  if (field) field.setPalette(readPalette());
}

// ---- eventos ----------------------------------------------------------------------------------
goalsEl.addEventListener('click', (e) => {
  const b = e.target.closest('button.goal');
  if (b) dispatch({ type: 'selectGoal', goal: b.dataset.goal });
});
durationsEl.addEventListener('click', (e) => {
  const b = e.target.closest('button.dur');
  if (b) dispatch({ type: 'selectDuration', id: b.dataset.id });
});
playBtn.addEventListener('click', () => dispatch({ type: 'toggle' }));
volume.addEventListener('input', () => { audio.volume = Number(volume.value); });
audio.addEventListener('playing', () => { watchdog.clear(); dispatch({ type: 'playing' }); });
audio.addEventListener('ended', () => dispatch({ type: 'ended' }));
audio.addEventListener('error', () => { watchdog.clear(); dispatch({ type: 'error' }); });
// O navegador pausa/retoma sozinho (fones, ligação, tela de bloqueio): o estado acompanha.
audio.addEventListener('pause', () => { if (!audio.ended) dispatch({ type: 'mediaPaused' }); });
audio.addEventListener('play', () => dispatch({ type: 'mediaPlayed' }));
// Travou no meio da reprodução: se não voltar a andar em WATCHDOG_MS, vira erro visível.
['waiting', 'stalled'].forEach((name) => audio.addEventListener(name, () => {
  if (state.status === 'playing') watchdog.arm();
}));
audio.addEventListener('timeupdate', () => { if (state.status === 'playing') watchdog.clear(); renderTime(); });
audio.addEventListener('durationchange', renderTime);

if ('mediaSession' in navigator) {
  navigator.mediaSession.setActionHandler('play', () => { if (state.status === 'paused') dispatch({ type: 'toggle' }); });
  navigator.mediaSession.setActionHandler('pause', () => { if (state.status === 'playing') dispatch({ type: 'toggle' }); });
}

audio.volume = Number(volume.value);
render();
