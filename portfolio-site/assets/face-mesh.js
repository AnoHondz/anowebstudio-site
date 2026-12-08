/* Ano Content Studio brand mark: a particle-and-line facial mesh drawn on <canvas data-face-mesh>.
   Branding only. It is a procedural head shape and does not detect or recognise anyone. */
(() => {
  const canvases = [...document.querySelectorAll('canvas[data-face-mesh]')];
  if (!canvases.length) return;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const { sin, cos, exp, PI, max, min } = Math;
  const g = (x, s) => exp(-(x * x) / (2 * s * s));

  // Head built from profile tables: half-width W, front depth F and back depth B at each height y.
  const YS = [1.05, 0.97, 0.85, 0.6, 0.35, 0.2, 0.07, -0.1, -0.3, -0.5, -0.68, -0.82, -0.93, -1.08, -1.25];
  const W = [0, 0.4, 0.6, 0.75, 0.8, 0.8, 0.78, 0.74, 0.68, 0.6, 0.5, 0.44, 0.42, 0.43, 0.5];
  const F = [0, 0.42, 0.66, 0.86, 0.93, 0.96, 0.86, 0.9, 0.9, 0.88, 0.85, 0.66, 0.44, 0.42, 0.48];
  const B = [0, 0.55, 0.82, 1.0, 1.05, 1.03, 0.98, 0.9, 0.78, 0.62, 0.5, 0.44, 0.42, 0.44, 0.52];
  function lerp(tab, y) {
    for (let k = 0; k < YS.length - 1; k++) if (y <= YS[k] && y >= YS[k + 1]) {
      const f = (YS[k] - y) / (YS[k] - YS[k + 1]), e = (1 - cos(f * PI)) / 2;
      return tab[k] + (tab[k + 1] - tab[k]) * e;
    }
    return tab[tab.length - 1];
  }
  // u: around the vertical axis (0 = facing +z), v: crown (0) to neck (1)
  function point(u, v) {
    const y = YS[0] - v * (YS[0] - YS[YS.length - 1]);
    const w = lerp(W, y), cu = cos(u);
    let x = w * sin(u), z = cu * (cu > 0 ? lerp(F, y) : lerp(B, y));
    const front = max(0, cu) ** 2, ax = Math.abs(x);
    const nose = (y < 0.14 && y > -0.3 ? (y > -0.17 ? 0.05 + (0.14 - y) / 0.31 * 0.19 : 0.24 * (1 - (-0.17 - y) / 0.13)) : 0)
      * g(x, 0.1 + 0.05 * g(y + 0.24, 0.04));
    const eyes = -0.11 * g(y - 0.06, 0.06) * g(ax - 0.3, 0.1);
    const brow = 0.05 * g(y - 0.17, 0.04) * g(ax - 0.28, 0.18);
    const lips = (0.06 * g(y + 0.4, 0.035) + 0.05 * g(y + 0.52, 0.04) - 0.03 * g(y + 0.46, 0.012)) * g(x, 0.2);
    const chin = 0.05 * g(y + 0.7, 0.06) * g(x, 0.2);
    z += (nose + eyes + brow + lips + chin) * front;
    x += Math.sign(x) * 0.1 * g(Math.abs(u) - PI / 2, 0.14) * g(y - 0.02, 0.16);   // ears
    return [x, y, z];
  }

  const NU = 72, NV = 40;
  const grid = [];
  for (let j = 0; j <= NV; j++) {
    const row = [];
    for (let i = 0; i < NU; i++) row.push(point((i / NU) * 2 * PI - PI, j / NV));
    grid.push(row);
  }
  const dust = Array.from({ length: 70 }, () => [Math.random() * 2 - 1, Math.random() * 2 - 1, Math.random(), Math.random() * 2 * PI]);

  function setup(c) {
    const ctx = c.getContext('2d');
    let w = 0, h = 0, dpr = 1, raf = 0, visible = true, t0 = performance.now();
    const css = getComputedStyle(c);
    const hue = css.getPropertyValue('--mesh').trim() || '96, 196, 255';
    function size() {
      dpr = min(2, devicePixelRatio || 1);
      w = c.clientWidth; h = c.clientHeight;
      c.width = Math.round(w * dpr); c.height = Math.round(h * dpr);
    }
    function draw(now) {
      const t = (now - t0) / 1000;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);
      const yaw = -0.95 + sin(t * 0.3) * 0.35, pitch = 0.06 + sin(t * 0.23) * 0.04;
      const cy = cos(yaw), sy = sin(yaw), cp = cos(pitch), sp = sin(pitch);
      const s = min(w, h) * 0.36, ox = w * 0.5, oy = h * 0.46;
      const P = grid.map(row => row.map(([x, y, z]) => {
        const x1 = x * cy + z * sy, z1 = -x * sy + z * cy;
        const y1 = y * cp - z1 * sp, z2 = y * sp + z1 * cp;
        const f = 3.2 / (3.2 - z2);
        return [ox + x1 * s * f, oy - y1 * s * f, z2];
      }));
      ctx.lineWidth = max(0.6, s / 260);
      const line = (a, b) => {
        const d = (a[2] + b[2]) / 2;                 // -1 back .. +1 front
        const al = 0.035 + max(0, d + 0.1) ** 1.3 * 0.75;
        ctx.strokeStyle = `rgba(${hue},${al.toFixed(3)})`;
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      };
      for (let j = 0; j <= NV; j++) for (let i = 0; i < NU; i++) {
        const a = P[j][i];
        line(a, P[j][(i + 1) % NU]);
        if (j < NV) line(a, P[j + 1][i]);
      }
      // particles at the vertices, brighter on the near side, with a slow shimmer
      for (let j = 0; j <= NV; j++) for (let i = 0; i < NU; i++) {
        const [x, y, z] = P[j][i];
        if (z < -0.2) continue;
        const tw = 0.55 + 0.45 * sin(t * 2 + i * 0.7 + j * 1.3);
        ctx.fillStyle = `rgba(${hue},${(0.25 + z * 0.6 * tw).toFixed(3)})`;
        ctx.beginPath(); ctx.arc(x, y, max(0.8, s / 170) * (0.7 + z * 0.5), 0, 2 * PI); ctx.fill();
      }
      for (const d of dust) {
        const x = ox + (d[0] + sin(t * 0.1 + d[3]) * 0.05) * w * 0.5, y = oy + ((d[1] - t * 0.02 * d[2]) % 1.2) * h * 0.55;
        ctx.fillStyle = `rgba(${hue},${(0.15 + 0.35 * d[2] * (0.5 + 0.5 * sin(t + d[3]))).toFixed(3)})`;
        ctx.fillRect(x, y, 1.4, 1.4);
      }
      if (!reduce && visible) raf = requestAnimationFrame(draw);
    }
    size();
    new ResizeObserver(() => { size(); if (reduce || !visible) draw(performance.now()); }).observe(c);
    new IntersectionObserver(([e]) => {
      visible = e.isIntersecting;
      cancelAnimationFrame(raf);
      if (visible) raf = requestAnimationFrame(draw);
    }).observe(c);
    document.addEventListener('visibilitychange', () => { visible = !document.hidden; cancelAnimationFrame(raf); if (visible) raf = requestAnimationFrame(draw); });
    draw(performance.now());
  }
  canvases.forEach(setup);
})();
