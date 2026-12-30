(function (root) {
  'use strict';
  root.StillClock = function (getSettings) {
    var timer = null, active = false, lastDate = '';
    var digital = document.getElementById('digital'), analog = document.getElementById('analog');
    var ticks = document.getElementById('ticks'), i, tick;
    for (i = 0; i < 60; i += 1) {
      tick = document.createElementNS('http://www.w3.org/2000/svg', 'line');
      tick.setAttribute('x1', '200'); tick.setAttribute('x2', '200');
      tick.setAttribute('y1', '20'); tick.setAttribute('y2', i % 5 === 0 ? '31' : '24');
      tick.setAttribute('stroke-opacity', i % 5 === 0 ? '.8' : '.3');
      tick.setAttribute('stroke-width', i % 5 === 0 ? '2' : '1');
      tick.setAttribute('transform', 'rotate(' + i * 6 + ' 200 200)');
      ticks.appendChild(tick);
    }
    function draw() {
      var s = getSettings(), now = new Date(), t = root.StillCore.time(now, s.hour24);
      var label = t.digits + ' ' + t.period, date = now.toLocaleDateString();
      digital.className = s.face === 'digital' ? '' : 'hidden';
      analog.setAttribute('class', s.face === 'analog' ? '' : 'hidden');
      if (s.face === 'digital') {
        document.getElementById('digits').textContent = t.digits;
        document.getElementById('period').textContent = t.period;
        digital.setAttribute('aria-label', label);
      } else {
        document.getElementById('hour-hand').setAttribute('transform', 'rotate(' + t.hourAngle + ' 200 200)');
        document.getElementById('minute-hand').setAttribute('transform', 'rotate(' + t.minuteAngle + ' 200 200)');
        analog.setAttribute('aria-label', label);
      }
      if (date !== lastDate) { document.getElementById('date').textContent = date; lastDate = date; }
    }
    function refresh() {
      clearTimeout(timer); timer = null;
      if (!active) { return; }
      draw();
      timer = setTimeout(refresh, root.StillCore.minuteDelay(Date.now()));
    }
    return { refresh: refresh, setActive: function (value) { active = value; refresh(); } };
  };
}(this));
