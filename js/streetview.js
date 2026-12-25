// Real 360° photos via Google Street View. Owner: ChatGPT (globe data and infrastructure).
// ---------- Real 360° street-level photos (Google Street View, needs the owner's own key) ----------
function loadGoogle(key) { return new Promise((res, rej) => { if (window.google && google.maps && google.maps.StreetViewService) return res();
  window.__gm = () => res(); window.gm_authFailure = () => { try { localStorage.removeItem('gkey'); } catch (e) {} $('svmsg').textContent = 'Google rejected that key. Check that the Maps JavaScript API is enabled for it, then reload this page and paste it again.'; $('svmsg').hidden = false; };
  const s = document.createElement('script'); s.src = 'https://maps.googleapis.com/maps/api/js?key=' + encodeURIComponent(key) + '&callback=__gm&v=weekly'; s.onerror = () => rej(new Error('load')); document.head.append(s); }); }
async function realPhotos(lat, lng) {
  let key = ''; try { key = localStorage.getItem('gkey') || ''; } catch (e) {}
  if (!key) { try { const r = await fetch('/api/config'); if (r.ok) key = String((await r.json()).googleMapsKey || ''); } catch (e) {} }
  $('sv').hidden = false; $('svmsg').hidden = true; $('svkey').hidden = !!key; G.sv = [lat, lng];
  if (!key) return;
  $('svmsg').textContent = 'Looking for real 360° photos near this spot…'; $('svmsg').hidden = false;
  try { await loadGoogle(key);
    const {data} = await new google.maps.StreetViewService().getPanorama({location: {lat, lng}, radius: 5000, preference: 'nearest', sources: ['outdoor']});
    new google.maps.StreetViewPanorama($('svpano'), {pano: data.location.pano, pov: {heading: 0, pitch: 0}, addressControl: true, fullscreenControl: false});
    $('svmsg').hidden = true;
  } catch (e) { $('svmsg').textContent = 'No 360° photos were found within 5 km of this spot. Try nearer a road, town, beach or viewpoint.'; }
}
$('g360').onclick = () => realPhotos(G.lat, G.lng);
$('b-360').onclick = () => { if (map.getZoom() < 10) { $('where').textContent = 'Zoom in closer first, then press Real 360° photos'; return; } const c = map.getCenter(); realPhotos(c.lat, c.lng); };
$('svexit').onclick = () => { $('sv').hidden = true; $('svpano').replaceChildren(); };
$('svkey').onsubmit = e => { e.preventDefault(); const k = $('svinput').value.trim(); if (!k) return; try { localStorage.setItem('gkey', k); } catch (err) {} $('svinput').value = ''; realPhotos(G.sv[0], G.sv[1]); };
