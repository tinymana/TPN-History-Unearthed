"""Packs the baked light into small web images.   python tools/light_map.py work_dir"""
import sys, os, shutil, numpy as np, cv2
w = sys.argv[1]; A = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio', 'assets'); a = np.load(w + '/bake.npy').astype(np.float32); MAX = 4.0
v = (np.clip(a / MAX, 0, 1) ** (1 / 2.4) * 255); v = cv2.bilateralFilter(v, 7, 12, 3.); v = np.clip(v + np.random.default_rng(1).uniform(-.5, .5, v.shape[:2])[..., None], 0, 255).round().astype(np.uint8)[..., ::-1]
for n, s in (('light', len(v)), ('light_small', 1536)): cv2.imwrite(f'{A}/{n}.webp', v if s == len(v) else cv2.resize(v, (s, s), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 90]); print(n, s, os.path.getsize(f'{A}/{n}.webp') // 1000, 'KB')
shutil.copy(w + '/env.hdr', f'{A}/env.hdr')
