(function (root) {
  'use strict';
  // Sky, sun, far land, near land, ground. White stays readable on every colour except the sun.
  var palettes = [
    ['#c0694c', '#ffc27a', '#94504c', '#3f3f50', '#0f2430'], ['#bd5f5c', '#ffd3a0', '#8a4352', '#47304a', '#1f1a33'],
    ['#b0607e', '#ffd9c2', '#80466a', '#4a3158', '#221a38'], ['#7d6aa8', '#ffd0b0', '#5c4a88', '#3a3163', '#1a1838'],
    ['#4d62a0', '#f6e3b4', '#3a4a82', '#28345f', '#121a38'], ['#4380a8', '#fff0c2', '#326688', '#234864', '#102a3c'],
    ['#35807f', '#ffe2a0', '#296669', '#1d4a50', '#0e2c33'], ['#64825c', '#ffe6a8', '#48664c', '#30493d', '#152a26'],
    ['#9c7230', '#ffe3a0', '#76552c', '#4b3a2a', '#241f1c'], ['#34405f', '#f2efe2', '#29334f', '#1e2740', '#0e1424']
  ];
  var W = 1024, H = 768;
  function shape(d, fill) { return '<path d="' + d + '" fill="' + fill + '"/>'; }
  function box(x, y, w, h, fill, round) {
    return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (round || 0) + '" fill="' + fill + '"/>';
  }
  function disc(x, y, r, fill) { return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + fill + '"/>'; }
  // Scene n is always the same picture: n picks one of ten kinds and one of ten palettes.
  function svg(n) {
    var c = palettes[n % 10], kind = Math.floor(n / 10), seed = n * 7919 + 17, out, i, x, y, w, sunX, sunY, sunR;
    function pick(low, high) { seed = (seed * 16807 + 11) % 2147483647; return Math.round(low + (high - low) * seed / 2147483647); }
    // Land from one edge to the other; peaks are straight, hills are curved.
    function land(top, bottom, step, fill, curved) {
      var d = 'M-80 ' + H + 'V' + pick(top, bottom), at = -80, next, high = true, level;
      while (at < W + 80) {
        next = at + pick(step * 0.7, step * 1.3); level = high ? pick(top, (top + bottom) / 2) : pick((top + bottom) / 2, bottom);
        d += curved ? 'S' + Math.round((at + next) / 2) + ' ' + level + ' ' + next + ' ' + level : 'L' + next + ' ' + level;
        at = next; high = !high;
      }
      return shape(d + 'V' + H + 'Z', fill);
    }
    pick(0, 1); pick(0, 1);
    sunX = pick(330, 694); sunR = pick(64, 130); sunY = pick(110, 150);
    out = box(0, 0, W, H, c[0]);
    if (kind === 9) {
      for (i = 0; i < 34; i += 1) { out += disc(pick(0, W), pick(8, 190), pick(1, 3), c[1]); }
      sunR = pick(44, 62); sunY = pick(84, 110);
      out += disc(sunX, sunY, sunR, c[1]) + disc(sunX + Math.round(sunR * 0.45), sunY - Math.round(sunR * 0.2), Math.round(sunR * 0.86), c[0]);
      out += land(150, 270, 150, c[2]) + land(230, 330, 190, c[3], true);
    } else {
      out += disc(sunX, kind === 0 || kind === 6 ? 192 : sunY, sunR, c[1]);
    }
    if (kind === 0) {
      out += box(0, 192, W, H, c[4]);
      for (i = 0; i < 6; i += 1) { w = pick(60, 260); out += box(sunX - w / 2 + pick(-60, 60), 214 + i * 26, w, 5, c[3], 2); }
    } else if (kind === 1) {
      out += land(90, 230, 130, c[2]) + land(180, 290, 170, c[3]);
    } else if (kind === 2) {
      out += land(140, 210, 260, c[2], true) + land(190, 280, 320, c[3], true);
    } else if (kind === 3) {
      y = pick(150, 190);
      out += shape('M0 ' + (y + 60) + 'Q' + pick(180, 420) + ' ' + (y - 90) + ' ' + pick(560, 700) + ' ' + (y + 40) + 'T' + W + ' ' + y + 'V' + H + 'H0Z', c[2]);
      out += shape('M0 ' + (y + 20) + 'Q' + pick(240, 480) + ' ' + (y + 170) + ' ' + W + ' ' + (y + 60) + 'V' + H + 'H0Z', c[3]);
    } else if (kind === 4) {
      for (x = -20; x < W; x += w) { w = pick(44, 96); y = pick(90, 230); out += box(x, y, w + 1, H, c[2]); }
      for (x = -30; x < W; x += w) { w = pick(60, 130); y = pick(180, 290); out += box(x, y, w - 8, H, c[3]); }
    } else if (kind === 5) {
      out += land(150, 220, 280, c[2], true);
      for (x = -10; x < W + 30; x += pick(26, 58)) {
        y = pick(120, 230); w = pick(22, 40);
        out += shape('M' + x + ' ' + y + 'l' + w + ' ' + w * 5 + 'h' + -2 * w + 'Z', c[3]);
      }
    } else if (kind === 6) {
      out += box(0, 192, W, H, c[4]);
      for (i = 0; i < 3; i += 1) {
        x = pick(i * 340 - 60, i * 340 + 160); w = pick(170, 340);
        out += shape('M' + x + ' 206q' + Math.round(w * 0.35) + ' ' + -pick(70, 170) + ' ' + w + ' 0Z', c[i === 1 ? 3 : 2]);
      }
    } else if (kind === 7) {
      for (i = 0; i < 5; i += 1) {
        x = pick(-60, 820); y = pick(24, 170); w = pick(150, 300);
        out += box(x, y, w, 30, c[2], 15) + box(x + Math.round(w * 0.22), y - 20, Math.round(w * 0.45), 40, c[2], 20);
      }
      out += land(200, 270, 300, c[3], true);
    } else if (kind === 8) {
      out += land(190, 230, 300, c[2], true);
      for (x = pick(-60, 40); x < W; x += w + pick(50, 150)) {
        w = pick(130, 250); y = pick(100, 200);
        out += shape('M' + x + ' ' + H + 'L' + (x + 26) + ' ' + y + 'h' + (w - 52) + 'L' + (x + w) + ' ' + H + 'Z', c[3]);
      }
    }
    if (kind !== 0 && kind !== 6) { out += land(270, 330, 380, c[4], true); }
    return '<svg xmlns="http://www.w3.org/2000/svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '">' + out + '</svg>';
  }
  root.StillScenes = {count: 100, palettes: palettes, svg: svg};
  if (typeof module !== 'undefined' && module.exports) { module.exports = root.StillScenes; }
}(typeof window !== 'undefined' ? window : this));
