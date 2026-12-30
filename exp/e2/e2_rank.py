"""E2: จัดอันดับด้วย Qwen3 อย่างเดียว แล้วเทียบกับ E1 บนข้อมูลชุดเดียวกัน

คะแนน E2 = cosine ระหว่าง "เวกเตอร์เฉลี่ยของทักษะผู้สมัคร" กับ "เวกเตอร์เฉลี่ยของทักษะในประกาศ" x 100
(สูตรเดียวกับ semantic_detail ใน Dek-intern-matching ไม่มีน้ำหนัก Must / Nice ในคะแนน)
ใช้เวกเตอร์ชุด related จาก E0 จึงไม่ต้องโหลดโมเดล
"""
import json
import statistics as st
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "e1"))
import e1_rank  # ใช้ตัวคิดคะแนน E1 และตัววัดผลเดิม

e1_rank.MUST_W, e1_rank.NICE_W, e1_rank.ALPHA = 5, 1, 0.2  # ค่าที่เลือกจาก E1

# ---------- เวกเตอร์ของทักษะ ----------
npz = np.load(HERE.parent / "e0" / "vectors_e0.npz")
VEC = {str(name): v for name, v in zip(npz["skills"], npz["related"])}


def mean_vector(skills):
    """เฉลี่ยเวกเตอร์ของทุกทักษะ แล้วปรับความยาวเป็น 1"""
    m = np.mean([VEC[s] for s in skills], axis=0)
    return m / np.linalg.norm(m)


def semantic_score(skills, job):
    return float(mean_vector(skills) @ mean_vector(job["must"] + job["nice"])) * 100


def control_score(skills, job):
    """ตัวควบคุม: Cosine นับทักษะที่ตรงกันอย่างเดียว (ไม่มีน้ำหนัก Must/Nice ไม่มีโมเดล)"""
    s, wanted = set(skills), set(job["must"] + job["nice"])
    return len(s & wanted) / (len(s) * len(wanted)) ** 0.5 * 100


def order(rows, must_first):
    """เรียง: (Must ที่ขาด ถ้าเปิดกฎ) > คะแนน > วันทับกัน > GPA > สมัครก่อน"""
    return sorted(rows, key=lambda r: (r["missing"] if must_first else 0,
                                       -round(r["score"], 6), -r["overlap"], -r["gpa"], r["app"]))


def main():
    data = json.loads((HERE.parent / "e1" / "e1_data.json").read_text(encoding="utf-8"))
    students = {s["id"]: s for s in data["students"]}
    related = {frozenset(pair) for pair in data["related_roles"]}

    def relevance(sid, job):  # เฉลย ใช้ตอนวัดผลเท่านั้น
        role = students[sid]["role"]
        if role == job["role"]:
            return 2
        return 1 if frozenset((role, job["role"])) in related else 0

    names = ["E1", "ควบคุม", "E2 เปิดกฎ", "E2 ปิดกฎ"]
    m = {n: {"nd3": [], "nd5": [], "p3": [], "lack": [], "viol": 0, "changed": 0} for n in names}
    rankings, example = {}, None

    for job in data["jobs"]:
        applicants = [(a["id"], students[a["student"]]) for a in data["applications"] if a["job"] == job["id"]]
        base = e1_rank.rank(job, applicants)
        semantic = [{**r, "score": semantic_score(students[r["student"]]["skills"], job)} for r in base]
        control = [{**r, "score": control_score(students[r["student"]]["skills"], job)} for r in base]
        results = {"E1": order(base, True),
                   "ควบคุม": order(control, True),
                   "E2 เปิดกฎ": order(semantic, True),
                   "E2 ปิดกฎ": order(semantic, False)}
        top3_e1 = {r["student"] for r in results["E1"][:3]}

        for name, rows in results.items():
            rels = [relevance(r["student"], job) for r in rows]
            x = m[name]
            x["nd3"].append(e1_rank.ndcg(rels, 3))
            x["nd5"].append(e1_rank.ndcg(rels, 5))
            x["p3"].append(e1_rank.precision(rels, 3))
            lacking = [relevance(r["student"], job) for r in rows if r["missing"]]
            if lacking:
                x["lack"].append(e1_rank.ndcg(lacking, 3))
            x["changed"] += {r["student"] for r in rows[:3]} != top3_e1
            above = 0
            for r in rows:
                if r["missing"]:
                    above += 1
                else:
                    x["viol"] += above

        rankings[job["id"]] = [r["student"] for r in results["E2 เปิดกฎ"]]
        if job["id"] == 1:
            example = (job, results)

    job, results = example
    print("===== ตัวอย่างงานที่ 1: 5 อันดับแรก =====")
    print(f"ตำแหน่ง {job['role']} | Must {job['must']} | Nice {job['nice']}")
    for name in ("E1", "E2 เปิดกฎ"):
        print(f"\n-- {name} --")
        for i, r in enumerate(results[name][:5], 1):
            print(f"{i}. นศ.{r['student']:3d} ขาด Must {r['missing']} | คะแนน {r['score']:5.1f} | "
                  f"เฉลย {relevance(r['student'], job)} ({students[r['student']]['role']})")

    print("\n===== ผลรวม (เฉลี่ย 100 งาน) =====")
    print(f"{'':24}" + "".join(f"{n:>12}" for n in names))

    def row(label, f):
        print(f"{label:24}" + "".join(f"{f(m[n]):>12}" for n in names))

    row("NDCG@3", lambda x: f"{st.mean(x['nd3']):.4f}")
    row("NDCG@5", lambda x: f"{st.mean(x['nd5']):.4f}")
    row("P@3", lambda x: f"{st.mean(x['p3']):.4f}")
    row("NDCG@3 คนที่ขาด Must", lambda x: f"{st.mean(x['lack']):.4f}")
    row("ผิดกฎ Must-have", lambda x: str(x["viol"]))
    row("งานที่ Top-3 ต่างจาก E1", lambda x: str(x["changed"]))

    (HERE / "e2_ranking.json").write_text(json.dumps(rankings), encoding="utf-8")


if __name__ == "__main__":
    main()
