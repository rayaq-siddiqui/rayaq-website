(function (root) {
  'use strict';
  root.StillClock = function (getFace, onNight) {
    var timer = null, active = false, lastDate = '', fitted = '';
    var digital = document.getElementById('digital'), analog = document.getElementById('analog');
    var ticks = document.getElementById('ticks'), i, tick;
    // Twelve bold marks and no minute dots: thin ones blur on this screen and vanish across a room.
    for (i = 0; i < 12; i += 1) {
      tick = document.createElementNS('http://www.w3.org/2000/svg', 'line');
      tick.setAttribute('x1', '200'); tick.setAttribute('x2', '200');
      tick.setAttribute('y1', '22'); tick.setAttribute('y2', i % 3 === 0 ? '46' : '34');
      tick.setAttribute('class', i === 0 ? 'top' : '');
      tick.setAttribute('stroke-width', i % 3 === 0 ? '9' : '5');
      tick.setAttribute('transform', 'rotate(' + i * 30 + ' 200 200)');
      ticks.appendChild(tick);
    }
    // Fit once per hour length and screen size, against wide digits so the size holds from minute to minute.
    function fit(hourLength) {
      var key = hourLength + ' ' + window.innerWidth + ' ' + window.innerHeight, digits, hours, minutes, size;
      if (key === fitted) { return; }
      digits = document.getElementById('digits');
      hours = document.getElementById('hours'); minutes = document.getElementById('minutes');
      hours.textContent = hourLength > 1 ? '00' : '0'; minutes.textContent = '00';
      digits.style.fontSize = '100px';
      size = 97 * digital.clientWidth / digits.getBoundingClientRect().width;
      digits.style.fontSize = Math.floor(Math.min(size, window.innerHeight * 0.56)) + 'px';
      fitted = key;
    }
    function draw() {
      var face = getFace(), now = new Date(), t = root.StillCore.time(now);
      var label = t.digits + ' ' + t.period, parts = t.digits.split(':'), date = root.StillCore.day(now);
      document.getElementById('display').className = face + (root.StillCore.night(now) ? ' night' : '');
      digital.className = face === 'digital' ? '' : 'hidden';
      analog.setAttribute('class', face === 'analog' ? '' : 'hidden');
      if (face === 'digital') {
        fit(parts[0].length);
        document.getElementById('hours').textContent = parts[0];
        document.getElementById('minutes').textContent = parts[1];
        document.getElementById('period').textContent = t.period;
        digital.setAttribute('aria-label', label);
      } else {
        document.getElementById('hour-hand').setAttribute('transform', 'rotate(' + t.hourAngle + ' 200 200)');
        document.getElementById('minute-hand').setAttribute('transform', 'rotate(' + t.minuteAngle + ' 200 200)');
        analog.setAttribute('aria-label', label);
      }
      if (date !== lastDate) { document.getElementById('date').textContent = date; lastDate = date; }
      onNight(root.StillCore.night(now));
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
