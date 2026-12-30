"""E3: แบบผสม = สูตร E1 + Qwen3 ให้คะแนนบางส่วนกับทักษะที่ผู้สมัครขาด

ทักษะที่ตรง        -> ได้น้ำหนักเต็ม (เหมือน E1)
ทักษะที่ขาด        -> หาทักษะของผู้สมัครที่ใกล้ที่สุด ถ้าความใกล้ >= THETA ได้ น้ำหนัก x min(CAP, ความใกล้)
กฎ Must ก่อน      -> เปิดเสมอ และคะแนนบางส่วนไม่นับว่า "มี" ทักษะนั้น (AI ไม่รับรองทักษะ)

เกณฑ์ที่ตั้งก่อนดูผล: บอกว่าช่วย เมื่อ E3 (หรือ E2) ชนะ E1 ที่ NDCG@3 อย่างน้อย 8 จาก 10 ชุด
E2 ให้ตัดสินจากชุดใหม่ 11-20 ที่ ALPHA 0.2 :  python e3_rank.py 11 12 13 14 15 16 17 18 19 20
ไม่เขียนไฟล์ใดๆ  วิธีรัน:  python e3_rank.py        (ชุด 1-10)
                        python e3_rank.py 42     (ชุดที่ระบุ)
"""
import statistics as st
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "e1"))
sys.path.insert(0, str(HERE.parent / "e2"))
import e1_data   # ตัวสร้างข้อมูล
import e1_rank   # คะแนน E1 และตัววัด
import e2_rank   # คะแนน E2 (import จะตั้งค่า e1_rank เราตั้งทับด้านล่าง)

MUST_W, NICE_W = 5, 1
THETA, CAP = 0.6, 0.5
ALPHAS = (0.2, 0.8)          # 0.2 = ค่าที่เลือก, 0.8 = ค่าเดิม (โมเดลมีเสียงมากขึ้น)
SEEDS = [int(x) for x in sys.argv[1:]] or list(range(1, 11))
e1_rank.MUST_W, e1_rank.NICE_W = MUST_W, NICE_W

VEC = e2_rank.VEC            # เวกเตอร์ related จาก E0


def best_match(need, skills):
    """ทักษะของผู้สมัครที่ใกล้ need ที่สุด คืน (ความใกล้, ชื่อ)"""
    return max((float(VEC[need] @ VEC[s]), s) for s in skills)


def hybrid_score(skills, job, alpha):
    skills = set(skills)
    wanted = set(job["must"]) | set(job["nice"])
    total, got = 0.0, 0.0
    for need, w in [(x, MUST_W) for x in job["must"]] + [(x, NICE_W) for x in job["nice"]]:
        total += w
        if need in skills:
            got += w
            continue
        sim, _ = best_match(need, skills)
        if sim >= THETA:
            got += w * min(CAP, sim)
    weighted = got / total * 100
    cosine = len(skills & wanted) / (len(skills) * len(wanted)) ** 0.5 * 100  # นับเฉพาะทักษะที่ตรง
    return alpha * weighted + (1 - alpha) * cosine


def run_seed(data, alpha):
    """จัดอันดับทุกงานด้วย E1, E2, E3 บนข้อมูลชุดเดียวกัน"""
    e1_rank.ALPHA = alpha
    students = {s["id"]: s for s in data["students"]}
    related = {frozenset(pair) for pair in data["related_roles"]}
    m = {n: {"nd3": [], "p3": [], "lack": [], "changed": 0} for n in ("E1", "E2", "E3")}

    for job in data["jobs"]:
        applicants = [(a["id"], students[a["student"]]) for a in data["applications"] if a["job"] == job["id"]]
        base = e1_rank.rank(job, applicants)
        results = {"E1": e2_rank.order(base, True)}
        for name, fn in (("E2", lambda sk: e2_rank.semantic_score(sk, job)),
                         ("E3", lambda sk: hybrid_score(sk, job, alpha))):
            rows = [{**r, "score": fn(students[r["student"]]["skills"])} for r in base]
            results[name] = e2_rank.order(rows, True)
        top3_e1 = {r["student"] for r in results["E1"][:3]}

        for name, rows in results.items():
            rels = []
            for r in rows:
                role = students[r["student"]]["role"]
                rels.append(2 if role == job["role"] else 1 if frozenset((role, job["role"])) in related else 0)
            m[name]["nd3"].append(e1_rank.ndcg(rels, 3))
            m[name]["p3"].append(e1_rank.precision(rels, 3))
            lacking = [rel for rel, r in zip(rels, rows) if r["missing"]]
            if lacking:
                m[name]["lack"].append(e1_rank.ndcg(lacking, 3))
            m[name]["changed"] += {r["student"] for r in rows[:3]} != top3_e1

    return {n: (st.mean(x["nd3"]), st.mean(x["p3"]), st.mean(x["lack"]), x["changed"]) for n, x in m.items()}


def main():
    datasets = {}
    for seed in SEEDS:
        e1_data.SEED = seed
        datasets[seed] = e1_data.generate()

    for alpha in ALPHAS:
        results = {seed: run_seed(d, alpha) for seed, d in datasets.items()}
        print(f"\n===== ALPHA = {alpha} | theta {THETA} cap {CAP} =====")
        print(f"{'SEED':>5} | {'NDCG@3 E1':>9} {'E3':>7} {'ต่าง':>8} | {'ขาด Must E1':>11} {'E3':>7}")
        for seed, r in results.items():
            a, b = r["E1"], r["E3"]
            print(f"{seed:>5} | {a[0]:9.4f} {b[0]:7.4f} {b[0] - a[0]:+8.4f} | {a[2]:11.4f} {b[2]:7.4f}")

        print(f"\n{'เฉลี่ยทุกชุด':20}{'E1':>9}{'E2':>9}{'E3':>9}")
        for i, label, fmt in ((0, "NDCG@3", ".4f"), (1, "P@3", ".4f"),
                              (2, "NDCG@3 คนขาด Must", ".4f"), (3, "งาน Top-3 ต่างจาก E1", ".1f")):
            print(f"{label:20}" + "".join(f"{st.mean(r[n][i] for r in results.values()):9{fmt}}"
                                          for n in ("E1", "E2", "E3")))

        for name in ("E2", "E3"):
            for i, label in ((0, "NDCG@3"), (2, "คนขาด Must")):
                d = [r[name][i] - r["E1"][i] for r in results.values()]
                win, lose = sum(x > 1e-9 for x in d), sum(x < -1e-9 for x in d)
                print(f"{name} เทียบ E1 ({label}): ชนะ {win} แพ้ {lose} เสมอ {len(d) - win - lose} "
                      f"| ต่างเฉลี่ย {st.mean(d):+.4f}")


if __name__ == "__main__":
    main()
