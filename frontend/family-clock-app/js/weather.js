(function (root) {
  'use strict';
  // Cambridge, Ontario. rayaq.ca keeps the forecast; without it the corner stays empty.
  root.StillWeather = function () {
    var every = 30 * 60000, oldest = 2 * 3600000;
    var active = false, timer = null, expiry = null, request = null, failures = 0, nextTry = 0, received = null, age = 0;
    var corner = document.getElementById('open-weather'), page = document.getElementById('weather'), open = false;
    var names = { Mon: 'Monday', Tue: 'Tuesday', Wed: 'Wednesday', Thu: 'Thursday', Fri: 'Friday', Sat: 'Saturday', Sun: 'Sunday' };
    var directions = { N: 'north', NE: 'northeast', E: 'east', SE: 'southeast', S: 'south', SW: 'southwest', W: 'west', NW: 'northwest' };
    function id(name) { return document.getElementById(name); }
    function text(value) { return String(value).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
    // Safari 9 only follows xlink:href.
    function icon(name) {
      return '<svg viewBox="0 0 48 48" aria-hidden="true"><use xlink:href="#weather-' + text(name) + '"/></svg>';
    }
    function degrees(value) { return typeof value === 'number' ? (value < 0 ? '\u2212' : '') + Math.abs(value) + '\u00b0' : '\u2013'; }
    function chance(value) { return value >= 10 ? Math.round(value) + '%' : ''; }
    function percent(value) { return Math.max(0, Math.min(100, Number(value) || 0)); }
    function ago(milliseconds) {
      var minutes = Math.floor(milliseconds / 60000), hours = Math.floor(minutes / 60);
      if (minutes < 1) { return 'just now'; }
      if (hours < 1) { return minutes + ' min ago'; }
      return hours + (hours === 1 ? ' hour ago' : ' hours ago');
    }
    function fill(data) {
      var now = data.now, today = data.today, html = '', facts = [], i, row, wet;
      corner.innerHTML = icon(now.icon) + '<span>' + degrees(now.temp) + '</span>';
      corner.setAttribute('aria-label', 'Weather: ' + now.sky + ', ' + degrees(now.temp) + '. Open the forecast.');
      id('weather-now').innerHTML = icon(now.icon) + '<p class="weather-temp">' + degrees(now.temp) + '</p><p class="weather-sky">' + text(now.sky) +
        '</p><p class="weather-high-low">High ' + degrees(now.high) + '<span>Low ' + degrees(now.low) + '</span></p>';
      if (typeof now.feels === 'number') { facts.push(['Feels like', degrees(now.feels)]); }
      if (today) {
        facts.push(['Wind', today.wind + ' km/h ' + (directions[today.wind_from] || '')], ['Humidity', today.humidity + '%'],
          [today.rain_kind + ' today', today.rain + ' mm']);
        if (today.sunrise) { facts.push(['Sunrise', today.sunrise], ['Sunset', today.sunset]); }
      }
      for (i = 0; i < facts.length; i += 1) { html += '<p><span>' + text(facts[i][0]) + '</span>' + text(facts[i][1]) + '</p>'; }
      id('weather-facts').innerHTML = html; html = '';
      for (i = 0; i < data.hours.length; i += 1) {
        row = data.hours[i];
        html += '<div class="weather-hour"><p>' + text(row.label) + '</p>' + icon(row.icon) + '<p class="weather-chance">' + chance(row.chance) +
          '</p><p class="weather-t">' + degrees(row.temp) + '</p></div>';
      }
      id('weather-hours').innerHTML = html; html = '';
      for (i = 0; i < data.days.length; i += 1) {
        row = data.days[i]; wet = chance(row.chance);
        html += '<div class="weather-day">' + text(names[row.name] || row.name) + '<div class="weather-pic' + (wet ? ' weather-wet' : '') + '">' + icon(row.icon) +
          (wet ? '<span class="weather-chance">' + wet + '</span>' : '') + '</div><span class="weather-low">' + degrees(row.low) +
          '</span><div class="weather-range"><i style="left:' + percent(row.from) + '%;right:' + percent(row.to) + '%"></i>' +
          (typeof row.now_at === 'number' ? '<b style="left:' + percent(row.now_at) + '%"></b>' : '') + '</div><span class="weather-high">' + degrees(row.high) + '</span></div>';
      }
      id('weather-week').innerHTML = html;
    }
    // The server sends a reading up to an hour old, and after that its forecast for the hour we asked.
    function lasts() { return oldest - (age <= 3600000 ? age : 0); }
    // The clock may have been offline for hours; never leave an old temperature up as if it were current.
    function show() {
      var known = received !== null && Math.abs(Date.now() - received) < lasts(), total = known ? age + Math.max(0, Date.now() - received) : 0;
      corner.className = known ? '' : 'hidden';
      page.className = (open ? '' : 'hidden') + (known ? '' : ' weather-gone') + (total > oldest ? ' weather-old' : '');
      id('weather-updated').textContent = known ? (total > oldest ? 'Last updated ' : 'Updated ') + ago(total) : '';
    }
    function schedule() {
      var left = received === null ? 0 : received + lasts() - Date.now();
      clearTimeout(timer); clearTimeout(expiry); timer = expiry = null;
      if (!active) { return; }
      timer = setTimeout(load, Math.max(1000, Math.min(every, nextTry - Date.now())));
      if (left > 0) { expiry = setTimeout(show, Math.min(oldest, left)); }
    }
    function done(data) {
      request = null;
      if (data) {
        try { fill(data); received = Date.now(); age = Math.max(0, Number(data.age) || 0) * 1000; failures = 0; }
        catch (error) { data = null; }
      }
      if (!data) { failures += 1; }
      nextTry = Date.now() + (data ? every : Math.min(every, 30000 * Math.pow(2, failures - 1)));
      show(); schedule();
    }
    function load() {
      var current = new XMLHttpRequest();
      if (request) { return; }
      request = current;
      current.onreadystatechange = function () {
        var data = null;
        if (current.readyState !== 4 || request !== current) { return; }
        try { if (current.status === 200) { data = JSON.parse(current.responseText); } } catch (ignore) { /* Not a forecast. */ }
        done(data && data.now ? data : null);
      };
      current.open('GET', 'weather.json', true); current.timeout = 20000; current.send();
    }
    function close() {
      open = false; show(); id('display').removeAttribute('aria-hidden');
      if (corner.className !== 'hidden') { corner.focus(); }
    }
    corner.onclick = function () {
      open = true; show(); id('display').setAttribute('aria-hidden', 'true');
      page.scrollTop = 0; id('weather-hours').scrollLeft = 0; id('close-weather').focus();
    };
    id('close-weather').onclick = close;
    page.onkeydown = function (event) {
      if (event.keyCode === 27) { close(); }
      if (event.keyCode === 9) { event.preventDefault(); id(document.activeElement === id('close-weather') ? 'weather-credit' : 'close-weather').focus(); }
    };
    return {
      setActive: function (value) {
        active = value; show();
        if (!active) { schedule(); }
        else if (!request && Date.now() >= nextTry) { load(); }
        else if (!request) { schedule(); }
      }
    };
  };
}(this));
