/* Nieve de Navidad en la portada. Se apaga sola: último día, el 6 de enero de 2027 (Reyes).
   No tapa clics, se para con la pestaña oculta y no sale si el dispositivo pide menos movimiento.
   Para quitarla antes: borrar la línea <script src="nieve.js"> de index.html. */
(function () {
  if (Date.now() >= new Date(2027, 0, 7).getTime()) return;
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  var CLAVE = 'dx-sin-nieve', guardado = null;
  try { guardado = localStorage.getItem(CLAVE); } catch (e) {}

  var c = document.createElement('canvas'), x = c.getContext('2d');
  c.setAttribute('aria-hidden', 'true');
  c.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:10000';
  var b = document.createElement('button');
  b.type = 'button';
  b.textContent = '❄';
  b.style.cssText = 'position:fixed;left:12px;bottom:12px;z-index:501;width:40px;height:40px;border-radius:50%;border:1px solid #C9A24B;background:#0D2C54;color:#fff;font-size:19px;line-height:1;cursor:pointer;padding:0';

  var W, H, copos = [], raf = 0, antes = 0, activa = guardado !== '1';
  function copo(arriba) {
    var r = 1.4 + Math.random() * 2.8;
    return { x: Math.random() * W, y: arriba ? -8 : Math.random() * H, r: r, v: 14 + r * 9, f: Math.random() * 6.28, a: 8 + Math.random() * 16 };
  }
  function medir() {
    var d = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth; H = window.innerHeight;
    c.width = W * d; c.height = H * d; x.setTransform(d, 0, 0, d, 0, 0);
    var n = W < 700 ? 28 : 60;
    while (copos.length < n) copos.push(copo(false));
    copos.length = n;
  }
  function pinta(t) {
    var s = Math.min((t - antes) / 1000, 0.05); antes = t;
    x.clearRect(0, 0, W, H);
    for (var i = 0; i < copos.length; i++) {
      var p = copos[i];
      p.y += p.v * s; p.f += s * 0.9;
      if (p.y > H + 8) p = copos[i] = copo(true);
      x.beginPath();
      x.arc(p.x + Math.sin(p.f) * p.a, p.y, p.r, 0, 6.2832);
      x.fillStyle = 'rgba(255,255,255,.95)'; x.fill();
      x.lineWidth = 0.8; x.strokeStyle = 'rgba(62,111,176,.45)'; x.stroke();
    }
    raf = requestAnimationFrame(pinta);
  }
  function mueve() {
    cancelAnimationFrame(raf); raf = 0;
    if (activa && !document.hidden) { antes = performance.now(); raf = requestAnimationFrame(pinta); }
    else if (!activa) x.clearRect(0, 0, W, H);
  }
  function rotulo() {
    var en = document.documentElement.lang === 'en';
    b.title = activa ? (en ? 'Stop the snow' : 'Quitar la nieve') : (en ? 'Let it snow' : 'Poner la nieve');
    b.setAttribute('aria-label', b.title);
    b.style.opacity = activa ? '1' : '.55';
  }
  b.onclick = function () {
    activa = !activa;
    try { localStorage.setItem(CLAVE, activa ? '0' : '1'); } catch (e) {}
    rotulo(); mueve();
  };
  b.onmouseenter = b.onfocus = rotulo;
  function inicia() {
    document.body.appendChild(c); document.body.appendChild(b);
    medir(); rotulo(); mueve();
    window.addEventListener('resize', medir);
    document.addEventListener('visibilitychange', mueve);
  }
  if (document.body) inicia(); else document.addEventListener('DOMContentLoaded', inicia);
})();
