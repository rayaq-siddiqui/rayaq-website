(function (root) {
  'use strict';
  var defaults = { face: 'digital', hour24: false, interval: 15, fit: 'cover', fade: true };
  function settings(value) {
    value = value || {};
    return {
      face: value.face === 'analog' ? 'analog' : 'digital',
      hour24: value.hour24 === true,
      interval: [1, 5, 15, 30].indexOf(value.interval) >= 0 ? value.interval : 15,
      fit: value.fit === 'contain' ? 'contain' : 'cover',
      fade: value.fade !== false
    };
  }
  function time(date, hour24) {
    var h = date.getHours(), m = date.getMinutes();
    return {
      digits: (hour24 ? (h < 10 ? '0' : '') + h : String(h % 12 || 12)) + ':' + (m < 10 ? '0' : '') + m,
      period: hour24 ? '' : (h < 12 ? 'AM' : 'PM'),
      hourAngle: (h % 12) * 30 + m / 2,
      minuteAngle: m * 6
    };
  }
  function minuteDelay(now) { return 60000 - (now % 60000) + 25; }
  function fittedSize(width, height, limit) {
    var scale = Math.min(1, limit / Math.max(width, height));
    return { width: Math.max(1, Math.round(width * scale)), height: Math.max(1, Math.round(height * scale)) };
  }
  var api = { defaults: defaults, settings: settings, time: time, minuteDelay: minuteDelay, fittedSize: fittedSize };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; }
  else { root.StillCore = api; }
}(this));
