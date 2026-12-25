// Globe, satellite imagery, terrain and the species panel. Owner: ChatGPT (globe data and infrastructure).
function fatal(msg){ const d=document.getElementById('fatal'); if(!d.hidden) return; d.textContent=msg; d.hidden=false; }
window.addEventListener('error', e => { if (e.message) fatal('Something went wrong: ' + e.message + (e.filename ? ' (' + e.filename.split('/').pop() + ':' + e.lineno + ')' : '')); });
if (!window.maplibregl) { fatal('The map engine could not load. This usually means the file is being shown in a preview that blocks outside sites. Download the file and open it in Chrome, Edge or Safari with an internet connection.'); throw new Error('map engine missing'); }
const CATS = [
  {id:'fish',    label:'Fish',        q:'iconic_taxa=Actinopterygii'},
  {id:'plants',  label:'Trees & plants', q:'iconic_taxa=Plantae'},
  {id:'flowers', label:'In flower',   q:'iconic_taxa=Plantae&term_id=12&term_value_id=13'},
  {id:'fruits',  label:'In fruit',    q:'iconic_taxa=Plantae&term_id=12&term_value_id=14'},
  {id:'insects', label:'Insects',     q:'iconic_taxa=Insecta'},
  {id:'birds',   label:'Birds',       q:'iconic_taxa=Aves'},
  {id:'mammals', label:'Mammals',     q:'iconic_taxa=Mammalia'},
  {id:'reptiles',label:'Reptiles',    q:'iconic_taxa=Reptilia'},
  {id:'amphib',  label:'Amphibians',  q:'iconic_taxa=Amphibia'},
  {id:'spiders', label:'Spiders',     q:'iconic_taxa=Arachnida'},
  {id:'mollusk', label:'Snails & shellfish', q:'iconic_taxa=Mollusca'},
  {id:'fungi',   label:'Fungi',       q:'iconic_taxa=Fungi'},
  {id:'other',   label:'Other animals', q:'iconic_taxa=Animalia'}
];
const PLACES = [
  ['Amazon, Peru', -76.36, -6.49, 11.5],
  ['Great Barrier Reef', 145.78, -16.75, 10.5],
  ['Serengeti', 34.83, -2.33, 10],
  ['Borneo', 117.6, 5.05, 10.5],
  ['Yellowstone', -110.5, 44.6, 10],
  ['Whole Earth', -60, -5, 1.6]
];
const MIN_ZOOM = 7;       // below this the view covers too much ground to mean "this area"
const $ = id => document.getElementById(id);
let cat = 'fish', ctl = null, timer = null;
const cache = new Map();

const map = new maplibregl.Map({
  container:'map', center:[-60,-5], zoom:1.6, maxPitch:80, attributionControl:false,
  style:{
    version:8, projection:{type:'globe'},
    sources:{
      sat:{type:'raster', tileSize:256, maxzoom:19,
        tiles:['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'],
        attribution:'Imagery © Esri, Maxar, Earthstar Geographics'},
      names:{type:'raster', tileSize:256, maxzoom:19,
        tiles:['https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}']},
      dem:{type:'raster-dem', encoding:'terrarium', tileSize:256, maxzoom:14,
        tiles:['https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'],
        attribution:'Terrain: Mapzen / AWS'}
    },
    layers:[
      {id:'space', type:'background', paint:{'background-color':'#05080c'}},
      {id:'sat', type:'raster', source:'sat'},
      {id:'names', type:'raster', source:'names', layout:{visibility:'none'}}
    ],
    sky:{'atmosphere-blend':['interpolate',['linear'],['zoom'],0,1,5,1,8,0]}
  }
});
map.addControl(new maplibregl.NavigationControl({visualizePitch:true}), 'bottom-left');
map.addControl(new maplibregl.AttributionControl({compact:true}), 'bottom-left');
let tileFails = 0, tileOK = false;
map.on('data', e => { if (e.dataType === 'source' && e.tile) tileOK = true; });
map.on('error', e => { if (tileOK) return; if (++tileFails === 6) fatal('The satellite imagery is not loading. If you are looking at this inside a preview pane, download the file and open it in a normal browser window instead. Otherwise check the internet connection.'); });
map.on('load', () => { try { map.setTerrain({source:'dem', exaggeration:1.3}); } catch(e){} });
map.on('moveend', () => { clearTimeout(timer); timer = setTimeout(refresh, 450); });

// ---- controls
for (const [name,lng,lat,z] of PLACES) {
  const b = document.createElement('button'); b.className = 'pill'; b.textContent = name;
  b.onclick = () => map.flyTo({center:[lng,lat], zoom:z, pitch: z>5?50:0, duration:6000, essential:true});
  $('places').append(b);
}
for (const c of CATS) {
  const b = document.createElement('button'); b.textContent = c.label; b.dataset.id = c.id;
  b.setAttribute('aria-pressed', c.id===cat);
  b.onclick = () => { cat = c.id; for (const x of $('cats').children) x.setAttribute('aria-pressed', x.dataset.id===cat); refresh(); };
  $('cats').append(b);
}
const press = (b,on) => b.setAttribute('aria-pressed', on);
$('b-relief').onclick = e => { const on = !map.getTerrain(); map.setTerrain(on ? {source:'dem', exaggeration:1.3} : null); press(e.currentTarget,on); };
$('b-labels').onclick = e => { const on = map.getLayoutProperty('names','visibility')==='none'; map.setLayoutProperty('names','visibility', on?'visible':'none'); press(e.currentTarget,on); };
$('b-tilt').onclick = e => { const on = map.getPitch() < 30; map.easeTo({pitch:on?60:0, duration:900}); press(e.currentTarget,on); };
$('toggle').onclick = e => { const m = $('panel').classList.toggle('min'); e.currentTarget.textContent = m ? 'Show' : 'Hide'; };

// ---- species lookup
function viewRadiusKm() {
  const b = map.getBounds(), c = map.getCenter();
  const km = Math.abs(b.getEast() - b.getWest()) / 2 * 111.32 * Math.cos(c.lat * Math.PI / 180);
  return Math.max(1, Math.min(150, Math.round(km)));
}
const fmt = (v,pos,neg) => Math.abs(v).toFixed(3) + '° ' + (v >= 0 ? pos : neg);

function hint(html) { const d = document.createElement('div'); d.id = 'hint'; d.innerHTML = html; $('list').replaceChildren(d); }

const CACHE_LIMIT = 64, CACHE_MS = 15 * 60 * 1000;
let nextLookup = 0;

function waitForLookup(ms, signal) {
  return new Promise((resolve, reject) => {
    const id = setTimeout(() => {
      signal.removeEventListener('abort', cancel);
      resolve();
    }, ms);
    function cancel() {
      clearTimeout(id);
      reject(signal.reason);
    }
    signal.addEventListener('abort', cancel, {once:true});
  });
}

async function lookup(c, lat, lng, km, signal) {
  const url = 'https://api.inaturalist.org/v1/observations/species_counts?' + c.q +
    `&lat=${lat.toFixed(4)}&lng=${lng.toFixed(4)}&radius=${km}&quality_grade=research&per_page=40&locale=en`;
  signal.throwIfAborted();
  const hit = cache.get(url);
  if (hit && hit.expires > Date.now()) return hit.value;
  cache.delete(url);

  // Only the active panel query should consume the next request slot.
  while (nextLookup > Date.now()) {
    await waitForLookup(nextLookup - Date.now(), signal);
    signal.throwIfAborted();
  }
  nextLookup = Date.now() + 1100;
  const r = await fetch(url, {signal});
  if (r.status === 429) {
    const retry = r.headers.get('Retry-After');
    const until = Number(retry) > 0 ? Date.now() + Number(retry) * 1000 : Date.parse(retry);
    nextLookup = Math.max(nextLookup, until > Date.now() ? until : Date.now() + 60000);
    throw new Error('rate limit');
  }
  if (!r.ok) throw new Error('HTTP ' + r.status);
  const j = await r.json();
  signal.throwIfAborted();
  if (!Array.isArray(j.results)) throw new Error('Invalid species response');
  const out = {total: j.total_results ?? j.results.length, items: j.results};
  if (cache.size >= CACHE_LIMIT) cache.delete(cache.keys().next().value);
  cache.set(url, {value:out, expires:Date.now() + CACHE_MS});
  return out;
}

async function refresh(retry = true) {
  $('detail').hidden = true;
  if (ctl) ctl.abort();
  const z = map.getZoom(), c = map.getCenter();
  if (z < MIN_ZOOM) {
    $('title').textContent = 'What lives here';
    $('where').textContent = 'Zoom in on any spot to see its wildlife';
    $('status').textContent = '';
    hint('Spin the globe and <b>zoom in</b> on a river, forest, reef or mountainside. Once you are close, this panel fills with the species actually recorded there, with photos. Or pick a place at the top left.');
    return;
  }
  const C = CATS.find(x => x.id === cat);
  let km = viewRadiusKm();
  $('title').textContent = C.label + ' recorded here';
  $('where').textContent = `${fmt(c.lat,'N','S')}, ${fmt(c.lng,'E','W')} · within ${km} km`;
  $('status').textContent = 'Looking up records…';
  $('list').replaceChildren();
  ctl = new AbortController();
  const {signal} = ctl;
  try {
    let res = await lookup(C, c.lat, c.lng, km, signal), widened = false;
    if (signal.aborted) return;
    if (!res.items.length && km < 150) {
      km = Math.min(150, km * 4); widened = true;
      res = await lookup(C, c.lat, c.lng, km, signal);
    }
    if (signal.aborted) return;
    $('where').textContent = `${fmt(c.lat,'N','S')}, ${fmt(c.lng,'E','W')} · within ${km} km`;
    if (!res.items.length) {
      $('status').textContent = '';
      hint(`No verified ${C.label.toLowerCase()} records within ${km} km of this spot yet. That means nobody has logged one here, not that none live here. Try another kind of life, or a spot nearer a trail, town or park.`);
      return;
    }
    $('status').textContent = (widened ? 'Nothing logged in view, so the search was widened. ' : '') +
      `${res.total.toLocaleString()} species recorded` + (res.total > res.items.length ? `, showing the ${res.items.length} most often seen` : '');
    $('list').replaceChildren(...res.items.map(card));
    $('list').scrollTop = 0;
  } catch (e) {
    if (signal.aborted) return;
    if (retry && e.message === 'rate limit') {
      $('status').textContent = 'iNaturalist is busy. Retrying shortly…';
      await waitForLookup(nextLookup - Date.now(), signal).catch(() => {});
      if (!signal.aborted) refresh(false);
      return;
    }
    $('status').textContent = '';
    hint('Could not reach the species database just now. Check the connection, then move the map a little to try again.');
  }
}

function card(it) {
  const t = it.taxon || {}, p = t.default_photo;
  const b = document.createElement('button'); b.className = 'card';
  let im;
  if (p && /^https:\/\//.test(p.medium_url || p.square_url || '')) {
    im = document.createElement('img'); im.loading = 'lazy'; im.alt = ''; im.src = p.medium_url || p.square_url;
  } else { im = document.createElement('div'); im.className = 'noimg'; }
  const box = document.createElement('div'); box.className = 't';
  const n = document.createElement('div'); n.className = 'n'; n.textContent = t.preferred_common_name || t.name || 'Unnamed';
  const s = document.createElement('div'); s.className = 's'; s.textContent = t.preferred_common_name ? (t.name || '') : '';
  const k = document.createElement('div'); k.className = 'c'; k.textContent = it.count + (it.count === 1 ? ' sighting' : ' sightings');
  box.append(n, s, k); b.append(im, box);
  b.onclick = () => showDetail(it);
  return b;
}

function showDetail(it) {
  const t = it.taxon || {}, p = t.default_photo, d = $('detail');
  const back = document.createElement('button'); back.id = 'back'; back.textContent = '← Back to list';
  back.onclick = () => { d.hidden = true; };
  const kids = [back];
  if (p && /^https:\/\//.test(p.medium_url || '')) {
    const im = document.createElement('img'); im.alt = t.preferred_common_name || t.name || ''; im.src = p.medium_url.replace('/medium.', '/large.');
    im.onerror = () => { im.onerror = null; im.src = p.medium_url; };
    kids.push(im);
  }
  const body = document.createElement('div'); body.className = 'body';
  const h = document.createElement('h2'); h.textContent = t.preferred_common_name || t.name || 'Unnamed';
  const s = document.createElement('div'); s.className = 's'; s.textContent = t.name || '';
  const k = document.createElement('div'); k.textContent = `${it.count} verified ${it.count === 1 ? 'sighting' : 'sightings'} in this area` +
    (t.observations_count ? ` · ${t.observations_count.toLocaleString()} worldwide` : '');
  body.append(h, s, k);
  if (t.id) { const a = document.createElement('a'); a.href = 'https://www.inaturalist.org/taxa/' + encodeURIComponent(t.id); a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Photos, range map and more on iNaturalist'; body.append(a); }
  const wiki = (t.wikipedia_url || '').replace(/^http:\/\//, 'https://');
  if (/^https:\/\/[a-z-]+\.wikipedia\.org\//.test(wiki)) { const a = document.createElement('a'); a.href = wiki; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Read about it on Wikipedia'; body.append(a); }
  if (p && p.attribution) { const c = document.createElement('div'); c.className = 'credit'; c.textContent = 'Photo: ' + p.attribution; body.append(c); }
  kids.push(body);
  d.replaceChildren(...kids); d.hidden = false; d.scrollTop = 0;
}

refresh();
