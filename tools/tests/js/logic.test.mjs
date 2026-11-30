import test from 'node:test';
import assert from 'node:assert/strict';
import {
  formatRemaining, remainingSeconds, initialState, reduce, chooseParticleCount,
} from '../../../assets/logic.js';

const S = [
  { id: 'sleep-10min', goal: 'sleep', minutes: 10, file: 'assets/sessions/sleep-10min.mp3', bytes: 1 },
  { id: 'sleep-20min', goal: 'sleep', minutes: 20, file: 'assets/sessions/sleep-20min.mp3', bytes: 1 },
  { id: 'sleep-30min', goal: 'sleep', minutes: 30, file: 'assets/sessions/sleep-30min.mp3', bytes: 1 },
  { id: 'calm-5min', goal: 'calm', minutes: 5, file: 'assets/sessions/calm-5min.mp3', bytes: 1 },
];

const apply = (state, ...events) => events.reduce((acc, ev) => {
  const r = reduce(acc.state, ev);
  return { state: r.state, effects: [...acc.effects, ...r.effects], last: r.effects };
}, { state, effects: [], last: [] });

const ready = () => apply(initialState(S), { type: 'selectGoal', goal: 'sleep' }).state;

test('formatRemaining formats m:ss, hours and negatives', () => {
  assert.equal(formatRemaining(0), '0:00');
  assert.equal(formatRemaining(61), '1:01');
  assert.equal(formatRemaining(3000), '50:00');
  assert.equal(formatRemaining(3661), '1:01:01');
  assert.equal(formatRemaining(-3), '0:00');
});

test('remainingSeconds follows the media clock and never goes negative', () => {
  assert.equal(remainingSeconds(600, 0), 600);
  assert.equal(remainingSeconds(600, 125.4), 475);
  assert.equal(remainingSeconds(600, 601), 0);
  assert.equal(remainingSeconds(NaN, 5), 0);
});

test('selecting a goal preselects its middle length and does not start anything', () => {
  const r = apply(initialState(S), { type: 'selectGoal', goal: 'sleep' });
  assert.equal(r.state.goal, 'sleep');
  assert.equal(r.state.sessionId, 'sleep-20min');
  assert.equal(r.state.status, 'idle');
  assert.deepEqual(r.effects, []);
});

test('double toggle while loading emits exactly one start', () => {
  const r = apply(ready(), { type: 'toggle' }, { type: 'toggle' });
  assert.equal(r.state.status, 'loading');
  assert.deepEqual(r.effects, [{ type: 'start', file: 'assets/sessions/sleep-20min.mp3' }]);
});

test('changing duration while playing emits stop and ends idle without start', () => {
  const playing = apply(ready(), { type: 'toggle' }, { type: 'playing' }).state;
  assert.equal(playing.status, 'playing');
  const r = apply(playing, { type: 'selectDuration', id: 'sleep-30min' });
  assert.deepEqual(r.effects, [{ type: 'stop' }]);
  assert.equal(r.state.status, 'idle');
  assert.equal(r.state.sessionId, 'sleep-30min');
});

test('changing goal while paused stops and ends idle without start', () => {
  const paused = apply(ready(), { type: 'toggle' }, { type: 'playing' }, { type: 'toggle' }).state;
  assert.equal(paused.status, 'paused');
  const r = apply(paused, { type: 'selectGoal', goal: 'calm' });
  assert.deepEqual(r.effects, [{ type: 'stop' }]);
  assert.equal(r.state.status, 'idle');
  assert.equal(r.state.sessionId, 'calm-5min');
});

test('pause and resume use their own effects', () => {
  const playing = apply(ready(), { type: 'toggle' }, { type: 'playing' }).state;
  const p = apply(playing, { type: 'toggle' });
  assert.deepEqual(p.effects, [{ type: 'pause' }]);
  const r = apply(p.state, { type: 'toggle' });
  assert.deepEqual(r.effects, [{ type: 'resume' }]);
  assert.equal(r.state.status, 'playing');
});

test('error then toggle retries with a start', () => {
  const failed = apply(ready(), { type: 'toggle' }, { type: 'error' }).state;
  assert.equal(failed.status, 'error');
  const r = apply(failed, { type: 'toggle' });
  assert.equal(r.state.status, 'loading');
  assert.deepEqual(r.effects, [{ type: 'start', file: 'assets/sessions/sleep-20min.mp3' }]);
});

test('ended then toggle restarts the session', () => {
  const done = apply(ready(), { type: 'toggle' }, { type: 'playing' }, { type: 'ended' }).state;
  assert.equal(done.status, 'ended');
  const r = apply(done, { type: 'toggle' });
  assert.deepEqual(r.effects, [{ type: 'start', file: 'assets/sessions/sleep-20min.mp3' }]);
});

test('stale media events after a stop are ignored', () => {
  const playing = apply(ready(), { type: 'toggle' }, { type: 'playing' }).state;
  const stopped = apply(playing, { type: 'selectDuration', id: 'sleep-10min' }).state;
  for (const type of ['error', 'ended', 'playing']) {
    const r = apply(stopped, { type });
    assert.equal(r.state.status, 'idle', type);
    assert.deepEqual(r.effects, [], type);
  }
});

test('toggle without a chosen session does nothing', () => {
  const r = apply(initialState(S), { type: 'toggle' });
  assert.equal(r.state.status, 'idle');
  assert.deepEqual(r.effects, []);
});

test('a duration from another goal is ignored', () => {
  const r = apply(ready(), { type: 'selectDuration', id: 'calm-5min' });
  assert.equal(r.state.sessionId, 'sleep-20min');
  assert.deepEqual(r.effects, []);
});

test('no sessions: the player stays in the soon state and toggle is a no-op', () => {
  const s = initialState([]);
  assert.equal(s.status, 'soon');
  const r = apply(s, { type: 'selectGoal', goal: 'sleep' }, { type: 'toggle' });
  assert.equal(r.state.status, 'soon');
  assert.deepEqual(r.effects, []);
});

test('chooseParticleCount: none with reduced motion, fewer on phones, capped on desktop', () => {
  assert.equal(chooseParticleCount(1280, true), 0);
  assert.ok(chooseParticleCount(390, false) > 0 && chooseParticleCount(390, false) <= 45);
  assert.ok(chooseParticleCount(1280, false) > chooseParticleCount(390, false));
  assert.ok(chooseParticleCount(3000, false) <= 90);
});

import { createWatchdog, durationItems, shouldAnimate, shouldReseed } from '../../../assets/logic.js';

const playingState = () => apply(ready(), { type: 'toggle' }, { type: 'playing' }).state;

test('a pause started by the browser moves playing to paused and the next toggle resumes', () => {
  const r = apply(playingState(), { type: 'mediaPaused' });
  assert.equal(r.state.status, 'paused');
  assert.deepEqual(r.effects, []);
  assert.deepEqual(apply(r.state, { type: 'toggle' }).effects, [{ type: 'resume' }]);
});

test('lock-screen play moves paused to playing without effects', () => {
  const paused = apply(playingState(), { type: 'toggle' }).state;
  const r = apply(paused, { type: 'mediaPlayed' });
  assert.equal(r.state.status, 'playing');
  assert.deepEqual(r.effects, []);
});

test('mediaPaused only applies while playing and mediaPlayed only while paused', () => {
  for (const [type, from] of [['mediaPaused', ready()], ['mediaPaused', apply(ready(), { type: 'toggle' }).state],
    ['mediaPlayed', ready()], ['mediaPlayed', playingState()]]) {
    const r = apply(from, { type });
    assert.equal(r.state.status, from.status, `${type} from ${from.status}`);
    assert.deepEqual(r.effects, []);
  }
});

function fakeTimers() {
  let id = 0;
  const q = new Map();
  return {
    setT: (f) => { id += 1; q.set(id, f); return id; },
    clearT: (i) => { q.delete(i); },
    fire: () => { const fs = [...q.values()]; q.clear(); fs.forEach((f) => f()); },
    pending: () => q.size,
  };
}

test('watchdog fires once, re-arming replaces the timer and clear cancels it', () => {
  const t = fakeTimers();
  let fired = 0;
  const w = createWatchdog({ ms: 1000, onFire: () => { fired += 1; }, setT: t.setT, clearT: t.clearT });
  w.arm();
  w.arm();
  assert.equal(t.pending(), 1);
  t.fire();
  assert.equal(fired, 1);
  w.arm();
  w.clear();
  assert.equal(t.pending(), 0);
  t.fire();
  assert.equal(fired, 1);
});

test('durationItems lists the lengths of the chosen goal and marks the chosen one', () => {
  const s = ready();
  assert.deepEqual(durationItems(s, (m) => `${m} min`), [
    { id: 'sleep-10min', label: '10 min', pressed: false },
    { id: 'sleep-20min', label: '20 min', pressed: true },
    { id: 'sleep-30min', label: '30 min', pressed: false },
  ]);
  assert.deepEqual(durationItems(initialState(S), (m) => `${m}`), []);
});

test('shouldAnimate needs a visible tab, an on-screen hero and no reduced motion', () => {
  assert.equal(shouldAnimate({ hidden: false, intersecting: true, reducedMotion: false }), true);
  assert.equal(shouldAnimate({ hidden: true, intersecting: true, reducedMotion: false }), false);
  assert.equal(shouldAnimate({ hidden: false, intersecting: false, reducedMotion: false }), false);
  assert.equal(shouldAnimate({ hidden: false, intersecting: true, reducedMotion: true }), false);
});

test('shouldReseed ignores height-only changes and tiny width changes', () => {
  assert.equal(shouldReseed(0, 390), true);
  assert.equal(shouldReseed(390, 392), false);
  assert.equal(shouldReseed(390, 800), true);
});
