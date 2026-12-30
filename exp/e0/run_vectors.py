import numpy as np
from pathlib import Path
VECTORS = Path(__file__).with_name("vectors_e0.npz")
d = np.load(VECTORS)
v = d["interchangeable"]
print(v.shape, np.linalg.norm(v, axis=1)[:3])   # ควรได้ (223, 1024) และค่า ~1.0
print(d["skills"][:5])