(function (root) {
  'use strict';
  function inspect(buffer) {
    var v = new DataView(buffer), length = v.byteLength, p = 2, marker, size, end, base, little, ifd, count, i, entry;
    var info = { width: 0, height: 0, orientation: 1, type: '' };
    if (length >= 24 && v.getUint32(0) === 0x89504e47 && v.getUint32(4) === 0x0d0a1a0a) {
      info.width = v.getUint32(16); info.height = v.getUint32(20); info.type = 'image/png';
    } else if (length >= 4 && v.getUint16(0) === 0xffd8) {
      info.type = 'image/jpeg';
      while (p + 4 <= length) {
        if (v.getUint8(p) !== 0xff) { break; }
        marker = v.getUint8(p + 1);
        if (marker === 0xff) { p += 1; continue; }
        if (marker === 0xda || marker === 0xd9) { break; }
        size = v.getUint16(p + 2); end = p + 2 + size;
        if (size < 2 || end > length) { break; }
        if ((marker >= 0xc0 && marker <= 0xc3) && size >= 8) {
          info.height = v.getUint16(p + 5); info.width = v.getUint16(p + 7);
        }
        if (marker === 0xe1 && size >= 16 && v.getUint32(p + 4) === 0x45786966 && v.getUint16(p + 8) === 0) {
          base = p + 10; little = v.getUint16(base) === 0x4949;
          if (v.getUint16(base + 2, little) === 42) {
            ifd = base + v.getUint32(base + 4, little);
            if (ifd >= base && ifd + 2 <= end) {
              count = v.getUint16(ifd, little);
              for (i = 0; i < count; i += 1) {
                entry = ifd + 2 + i * 12;
                if (entry + 12 > end) { break; }
                if (v.getUint16(entry, little) === 274 && v.getUint16(entry + 2, little) === 3 && v.getUint32(entry + 4, little) === 1) {
                  info.orientation = v.getUint16(entry + 8, little);
                  if (info.orientation < 1 || info.orientation > 8) { info.orientation = 1; }
                  // Normalize before decoding so old and modern browsers rotate only once.
                  v.setUint16(entry + 8, 1, little);
                }
              }
            }
          }
        }
        p = end;
      }
    }
    if (!info.type || !info.width || !info.height) { throw new Error('Choose a JPEG or PNG photo.'); }
    if (info.width * info.height > 16000000 || Math.max(info.width, info.height) > 12000) {
      throw new Error('This photo is too large for this iPad. Choose a copy under 16 megapixels.');
    }
    return info;
  }
  // Kept as bytes: iOS 9 cannot store a Blob, and base64 text takes about 2.7 times the space.
  function bytes(dataUrl) {
    var text = root.atob(dataUrl.slice(dataUrl.indexOf(',') + 1)), array = new Uint8Array(text.length), i;
    for (i = 0; i < text.length; i += 1) { array[i] = text.charCodeAt(i); }
    return array.buffer;
  }
  function resize(file, callback) {
    var reader = new FileReader(), image = null, url = null, canvas = null, done = false;
    var urls = root.URL || root.webkitURL, timer;
    function finish(error, photo) {
      if (done) { return; }
      done = true; clearTimeout(timer);
      if (image) { image.onload = null; image.onerror = null; image.src = ''; image = null; }
      if (url) { urls.revokeObjectURL(url); url = null; }
      if (canvas) { canvas.width = 1; canvas.height = 1; canvas = null; }
      if (reader.readyState === 1) { reader.abort(); }
      reader.onload = null; callback(error, photo);
    }
    timer = setTimeout(function () { finish(new Error('Photo import timed out. Download the photo in Photos and try again.')); }, 60000);
    reader.onerror = function () { finish(new Error('Could not read this photo. Try downloading it in Photos first.')); };
    reader.onload = function () {
      var info;
      try { info = inspect(reader.result); }
      catch (error) { finish(error); return; }
      image = new Image();
      image.onerror = function () { finish(new Error('This photo could not be opened. Choose a JPEG or PNG copy.')); };
      image.onload = function () {
        var dimensions = root.StillCore.fittedSize(image.naturalWidth, image.naturalHeight, 1024);
        var w = dimensions.width, h = dimensions.height, o = info.orientation, ctx, data;
        try {
          canvas = document.createElement('canvas');
          canvas.width = o >= 5 ? h : w; canvas.height = o >= 5 ? w : h;
          ctx = canvas.getContext('2d');
          ctx.fillStyle = '#192722'; ctx.fillRect(0, 0, canvas.width, canvas.height);
          if (o === 2) { ctx.transform(-1, 0, 0, 1, w, 0); }
          if (o === 3) { ctx.transform(-1, 0, 0, -1, w, h); }
          if (o === 4) { ctx.transform(1, 0, 0, -1, 0, h); }
          if (o === 5) { ctx.transform(0, 1, 1, 0, 0, 0); }
          if (o === 6) { ctx.transform(0, 1, -1, 0, h, 0); }
          if (o === 7) { ctx.transform(0, -1, -1, 0, h, w); }
          if (o === 8) { ctx.transform(0, -1, 1, 0, 0, w); }
          ctx.drawImage(image, 0, 0, w, h);
          data = canvas.toDataURL('image/jpeg', 0.78);
          if (data.indexOf('data:image/jpeg') !== 0) { throw new Error('Could not resize this photo.'); }
          finish(null, {name: file.name || 'Photo', data: bytes(data)});
        } catch (error) { finish(error); }
      };
      try {
        url = urls.createObjectURL(new Blob([reader.result], {type: info.type}));
        image.src = url;
      } catch (error) { finish(error); }
    };
    if (!file || file.size > 16 * 1024 * 1024) { finish(new Error('Choose a photo smaller than 16 MB.')); }
    else { try { reader.readAsArrayBuffer(file); } catch (error) { finish(error); } }
  }
  var api = { inspect: inspect, resize: resize };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; }
  else { root.StillImage = api; }
}(this));
