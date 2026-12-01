/* Page helpers and drawn visuals, from the Vitals Bio site kit (vitalsbio.pages.dev). No libraries, no trackers, no cookies. */
(function () {
  "use strict";
  var root = document.documentElement;
  root.classList.remove("no-js");
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
  document.querySelectorAll(".menu-panel a").forEach(function (a) { a.addEventListener("click", function () { var d = a.closest("details"); if (d) d.open = false; }); });

  var items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }); }, { rootMargin: "0px 0px -8% 0px" });
    items.forEach(function (el) { io.observe(el); });
  } else items.forEach(function (el) { el.classList.add("in"); });

  /* Canvas helper: crisp at the screen's resolution, redrawn every frame while on screen. */
  function canvasLoop(cv, draw) {
    var x = cv.getContext("2d"), visible = true, drawn = false, t0 = performance.now();
    function size() { var d = Math.min(window.devicePixelRatio || 1, 2); cv.width = Math.round(cv.clientWidth * d); cv.height = Math.round(cv.clientHeight * d); drawn = false; if (reduce) frame(performance.now()); }
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; }).observe(cv);
    function frame(now) { if (visible || !drawn) { draw(x, cv.width, cv.height, (now - t0) / 1000); drawn = true; } if (!reduce) requestAnimationFrame(frame); }
    size(); window.addEventListener("resize", size);
    if ("ResizeObserver" in window) new ResizeObserver(function () { if (cv.width !== Math.round(cv.clientWidth * Math.min(window.devicePixelRatio || 1, 2))) size(); }).observe(cv);
    requestAnimationFrame(frame);
  }
  var lerp = function (a, b, t) { return a + (b - a) * t; };
  function mix(c1, c2, t) { return "rgb(" + [0, 1, 2].map(function (i) { return Math.round(lerp(c1[i], c2[i], t)); }).join(",") + ")"; }
  var STOPS = [[255, 159, 107], [255, 94, 138], [155, 107, 255], [39, 50, 214], [95, 200, 255]];
  function ramp(t) { t = Math.max(0, Math.min(.999, t)) * (STOPS.length - 1); var i = Math.floor(t); return mix(STOPS[i], STOPS[i + 1], t - i); }

  /* The hero silk: dozens of breathing waves, fanned out like a ribbon. Breath rate ~14 a minute. */
  document.querySelectorAll("canvas[data-silk]").forEach(function (cv) {
    canvasLoop(cv, function (x, W, H, t) {
      x.clearRect(0, 0, W, H);
      var N = 64, breath = 0.5 + 0.5 * Math.sin(t * 2 * Math.PI * (14 / 60));
      x.lineWidth = Math.max(1, W / 900);
      for (var k = 0; k < N; k++) {
        var f = k / (N - 1);
        x.strokeStyle = ramp(f); x.globalAlpha = 0.18 + 0.55 * Math.sin(Math.PI * f);
        x.beginPath();
        for (var i = 0; i <= 80; i++) {
          var u = i / 80;
          var px = lerp(W * 0.05, W * 1.02, u);
          var base = lerp(H * 0.98, H * 0.02, Math.pow(u, 0.9));
          var amp = H * (0.06 + 0.1 * f) * (0.75 + 0.25 * breath);
          var py = base + Math.sin(u * 5.2 + f * 2.4 + t * 0.35) * amp + (f - 0.5) * H * 0.42 * (1 - u * 0.6);
          i ? x.lineTo(px, py) : x.moveTo(px, py);
        }
        x.stroke();
      }
      x.globalAlpha = 1;
    });
  });

  /* Tiny live trace next to the hero ticker, and the number it reads. */
  document.querySelectorAll("canvas[data-trace]").forEach(function (cv) {
    var out = document.querySelector("[data-trace-out]");
    canvasLoop(cv, function (x, W, H, t) {
      x.clearRect(0, 0, W, H); x.strokeStyle = "#2732D6"; x.lineWidth = Math.max(1.4, W / 60); x.beginPath();
      for (var i = 0; i <= W; i += 2) { var tt = t - (W - i) / W * 5; var y = H / 2 - H * 0.36 * Math.sin(tt * 2 * Math.PI * 17 / 60) - H * 0.06 * Math.sin(tt * 2 * Math.PI * 1.2); i ? x.lineTo(i, y) : x.moveTo(i, y); }
      x.stroke();
    });
    if (out && !reduce) setInterval(function () { out.textContent = (16.6 + Math.random() * 1.1).toFixed(1); }, 1600);
  });

  /* The three packs, each with its own signal. */
  var SIG = {
    pets: function (t, u) { return Math.sin((t - u * 6) * 2 * Math.PI * 24 / 60) * 0.7; },
    people: function (t, u) { var p = (t - u * 6); return Math.sin(p * 2 * Math.PI * 15 / 60) * 0.6 + Math.sin(p * 2 * Math.PI * 1.1) * 0.12; },
    cattle: function (t, u) { var day = Math.floor((u * 14 + t * 0.15)) % 14; return (Math.sin(day * 1.7) * 0.5) * (day > 10 ? 1.6 : 1); }
  };
  document.querySelectorAll("canvas[data-signal]").forEach(function (cv) {
    var kind = cv.getAttribute("data-signal"), fn = SIG[kind];
    canvasLoop(cv, function (x, W, H, t) {
      x.clearRect(0, 0, W, H);
      x.fillStyle = "rgba(39,50,214,.07)"; x.fillRect(0, H * 0.32, W, H * 0.36);
      x.strokeStyle = kind === "cattle" ? "#E8743B" : "#2732D6"; x.lineWidth = Math.max(1.5, W / 220); x.beginPath();
      for (var i = 0; i <= W; i += 3) { var u = 1 - i / W; var y = H / 2 - fn(t, u) * H * 0.4; i ? x.lineTo(i, y) : x.moveTo(i, y); }
      x.stroke();
    });
  });

  /* The terms section: lines bursting up from one point, like a pulse. */
  document.querySelectorAll("canvas[data-burst]").forEach(function (cv) {
    canvasLoop(cv, function (x, W, H, t) {
      x.clearRect(0, 0, W, H);
      var cx = W / 2, cy = H * 1.02, N = 120, pulse = 0.5 + 0.5 * Math.sin(t * 2 * Math.PI * (60 / 60));
      for (var k = 0; k < N; k++) {
        var a = Math.PI * (0.08 + 0.84 * k / (N - 1)), len = H * (0.55 + 0.4 * Math.abs(Math.sin(k * 12.9898))) * (0.92 + 0.08 * pulse);
        var ex = cx + Math.cos(a) * len * 1.6, ey = cy - Math.sin(a) * len;
        var g = x.createLinearGradient(cx, cy, ex, ey); g.addColorStop(0, "rgba(255,159,107,.9)"); g.addColorStop(1, "rgba(39,50,214,0)");
        x.strokeStyle = g; x.lineWidth = Math.max(1, W / 1400); x.beginPath(); x.moveTo(cx, cy); x.lineTo(ex, ey); x.stroke();
        x.fillStyle = "rgba(39,50,214,.75)"; x.beginPath(); x.arc(cx + (ex - cx) * 0.82, cy + (ey - cy) * 0.82, Math.max(1.2, W / 900), 0, 7); x.fill();
      }
    });
  });

  /* Developer section: slow wave lines along the bottom. */
  document.querySelectorAll("canvas[data-waves]").forEach(function (cv) {
    canvasLoop(cv, function (x, W, H, t) {
      x.clearRect(0, 0, W, H); var N = 40; x.lineWidth = Math.max(1, W / 1600);
      for (var k = 0; k < N; k++) {
        var f = k / (N - 1); x.strokeStyle = ramp(0.35 + f * 0.6); x.globalAlpha = 0.12 + 0.4 * Math.sin(Math.PI * f); x.beginPath();
        for (var i = 0; i <= 120; i++) { var u = i / 120; var y = H * 0.7 - Math.sin(u * 7 + f * 1.8 + t * 0.4) * H * (0.12 + 0.18 * f) * Math.sin(Math.PI * u); i ? x.lineTo(u * W, y) : x.moveTo(0, y); }
        x.stroke();
      }
      x.globalAlpha = 1;
    });
  });

  /* Vitals Life: the same signs of being unwell in different animals (drawn, not real data). */
  document.querySelectorAll("canvas[data-drop]").forEach(function (cv) {
    var rate = parseFloat(cv.getAttribute("data-drop")) || 1;
    canvasLoop(cv, function (x, W, H, t) {
      x.clearRect(0, 0, W, H); x.lineWidth = Math.max(1.4, W / 200);
      var split = W * 0.58;
      x.strokeStyle = "rgba(169,176,255,.18)"; x.beginPath(); x.moveTo(split, 0); x.lineTo(split, H); x.stroke();
      for (var pass = 0; pass < 2; pass++) {
        x.strokeStyle = pass ? "#FFB27A" : "#A9B0FF"; x.beginPath(); var started = false;
        for (var i = pass ? Math.floor(split) : 0; i <= (pass ? W : split); i += 2) {
          var u = i / W, amp = u < 0.58 ? 0.36 : 0.36 - (u - 0.58) * 0.55;
          var y = H / 2 - Math.sin(u * 40 * rate + t * 0.9) * H * amp * (0.8 + 0.2 * Math.sin(u * 7 + rate));
          started ? x.lineTo(i, y) : (x.moveTo(i, y), started = true);
        }
        x.stroke();
      }
    });
  });

  /* Vitals Life: a forecast with two futures (illustrative). */
  document.querySelectorAll("canvas[data-forecast]").forEach(function (cv) {
    canvasLoop(cv, function (x, W, H, t) {
      x.clearRect(0, 0, W, H);
      var now = W * 0.55, base = H * 0.32, lw = Math.max(1.6, W / 180);
      function hist(u) { return base + (u > 0.38 ? (u - 0.38) * H * 0.7 : 0) + Math.sin(u * 46) * H * 0.025; }
      x.fillStyle = "rgba(39,50,214,.07)"; x.fillRect(0, base - H * 0.08, W, H * 0.16);
      x.strokeStyle = "#DCE1E8"; x.lineWidth = 1; x.setLineDash([3, 4]); x.beginPath(); x.moveTo(now, 0); x.lineTo(now, H); x.stroke();
      x.setLineDash([]); x.strokeStyle = "#2732D6"; x.lineWidth = lw; x.beginPath();
      for (var i = 0; i <= now; i += 2) { var u = i / W * 0.55 / 0.55; var y = hist(i / W); i ? x.lineTo(i, y) : x.moveTo(i, y); } x.stroke();
      var y0 = hist(now / W), off = -t * 14;
      function branch(color, end) { x.strokeStyle = color; x.setLineDash([6, 5]); x.lineDashOffset = off; x.beginPath(); x.moveTo(now, y0);
        for (var i = now; i <= W; i += 3) { var v = (i - now) / (W - now); x.lineTo(i, y0 + (end - y0) * (1 - Math.pow(1 - v, 2))); } x.stroke(); }
      branch("#B0352B", H * 0.9); branch("#2E8B57", base + H * 0.04);
      x.setLineDash([]);
    });
  });

  /* Vitals Bio: the tracked-animal overlay. Each track is placed by hand on a stock photo: a box, an ID, a
   * quadruped skeleton fitted to the box, a state, and a ghost of where it is likely to be over the next seconds.
   * Illustrative: drawn by us to show the API's output, not produced by a trained model. */
  var LEG = { calm: "#7CD6A0", resting: "#A9B0FF", active: "#7FD3FF", alert: "#FFD27A", stressed: "#FFB27A", "in pain": "#FF8A7A", lame: "#FF8A7A", unwell: "#FF8A7A" };
  // front view: head at (hx, hy) inside the box, legs below the shoulders
  function front(b, tr, phase) {
    var hx = tr.hx || 0.5, hy = tr.hy || 0.18, sw = Math.sin(phase) * 0.01, P = {
      eyeL: [hx - 0.1, hy], eyeR: [hx + 0.1, hy], nose: [hx, hy + 0.2], chest: [0.5, 0.56], shL: [0.22, 0.5], shR: [0.78, 0.5],
      kL: [0.25, 0.76 + sw], hL: [0.26, 0.98], kR: [0.75, 0.76 - sw], hR: [0.74, 0.98] };
    var out = {}; for (var k in P) out[k] = [b.x + b.w * P[k][0], b.y + b.h * P[k][1]]; return out;
  }
  var FBONES = [["eyeL", "eyeR"], ["eyeL", "nose"], ["eyeR", "nose"], ["nose", "chest"], ["chest", "shL"], ["chest", "shR"], ["shL", "kL"], ["kL", "hL"], ["shR", "kR"], ["kR", "hR"]];
  function skeleton(b, dir, phase) {
    // keypoints as fractions of the box, facing right; mirrored when dir < 0
    var sw = Math.sin(phase) * 0.035, P = {
      nose: [0.97, 0.30], head: [0.86, 0.22], withers: [0.70, 0.18], back: [0.45, 0.20], hip: [0.20, 0.20], tail: [0.05, 0.28],
      fs: [0.70, 0.45], fk: [0.72 + sw, 0.70], fh: [0.70 + sw * 2, 0.97], fs2: [0.64, 0.45], fk2: [0.62 - sw, 0.70], fh2: [0.60 - sw * 2, 0.97],
      hs: [0.22, 0.45], hk: [0.18 - sw, 0.70], hh: [0.20 - sw * 2, 0.97], hs2: [0.28, 0.45], hk2: [0.30 + sw, 0.70], hh2: [0.32 + sw * 2, 0.97]
    };
    var out = {};
    for (var k in P) out[k] = [b.x + b.w * (dir < 0 ? 1 - P[k][0] : P[k][0]), b.y + b.h * P[k][1]];
    return out;
  }
  var BONES = [["nose", "head"], ["head", "withers"], ["withers", "back"], ["back", "hip"], ["hip", "tail"], ["withers", "fs"], ["fs", "fk"], ["fk", "fh"],
    ["withers", "fs2"], ["fs2", "fk2"], ["fk2", "fh2"], ["hip", "hs"], ["hs", "hk"], ["hk", "hh"], ["hip", "hs2"], ["hs2", "hk2"], ["hk2", "hh2"]];
  document.querySelectorAll("[data-tracks]").forEach(function (wrap) {
    var cv = wrap.querySelector("canvas"), img = wrap.querySelector("img"), tracks;
    try { tracks = JSON.parse(wrap.getAttribute("data-tracks")); } catch (e) { return; }
    canvasLoop(cv, function (x, CW, CH, t) {
      x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, CW, CH);
      // map photo fractions onto the canvas, following object-fit: cover and object-position
      var u = CW / (cv.clientWidth || 1), iw = img.naturalWidth || CW, ih = img.naturalHeight || CH;
      var sc = Math.max(CW / iw, CH / ih), cs = getComputedStyle(img), pos = (cs.objectPosition || "50% 50%").split(" ");
      var px = parseFloat(pos[0]) / 100, py = parseFloat(pos[1] || pos[0]) / 100; if (isNaN(px)) px = .5; if (isNaN(py)) py = .5;
      var W = iw * sc, H = ih * sc; x.translate((CW - W) * px, (CH - H) * py);
      var cssW = cv.clientWidth, small = cssW < 560, font = Math.min(11.5, Math.max(9, cssW / 52)) * u;
      tracks.forEach(function (tr, n) {
        var col = LEG[tr.state] || "#A9B0FF";
        if (tr.view === "top") { // seen from a drone: a ring, a heading and where it is heading next
          var cx = tr.x * W, cy = tr.y * H, r = Math.max(5, tr.r * W);
          for (var g2 = 1; g2 <= 3; g2++) { x.globalAlpha = 0.5 / g2; x.strokeStyle = "#fff"; x.lineWidth = Math.max(1, 1.4 * u); x.setLineDash([3 * u, 3 * u]);
            x.beginPath(); x.arc(cx + tr.vx * g2 * W, cy + tr.vy * g2 * H, r, 0, 7); x.stroke(); }
          x.setLineDash([]); x.globalAlpha = 1; x.strokeStyle = col; x.lineWidth = Math.max(1.5, 2.2 * u);
          x.beginPath(); x.arc(cx, cy, r, 0, 7); x.stroke();
          x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + tr.vx * 3 * W, cy + tr.vy * 3 * H); x.stroke();
          if (tr.id) { var f2 = 11 * u; x.font = "500 " + f2 + "px Geist, system-ui, sans-serif"; var w2 = x.measureText(tr.id).width;
            x.fillStyle = "rgba(11,18,53,.82)"; x.fillRect(cx + r + 4, cy - f2, w2 + f2, f2 * 1.5); x.fillStyle = "#fff"; x.fillText(tr.id, cx + r + 4 + f2 / 2, cy + f2 * 0.15); }
          return;
        }
        var b = { x: tr.x * W, y: tr.y * H, w: tr.w * W, h: tr.h * H }, dir = tr.dir || 1;
        var phase = t * (tr.speed ? 5 : 0.6) + n;
        // ghost: where it is likely to be over the next few seconds
        if (tr.speed) for (var g = 3; g >= 1; g--) {
          var off = dir * tr.speed * g * W * (0.9 + 0.1 * Math.sin(t * 1.5));
          var gb = { x: b.x + off, y: b.y - tr.rise * g * H, w: b.w, h: b.h }, sk = skeleton(gb, dir, phase + g);
          x.globalAlpha = 0.16 / g + 0.06; x.strokeStyle = "#fff"; x.lineWidth = Math.max(1, 1.6 * u);
          x.setLineDash([4 * u, 4 * u]); x.strokeRect(gb.x, gb.y, gb.w, gb.h); x.setLineDash([]);
          x.beginPath(); BONES.forEach(function (bn) { x.moveTo(sk[bn[0]][0], sk[bn[0]][1]); x.lineTo(sk[bn[1]][0], sk[bn[1]][1]); }); x.stroke();
          x.globalAlpha = 0.75; x.fillStyle = "#fff"; x.font = "500 " + font * 0.85 + "px Geist, system-ui, sans-serif";
          if (g === 3) x.fillText("+" + g + "s", gb.x + gb.w / 2 - font, gb.y - font * 0.5);
        }
        x.globalAlpha = 1;
        if (tr.speed) { // predicted path
          x.strokeStyle = "rgba(255,255,255,.8)"; x.lineWidth = Math.max(1.2, 2 * u); x.setLineDash([2 * u, 6 * u]); x.lineDashOffset = -t * 20 * u;
          x.beginPath(); x.moveTo(b.x + b.w / 2, b.y + b.h); x.lineTo(b.x + b.w / 2 + dir * tr.speed * 3 * W, b.y + b.h - tr.rise * 3 * H); x.stroke(); x.setLineDash([]);
        }
        // box corners
        var c = Math.min(b.w, b.h) * 0.18; x.strokeStyle = "#fff"; x.lineWidth = Math.max(1.5, 2.2 * u);
        [[b.x, b.y, 1, 1], [b.x + b.w, b.y, -1, 1], [b.x, b.y + b.h, 1, -1], [b.x + b.w, b.y + b.h, -1, -1]].forEach(function (k) {
          x.beginPath(); x.moveTo(k[0] + k[2] * c, k[1]); x.lineTo(k[0], k[1]); x.lineTo(k[0], k[1] + k[3] * c); x.stroke(); });
        // skeleton
        if (tr.view !== "box") {
          var isF = tr.view === "front", sk = isF ? front(b, tr, phase) : skeleton(b, dir, phase), bones = isF ? FBONES : BONES;
          x.strokeStyle = col; x.lineWidth = Math.max(1.5, 2.4 * u);
          x.beginPath(); bones.forEach(function (bn) { x.moveTo(sk[bn[0]][0], sk[bn[0]][1]); x.lineTo(sk[bn[1]][0], sk[bn[1]][1]); }); x.stroke();
          x.fillStyle = "#fff"; for (var k in sk) { x.beginPath(); x.arc(sk[k][0], sk[k][1], Math.max(1.6, 2.6 * u), 0, 7); x.fill(); }
        }
        // label (on small screens only the key tracks, so labels don't pile up)
        if (small && !tr.key) return;
        var label = tr.id + "  " + tr.state, pad = font * 0.55; x.font = "500 " + font + "px Geist, system-ui, sans-serif";
        var tw = x.measureText(label).width, ly = Math.max(0, b.y - font * 1.9);
        x.fillStyle = "rgba(11,18,53,.82)"; x.beginPath(); x.roundRect ? x.roundRect(b.x, ly, tw + pad * 2 + font * 0.9, font * 1.6, font * 0.35) : x.rect(b.x, ly, tw + pad * 2 + font * 0.9, font * 1.6); x.fill();
        x.fillStyle = col; x.beginPath(); x.arc(b.x + pad + font * 0.3, ly + font * 0.8, font * 0.28, 0, 7); x.fill();
        x.fillStyle = "#fff"; x.fillText(label, b.x + pad + font * 0.9, ly + font * 1.15);
      });
    });
  });

})();
