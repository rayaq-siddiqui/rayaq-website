(function () {
  'use strict';
  var core = window.StillCore, saved = null, storeKey = 'still.settings.v1';
  try { saved = JSON.parse(localStorage.getItem(storeKey)); } catch (ignore) { /* Private browsing can deny storage. */ }
  var settings = core.settings(saved), wrap = document.getElementById('settings-wrap');
  var panel = document.getElementById('settings'), opener = document.getElementById('open-settings');
  var face = document.getElementById('clock-style'), format = document.getElementById('hour-format');
  var clock = window.StillClock(function () { return settings; });
  var photoApp = null, pageActive = !document.hidden;
  face.value = settings.face; format.checked = settings.hour24;
  function save() {
    try { localStorage.setItem(storeKey, JSON.stringify(settings)); }
    catch (error) { document.getElementById('settings-message').textContent = 'Settings cannot be saved here. They will reset when you reopen.'; }
    clock.refresh();
    if (photoApp) { photoApp.configure(); }
  }
  function close() {
    wrap.className = 'hidden'; document.getElementById('display').removeAttribute('aria-hidden'); opener.focus();
  }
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
  face.onchange = function () { settings.face = face.value; save(); };
  format.onchange = function () { settings.hour24 = format.checked; save(); };
  function activity(value) {
    pageActive = value;
    clock.setActive(value);
    if (photoApp) { photoApp.setActive(value); }
  }
  document.addEventListener('visibilitychange', function () { activity(!document.hidden); });
  window.addEventListener('pagehide', function () { activity(false); });
  window.addEventListener('pageshow', function () { activity(!document.hidden); });
  window.addEventListener('focus', function () { if (!document.hidden) { activity(true); } });
  activity(pageActive);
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
  if (window.StillPhotos) { photoApp = window.StillPhotos(settings, save); photoApp.setActive(pageActive); }
}());
