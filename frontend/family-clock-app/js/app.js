(function () {
  'use strict';
  var core = window.StillCore, saved = null, storeKey = 'still.settings.v1';
  try { saved = JSON.parse(localStorage.getItem(storeKey)); } catch (ignore) { /* Private browsing can deny storage. */ }
  var style = core.face(saved && saved.face), wrap = document.getElementById('settings-wrap');
  var panel = document.getElementById('settings'), opener = document.getElementById('open-settings');
  var face = document.getElementById('clock-style');
  var clock = window.StillClock(function () { return style; }), photos = null;
  face.value = style;
  function close(event) {
    wrap.className = 'hidden'; document.getElementById('display').removeAttribute('aria-hidden');
    // After a tap, keep focus but not its outline, which would stay on the clock all day.
    opener.className = event && event.detail ? 'tapped' : '';
    opener.focus();
  }
  opener.onblur = function () { opener.className = ''; };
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
    nodes = panel.querySelectorAll('button:not([disabled]), select:not([disabled]), input:not([disabled]), [tabindex="0"]');
    for (i = 0; i < nodes.length; i += 1) { if (nodes[i].getClientRects().length) { visible.push(nodes[i]); } }
    first = visible[0]; last = visible[visible.length - 1];
    if (event.shiftKey && document.activeElement === first) { last.focus(); event.preventDefault(); }
    else if (!event.shiftKey && document.activeElement === last) { first.focus(); event.preventDefault(); }
  };
  face.onchange = function () {
    style = core.face(face.value);
    try { localStorage.setItem(storeKey, JSON.stringify({ face: style })); }
    catch (error) { document.getElementById('settings-message').textContent = 'This choice cannot be saved here. It will reset when you reopen.'; }
    clock.refresh();
  };
  function activity(value) {
    clock.setActive(value);
    if (photos) { photos.setActive(value); }
  }
  document.addEventListener('visibilitychange', function () { activity(!document.hidden); });
  window.addEventListener('pagehide', function () { activity(false); });
  window.addEventListener('pageshow', function () { activity(!document.hidden); });
  window.addEventListener('focus', function () { if (!document.hidden) { activity(true); } });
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
