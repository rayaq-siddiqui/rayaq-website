(function () {
  'use strict';
  var core = window.StillCore, saved = null, storeKey = 'still.settings.v1';
  try { saved = JSON.parse(localStorage.getItem(storeKey)); } catch (ignore) { /* Private browsing can deny storage. */ }
  var style = core.face(saved && saved.face), wrap = document.getElementById('settings-wrap');
  var panel = document.getElementById('settings'), opener = document.getElementById('open-settings');
  var choices = [document.getElementById('clock-digital'), document.getElementById('clock-analog')], page = document.documentElement;
  var photos = null, weather = window.StillWeather();
  var clock = window.StillClock(function () { return style; }, function (night) { if (photos) { photos.setNight(night); } });
  choices[style === 'analog' ? 1 : 0].checked = true;
  function close() {
    wrap.className = 'hidden'; document.getElementById('display').removeAttribute('aria-hidden');
    opener.focus();
  }
  // Focus outlines are for keyboards. After a tap one would stay on the clock all day.
  function touched() { page.className = 'touched'; }
  document.addEventListener('touchstart', touched, false);
  document.addEventListener('mousedown', touched, false);
  document.addEventListener('keydown', function () { page.className = ''; }, true);
  opener.onclick = function () {
    wrap.className = ''; document.getElementById('display').setAttribute('aria-hidden', 'true');
    document.getElementById('close-settings').focus();
  };
  document.getElementById('close-settings').onclick = close;
  document.getElementById('scrim').onclick = close;
  panel.onkeydown = function (event) {
    var nodes, visible = [], first, last, i;
    if (event.keyCode === 27) { close(); }
    if (event.keyCode !== 9) { return; }
    nodes = panel.querySelectorAll('button:not([disabled]), input:checked, input[type="file"]:not([disabled])');
    for (i = 0; i < nodes.length; i += 1) { if (nodes[i].getClientRects().length) { visible.push(nodes[i]); } }
    first = visible[0]; last = visible[visible.length - 1];
    if (event.shiftKey && document.activeElement === first) { last.focus(); event.preventDefault(); }
    else if (!event.shiftKey && document.activeElement === last) { first.focus(); event.preventDefault(); }
  };
  function choose() {
    style = core.face(this.value);
    try { localStorage.setItem(storeKey, JSON.stringify({ face: style })); }
    catch (error) { document.getElementById('settings-message').textContent = 'This choice cannot be saved here. It will reset when you reopen.'; }
    clock.refresh();
  }
  choices[0].onchange = choose; choices[1].onchange = choose;
  function activity(value) {
    clock.setActive(value); weather.setActive(value);
    if (photos) { photos.setActive(value); }
  }
  document.addEventListener('visibilitychange', function () { activity(!document.hidden); });
  window.addEventListener('pagehide', function () { activity(false); });
  window.addEventListener('pageshow', function () { activity(!document.hidden); });
  window.addEventListener('focus', function () { if (!document.hidden) { activity(true); } });
  window.addEventListener('resize', clock.refresh);
  activity(!document.hidden);
  function offlineStatus() {
    var cache = window.applicationCache, text;
    if (!cache) { text = 'This browser cannot save Still. Keep Wi-Fi available when reopening.'; }
    else if (cache.status === 1 || cache.status === 4) { text = 'Saved on this iPad. Still opens without Wi-Fi.'; }
    else if (cache.status === 2 || cache.status === 3) { text = 'Saving Still on this iPad… Keep Wi-Fi on.'; }
    else { text = 'Not saved on this iPad yet. Reopen Still with Wi-Fi on.'; }
    document.getElementById('offline-status').textContent = text;
  }
  if (window.applicationCache) {
    ['checking', 'downloading', 'cached', 'noupdate', 'updateready', 'obsolete', 'error'].forEach(function (name) {
      window.applicationCache.addEventListener(name, offlineStatus, false);
    });
  }
  offlineStatus();
  photos = window.StillPhotos(); photos.setActive(!document.hidden);
}());
