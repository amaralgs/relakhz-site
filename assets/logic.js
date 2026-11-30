// Lógica pura do player (sem DOM no import): máquina de estados, tempo restante, partículas.
// Testada com `node --test tools/tests/js`.

export function formatRemaining(seconds) {
  const s = Math.max(0, Math.floor(Number.isFinite(seconds) ? seconds : 0));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const ss = String(s % 60).padStart(2, '0');
  return h > 0 ? `${h}:${String(m).padStart(2, '0')}:${ss}` : `${m}:${ss}`;
}

export function remainingSeconds(durationS, currentTimeS) {
  if (!Number.isFinite(durationS) || !Number.isFinite(currentTimeS)) return 0;
  return Math.max(0, Math.round(durationS - currentTimeS));
}

export function initialState(sessions) {
  return { goal: null, sessionId: null, status: sessions.length ? 'idle' : 'soon', sessions };
}

const ACTIVE = new Set(['loading', 'playing', 'paused']);
const unchanged = (state) => ({ state, effects: [] });

function sessionsOf(state, goal) {
  return state.sessions.filter((s) => s.goal === goal);
}

function fileOf(state) {
  const s = state.sessions.find((x) => x.id === state.sessionId);
  return s ? s.file : null;
}

// Trocar a escolha nunca inicia nada: só para o que estiver ativo e volta a "idle".
function chosen(state, patch) {
  const effects = ACTIVE.has(state.status) ? [{ type: 'stop' }] : [];
  return { state: { ...state, ...patch, status: 'idle' }, effects };
}

export function reduce(state, event) {
  if (state.status === 'soon') return unchanged(state);
  switch (event.type) {
    case 'selectGoal': {
      const list = sessionsOf(state, event.goal);
      const pick = list.length ? list[Math.floor(list.length / 2)].id : null;
      return chosen(state, { goal: event.goal, sessionId: pick });
    }
    case 'selectDuration': {
      const ok = sessionsOf(state, state.goal).some((s) => s.id === event.id);
      return ok ? chosen(state, { sessionId: event.id }) : unchanged(state);
    }
    case 'toggle': {
      const file = fileOf(state);
      if (!file) return unchanged(state);
      if (state.status === 'playing') return { state: { ...state, status: 'paused' }, effects: [{ type: 'pause' }] };
      if (state.status === 'paused') return { state: { ...state, status: 'playing' }, effects: [{ type: 'resume' }] };
      if (state.status === 'loading') return unchanged(state);          // dois toques: um único start
      return { state: { ...state, status: 'loading' }, effects: [{ type: 'start', file }] };
    }
    case 'playing':
      return state.status === 'loading' ? { state: { ...state, status: 'playing' }, effects: [] } : unchanged(state);
    case 'ended':
      return state.status === 'playing' ? { state: { ...state, status: 'ended' }, effects: [] } : unchanged(state);
    case 'error':
      return ACTIVE.has(state.status) ? { state: { ...state, status: 'error' }, effects: [] } : unchanged(state);
    default:
      return unchanged(state);
  }
}

export function chooseParticleCount(width, reducedMotion) {
  if (reducedMotion) return 0;
  return width < 600 ? 45 : Math.min(90, Math.round(width / 16));
}
