"""E4: ถ้าเอาระดับทักษะมาคูณคะแนน อันดับเปลี่ยนมากแค่ไหน

ระดับ: มืออาชีพ x1.0, ปานกลาง x0.8, พื้นฐาน x0.6  (คูณเฉพาะแต้มทักษะที่ตรง ในส่วน Weighted)
Cosine, กฎ Must ก่อน และการตัดสินคะแนนเสมอ เหมือน E1
ระดับเป็นค่าสุ่ม ไม่มีเฉลย จึงวัดได้แค่ว่าอันดับ "เปลี่ยน" ไม่ได้บอกว่า "ดีขึ้น"

เกณฑ์ที่ตั้งก่อนดูผล (ALPHA 0.2, คำถามที่ 1):
  อันดับ 1 เปลี่ยนน้อยกว่า 10 จาก 100 งาน -> มีผลน้อย ให้โชว์ระดับอย่างเดียว ไม่เอาเข้าคะแนน

ไม่เขียนไฟล์ใดๆ  วิธีรัน:  python e4_level.py        (ชุด 1-10)
                        python e4_level.py 42     (ชุดที่ระบุ)
"""
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "e1"))
import e1_data   # ตัวสร้างข้อมูล
import e1_rank   # สูตร E1

MUST_W, NICE_W = 5, 1
ALPHAS = (0.2, 0.8)
MULT = {3: 1.0, 2: 0.8, 1: 0.6}     # 3 มืออาชีพ, 2 ปานกลาง, 1 พื้นฐาน
OVERRATE = 0.5                      # โอกาสที่เลือกระดับสูงกว่าจริง 1 ขั้น (ต่อหนึ่งทักษะ)
LIMIT = 10
SEEDS = [int(x) for x in sys.argv[1:]] or list(range(1, 11))


def assign_levels(data, seed):
    """คืน (ระดับจริง, ระดับที่แจ้ง) แบบ {(นักศึกษา, ทักษะ): 1-3}"""
    rng = random.Random(1000 + seed)
    true, reported = {}, {}
    for s in data["students"]:
        for skill in s["skills"]:
            level = rng.choice([1, 2, 3])
            true[s["id"], skill] = level
            reported[s["id"], skill] = min(3, level + (rng.random() < OVERRATE))
    return true, reported


def rank(job, applicants, alpha, levels):
    """levels=None คือไม่ใช้ระดับ (E1 ปกติ)"""
    must, nice = set(job["must"]), set(job["nice"])
    total = MUST_W * len(must) + NICE_W * len(nice)
    rows = []
    for app_id, s in applicants:
        skills = set(s["skills"])

        def m(skill):
            return 1.0 if levels is None else MULT[levels[s["id"], skill]]

        got = sum(MUST_W * m(x) for x in must if x in skills) + sum(NICE_W * m(x) for x in nice if x in skills)
        cosine = len(skills & (must | nice)) / (len(skills) * len(must | nice)) ** 0.5 * 100
        rows.append((len(must - skills), -round(alpha * got / total * 100 + (1 - alpha) * cosine, 6),
                     -e1_rank.overlap_days(s, job), -s["gpa"], app_id, s["id"]))
    return [r[-1] for r in sorted(rows)]


def kendall_tau(a, b):
    """1 = เรียงเหมือนกันทุกคู่, 0 = เหมือนสุ่ม"""
    pos = {x: i for i, x in enumerate(b)}
    seq = [pos[x] for x in a]
    n = len(seq)
    disc = sum(seq[i] > seq[j] for i in range(n) for j in range(i + 1, n))
    return 1 - 2 * disc / (n * (n - 1) / 2)


def compare(before, after):
    """before/after = อันดับของทุกงาน คืน (งานที่อันดับ 1 เปลี่ยน, คนเดิมใน Top-3, Kendall tau)"""
    return (sum(a[0] != b[0] for a, b in zip(before, after)),
            st.mean(len(set(a[:3]) & set(b[:3])) for a, b in zip(before, after)),
            st.mean(kendall_tau(a, b) for a, b in zip(before, after)))


def run_seed(data, seed, alpha):
    students = {s["id"]: s for s in data["students"]}
    true, reported = assign_levels(data, seed)
    lists = [(job, [(a["id"], students[a["student"]]) for a in data["applications"] if a["job"] == job["id"]])
             for job in data["jobs"]]
    plain, with_true, with_reported = ([rank(j, ap, alpha, lv) for j, ap in lists]
                                       for lv in (None, true, reported))
    return compare(plain, with_true), compare(with_true, with_reported)


def main():
    datasets = {}
    for seed in SEEDS:
        e1_data.SEED = seed
        datasets[seed] = e1_data.generate()

    for alpha in ALPHAS:
        results = [run_seed(d, seed, alpha) for seed, d in datasets.items()]
        print(f"\n===== ALPHA = {alpha} (เฉลี่ย {len(results)} ชุด ชุดละ 100 งาน) =====")
        print(f"{'':44}{'อันดับ1เปลี่ยน':>14}{'เหมือนเดิมใน Top-3':>20}{'Kendall':>9}")
        for i, label in enumerate(("1) ไม่ใช้ระดับ -> ใช้ระดับ", "2) ระดับจริง -> แจ้งเกินจริง")):
            top1, top3, tau = (st.mean(r[i][k] for r in results) for k in range(3))
            print(f"{label:44}{top1:11.1f} งาน{top3:14.2f} จาก 3{tau:12.3f}")
        if alpha == 0.2:
            top1 = st.mean(r[0][0] for r in results)
            print(f"สรุปตามเกณฑ์: อันดับ 1 เปลี่ยน {top1:.1f} งาน -> "
                  + ("มีผลน้อย โชว์ระดับอย่างเดียว" if top1 < LIMIT else "มีผลมาก ต้องคุยต่อว่าจะใช้ไหม"))


if __name__ == "__main__":
    main()
