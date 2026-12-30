"""E1: เทียบ MUST_W = 2 กับ 5 บนข้อมูลจำลองหลายชุด (หลาย SEED)

ไม่เขียนไฟล์ใดๆ ข้อมูลแต่ละชุดสร้างในหน่วยความจำแล้วทิ้ง
เกณฑ์ที่ตั้งไว้ก่อนดูผล: 5 ต้องชนะอย่างน้อย 8 จาก 10 ชุดจึงเปลี่ยนค่า
"""
import statistics as st
import sys

import e1_data   # ตัวสร้างข้อมูลเดิม
import e1_rank   # ตัวจัดอันดับเดิม

WEIGHTS = (2, 5)
SEEDS = [int(x) for x in sys.argv[1:]] or list(range(1, 11))  # ไม่ระบุ = ชุดที่ 1-10

e1_rank.NICE_W, e1_rank.ALPHA = 1, 0.8   # ล็อกค่าอื่นให้คงที่


def evaluate(data, must_w):
    """คืน (P@3, NDCG@3, จำนวนคู่ที่ผิดกฎ) เฉลี่ยจากทุกงาน"""
    e1_rank.MUST_W = must_w
    students = {s["id"]: s for s in data["students"]}
    related = {frozenset(pair) for pair in data["related_roles"]}
    p3, nd3, violations = [], [], 0

    for job in data["jobs"]:
        applicants = [(a["id"], students[a["student"]]) for a in data["applications"] if a["job"] == job["id"]]
        rows = e1_rank.rank(job, applicants)
        rows.sort(key=lambda r: r["missing"])  # เปิดกฎ Must ก่อนเสมอ ไม่ว่า e1_rank.py จะตั้งไว้แบบใด (ลำดับเดิมในกลุ่มคงอยู่)

        rels = []  # เฉลยของแต่ละอันดับ: 2 ตรงสาย, 1 ใกล้เคียง, 0 ไม่เกี่ยว
        for r in rows:
            role = students[r["student"]]["role"]
            rels.append(2 if role == job["role"] else 1 if frozenset((role, job["role"])) in related else 0)
        p3.append(e1_rank.precision(rels, 3))
        nd3.append(e1_rank.ndcg(rels, 3))

        above = 0
        for r in rows:
            if r["missing"]:
                above += 1
            else:
                violations += above

    return st.mean(p3), st.mean(nd3), violations


results = {}
print(f"{'SEED':>5} | {'P@3 w=2':>8} {'P@3 w=5':>8} | {'NDCG w=2':>8} {'NDCG w=5':>8} | ผิดกฎ")
for seed in SEEDS:
    e1_data.SEED = seed
    data = e1_data.generate()
    a, b = (evaluate(data, w) for w in WEIGHTS)
    results[seed] = (a, b)
    print(f"{seed:>5} | {a[0]:8.4f} {b[0]:8.4f} | {a[1]:8.4f} {b[1]:8.4f} | {a[2] + b[2]}")

print()
for i, name in ((0, "P@3"), (1, "NDCG@3")):
    diff = [b[i] - a[i] for a, b in results.values()]
    win = sum(d > 1e-9 for d in diff)
    lose = sum(d < -1e-9 for d in diff)
    print(f"{name:7}: w=5 ชนะ {win} | แพ้ {lose} | เสมอ {len(diff) - win - lose} "
          f"| ต่างเฉลี่ย {st.mean(diff):+.4f} (ต่ำสุด {min(diff):+.4f}, สูงสุด {max(diff):+.4f})")
