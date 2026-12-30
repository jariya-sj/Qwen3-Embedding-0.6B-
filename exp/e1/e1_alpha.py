"""E1: เลือกค่า ALPHA จากข้อมูลชุด 1-10 แล้วยืนยันกับชุดใหม่ 11-20

ไม่เขียนไฟล์ใดๆ  ล็อก MUST_W=5, NICE_W=1 และเปิดกฎ Must ก่อนเสมอ
เกณฑ์ที่ตั้งก่อนดูผล
  เลือก : ALPHA ตัวมากที่สุดที่ NDCG@3 เฉลี่ย ต่ำกว่าค่าสูงสุดไม่เกิน 0.005
  ยืนยัน: ค่าที่เลือกต้องชนะ 0.8 อย่างน้อย 8 จาก 10 ชุดใหม่

วิธีรัน:  python e1_alpha.py        (ทำครบสองขั้น)
          python e1_alpha.py 42     (พิมพ์ตารางของชุด 42 ไว้เทียบกับที่ทำมือ)
"""
import statistics as st
import sys

import e1_data   # ตัวสร้างข้อมูลเดิม
import e1_rank   # ตัวจัดอันดับเดิม

ALPHAS = (1.0, 0.8, 0.6, 0.4, 0.2, 0.0)
CURRENT, TOLERANCE, NEED_WINS = 0.8, 0.005, 8
e1_rank.MUST_W, e1_rank.NICE_W = 5, 1


def evaluate(data, alpha):
    """คืน (NDCG@3, P@3) เฉลี่ยจากทุกงานของข้อมูลชุดหนึ่ง"""
    e1_rank.ALPHA = alpha
    students = {s["id"]: s for s in data["students"]}
    related = {frozenset(pair) for pair in data["related_roles"]}
    nd3, p3 = [], []
    for job in data["jobs"]:
        applicants = [(a["id"], students[a["student"]]) for a in data["applications"] if a["job"] == job["id"]]
        rows = e1_rank.rank(job, applicants)
        rows.sort(key=lambda r: r["missing"])  # เปิดกฎ Must ก่อน ไม่ว่า e1_rank.py ตั้งไว้แบบใด
        rels = []  # เฉลย: 2 ตรงสาย, 1 ใกล้เคียง, 0 ไม่เกี่ยว
        for r in rows:
            role = students[r["student"]]["role"]
            rels.append(2 if role == job["role"] else 1 if frozenset((role, job["role"])) in related else 0)
        nd3.append(e1_rank.ndcg(rels, 3))
        p3.append(e1_rank.precision(rels, 3))
    return st.mean(nd3), st.mean(p3)


def make(seed):
    e1_data.SEED = seed
    return e1_data.generate()


def table(seeds):
    """เฉลี่ยผลของทุก ALPHA บนข้อมูลหลายชุด แล้วพิมพ์เป็นตาราง"""
    datasets = [make(s) for s in seeds]
    result = {}
    for alpha in ALPHAS:
        scores = [evaluate(d, alpha) for d in datasets]
        result[alpha] = (st.mean(x[0] for x in scores), st.mean(x[1] for x in scores))
    best = max(v[0] for v in result.values())
    print(f"{'ALPHA':>5} | {'NDCG@3':>7} {'P@3':>7} | {'ห่างสูงสุด':>9} | เข้าเกณฑ์")
    for alpha, (nd3, p3) in result.items():
        ok = "ผ่าน" if best - nd3 <= TOLERANCE else "-"
        print(f"{alpha:5.1f} | {nd3:7.4f} {p3:7.4f} | {best - nd3:9.4f} | {ok}")
    return max(a for a, v in result.items() if best - v[0] <= TOLERANCE)


def confirm(chosen, seeds):
    print(f"\n===== ขั้นที่ 2: ยืนยัน ALPHA {chosen} เทียบกับ {CURRENT} บนชุดใหม่ =====")
    print(f"{'SEED':>5} | {CURRENT:>7} {chosen:>7} | ต่าง")
    diffs = []
    for seed in seeds:
        data = make(seed)
        old, new = evaluate(data, CURRENT)[0], evaluate(data, chosen)[0]
        diffs.append(new - old)
        print(f"{seed:>5} | {old:7.4f} {new:7.4f} | {new - old:+.4f}")
    wins = sum(d > 1e-9 for d in diffs)
    print(f"\nชนะ {wins} จาก {len(diffs)} | ต่างเฉลี่ย {st.mean(diffs):+.4f}")
    print("สรุป:", f"ผ่าน ใช้ ALPHA = {chosen}" if wins >= NEED_WINS else f"ไม่ผ่าน คง {CURRENT}")


def main():
    if len(sys.argv) > 1:
        table([int(x) for x in sys.argv[1:]])
        return
    print("===== ขั้นที่ 1: เลือก ALPHA จากข้อมูลชุด 1-10 (ค่าเฉลี่ย) =====")
    chosen = table(range(1, 11))
    print(f"\nค่าที่เลือกตามเกณฑ์: {chosen}")
    if chosen == CURRENT:
        print("ตรงกับค่าเดิม ไม่ต้องยืนยัน")
        return
    confirm(chosen, range(11, 21))


if __name__ == "__main__":
    main()
