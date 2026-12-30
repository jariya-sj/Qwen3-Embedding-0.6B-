import numpy as np
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # skill_catalog.py อยู่ใน exp/
VECTORS = Path(__file__).with_name("vectors_e0.npz")
from skill_catalog import all_pairs

d = np.load(VECTORS)
idx = {str(s): i for i, s in enumerate(d["skills"])}

def get(name):
    V = d[name]
    sims = {1: [], 2: [], 3: []}
    for a, b, t in all_pairs(False):
        sims[t].append(float(V[idx[a]] @ V[idx[b]]))
    return {t: np.array(v) for t, v in sims.items()}


R = {n: get(n) for n in ("none", "related", "interchangeable")}
TH = 0.70

# R = {n: get(n) for n in ("related", "interchangeable")}
# TH = 0.70

print(f"{'':32}{'none':>12}{'related':>12}{'interchangeable':>18}")
def row(label, f):
    print(f"{label:32}" + "".join(f"{f(R[n]):>{w}}" for n, w in (("none", 12), ("related", 12), ("interchangeable", 18))))

# print(f"{'':32}{'related':>12}{'interchangeable':>18}")
# def row(label, f):
#     print(f"{label:32}" + "".join(f"{f(R[n]):>{w}}" for n, w in (("related", 12), ("interchangeable", 18))))



row("เฉลี่ย ชั้น 1",  lambda s: f"{s[1].mean():.3f}")
row("เฉลี่ย ชั้น 2",  lambda s: f"{s[2].mean():.3f}")
row("เฉลี่ย ชั้น 3",  lambda s: f"{s[3].mean():.3f}")
row("B. ช่องว่าง (ชั้น1 - ชั้น3)", lambda s: f"{s[1].mean()-s[3].mean():.3f}")
row("A. ชั้น1 > ชั้น3 ถูก",  lambda s: f"{(s[1][:,None] > s[3][None,:]).mean():.1%}")
row("   ชั้น2 > ชั้น3 ถูก",  lambda s: f"{(s[2][:,None] > s[3][None,:]).mean():.1%}")
row(f"C. ที่ θ={TH}: ชั้น 1 ผ่าน",  lambda s: f"{(s[1]>=TH).mean():.1%}")
row(f"   ที่ θ={TH}: ชั้น 3 ผ่าน",  lambda s: f"{(s[3]>=TH).mean():.1%}")

print()
for n in R:
    s = R[n]
    for fpr in (0.005, 0.01, 0.02):
        th = np.quantile(s[3], 1 - fpr)
        print(f"{n:16} ชั้น3 ผ่าน {fpr:.1%} -> θ={th:.3f} | "
              f"ชั้น1 ผ่าน {(s[1]>=th).mean():.1%} | ชั้น2 ผ่าน {(s[2]>=th).mean():.1%}")