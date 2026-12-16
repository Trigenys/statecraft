// Adapted from govSim src/engine/director.ts at a5a63335d4139bb7d40875d5f81d044ddff75a4d (MIT; see LICENSE).
// Existing Statecraft kernel owns scheduling and execution. This module proposes calendar entries only.
import { draw } from './rng.ts';

export interface Archetype { id: string; realm: string; kind: string; version: string; duration: number }
export interface Pack { id: string; version: string; firstMin: number; firstMax: number; lastTurn: number; minCount: number; maxCount: number; archetypes: Archetype[] }
const realms = new Set('WT GT PD CA CL EP LG PA JA PF MM EE BM IP MO SO DT EC CN SP'.split(' '));
function check(ok: unknown, why: string): asserts ok { if (!ok) throw new Error(why); }
const integer = (x: number) => Number.isInteger(x) && x >= 0 && x <= 2147483647;
const key = (x: unknown) => typeof x === 'string' && /^[a-zA-Z0-9._-]{1,128}$/.test(x);
export function validate(pack: Pack) {
  check(pack && key(pack.id) && key(pack.version), 'invalid pack identity');
  check([pack.firstMin,pack.firstMax,pack.lastTurn,pack.minCount,pack.maxCount].every(integer), 'invalid bounds');
  check(pack.firstMin > 0 && pack.firstMin <= pack.firstMax && pack.firstMax <= pack.lastTurn &&
    pack.lastTurn - pack.firstMin <= 10000 && pack.minCount > 0 && pack.minCount <= pack.maxCount &&
    pack.maxCount <= pack.lastTurn-pack.firstMin+1, 'inconsistent calendar');
  check(Array.isArray(pack.archetypes) && pack.archetypes.length > 0 && pack.archetypes.length <= 1000, 'invalid catalog');
  check(pack.archetypes.every(a => key(a.id) && realms.has(a.realm) && key(a.kind) && key(a.version) &&
    integer(a.duration) && a.duration > 0 && pack.lastTurn+a.duration <= 2147483647), 'invalid archetype');
  check(new Set(pack.archetypes.map(a=>a.id)).size === pack.archetypes.length, 'duplicate archetype');
}
export function getExogenousSchedule(seed: number, pack: Pack): Map<number, string> {
  validate(pack); check(integer(seed), 'invalid seed');
  const archetypes = [...pack.archetypes].sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0);

  const firstTurn = Math.floor(
    pack.firstMin +
      draw(seed, 'events', 0, 'first_turn') *
        (pack.firstMax - pack.firstMin + 1),
  );

  const targetCount = Math.floor(
    pack.minCount +
      draw(seed, 'events', 0, 'target_count') *
        (pack.maxCount - pack.minCount + 1),
  );

  const activeTurns = new Set<number>([firstTurn]);

  const candidates: { turn: number; prio: number }[] = [];
  for (let t = pack.firstMin; t <= pack.lastTurn; t += 1) {
    if (t !== firstTurn) {
      candidates.push({ turn: t, prio: draw(seed, 'events', t, 'turn_prio') });
    }
  }
  candidates.sort((a, b) => (a.prio < b.prio ? -1 : a.prio > b.prio ? 1 : 0));

  for (const cand of candidates) {
    if (activeTurns.size >= targetCount) break;
    const t = cand.turn;
    const one = 1;
    const two = 1 + 1;
    if (activeTurns.has(t - one) && activeTurns.has(t - two)) continue;
    if (activeTurns.has(t - one) && activeTurns.has(t + one)) continue;
    if (activeTurns.has(t + one) && activeTurns.has(t + two)) continue;
    activeTurns.add(t);
  }

  const shuffled = archetypes.map((c, i) => ({
    id: c.id,
    prio: draw(seed, 'events', 0, `arch_${i}`),
  }))
    .sort((a, b) => (a.prio < b.prio ? -1 : a.prio > b.prio ? 1 : 0))
    .map((x) => x.id);

  const sortedTurns = Array.from(activeTurns).sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
  const schedule = new Map<number, string>();
  for (let i = 0; i < sortedTurns.length; i += 1) {
    const turn = sortedTurns[i];
    const arch = shuffled[i % shuffled.length];
    if (turn !== undefined && arch !== undefined) {
      schedule.set(turn, arch);
    }
  }
  return schedule;
}
export function calendar(seed: number, pack: Pack) {
  const schedule = getExogenousSchedule(seed,pack);
  const targetCount = Math.floor(pack.minCount + draw(seed,'events',0,'target_count')*(pack.maxCount-pack.minCount+1));
  // Original greedy algorithm can exhaust feasible turns; expose a shortfall, never silently hide it.
  const entries = [...schedule].map(([tick,id])=>{
    const a=pack.archetypes.find(x=>x.id===id)!;
    return { id: `${pack.id}:${pack.version}:${id}:${tick}`, tick, deadline: tick+a.duration,
      archetype:id, realm:a.realm, kind:a.kind, version:a.version };
  });
  return { pack:pack.id, version:pack.version, seed, targetCount, shortfall:targetCount-entries.length, entries };
}
export function dueEscalation(tick: number, deadline: number, resolved: boolean) {
  check(integer(tick) && integer(deadline) && typeof resolved==='boolean','invalid deadline');
  return !resolved && tick > deadline;
}
