(function (root) {
  'use strict';
  root.StillPhotos = function (settings, saveSettings) {
    function el(id) { return document.getElementById(id); }
    var input = el('photo-input'), message = el('photo-message'), list = el('photo-list');
    var layers = [el('photo-a'), el('photo-b')], visible = 0, shown = null, entries = [];
    var active = false, available = false, timer = null, fadeTimer = null, decodeTimer = null;
    var token = 0, loader = null, job = null, cancelResize = null;
    var interval = el('photo-interval'), fit = el('photo-fit'), fade = el('photo-fade');
    interval.value = String(settings.interval); fit.value = settings.fit; fade.checked = settings.fade;
    function tell(text) { message.textContent = text; }
    function settleFade() {
      clearTimeout(fadeTimer); fadeTimer = null;
      layers[1 - visible].style.backgroundImage = '';
      layers[1 - visible].style.opacity = '0';
    }
    function stop() {
      clearTimeout(timer); timer = null; clearTimeout(decodeTimer); decodeTimer = null;
      token += 1;
      if (loader) { loader.onload = null; loader.onerror = null; loader.src = ''; loader = null; }
      settleFade();
    }
    function schedule() {
      clearTimeout(timer); timer = null;
      if (active && available && entries.length > 1) {
        timer = setTimeout(function () { show(nextIndex(), 0); }, settings.interval * 60000);
      }
    }
    function indexOfShown() {
      var i;
      for (i = 0; i < entries.length; i += 1) { if (entries[i].id === shown) { return i; } }
      return -1;
    }
    function nextIndex() { return (indexOfShown() + 1) % entries.length; }
    function show(index, attempts) {
      var requestToken, entry;
      if (!active || !available || !entries.length) { return; }
      stop(); requestToken = token; entry = entries[index];
      if (entry.id === shown) { schedule(); return; }
      function failed() {
        if (requestToken !== token || !active) { return; }
        clearTimeout(decodeTimer);
        if (loader) { loader.onload = null; loader.onerror = null; loader.src = ''; loader = null; }
        tell('A saved photo could not be opened. You can remove it and select it again.');
        if (attempts + 1 < entries.length) { show((index + 1) % entries.length, attempts + 1); }
        else { schedule(); }
      }
      db.get(entry.id, function (error, data) {
        if (requestToken !== token || !active) { return; }
        if (error || !data) { failed(); return; }
        loader = new Image();
        loader.onerror = failed;
        loader.onload = function () {
          var previous = visible, next = 1 - visible;
          var reduced = root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches;
          var animate = settings.fade && !reduced && shown !== null;
          if (requestToken !== token || !active) { return; }
          clearTimeout(decodeTimer); decodeTimer = null;
          layers[next].style.webkitTransition = animate ? 'opacity 1.2s ease' : 'none';
          layers[next].style.transition = animate ? 'opacity 1.2s ease' : 'none';
          layers[previous].style.webkitTransition = animate ? 'opacity 1.2s ease' : 'none';
          layers[previous].style.transition = animate ? 'opacity 1.2s ease' : 'none';
          layers[next].style.backgroundImage = 'url("' + data + '")';
          layers[next].style.backgroundSize = settings.fit;
          // The layer is already laid out at zero opacity; only the brief fade animates.
          layers[next].style.opacity = '1'; layers[previous].style.opacity = '0';
          visible = next; shown = entry.id;
          el('photo-caption').textContent = 'A moment worth keeping.';
          loader.onload = null; loader.onerror = null; loader.src = ''; loader = null;
          if (animate) { fadeTimer = setTimeout(settleFade, 1300); } else { settleFade(); }
          schedule();
        };
        decodeTimer = setTimeout(failed, 10000);
        loader.src = data;
      });
    }
    function empty() {
      stop(); shown = null;
      layers[0].style.backgroundImage = ''; layers[1].style.backgroundImage = '';
      layers[0].style.opacity = '0'; layers[1].style.opacity = '0';
      el('photo-caption').textContent = 'Make yourself at home.';
    }
    function controls() {
      var buttons = list.getElementsByTagName('button'), i;
      input.disabled = !available || job !== null || entries.length >= 99;
      el('clear-photos').disabled = !available || job !== null || !entries.length;
      el('confirm-clear').disabled = !available || job !== null;
      for (i = 0; i < buttons.length; i += 1) { buttons[i].disabled = !available || job !== null; }
      el('stop-import').className = job ? 'secondary' : 'secondary hidden';
      el('photo-count').textContent = available ? entries.length + ' of 99 photos selected' : 'Photo storage unavailable';
    }
    function renderList() {
      var i;
      list.textContent = '';
      function row(entry) {
        var li = document.createElement('li'), label = document.createElement('span'), button = document.createElement('button');
        label.textContent = entry.name; button.textContent = 'Remove'; button.type = 'button'; button.className = 'secondary';
        button.setAttribute('aria-label', 'Remove ' + entry.name);
        button.onclick = function () {
          button.disabled = true;
          db.remove(entry.id, function (error) {
            if (error) { tell('Could not remove this copy. Please try again.'); button.disabled = false; return; }
            reload(function () { el('manage-photos').focus(); });
          });
        };
        li.appendChild(label); li.appendChild(button); list.appendChild(li);
      }
      for (i = 0; i < entries.length; i += 1) { row(entries[i]); }
      controls();
    }
    function reload(callback) {
      db.list(function (error, items) {
        if (error) { tell('Could not read saved photos. Reload to try again.'); if (callback) { callback(); } return; }
        entries = items; renderList();
        if (!entries.length) { empty(); }
        else if (indexOfShown() < 0) { show(0, 0); }
        else { schedule(); }
        if (callback) { callback(); }
      });
    }
    function completeImport(current, suffix) {
      if (job !== current) { return; }
      job = null; cancelResize = null; input.value = '';
      reload(function () {
        tell(current.added + ' added.' + (current.failed ? ' ' + current.failed + ' skipped.' : '') +
          (current.omitted ? ' ' + current.omitted + ' not selected because the limit is 99.' : '') +
          (suffix ? ' ' + suffix : '') + (current.lastError ? ' ' + current.lastError : ''));
        controls();
      });
    }
    function importNext() {
      var current = job, file, cancel, completed = false;
      if (!current || !active || current.busy) { return; }
      if (current.index >= current.files.length) { completeImport(current, 'Originals in Photos are unchanged.'); return; }
      file = current.files[current.index]; current.index += 1; current.busy = true;
      tell('Preparing photo ' + current.index + ' of ' + current.files.length + '…');
      cancel = root.StillImage.resize(file, function (error, photo) {
        completed = true; cancelResize = null;
        if (job !== current) { return; }
        if (current.stopped) { completeImport(current, 'Import stopped.'); return; }
        if (error) {
          current.failed += 1; current.lastError = error.message; current.busy = false;
          setTimeout(importNext, 0); return;
        }
        db.add(photo, function (storageError) {
          if (job !== current) { return; }
          current.busy = false;
          if (storageError) {
            current.lastError = storageError.message || 'Storage is full or unavailable. Remove some copies and try again.';
            completeImport(current, 'Existing photos have been kept.'); return;
          }
          current.added += 1;
          if (current.stopped) { completeImport(current, 'Import stopped.'); }
          else { setTimeout(importNext, 0); }
        });
      });
      if (!completed) { cancelResize = cancel; }
    }
    input.onchange = function () {
      var files = [], i, room = 99 - entries.length;
      if (!input.files || !input.files.length || job) { return; }
      for (i = 0; i < Math.min(input.files.length, room); i += 1) { files.push(input.files[i]); }
      job = {files: files, index: 0, added: 0, failed: 0, omitted: input.files.length - files.length, lastError: '', busy: false, stopped: false};
      controls(); importNext();
    };
    input.onfocus = function () { input.parentNode.className = 'file-button focused'; };
    input.onblur = function () { input.parentNode.className = 'file-button'; };
    el('stop-import').onclick = function () {
      if (!job) { return; }
      job.stopped = true;
      if (cancelResize) { cancelResize(); }
      else if (!job.busy) { completeImport(job, 'Import stopped.'); }
    };
    el('manage-photos').onclick = function () {
      var open = el('photo-library').className === 'hidden';
      el('photo-library').className = open ? '' : 'hidden';
      this.setAttribute('aria-expanded', String(open));
    };
    el('clear-photos').onclick = function () { el('clear-confirm').className = ''; el('cancel-clear').focus(); };
    el('cancel-clear').onclick = function () { el('clear-confirm').className = 'hidden'; el('clear-photos').focus(); };
    el('confirm-clear').onclick = function () {
      this.disabled = true;
      db.clear(function (error) {
        el('clear-confirm').className = 'hidden';
        if (error) { tell('Could not remove the copies. Please try again.'); controls(); return; }
        reload(function () { tell('Selected copies removed. Originals in Photos are unchanged.'); el('manage-photos').focus(); });
      });
    };
    interval.onchange = function () { settings.interval = Number(interval.value); saveSettings(); };
    fit.onchange = function () { settings.fit = fit.value; saveSettings(); };
    fade.onchange = function () { settings.fade = fade.checked; saveSettings(); };
    var db = root.StillStorage(function (error) {
      available = !error;
      if (error) { tell(error.message + ' The clock still works.'); controls(); return; }
      reload();
    }, function (text) { available = false; stop(); tell(text); controls(); });
    return {
      configure: function () {
        layers[0].style.backgroundSize = settings.fit; layers[1].style.backgroundSize = settings.fit;
        if (!settings.fade) { settleFade(); }
        schedule();
      },
      setActive: function (value) {
        if (active === value) { return; }
        active = value;
        if (!active) { stop(); }
        else { if (entries.length) { show(Math.max(0, indexOfShown()), 0); } importNext(); }
      }
    };
  };
}(this));
