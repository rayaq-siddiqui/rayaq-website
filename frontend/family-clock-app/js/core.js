(function (root) {
  'use strict';
  function face(value) { return value === 'analog' ? 'analog' : 'digital'; }
  function time(date) {
    var h = date.getHours(), m = date.getMinutes();
    return {
      digits: (h % 12 || 12) + ':' + (m < 10 ? '0' : '') + m,
      period: h < 12 ? 'AM' : 'PM',
      hourAngle: (h % 12) * 30 + m / 2,
      minuteAngle: m * 6
    };
  }
  // Written out here because iOS 9 has no Intl and formats dates differently from current browsers.
  function day(date) {
    var days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
    var months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
      'October', 'November', 'December'];
    return days[date.getDay()] + ', ' + months[date.getMonth()] + ' ' + date.getDate();
  }
  function minuteDelay(now) { return 60000 - (now % 60000) + 25; }
  function fittedSize(width, height, limit) {
    var scale = Math.min(1, limit / Math.max(width, height));
    return { width: Math.max(1, Math.round(width * scale)), height: Math.max(1, Math.round(height * scale)) };
  }
  var api = { face: face, time: time, day: day, minuteDelay: minuteDelay, fittedSize: fittedSize };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; }
  else { root.StillCore = api; }
}(this));
