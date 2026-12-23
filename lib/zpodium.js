/* Winners' stage of the older games (SNOW, BRIDGE, PAINT): the same painted podium as in the zcore games, with the real
   3D players of the match on it.
   ZPOD.open(order, p => text)              when the results show; order = players, winner first
   if (ZPOD.run(live, ctx, gc, t, dt, W, H, DPR, draw)) return;   first thing in every frame; live = the match is over and on screen
   draw([{p, k, x, y, h}])                  paints the players into gc: k = place 0..2, feet at x, y (CSS px), h = height in px
   ZPOD.cam(x, y, s, W, H, up)              flat camera matrix: world units * s px, feet at x, y; up = how much depth leans upwards */
(function () { 'use strict';
  // picture, its size, then foot x, foot y, plate y of 1st, 2nd, 3rd, then the floor line (same numbers as STG in zcore.js)
  var S = {w: ['a/2f06fe94e217.webp', 1000, 661, [[499, 356, 424], [349, 413, 462], [650, 413, 462]], 490], p: ['a/c15af2dd4841.webp', 525, 798, [[262, 467, 532], [105, 530, 574], [420, 530, 574]], 625]};
  var ps = null, on = false, tags = [], conf = [], T = 0, C = ['#ff4fae', '#36d6ff', '#ffd23f', '#7dff5a'];
  var css = document.createElement('style'); css.textContent =
    '#res.stage{background:linear-gradient(rgba(20,6,48,.5),transparent 24%,transparent calc(var(--fl,70vh) - 10px),rgba(20,6,44,.82) calc(var(--fl,70vh) + 40px),#170833)!important;justify-content:flex-start;gap:8px}' +
    '#res.stage h2,#res.stage #rti{margin-bottom:auto!important}#res.stage #rti{width:min(56vw,300px,30vh)!important}#res.stage #rank{display:none}' +
    '#res.stage .pod{position:absolute;inset:0;margin:0;pointer-events:none;display:block}#res.stage .pod div{position:absolute;transform:translate(-50%,-50%)}#res.stage .pod b{font-size:clamp(20px,4.4vh,34px)!important;line-height:1}' +
    '#res.stage .pod span{margin-top:2px;border-radius:10px;padding:4px 10px;line-height:1.15;text-align:center;box-shadow:0 3px 0 rgba(0,0,0,.35);white-space:nowrap;color:#1a0d05}' +
    '@media (max-height:430px){#res.stage{flex-flow:row wrap;justify-content:center;align-content:space-between;gap:0 14px;padding-top:8px;padding-bottom:8px}#res.stage h2{flex:0 0 100%;font-size:26px;text-align:center}#res.stage #rti{margin:0 30% auto!important;width:110px!important}#res.stage .go{min-height:40px;padding:4px 22px;font-size:17px}#res.stage .pod b{display:none}#res.stage .pod span{font-size:12px;padding:2px 8px}}';
  document.head.appendChild(css);
  function off(gc) { on = false; ps = null; conf = []; if (gc) { gc.style.background = ''; gc._pod = 1 } var r = document.getElementById('res'); if (r) r.classList.remove('stage') }
  window.ZPOD = {
    open: function (order, txt) { ps = order.slice(0, 3).map(function (p) { return {i: p.i, id: p.id, hue: p.hue, col: p.col, name: p.name, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, r: 1, a: Math.PI / 2, sp: 0, steer: 0, wheel: 0, alive: true, src: p} }); on = true; T = 0; conf = [];
      var pod = document.getElementById('pod'); pod.innerHTML = order.slice(0, 3).map(function (p, k) { return '<div style="--c:' + p.col + '"><b>' + ['🥇', '🥈', '🥉'][k] + '</b><span>' + p.name + '<br>' + txt(p) + '</span></div>' }).join(''); tags = [].slice.call(pod.children); document.getElementById('res').classList.add('stage') },
    run: function (live, ctx, gc, t, dt, W, H, DPR, draw) { if (!on) return false; if (!live) { off(gc); return false } T += dt;
      var wide = W > H, g = S[wide ? 'w' : 'p'], s = wide ? Math.max(W / g[1], H / g[2]) : Math.max(W / 500, H * .62 / g[2]), low = H < 430, top = low ? 34 : Math.min(120, H * .15), ox = W / 2 - g[3][0][0] * s, oy = wide ? Math.max(H - g[2] * s, Math.min(0, H * (low ? .54 : .58) - g[3][0][1] * s)) : 0;
      var bg = 'url(' + g[0] + ') ' + ox.toFixed(1) + 'px ' + oy.toFixed(1) + 'px/' + (g[1] * s).toFixed(1) + 'px ' + (g[2] * s).toFixed(1) + 'px no-repeat #170833'; if (gc._bg !== bg || !gc.style.background) { gc._bg = bg; gc.style.background = bg }
      document.getElementById('res').style.setProperty('--fl', Math.round(Math.min(H, oy + g[4] * s)) + 'px');
      draw(ps.map(function (p, k) { var q = g[3][k], e = tags[k]; if (e) { e.style.left = ox + q[0] * s + 'px'; e.style.top = oy + q[2] * s + 'px' } return {p: p, k: k, x: ox + q[0] * s, y: oy + q[1] * s, h: Math.min((wide ? 232 : 214) * s, q[1] * s + oy - top) * (k ? .84 : low ? .84 : 1), w: s} }));
      ctx.setTransform(DPR, 0, 0, DPR, 0, 0); ctx.clearRect(0, 0, W, H); if (T < 14 && conf.length < 90 && Math.random() < dt * 16) conf.push({x: Math.random() * W, y: -12, v: H * (.14 + Math.random() * .14), a: Math.random() * 6, c: C[Math.random() * 4 | 0], s: H * .012 + 3});
      conf = conf.filter(function (f) { f.y += f.v * dt; f.x += Math.sin(T * 2 + f.a) * 20 * dt; ctx.save(); ctx.translate(f.x, f.y); ctx.rotate(f.a + T * 2.4); ctx.scale(1, Math.cos(T * 5 + f.a)); ctx.fillStyle = f.c; ctx.fillRect(-f.s / 2, -f.s / 3, f.s, f.s * .66); ctx.restore(); return f.y < H + 20 }); return true },
    cam: function (x, y, s, W, H, up) { return new Float32Array([2 * s / W, 0, 0, 0, 0, 2 * s / H, 0, 0, 0, -2 * s * (up || 0) / H, -.02, 0, 2 * x / W - 1, 1 - 2 * y / H, 0, 1]) }
  };
})();
