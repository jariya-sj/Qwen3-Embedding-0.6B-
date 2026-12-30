import numpy as np
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # skill_catalog.py อยู่ใน exp/
VECTORS = Path(__file__).with_name("vectors_e0.npz")
from skill_catalog import all_pairs

d = np.load(VECTORS)
idx = {str(s): i for i, s in enumerate(d["skills"])}

def run(name, include_non_tech=False):
    V = d[name]
    sims = {1: [], 2: [], 3: []}
    rows = []
    for a, b, t in all_pairs(include_non_tech):
        s = float(V[idx[a]] @ V[idx[b]])
        sims[t].append(s)
        rows.append((s, t, a, b))
    sims = {t: np.array(v) for t, v in sims.items()}

    print(f"\n===== {name} =====")
    for t in (1, 2, 3):
        x = sims[t]
        print(f"ชั้น {t}: {len(x):6d} คู่ | เฉลี่ย {x.mean():.3f} | "
              f"กลาง {np.median(x):.3f} | ต่ำสุด {x.min():.3f} | สูงสุด {x.max():.3f}")

    def acc(hi, lo):
        return (sims[hi][:, None] > sims[lo][None, :]).mean()
    print(f"ชั้น1 > ชั้น3 ถูก {acc(1,3):.1%} | ชั้น2 > ชั้น3 ถูก {acc(2,3):.1%} | ชั้น1 > ชั้น2 ถูก {acc(1,2):.1%}")

    print("\nθ     ชั้น1ผ่าน  ชั้น2ผ่าน  ชั้น3ผ่าน(ผิด)")
    for th in np.arange(0.50, 0.91, 0.05):
        print(f"{th:.2f}   {(sims[1]>=th).mean():7.1%}   {(sims[2]>=th).mean():7.1%}   {(sims[3]>=th).mean():7.1%}")

    rows.sort()
    print("\nชั้น 1 ที่ได้ต่ำสุด 10 คู่ (ควรใกล้แต่โมเดลบอกไกล)")
    for s, t, a, b in [r for r in rows if r[1] == 1][:10]:
        print(f"  {s:.3f}  {a} - {b}")
    print("\nชั้น 3 ที่ได้สูงสุด 10 คู่ (ควรไกลแต่โมเดลบอกใกล้)")
    for s, t, a, b in [r for r in rows if r[1] == 3][-10:][::-1]:
        print(f"  {s:.3f}  {a} - {b}")

for name in ("related", "interchangeable"):
    run(name)