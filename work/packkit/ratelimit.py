"""Shared, cross-process rate limiting for every agent on this machine. ALWAYS use these instead of raw urllib/curl for these hosts."""
import fcntl,json,os,time,urllib.request,contextlib
D='/home/claude/packkit/locks'; os.makedirs(D,exist_ok=True)
UA_INAT={'User-Agent':'living-globe-research/0.2 (asset packs; https://github.com/popgen/living-globe)'}
UA_WM={'User-Agent':'LivingGlobeAssetPack/0.2 (https://github.com/popgen/living-globe) python-urllib'}
def _wait(name,gap):
    """Block until at least `gap` seconds have passed since any process last used `name`."""
    p=f'{D}/{name}'
    with open(p+'.lock','a+') as lk:
        fcntl.flock(lk,fcntl.LOCK_EX)
        try: last=float(open(p+'.ts').read())
        except Exception: last=0
        d=last+gap-time.time()
        if d>0: time.sleep(d)
        open(p+'.ts','w').write(str(time.time()))
def inat_get(url,tries=5):
    """GET an api.inaturalist.org URL, JSON-decoded. Globally spaced to about one request per 1.1 s."""
    err=None
    for k in range(tries):
        _wait('inat',1.1)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA_INAT),timeout=45))
        except Exception as e: err=e; time.sleep(5+10*k)
    raise err
def inat_photo(url,tries=3):
    """Download bytes from inaturalist-open-data.s3.amazonaws.com (no global spacing needed)."""
    err=None
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url,headers=UA_INAT),timeout=60).read()
        except Exception as e: err=e; time.sleep(2+3*k)
    raise err
def wm_get(url,tries=4,gap=6.0):
    """GET bytes from commons.wikimedia.org (file pages only; the API is blocked from here) or thumb.wikimedia.org. Globally spaced to one request per `gap` s; backs off on 429."""
    err=None
    for k in range(tries):
        _wait('wikimedia',gap)
        try: return urllib.request.urlopen(urllib.request.Request(url,headers=UA_WM),timeout=120).read()
        except Exception as e: err=e; time.sleep(20+25*k)
    raise err
@contextlib.contextmanager
def heavy_cpu():
    """Hold this while running background removal (rembg) or any other CPU-heavy batch: the machine has 2 cores shared by many agents, so only one heavy job runs at a time."""
    with open(f'{D}/cpu.lock','a+') as lk:
        fcntl.flock(lk,fcntl.LOCK_EX)
        try: yield
        finally: fcntl.flock(lk,fcntl.LOCK_UN)
@contextlib.contextmanager
def git_network():
    """Hold this around every git fetch/push/clone: the session's git proxy allows very few concurrent operations on this repo."""
    with open(f'{D}/git.lock','a+') as lk:
        fcntl.flock(lk,fcntl.LOCK_EX)
        try: yield
        finally: fcntl.flock(lk,fcntl.LOCK_UN)
