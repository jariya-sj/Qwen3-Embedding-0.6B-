"""E1 ขั้นที่ 2: จัดอันดับผู้สมัครแบบไม่ใช้ AI แล้ววัดผล (อ่าน e1_data.json)

คะแนน = 0.8 x Weighted + 0.2 x Cosine   (Must-have น้ำหนัก 2, Nice-to-have น้ำหนัก 1)
ลำดับ = Must-have ที่ขาด (น้อยก่อน) > คะแนน > วันฝึกที่ทับกัน > GPA > สมัครก่อน
ใช้กติกาและตัววัดเดียวกับ Dek-intern-matching/matching (engine.py, experiments.py)
"""
import json
import math
import random
import statistics as st
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
MUST_W, NICE_W, ALPHA = 5,1, 0.8


def score(skills, job):
    must, nice = set(job["must"]), set(job["nice"])
    total = MUST_W * len(must) + NICE_W * len(nice)
    weighted = (MUST_W * len(skills & must) + NICE_W * len(skills & nice)) / total * 100
    wanted = must | nice
    cosine = len(skills & wanted) / math.sqrt(len(skills) * len(wanted)) * 100
    return ALPHA * weighted + (1 - ALPHA) * cosine


def overlap_days(a, b):
    start = max(date.fromisoformat(a["start"]), date.fromisoformat(b["start"]))
    end = min(date.fromisoformat(a["end"]), date.fromisoformat(b["end"]))
    return max(0, (end - start).days + 1)


def rank(job, applicants):
    """applicants = [(id ใบสมัคร, นักศึกษา)] คืนรายการเรียงอันดับ  ห้ามอ่าน s["role"] ในฟังก์ชันนี้"""
    rows = []
    for app_id, s in applicants:
        skills = set(s["skills"])
        rows.append({"app": app_id, "student": s["id"],
                     "missing": len(set(job["must"]) - skills),
                     "score": score(skills, job),
                     "overlap": overlap_days(s, job), "gpa": s["gpa"]})
    rows.sort(key=lambda r: (r["missing"], -round(r["score"], 6), -r["overlap"], -r["gpa"], r["app"]))
    # rows.sort(key=lambda r: (-round(r["score"], 6), -r["overlap"], -r["gpa"], r["app"])) # ลองไม่เอาน้ำหนักของ must,nict มาเกี่ยว
    return rows


def ndcg(rels, k):
    def dcg(xs):
        return sum((2 ** r - 1) / math.log2(i + 2) for i, r in enumerate(xs[:k]))

    ideal = dcg(sorted(rels, reverse=True))
    return dcg(rels) / ideal if ideal > 0 else 0.0


def precision(rels, k):
    return sum(1 for r in rels[:k] if r == 2) / k


def main():
    data = json.loads((HERE / "e1_data.json").read_text(encoding="utf-8"))
    students = {s["id"]: s for s in data["students"]}
    related = {frozenset(pair) for pair in data["related_roles"]}

    def relevance(sid, job):  # เฉลย ใช้ตอนวัดผลเท่านั้น
        role = students[sid]["role"]
        if role == job["role"]:
            return 2
        return 1 if frozenset((role, job["role"])) in related else 0

    rng = random.Random(0)
    m = {k: [] for k in ("nd3", "nd5", "p3", "nd3_random", "p3_random", "lack_nd3", "share_full", "rel_full")}
    violations, rankings = 0, {}

    for job in data["jobs"]:
        applicants = [(a["id"], students[a["student"]]) for a in data["applications"] if a["job"] == job["id"]]
        rows = rank(job, applicants)
        rankings[job["id"]] = [r["student"] for r in rows]
        rels = [relevance(r["student"], job) for r in rows]
        m["nd3"].append(ndcg(rels, 3))
        m["nd5"].append(ndcg(rels, 5))
        m["p3"].append(precision(rels, 3))

        for _ in range(100):  # เรียงมั่ว 100 รอบ ไว้เป็นเส้นเทียบ
            mixed = rng.sample(rels, len(rels))
            m["nd3_random"].append(ndcg(mixed, 3))
            m["p3_random"].append(precision(mixed, 3))

        full = [r for r in rows if r["missing"] == 0]
        lacking = [r for r in rows if r["missing"] > 0]
        m["share_full"].append(len(full) / len(rows))
        if full:
            m["rel_full"].append(st.mean(relevance(r["student"], job) for r in full))
        if lacking:
            m["lack_nd3"].append(ndcg([relevance(r["student"], job) for r in lacking], 3))

        above = 0  # คนที่ขาด Must อยู่เหนือคนที่ครบ = ผิดกฎ
        for r in rows:
            if r["missing"]:
                above += 1
            else:
                violations += above

    print("===== ตัวอย่าง: 5 อันดับแรกของงานที่ 1 =====")
    job = data["jobs"][0]
    print(f"ตำแหน่ง {job['role']} | Must {job['must']} | Nice {job['nice']}")
    applicants = [(a["id"], students[a["student"]]) for a in data["applications"] if a["job"] == job["id"]]
    for i, r in enumerate(rank(job, applicants)[:5], 1):
        s = students[r["student"]]
        print(f"{i}. นศ.{s['id']:3d} ขาด Must {r['missing']} | คะแนน {r['score']:5.1f} | "
              f"เฉลย {relevance(s['id'], job)} ({s['role']})")

    print("\n===== ผลรวม E1 (เฉลี่ย 100 งาน) =====")
    for label, key in (("NDCG@3", "nd3"), ("NDCG@5", "nd5"), ("P@3", "p3")):
        print(f"{label:28} {st.mean(m[key]):.4f}")
    print(f"{'NDCG@3 ถ้าเรียงมั่ว':28} {st.mean(m['nd3_random']):.4f}")
    print(f"{'P@3 ถ้าเรียงมั่ว':28} {st.mean(m['p3_random']):.4f}")
    print(f"{'NDCG@3 เฉพาะคนที่ขาด Must':28} {st.mean(m['lack_nd3']):.4f}")
    print(f"{'สัดส่วนผู้สมัครที่ Must ครบ':28} {st.mean(m['share_full']):.1%}")
    print(f"{'เฉลยเฉลี่ยของคนที่ Must ครบ':28} {st.mean(m['rel_full']):.3f}")
    print(f"{'ผิดกฎ Must-have':28} {violations}")

    (HERE / "e1_ranking.json").write_text(json.dumps(rankings), encoding="utf-8")
    print("\nบันทึกอันดับแล้ว: e1_ranking.json (ไว้เทียบกับ E3)")


if __name__ == "__main__":
    main()
