(function (root) {
  'use strict';
  root.StillPhotos = function () {
    var interval = 15 * 60000, maxPhotos = 99;
    function el(id) { return document.getElementById(id); }
    var input = el('photo-input'), message = el('photo-message'), clear = el('clear-photos');
    var layers = [el('photo-a'), el('photo-b')], visible = 0, shown = null, entries = [];
    var active = false, available = false, timer = null, fadeTimer = null, decodeTimer = null;
    var urls = root.URL || root.webkitURL, layerUrls = ['', ''], loaderUrl = '';
    var token = 0, loader = null, job = null, db;
    function tell(text) { message.textContent = text; }
    function clearLayer(index) {
      layers[index].style.backgroundImage = ''; layers[index].style.opacity = '0';
      if (layerUrls[index]) { urls.revokeObjectURL(layerUrls[index]); layerUrls[index] = ''; }
    }
    function settleFade() { clearTimeout(fadeTimer); fadeTimer = null; clearLayer(1 - visible); }
    function dropLoader() {
      if (loader) { loader.onload = null; loader.onerror = null; loader.src = ''; loader = null; }
      if (loaderUrl) { urls.revokeObjectURL(loaderUrl); loaderUrl = ''; }
    }
    function stop() {
      clearTimeout(timer); timer = null; clearTimeout(decodeTimer); decodeTimer = null;
      token += 1; dropLoader();
      settleFade();
    }
    function indexOfShown() {
      var i;
      for (i = 0; i < entries.length; i += 1) { if (entries[i].id === shown) { return i; } }
      return -1;
    }
    function schedule() {
      clearTimeout(timer); timer = null;
      if (active && available && entries.length > 1) {
        timer = setTimeout(function () { show((indexOfShown() + 1) % entries.length, 0); }, interval);
      }
    }
    function show(index, attempts) {
      var requestToken, entry;
      if (!active || !available || !entries.length) { return; }
      stop(); requestToken = token; entry = entries[index];
      if (entry.id === shown) { schedule(); return; }
      function failed() {
        if (requestToken !== token || !active) { return; }
        clearTimeout(decodeTimer); dropLoader();
        tell('A saved photo could not be opened. Remove the photos and add them again.');
        if (attempts + 1 < entries.length) { show((index + 1) % entries.length, attempts + 1); }
        else { schedule(); }
      }
      db.get(entry.id, function (error, data) {
        if (requestToken !== token || !active) { return; }
        if (error || !data) { failed(); return; }
        loader = new Image();
        loader.onerror = failed;
        loader.onload = function () {
          var next = 1 - visible;
          var reduced = root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches;
          var animate = !reduced && shown !== null, i;
          if (requestToken !== token || !active) { return; }
          clearTimeout(decodeTimer); decodeTimer = null;
          for (i = 0; i < 2; i += 1) {
            layers[i].style.webkitTransition = animate ? 'opacity 1.2s ease' : 'none';
            layers[i].style.transition = animate ? 'opacity 1.2s ease' : 'none';
          }
          layers[next].style.backgroundImage = 'url("' + loaderUrl + '")';
          layerUrls[next] = loaderUrl; loaderUrl = '';
          // The layer is already laid out at zero opacity; only the brief fade animates.
          layers[next].style.opacity = '1'; layers[visible].style.opacity = '0';
          visible = next; shown = entry.id;
          dropLoader();
          if (animate) { fadeTimer = setTimeout(settleFade, 1300); } else { settleFade(); }
          schedule();
        };
        decodeTimer = setTimeout(failed, 10000);
        loaderUrl = urls.createObjectURL(new Blob([data], {type: 'image/jpeg'}));
        loader.src = loaderUrl;
      });
    }
    function controls() {
      input.disabled = !available || job !== null || entries.length >= maxPhotos;
      clear.disabled = !available || job !== null || !entries.length;
      el('photo-count').textContent = available ? entries.length + ' of ' + maxPhotos + ' photos' : 'Photo storage unavailable';
    }
    function reload(callback) {
      db.list(function (error, items) {
        if (error) { tell('Could not read saved photos. Close Still and open it again.'); }
        else {
          entries = items;
          if (!entries.length) { stop(); shown = null; clearLayer(0); clearLayer(1); }
          else if (indexOfShown() < 0) { show(0, 0); }
          else { schedule(); }
        }
        controls();
        if (callback) { callback(); }
      });
    }
    function completeImport() {
      var done = job;
      job = null; input.value = '';
      reload(function () {
        tell(done.added + ' added.' + (done.failed ? ' ' + done.failed + ' skipped.' : '') +
          (done.omitted ? ' ' + done.omitted + ' left out because the limit is ' + maxPhotos + '.' : '') +
          (done.lastError ? ' ' + done.lastError : ''));
      });
    }
    function importNext() {
      if (!job || !active || job.busy) { return; }
      if (job.index >= job.files.length) { completeImport(); return; }
      job.index += 1; job.busy = true;
      tell('Adding photo ' + job.index + ' of ' + job.files.length + '…');
      root.StillImage.resize(job.files[job.index - 1], function (error, photo) {
        if (error) {
          job.failed += 1; job.lastError = error.message; job.busy = false;
          setTimeout(importNext, 0); return;
        }
        db.add(photo, function (storageError) {
          job.busy = false;
          if (storageError) {
            job.lastError = storageError.message || 'This iPad has no room for more photos.';
            completeImport(); return;
          }
          job.added += 1;
          setTimeout(importNext, 0);
        });
      });
    }
    input.onchange = function () {
      var files = [], i, room = maxPhotos - entries.length;
      if (!input.files || !input.files.length || job) { return; }
      for (i = 0; i < Math.min(input.files.length, room); i += 1) { files.push(input.files[i]); }
      job = {files: files, index: 0, added: 0, failed: 0, omitted: input.files.length - files.length, lastError: '', busy: false};
      controls(); importNext();
    };
    input.onfocus = function () { input.parentNode.className = 'file-button focused'; };
    input.onblur = function () { input.parentNode.className = 'file-button'; };
    clear.onclick = function () {
      if (!root.confirm('Remove all photos from the clock? The originals in Photos stay.')) { return; }
      clear.disabled = true;
      db.clear(function (error) {
        if (error) { tell('Could not remove the photos. Please try again.'); controls(); return; }
        reload(function () { tell('Photos removed. The originals in Photos are unchanged.'); });
      });
    };
    db = root.StillStorage(function (error) {
      available = !error;
      if (error) { tell(error.message + ' The clock still works.'); controls(); return; }
      reload();
    }, function (text) { available = false; stop(); tell(text); controls(); });
    return {
      setActive: function (value) {
        if (active === value) { return; }
        active = value;
        if (!active) { stop(); return; }
        if (entries.length) { show(Math.max(0, indexOfShown()), 0); }
        importNext();
      }
    };
  };
}(this));
