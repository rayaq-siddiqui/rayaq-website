(function (root) {
  'use strict';
  root.StillStorage = function (ready, unavailable) {
    var db = null, settled = false, request, timeout;
    var maxPhotos = 99, maxBytes = 32 * 1024 * 1024;
    function finish(error) {
      if (settled) { return; }
      settled = true; clearTimeout(timeout); ready(error);
    }
    function transaction(stores, mode, action, callback) {
      var tx, result, customError = null, called = false;
      function respond(error, value) {
        if (called) { return; }
        called = true; callback(error, value);
      }
      if (!db) { callback(new Error('Photo storage is unavailable.')); return; }
      try {
        tx = db.transaction(stores, mode);
        tx.oncomplete = function () { respond(null, result); };
        tx.onabort = function () { respond(customError || tx.error || new Error('Could not save photos.')); };
        action(tx, function (value) { result = value; }, function (error) { customError = error; tx.abort(); });
      } catch (error) {
        if (tx) { try { tx.abort(); } catch (ignore) { /* The transaction may already be closed. */ } }
        respond(error);
      }
    }
    function open() {
      timeout = setTimeout(function () { finish(new Error('Photo storage did not open. Close other copies of Still and reload.')); }, 8000);
      try {
        if (!root.indexedDB) { throw new Error('This browser cannot store photos.'); }
        request = root.indexedDB.open('still.photos', 1);
        request.onupgradeneeded = function () {
          var database = request.result;
          database.createObjectStore('metadata', { keyPath: 'id' });
          database.createObjectStore('images');
        };
        request.onerror = function () { finish(new Error('Photo storage is unavailable. Try a normal Safari tab, outside Private Browsing.')); };
        request.onblocked = function () { finish(new Error('Close other copies of Still, then reload to open photo storage.')); };
        request.onsuccess = function () {
          if (settled) { request.result.close(); return; }
          db = request.result;
          db.onversionchange = function () {
            db.close(); db = null;
            if (unavailable) { unavailable('Photo storage changed in another window. Reload Still.'); }
          };
          finish(null);
        };
      } catch (error) { finish(error); }
    }
    setTimeout(open, 0);
    return {
      list: function (callback) {
        transaction(['metadata'], 'readonly', function (tx, result) {
          var items = [], cursor = tx.objectStore('metadata').openCursor();
          cursor.onsuccess = function () {
            var row = cursor.result;
            if (row) { items.push(row.value); row.continue(); }
            else { result(items); }
          };
        }, callback);
      },
      get: function (id, callback) {
        transaction(['images'], 'readonly', function (tx, result) {
          var store = tx.objectStore('images'), req = store.get('image-' + id);
          req.onsuccess = function () {
            var older;
            if (req.result) { result(req.result); return; }
            // Copies saved by earlier versions use the plain id.
            older = store.get(id);
            older.onsuccess = function () { result(older.result || null); };
          };
        }, callback);
      },
      // Safari 9 cannot open one transaction over two stores (WebKit bug 136937), so each step has
      // its own. The image goes first: a photo is only listed once its picture is safely saved.
      add: function (photo, callback) {
        var size = photo.data.byteLength, id = String(Date.now()) + '-' + Math.random().toString(36).slice(2, 10);
        transaction(['metadata'], 'readonly', function (tx, result, abort) {
          var count = 0, bytes = 0, cursor = tx.objectStore('metadata').openCursor();
          cursor.onsuccess = function () {
            var row = cursor.result;
            if (row) { count += 1; bytes += row.value.bytes; row.continue(); return; }
            if (count >= maxPhotos) { abort(new Error('The selection is full (99 photos). Remove a photo first.')); return; }
            if (bytes + size > maxBytes) { abort(new Error('Photo storage budget reached. Remove a few photos first.')); }
          };
        }, function (checkError) {
          if (checkError) { callback(checkError); return; }
          transaction(['images'], 'readwrite', function (tx) { tx.objectStore('images').add(photo.data, 'image-' + id); }, function (imageError) {
            if (imageError) { callback(imageError); return; }
            transaction(['metadata'], 'readwrite', function (tx) {
              tx.objectStore('metadata').add({ id: id, name: photo.name, bytes: size });
            }, function (listError) {
              if (!listError) { callback(null, id); return; }
              transaction(['images'], 'readwrite', function (tx) { tx.objectStore('images')['delete']('image-' + id); }, function () { callback(listError); });
            });
          });
        });
      },
      clear: function (callback) {
        transaction(['metadata'], 'readwrite', function (tx) { tx.objectStore('metadata').clear(); }, function (error) {
          if (error) { callback(error); return; }
          transaction(['images'], 'readwrite', function (tx) { tx.objectStore('images').clear(); }, callback);
        });
      }
    };
  };
}(this));
