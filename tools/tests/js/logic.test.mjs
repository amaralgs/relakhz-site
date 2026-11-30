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
