# Photo cutout -> textured 3D model through the public TRELLIS.2 Space. python3 gen.py <in.png> <out.glb> [resolution] [faces] [texture]
import sys, shutil, time, json
from gradio_client import Client, handle_file
src, out = sys.argv[1], sys.argv[2]
res = sys.argv[3] if len(sys.argv) > 3 else '1024'; faces = int(sys.argv[4]) if len(sys.argv) > 4 else 100000; tex = int(sys.argv[5]) if len(sys.argv) > 5 else 2048
t0 = time.time(); c = Client('microsoft/TRELLIS.2', verbose=False)
try: c.predict(api_name='/start_session')
except Exception as e: print('start_session:', repr(e)[:200])
pre = c.predict(handle_file(src), api_name='/preprocess_image'); print('preprocessed', pre if isinstance(pre, str) else json.dumps(pre)[:200], round(time.time() - t0), 's', flush=True)
img = handle_file(pre if isinstance(pre, str) else pre.get('path'))
glb = c.predict(img, 0, res, 7.5, 0.7, 12, 5.0, 7.5, 0.5, 12, 3.0, 1.0, 0.0, 12, 3.0, faces, tex, api_name='/generate_glb')
print('glb', glb, round(time.time() - t0), 's', flush=True)
shutil.copy(glb if isinstance(glb, str) else glb.get('path'), out); print('saved', out)
