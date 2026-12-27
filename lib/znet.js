/* GAMEZERA online rooms: friends meet with a 5 letter code and play the same match.
   The site is static, so there is no server of our own:
   1. two public MQTT relays carry the first hello (everything on them is encrypted with a key made from the room code),
   2. the phones then talk directly to each other over WebRTC,
   3. if a network does not allow a direct line, the match goes on over the relay, a little slower.
   One player (the host) runs the match; lib/znplay.js, inside the game, keeps the others in step with it.
   window.GZNET is the whole interface; the room window itself is lib/zroom.js. */
(function () { 'use strict';
const VER = 4, MAX = 4, ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const RELAYS = window.GZ_RELAYS || ['wss://broker.hivemq.com:8884/mqtt', 'wss://broker.emqx.io:8084/mqtt'];
const ICE = {iceServers: [{urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478']}]};
const te = new TextEncoder(), td = new TextDecoder(), now = () => performance.now();
const rid = n => Array.from(crypto.getRandomValues(new Uint8Array(n)), b => ABC[b % ABC.length]).join('');

/* ---------- the smallest MQTT 3.1.1 client that does the job (QoS 0 only) ---------- */
const vlen = n => { const a = []; do { let b = n % 128; n = n >> 7; if (n) b |= 128; a.push(b) } while (n); return a };
const str = s => { const b = te.encode(s); return [b.length >> 8, b.length & 255, ...b] };
function packet(head, ...parts) { let n = 0; for (const p of parts) n += p.length; const h = [head, ...vlen(n)], u = new Uint8Array(h.length + n); u.set(h); let o = h.length; for (const p of parts) { u.set(p, o); o += p.length } return u }
class Relay {
  constructor(url, topic, got, state) { Object.assign(this, {url, topic, got, state, up: false, dead: false, wait: 800, buf: new Uint8Array(0)}); this.open() }
  open() { if (this.dead) return; let w; try { w = new WebSocket(this.url, 'mqtt') } catch (e) { return this.again() }
    this.w = w; w.binaryType = 'arraybuffer'; this.buf = new Uint8Array(0); const slow = setTimeout(() => { if (!this.up) w.close() }, 9000);
    w.onopen = () => w.send(packet(16, str('MQTT'), [4, 2, 0, 45], str('gz' + rid(14))));
    w.onmessage = e => { if (this.w === w) this.feed(new Uint8Array(e.data)) };
    w.onclose = () => { clearTimeout(slow); if (this.w !== w) return; clearInterval(this.ka); if (this.up) { this.up = false; this.state() } this.again() } }
  again() { if (this.dead) return; clearTimeout(this.rt); this.rt = setTimeout(() => this.open(), this.wait); this.wait = Math.min(15000, this.wait * 1.8) }
  feed(d) { if (this.buf.length) { const u = new Uint8Array(this.buf.length + d.length); u.set(this.buf); u.set(d, this.buf.length); d = u } let o = 0;
    for (;;) { let i = o + 1, n = 0, k = 0, b; do { if (i >= d.length) { this.buf = d.slice(o); return } b = d[i++]; n += (b & 127) << 7 * k++ } while (b & 128 && k < 4); if (i + n > d.length) { this.buf = d.slice(o); return }
      const type = d[o] >> 4, p = d.subarray(i, i + n); o = i + n;
      if (type === 2) { if (p[1]) { this.w.close(); return } this.w.send(packet(130, [0, 1], str(this.topic), [0])); this.ka = setInterval(() => { try { this.w.send(new Uint8Array([192, 0])) } catch (e) {} }, 25000) }
      else if (type === 9) { this.up = true; this.wait = 800; this.state() }
      else if (type === 3) { const tl = p[0] << 8 | p[1]; this.got(p.slice(2 + tl), this) } } }
  pub(topic, body) { if (this.up && this.w.readyState === 1) this.w.send(packet(48, str(topic), body)) }
  stop() { this.dead = true; clearInterval(this.ka); clearTimeout(this.rt); try { this.w.close() } catch (e) {} }
}

/* ---------- the room ---------- */
let R = null; const L = {};   // R: the open room, L: listeners by message kind
const fire = (k, ...a) => { for (const f of (L[k] || []).slice()) try { f(...a) } catch (e) { console.warn('net', k, e) } };
const hex = b => Array.from(new Uint8Array(b), x => x.toString(16).padStart(2, '0')).join('');
async function secrets(code) { const base = await crypto.subtle.importKey('raw', te.encode('gamezera:' + code), 'PBKDF2', false, ['deriveBits']), bits = await crypto.subtle.deriveBits({name: 'PBKDF2', hash: 'SHA-256', salt: te.encode('gz-room-' + VER), iterations: 60000}, base, 384);
  return {topic: 'gmzr/' + hex(bits.slice(32)), key: await crypto.subtle.importKey('raw', bits.slice(0, 32), 'AES-GCM', false, ['encrypt', 'decrypt'])} }
const seal = async (r, o) => { const iv = crypto.getRandomValues(new Uint8Array(12)), c = new Uint8Array(await crypto.subtle.encrypt({name: 'AES-GCM', iv}, r.key, te.encode(JSON.stringify(o)))), u = new Uint8Array(12 + c.length); u.set(iv); u.set(c, 12); return u };
const unseal = async (r, u) => JSON.parse(td.decode(await crypto.subtle.decrypt({name: 'AES-GCM', iv: u.subarray(0, 12)}, r.key, u.subarray(12))));

async function enter(code, host, me) {
  leave(true); const r = R = {code, host, id: rid(10), me, peers: new Map(), seq: 0, seen: new Map(), list: [], relays: [], st: 'connecting', t0: now(), game: null};
  try { Object.assign(r, await secrets(code)) } catch (e) { if (R === r) { R = null; fire('fail', 'crypto') } return }
  if (R !== r) return;
  // the host listens on the room's own topic, a guest on one of its own; both relays are used at once, the copy that comes second is dropped
  const mine = r.topic + '/' + (host ? 'host' : r.id);
  r.relays = RELAYS.map(u => new Relay(u, mine, (b, via) => unseal(r, b).then(m => { if (R === r) wire(r, m, via) }, () => {}), () => { if (R !== r) return; if (r.relays.some(x => x.up)) { if (host && r.st === 'connecting') { r.st = 'open'; roster(r) } } fire('state') }));
  r.iv = setInterval(() => beat(r), 500); if (host) r.list = [seatOf(r, r.id, me)]; fire('state') }
const word = v => String(v || '').slice(0, 24), lookOf = l => l && typeof l === 'object' ? {ch: word(l.ch), fit: word(l.fit), dance: word(l.dance), acc: (Array.isArray(l.acc) ? l.acc : []).slice(0, 8).map(word)} : null;
const seatOf = (r, id, m) => ({id, name: String(m && m.name || '').slice(0, 14) || 'Zera', look: lookOf(m && m.look)});
const newMe = (r, id, m) => { const i = r.list.findIndex(x => x.id === id); if (i >= 0) { r.list[i] = seatOf(r, id, m); roster(r) } };   // somebody changed clothes between two matches
function toRelay(r, id, m, fast) { const s = r.seq = r.seq + 1, to = r.topic + '/' + (id === 'host' ? 'host' : id), P = r.peers.get(id); seal(r, {...m, f: r.id, s}).then(b => { const up = r.relays.filter(x => x.up), one = fast && P && P.via && P.via.up ? [P.via] : fast ? up.slice(0, 1) : up; for (const x of one) x.pub(to, b) }) }
/* a message from a relay */
function wire(r, m, via) { const old = r.seen.get(m.f) || (r.seen.set(m.f, new Set()), r.seen.get(m.f)); if (old.has(m.s)) return; old.add(m.s); if (old.size > 400) for (const k of old) { old.delete(k); if (old.size <= 250) break }
  const pid = r.host ? m.f : 'host', P = r.peers.get(pid);
  if (r.host && m.k === '_hi') { let p = P; if (!p) { if (m.v !== VER) return toRelay(r, m.f, {k: '_no', why: 'ver'}); if (r.peers.size >= MAX - 1) return toRelay(r, m.f, {k: '_no', why: 'full'}); p = addPeer(r, m.f, via); p.info = seatOf(r, m.f, m.me); r.list.push(p.info); dial(r, p) } p.last = now(); p.via = p.via || via; toRelay(r, m.f, {k: '_in', list: r.list, game: r.game}); roster(r); return }
  if (!r.host && m.k === '_no') { const why = m.why; leave(true); fire('fail', why); return }
  if (!r.host && m.k === '_in' && r.st !== 'open') { r.st = 'open'; const p = P || addPeer(r, 'host', via); p.last = now(); r.list = m.list; r.game = m.game; fire('state'); fire('roster', r.list); return }
  if (!P) { if (r.host && m.k !== '_bye') toRelay(r, m.f, {k: '_no', why: 'gone'}); return } P.via = via; take(r, P, m) }
function addPeer(r, id, via) { const p = {id, via, last: now(), pc: null, r: null, s: null, rtt: 0, ice: []}; r.peers.set(id, p); return p }
/* a message from anywhere; the ones that start with _ are ours */
function take(r, P, m) { P.last = now(); switch (m.k) {
    case '_ping': send1(r, P, {k: '_pong', t: m.t}, true); return;
    case '_pong': { const d = now() - m.t; P.rtt = P.rtt ? P.rtt * .7 + d * .3 : d; return }
    case '_list': r.list = m.list; r.game = m.game; fire('roster', r.list); return;
    case '_me': if (r.host) newMe(r, P.id, m.me); return;
    case '_sdp': case '_ice': signal(r, P, m).catch(e => console.warn('rtc', e)); return;
    case '_bye': drop(r, P, 'bye'); return }
  fire(m.k, m, P.id) }
/* direct line: the host calls, the guest answers. "r" keeps order and never loses anything, "s" is for things that are old a moment later */
function wirePc(r, P) { if (P.pc) try { P.pc.close() } catch (e) {} const pc = P.pc = new RTCPeerConnection(ICE); P.r = P.s = null; P.ice = [];
  pc.onicecandidate = e => { if (e.candidate && P.pc === pc) toRelay(r, P.id, {k: '_ice', n: P.n, c: e.candidate.toJSON()}) };
  pc.onconnectionstatechange = () => { if (P.pc === pc && pc.connectionState === 'failed') { P.r = P.s = null; fire('state'); if (r.host) P.redial = now() + 8000 } }; return pc }
function line(P, ch) { ch.onmessage = e => { if (R && R.peers.get(P.id) === P) { let m; try { m = JSON.parse(e.data) } catch (x) { return } take(R, P, m) } }; const set = () => { P[ch.label] = ch; fire('state') }; if (ch.readyState === 'open') set(); else ch.onopen = set; ch.onclose = () => { if (P[ch.label] === ch) { P[ch.label] = null; fire('state') } } }
async function dial(r, P) { if (!window.RTCPeerConnection || window.GZ_NODIRECT) return; try { P.n = (P.n || 0) + 1; P.redial = 0; const pc = wirePc(r, P); line(P, pc.createDataChannel('r')); line(P, pc.createDataChannel('s', {ordered: false, maxRetransmits: 0})); await pc.setLocalDescription(await pc.createOffer()); toRelay(r, P.id, {k: '_sdp', n: P.n, d: pc.localDescription.toJSON()}) } catch (e) { console.warn('dial', e) } }
async function signal(r, P, m) { if (window.GZ_NODIRECT) return; if (m.k === '_sdp') { if (m.d.type === 'offer') { P.early = (P.early || []).filter(x => x.n === m.n); P.n = m.n; const pc = wirePc(r, P); pc.ondatachannel = e => line(P, e.channel); await pc.setRemoteDescription(m.d); P.ok = m.n; for (const x of P.early) await pc.addIceCandidate(x.c).catch(() => {}); P.early = []; await pc.setLocalDescription(await pc.createAnswer()); toRelay(r, P.id, {k: '_sdp', n: m.n, d: pc.localDescription.toJSON()}) } else if (m.n === P.n && P.pc) { await P.pc.setRemoteDescription(m.d); P.ok = m.n; for (const x of P.early || []) if (x.n === m.n) await P.pc.addIceCandidate(x.c).catch(() => {}); P.early = [] } }
  else if (P.ok === m.n && P.pc) await P.pc.addIceCandidate(m.c).catch(() => {}); else (P.early = P.early || []).push(m) }
function send1(r, P, m, fast) { const ch = fast ? (P.s || P.r) : P.r; if (ch && ch.readyState === 'open') { if (fast && ch.bufferedAmount > 60000) return; try { ch.send(JSON.stringify(m)); return } catch (e) {} } toRelay(r, P.id, m, fast) }
const roster = r => { for (const p of r.peers.values()) send1(r, p, {k: '_list', list: r.list, game: r.game}); fire('roster', r.list); fire('state') };
function drop(r, P, why) { r.peers.delete(P.id); try { if (P.pc) P.pc.close() } catch (e) {} if (r.host) { r.list = r.list.filter(x => x.id !== P.id); roster(r); fire('left', P.id, why) } else { leave(true); fire('fail', why === 'bye' ? 'closed' : 'lost') } }
/* twice a second: hello until somebody answers, pings, and goodbye to the silent */
function beat(r) { if (R !== r) return; const t = now(); r.n = (r.n || 0) + 1;
  if (!r.host && r.st !== 'open') { if (r.n % 3 === 1 && r.relays.some(x => x.up)) toRelay(r, 'host', {k: '_hi', v: VER, me: r.me}); if (t - r.t0 > 16000) { const up = r.relays.some(x => x.up); leave(true); fire('fail', up ? 'nobody' : 'net') } return }
  if (r.host && r.st === 'connecting' && t - r.t0 > 16000) { leave(true); fire('fail', 'net'); return }
  for (const p of [...r.peers.values()]) { if (r.n % 4 === 0) send1(r, p, {k: '_ping', t}, true); if (t - p.last > 20000) drop(r, p, 'lost'); else if (r.host && p.redial && t > p.redial) dial(r, p) } }
function leave(quiet) { const r = R; if (!r) return; for (const p of r.peers.values()) { send1(r, p, {k: '_bye'}); toRelay(r, p.id, {k: '_bye'}) } R = null; clearInterval(r.iv); setTimeout(() => { for (const p of r.peers.values()) try { if (p.pc) p.pc.close() } catch (e) {} for (const x of r.relays) x.stop() }, 600); if (!quiet) fire('state') }
addEventListener('pagehide', e => { if (!e.persisted) leave(true) });

const clean = c => String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 5);
window.GZNET = {MAX, clean, on(k, f) { (L[k] = L[k] || []).push(f); return () => { L[k] = L[k].filter(x => x !== f) } },
  create: me => { const c = rid(5); enter(c, true, me); return c }, join: (c, me) => enter(clean(c), false, me), leave: () => leave(),
  get room() { return R && {code: R.code, host: R.host, open: R.st === 'open', me: R.id, list: R.list, game: R.game} },
  setMe(m) { const r = R; if (!r || JSON.stringify(m) === JSON.stringify(r.me)) return; r.me = m; if (r.host) newMe(r, r.id, m); else if (r.st === 'open') for (const p of r.peers.values()) send1(r, p, {k: '_me', me: m}) },
  /* how good is the line: ping in ms, and whether every line is direct */
  get line() { if (!R || !R.peers.size) return null; const a = [...R.peers.values()]; return {rtt: Math.round(Math.max(...a.map(p => p.rtt))), direct: a.every(p => p.r)} },
  setGame(g) { if (R && R.host) { R.game = g; roster(R) } },
  /* host: to everybody or to one guest; guest: always to the host */
  send(m, fast, to) { if (!R) return; for (const p of R.peers.values()) if (!to || p.id === to) send1(R, p, m, fast) } };
})();
