// Real photographs taken near where you are standing, from Wikimedia Commons. Owner: Claude (visuals and wildlife).
async function loadPlacePhotos(lat, lng, token) {
  const strip = $('gphotos'); strip.replaceChildren(); strip.hidden = true;
  const u = 'https://commons.wikimedia.org/w/api.php?origin=*&format=json&action=query&generator=geosearch&ggscoord=' + lat + '%7C' + lng +
    '&ggsradius=5000&ggslimit=60&ggsnamespace=6&prop=imageinfo%7Ccoordinates&iiprop=url%7Cmime%7Cextmetadata&iiurlwidth=960&iiextmetadatafilter=Artist%7CLicenseShortName%7CImageDescription&colimit=60';
  let pages = [];
  try { const j = await (await fetch(u)).json(); pages = Object.values((j.query && j.query.pages) || {}); } catch (e) { return; }
  if (token !== G.token) return;
  const plain = h => { try { return (new DOMParser().parseFromString(String(h || ''), 'text/html').body.textContent || '').trim(); } catch (e) { return ''; } };
  const km = c => { const dx = (c.lon - lng) * 111.32 * Math.cos(lat * Math.PI / 180), dy = (c.lat - lat) * 110.57; return Math.hypot(dx, dy); };
  const pics = pages.filter(p => p.imageinfo && /image\/(jpeg|png)/.test(p.imageinfo[0].mime) && /^https:\/\//.test(p.imageinfo[0].thumburl || '') && p.coordinates)
    .map(p => { const i = p.imageinfo[0], m = i.extmetadata || {}; return {src: i.thumburl, page: i.descriptionurl, d: km(p.coordinates[0]),
      title: plain(m.ImageDescription && m.ImageDescription.value).slice(0, 160) || p.title.replace(/^File:/, '').replace(/\.\w+$/, ''),
      by: plain(m.Artist && m.Artist.value).slice(0, 80), lic: plain(m.LicenseShortName && m.LicenseShortName.value)}; })
    .sort((a, b) => a.d - b.d).slice(0, 24);
  if (!pics.length) return;
  const label = document.createElement('div'); label.className = 'gplabel'; label.textContent = pics.length + ' real photos taken near here';
  strip.append(label);
  for (const p of pics) { const b = document.createElement('button'); b.className = 'gpthumb'; b.title = p.title;
    const im = document.createElement('img'); im.loading = 'lazy'; im.alt = p.title; im.src = p.src; b.append(im); b.onclick = () => showPlacePhoto(p); strip.append(b); }
  strip.hidden = false;
}
function showPlacePhoto(p) {
  const v = $('gphoto'), im = document.createElement('img'); im.src = p.src; im.alt = p.title;
  const cap = document.createElement('div'); cap.className = 'gpcap';
  const t = document.createElement('div'); t.textContent = p.title;
  const s = document.createElement('div'); s.className = 's'; s.textContent = (p.d < 1 ? Math.round(p.d * 1000) + ' m' : p.d.toFixed(1) + ' km') + ' from where you are standing' + (p.by ? ' · Photo: ' + p.by : '') + (p.lic ? ' · ' + p.lic : '');
  cap.append(t, s);
  if (/^https:\/\/commons\.wikimedia\.org\//.test(p.page || '')) { const a = document.createElement('a'); a.href = p.page; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Open on Wikimedia Commons'; cap.append(a); }
  const x = document.createElement('button'); x.className = 'pill'; x.textContent = 'Close'; x.onclick = () => { v.hidden = true; }; cap.append(x);
  v.replaceChildren(im, cap); v.hidden = false;
}
