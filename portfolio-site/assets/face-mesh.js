/* Ano Content Studio product mark: a particle face with a triangulated mesh and a scanning sweep.
   Branding only, not face recognition. The geometry is a hand-built face height field (no model, no camera),
   triangulated once; each frame only rotates and draws it. Pauses off screen; one still frame with reduced motion. */
(function () {
  "use strict";
  var canvases = [].slice.call(document.querySelectorAll("canvas[data-face-mesh]"));
  if (!canvases.length) return;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var seed = 11;
  function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
  function smooth(u) { return u * u * (3 - 2 * u); }

  // face half-width by height (y up, face spans about -1.17..1.28)
  var WT = [[1.28, 0], [1.2, 0.4], [1.02, 0.66], [0.72, 0.77], [0.38, 0.79], [0.06, 0.79], [-0.24, 0.74],
            [-0.52, 0.63], [-0.78, 0.47], [-0.98, 0.29], [-1.1, 0.14], [-1.17, 0]];
  function W(y) {
    if (y >= WT[0][0]) return 0;
    for (var i = 1; i < WT.length; i++) {
      if (y >= WT[i][0]) { var a = WT[i - 1], b = WT[i], u = smooth((y - b[0]) / (a[0] - b[0])); return b[1] + (a[1] - b[1]) * u; }
    }
    return 0;
  }
  function G(x, y, cx, cy, sx, sy) { var dx = (x - cx) / sx, dy = (y - cy) / sy; return Math.exp(-(dx * dx + dy * dy)); }
  function G2(x, y, cx, cy, sx, sy) { return G(x, y, cx, cy, sx, sy) + G(x, y, -cx, cy, sx, sy); }
  function Z(x, y) {
    var w = W(y); if (w < 0.001) return 0;
    var r = Math.min(1, Math.abs(x) / w), z = 0.7 * Math.pow(Math.max(0, 1 - r * r), 0.55);
    if (y > 0.85) z *= 1 - (y - 0.85) * 0.8;                       // forehead slopes back
    if (y < 0.33 && y > -0.46) {                                    // nose ridge, rising to the tip
      var t = (0.33 - y) / 0.79, win = Math.sin(Math.PI * Math.min(1, t * 1.07));
      z += (0.05 + 0.46 * Math.pow(t, 1.6)) * win * Math.exp(-Math.pow(x / (0.055 + 0.08 * t), 2));
    }
    z += 0.09 * G(x, y, 0, -0.36, 0.1, 0.07) + 0.05 * G2(x, y, 0.12, -0.39, 0.06, 0.05);
    z += -0.18 * G2(x, y, 0.34, 0.18, 0.17, 0.1) + 0.05 * G2(x, y, 0.34, 0.17, 0.08, 0.05);   // sockets, eyes
    z += 0.06 * G2(x, y, 0.34, 0.37, 0.22, 0.06) + 0.06 * G2(x, y, 0.52, -0.07, 0.18, 0.16);  // brow, cheekbones
    z += -0.04 * G2(x, y, 0.3, -0.32, 0.15, 0.18);
    z += 0.07 * G(x, y, 0, -0.6, 0.19, 0.045) + 0.065 * G(x, y, 0, -0.72, 0.16, 0.05) - 0.035 * G(x, y, 0, -0.665, 0.21, 0.018);
    z += 0.07 * G(x, y, 0, -0.97, 0.2, 0.09) - 0.03 * G(x, y, 0, -0.85, 0.15, 0.04);
    return z;
  }

  // ---- points: face contours first (they keep the features readable), then a feature-weighted fill
  var P = [];   // [x, y, z, kind]  kind 0 fill, 1 outline, 2 feature line, 3 cranium/neck
  function add(x, y, k) { P.push([x, y, Z(x, y), k]); }
  var i, j, a, s;
  for (j = 0; j <= 30; j++) { var yy = 1.27 - (j / 30) * 2.43, ww = W(yy) * 0.995; add(ww, yy, 1); if (ww > 0.02) add(-ww, yy, 1); }
  for (s = -1; s <= 1; s += 2) {
    for (i = 0; i < 14; i++) { a = (i / 14) * Math.PI * 2; add(s * (0.34 + 0.12 * Math.cos(a)), 0.18 + 0.045 * Math.sin(a) * (1 - 0.25 * Math.cos(a) * s), 2); }
    for (i = 0; i < 9; i++) { a = (i / 9) * Math.PI * 2; add(s * (0.34 + 0.18 * Math.cos(a)), 0.18 + 0.085 * Math.sin(a), 2); }
    for (i = 0; i <= 6; i++) { var u = i / 6; add(s * (0.17 + 0.36 * u), 0.32 + 0.05 * Math.sin(Math.PI * u) - 0.02 * u, 2); }
    for (i = 0; i <= 5; i++) { a = Math.PI * (0.15 + 0.8 * i / 5); add(s * (0.1 + 0.06 * Math.cos(a)), -0.39 + 0.055 * Math.sin(a), 2); }
    add(s * 0.05, -0.44, 2);
  }
  for (i = 0; i <= 7; i++) add(0, 0.27 - i * 0.085, 2);
  for (i = 0; i < 18; i++) {
    a = (i / 18) * Math.PI * 2;
    var bow = Math.sin(a) > 0 ? 0.012 * Math.cos(6 * (a - Math.PI / 2)) : 0;
    add(0.2 * Math.cos(a), -0.665 + 0.085 * Math.sin(a) * (Math.sin(a) > 0 ? 0.85 : 1.1) + bow, 2);
  }
  for (i = 1; i < 8; i++) add(-0.19 + i * 0.0475, -0.665, 2);
  for (i = 0; i <= 6; i++) { a = Math.PI * (1.15 + 0.7 * i / 6); add(0.22 * Math.cos(a), -0.93 + 0.1 * Math.sin(a), 2); }
  function dens(x, y) {
    return 1 + 1.6 * (G2(x, y, 0.34, 0.2, 0.25, 0.16) + G(x, y, 0, -0.2, 0.16, 0.3) + G(x, y, 0, -0.66, 0.3, 0.14));
  }
  for (i = 0; i < 9000; i++) {
    var x = rnd() * 1.7 - 0.85, y = rnd() * 2.5 - 1.2;
    if (Math.abs(x) > W(y) * 0.93) continue;
    var md = 0.085 / Math.sqrt(dens(x, y)), ok = true;
    for (j = 0; j < P.length; j++) { var dx = P[j][0] - x, dy = P[j][1] - y; if (dx * dx + dy * dy < md * md) { ok = false; break; } }
    if (ok) add(x, y, 0);
  }
  var NF = P.length;

  // ---- Delaunay triangulation (Bowyer-Watson) of the frontal projection, done once
  function delaunay(pts) {
    var n = pts.length, V = pts.map(function (p) { return [p[0], p[1]]; });
    V.push([-30, -30], [30, -30], [0, 30]);
    var T = [[n, n + 1, n + 2]];
    function circ(t) {
      var A = V[t[0]], B = V[t[1]], C = V[t[2]], d = 2 * (A[0] * (B[1] - C[1]) + B[0] * (C[1] - A[1]) + C[0] * (A[1] - B[1]));
      var a2 = A[0] * A[0] + A[1] * A[1], b2 = B[0] * B[0] + B[1] * B[1], c2 = C[0] * C[0] + C[1] * C[1];
      var ux = (a2 * (B[1] - C[1]) + b2 * (C[1] - A[1]) + c2 * (A[1] - B[1])) / d, uy = (a2 * (C[0] - B[0]) + b2 * (A[0] - C[0]) + c2 * (B[0] - A[0])) / d;
      return [ux, uy, (A[0] - ux) * (A[0] - ux) + (A[1] - uy) * (A[1] - uy)];
    }
    var C = [circ(T[0])];
    for (var p = 0; p < n; p++) {
      var px = V[p][0], py = V[p][1], edges = [], keepT = [], keepC = [];
      for (var t = 0; t < T.length; t++) {
        var c = C[t];
        if ((px - c[0]) * (px - c[0]) + (py - c[1]) * (py - c[1]) < c[2]) edges.push([T[t][0], T[t][1]], [T[t][1], T[t][2]], [T[t][2], T[t][0]]);
        else { keepT.push(T[t]); keepC.push(c); }
      }
      for (var e = 0; e < edges.length; e++) {
        var shared = false;
        for (var f = 0; f < edges.length; f++) if (e !== f && edges[e][0] === edges[f][1] && edges[e][1] === edges[f][0]) { shared = true; break; }
        if (!shared) { var nt = [edges[e][0], edges[e][1], p]; keepT.push(nt); keepC.push(circ(nt)); }
      }
      T = keepT; C = keepC;
    }
    return T.filter(function (t) { return t[0] < n && t[1] < n && t[2] < n; });
  }
  var E = [], seen = {};
  function edge(a, b, k) { var key = a < b ? a + "_" + b : b + "_" + a; if (!seen[key]) { seen[key] = 1; E.push([a, b, k]); } }
  delaunay(P).forEach(function (t) {
    var A = P[t[0]], B = P[t[1]], Cc = P[t[2]], cy = (A[1] + B[1] + Cc[1]) / 3, cx = (A[0] + B[0] + Cc[0]) / 3;
    if (Math.abs(cx) > W(cy)) return;
    var L = Math.max(Math.hypot(A[0] - B[0], A[1] - B[1]), Math.hypot(B[0] - Cc[0], B[1] - Cc[1]), Math.hypot(Cc[0] - A[0], Cc[1] - A[1]));
    if (L > 0.36) return;
    edge(t[0], t[1], 0); edge(t[1], t[2], 0); edge(t[2], t[0], 0);
  });

  // ---- cranium shell and neck behind the mask, joined by nearest neighbours
  var NC = 230, golden = Math.PI * (3 - Math.sqrt(5));
  for (i = 0; i < NC; i++) {
    var yv = 1 - (i / (NC - 1)) * 2, rr = Math.sqrt(1 - yv * yv), th = golden * i;
    var px3 = Math.cos(th) * rr * 0.83, py3 = 0.2 + yv * 1.08, pz3 = -0.3 + Math.sin(th) * rr * 1.02;
    if (pz3 > -0.02 || py3 < -0.7) continue;
    P.push([px3, py3, pz3, 3]);
  }
  for (j = 0; j < 4; j++) for (i = 0; i < 12; i++) {
    a = (i / 12) * Math.PI * 2 + j * 0.26;
    var nz = -0.42 + Math.sin(a) * 0.4;
    if (nz > -0.05 && j < 1) continue;
    P.push([Math.cos(a) * 0.38, -0.95 - j * 0.24, nz, 3]);
  }
  function knn(idx, k, from, to) {
    var p = P[idx], best = [];
    for (var q = from; q < to; q++) {
      if (q === idx) continue;
      var d = (P[q][0] - p[0]) * (P[q][0] - p[0]) + (P[q][1] - p[1]) * (P[q][1] - p[1]) + (P[q][2] - p[2]) * (P[q][2] - p[2]);
      best.push([d, q]);
    }
    best.sort(function (m, n) { return m[0] - n[0]; });
    return best.slice(0, k).map(function (b) { return b[1]; });
  }
  for (i = NF; i < P.length; i++) knn(i, 3, NF, P.length).forEach(function (q) { edge(i, q, 1); });
  for (i = 0; i < NF; i++) if (P[i][3] === 1) knn(i, 1, NF, P.length).forEach(function (q) { edge(i, q, 1); });

  var dust = [];
  for (i = 0; i < 26; i++) dust.push([rnd() * 2.6 - 1.3, rnd() * 3 - 1.5, rnd() * 1.6 - 1, rnd() * 6.28]);

  // ---- drawing
  var Q = new Float32Array(P.length * 3);
  function fade(k) { var y = P[k][1]; return y < -0.9 ? Math.max(0, 1 + (y + 0.9) / 0.75) : 1; }
  function draw(cv, t) {
    var dpr = Math.min(2, window.devicePixelRatio || 1), w = cv.clientWidth, h = cv.clientHeight;
    if (!w || !h) return;
    if (cv.width !== Math.round(w * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    var c = cv.getContext("2d"), Wd = cv.width, Hd = cv.height, small = w < 90;
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, Wd, Hd);
    var S = Hd / 3.05, ox = Wd * 0.5, oy = Hd * 0.47;
    var yaw = -0.78 + Math.sin(t * 0.33) * 0.26, pitch = 0.06 + Math.sin(t * 0.23) * 0.05;
    var cy_ = Math.cos(yaw), sy_ = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    for (var k = 0; k < P.length; k++) {
      var x = P[k][0], y = P[k][1], z = P[k][2] + 0.32;
      var x1 = x * cy_ + z * sy_, z1 = -x * sy_ + z * cy_, y1 = y * cp - z1 * sp, z2 = y * sp + z1 * cp;
      Q[k * 3] = ox + x1 * S; Q[k * 3 + 1] = oy - y1 * S; Q[k * 3 + 2] = z2;
    }
    var g = c.createRadialGradient(ox, oy - S * 0.1, 0, ox, oy, S * 1.7);
    g.addColorStop(0, "rgba(40,140,255,.22)"); g.addColorStop(1, "rgba(40,140,255,0)");
    c.fillStyle = g; c.fillRect(0, 0, Wd, Hd);
    var cyc = 4.2, ph = (t % cyc) / cyc, scanY = reduce ? -1e9 : oy - S * 1.45 + ph * S * 2.9 * 1.15, band = S * (small ? 0.09 : 0.13), bscale = small ? 0.3 : 1;
    c.globalCompositeOperation = "lighter";
    c.lineCap = "round";
    var lw = Math.max(0.5, (small ? 0.55 : 0.8) * dpr);
    for (var e = 0; e < E.length; e++) {
      var A = E[e][0] * 3, B = E[e][1] * 3, depth = (Q[A + 2] + Q[B + 2]) * 0.5;
      var near = Math.max(0, Math.min(1, (depth + 0.9) / 1.9));
      var al = E[e][2] ? 0.05 + 0.14 * near : 0.07 + 0.5 * Math.pow(near, 1.4);
      var my = (Q[A + 1] + Q[B + 1]) * 0.5, boost = Math.exp(-Math.pow((my - scanY) / band, 2));
      boost *= bscale; al += boost * 0.55;
      if (P[E[e][0]][3] === 2 && P[E[e][1]][3] === 2) al += small ? 0.06 : 0.22;
      al *= fade(E[e][0]) * fade(E[e][1]);
      c.strokeStyle = "rgba(" + Math.round(70 + 120 * boost) + "," + Math.round(170 + 70 * near + 15 * boost) + ",255," + Math.min(1, al).toFixed(3) + ")";
      c.lineWidth = lw;
      c.beginPath(); c.moveTo(Q[A], Q[A + 1]); c.lineTo(Q[B], Q[B + 1]); c.stroke();
    }
    for (k = 0; k < P.length; k++) {
      var d = Q[k * 3 + 2], nr = Math.max(0, Math.min(1, (d + 0.9) / 1.9)), bst = bscale * Math.exp(-Math.pow((Q[k * 3 + 1] - scanY) / band, 2));
      var feat = P[k][3] === 2 ? 1 : 0, cran = P[k][3] === 3;
      var pa = (cran ? 0.18 : 0.35) * nr + 0.12 + feat * 0.25 + bst * 0.7;
      var rad = (small ? 0.55 : 0.85) * dpr * (0.7 + nr * 0.6 + feat * 0.3 + bst * 0.6);
      pa *= fade(k);
      c.fillStyle = "rgba(" + Math.round(140 + 115 * bst) + ",225,255," + Math.min(1, pa).toFixed(3) + ")";
      c.beginPath(); c.arc(Q[k * 3], Q[k * 3 + 1], rad, 0, 6.2832); c.fill();
      if (!small && (feat || bst > 0.5) && nr > 0.5) {
        c.fillStyle = "rgba(120,210,255," + (0.08 + bst * 0.12).toFixed(3) + ")";
        c.beginPath(); c.arc(Q[k * 3], Q[k * 3 + 1], rad * 3.2, 0, 6.2832); c.fill();
      }
    }
    if (!small) {
      for (k = 0; k < dust.length; k++) {
        var D = dust[k], dyv = ((D[1] + t * 0.05 + 1.5) % 3) - 1.5;
        c.fillStyle = "rgba(120,200,255," + (0.15 + 0.15 * Math.sin(t + D[3])).toFixed(3) + ")";
        c.beginPath(); c.arc(ox + D[0] * S, oy - dyv * S, 0.7 * dpr, 0, 6.2832); c.fill();
      }
    }
    if (!reduce && scanY > oy - S * 1.4 && scanY < oy + S * 1.35) {
      var lg = c.createLinearGradient(ox - S, 0, ox + S, 0);
      lg.addColorStop(0, "rgba(90,210,255,0)"); lg.addColorStop(0.5, "rgba(150,230,255,.55)"); lg.addColorStop(1, "rgba(90,210,255,0)");
      c.fillStyle = lg; c.fillRect(ox - S, scanY - 0.5 * dpr, 2 * S, Math.max(1, dpr));
    }
    c.globalCompositeOperation = "source-over";
  }

  var visible = new Set(), raf = 0, t0 = performance.now();
  function loop(now) {
    raf = 0;
    if (document.hidden || !visible.size) return;
    var t = (now - t0) / 1000;
    visible.forEach(function (cv) { draw(cv, t); });
    raf = requestAnimationFrame(loop);
  }
  function kick() { if (!raf && !reduce) raf = requestAnimationFrame(loop); }
  canvases.forEach(function (cv) { draw(cv, 2.2); });
  if (reduce) { window.addEventListener("resize", function () { canvases.forEach(function (cv) { draw(cv, 2.2); }); }); return; }
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) visible.add(en.target); else visible.delete(en.target); });
      kick();
    });
    canvases.forEach(function (cv) { io.observe(cv); });
  } else { canvases.forEach(function (cv) { visible.add(cv); }); kick(); }
  document.addEventListener("visibilitychange", kick);
})();
