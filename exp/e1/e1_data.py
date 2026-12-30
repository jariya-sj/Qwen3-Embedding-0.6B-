"""E1 ขั้นที่ 1: สร้างข้อมูลจำลอง (นักศึกษา 500 คน, ประกาศงาน 100 งาน) เก็บเป็น e1_data.json

- ข้อมูลทั้งหมดเป็นของจำลอง ไม่ใช้ฐานข้อมูล ไม่ใช้โมเดล
- แบบจำลองดัดแปลงจาก Dek-intern-matching/matching/simulation.py (ไม่ได้แก้ไฟล์นั้น)
- นักศึกษาแต่ละคนมี "สายงานจริง" ซ่อนอยู่ ใช้เป็นเฉลย: 2 = ตรงสาย, 1 = สายใกล้เคียง, 0 = ไม่เกี่ยว
  ตัวจัดอันดับห้ามอ่านช่อง role ของนักศึกษา อ่านได้เฉพาะตอนวัดผล
"""
import json
import random
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # skill_catalog.py อยู่ใน exp/
from skill_catalog import SKILLS

N_JOBS = 100
N_STUDENTS = 500
APPS_PER_STUDENT = 12
SEED = 42

# ตำแหน่ง: (ทักษะหลัก, ทักษะเสริม)
ROLES = {
    "Web Developer": (["HTML", "CSS", "JavaScript", "PHP", "MySQL"], ["Laravel", "Git", "Tailwind CSS", "React", "Node.js", "REST API", "Bootstrap"]),
    "Frontend Developer": (["HTML", "CSS", "JavaScript", "React"], ["TypeScript", "Vue.js", "Next.js", "Tailwind CSS", "Figma", "Git", "GitHub"]),
    "Backend Developer": (["Python", "Django", "SQL", "REST API", "MySQL"], ["PostgreSQL", "Flask", "FastAPI", "Docker", "Git", "Linux"]),
    "Full-Stack Developer": (["JavaScript", "React", "Node.js", "SQL"], ["TypeScript", "MongoDB", "PostgreSQL", "Express.js", "REST API", "Docker", "Git"]),
    "Mobile App Developer": (["Flutter", "Dart", "Kotlin", "Java"], ["React Native", "Swift", "Android Studio", "Firebase", "REST API", "Git"]),
    "Data Analyst": (["SQL", "Python", "Power BI", "Excel"], ["Tableau", "Pandas", "Statistics", "Data Visualization", "Google Sheets"]),
    "Data Engineer": (["Python", "SQL", "PostgreSQL", "Apache Spark"], ["Hadoop", "Docker", "Linux", "MongoDB", "Pandas", "Git"]),
    "Software Tester (QA)": (["Postman", "REST API", "Selenium"], ["Playwright", "JUnit", "Python", "Java", "SQL", "Git"]),
    "UX/UI Designer": (["Figma", "Wireframing", "Prototyping"], ["Adobe XD", "Photoshop", "HTML", "CSS"]),
    "DevOps Engineer": (["Docker", "Linux", "Git", "CI/CD"], ["Kubernetes", "Jenkins", "GitHub Actions", "AWS", "Bash"]),
    "IT Support": (["Windows Server", "Computer Networking", "Troubleshooting"], ["Linux", "Active Directory", "Microsoft Word", "SQL"]),
    "AI/ML Engineer": (["Python", "scikit-learn", "NumPy", "Pandas"], ["TensorFlow", "PyTorch", "SQL", "Docker", "Git"]),
}

RELATED = [
    ("Web Developer", "Frontend Developer"), ("Web Developer", "Full-Stack Developer"),
    ("Web Developer", "Backend Developer"), ("Frontend Developer", "Full-Stack Developer"),
    ("Frontend Developer", "UX/UI Designer"), ("Frontend Developer", "Mobile App Developer"),
    ("Backend Developer", "Full-Stack Developer"), ("Backend Developer", "Data Engineer"),
    ("Backend Developer", "DevOps Engineer"), ("Backend Developer", "Software Tester (QA)"),
    ("Data Analyst", "Data Engineer"), ("Data Analyst", "AI/ML Engineer"),
    ("Data Engineer", "AI/ML Engineer"), ("Data Engineer", "DevOps Engineer"),
    ("DevOps Engineer", "IT Support"),
]

# ทักษะใกล้เคียงที่นักศึกษาอาจมี "แทน" ทักษะหลัก
SUBSTITUTES = {
    "MySQL": ["PostgreSQL"], "PostgreSQL": ["MySQL"], "SQL": ["MySQL", "PostgreSQL"],
    "Django": ["Flask", "FastAPI"], "React": ["Vue.js", "Angular"], "Node.js": ["Express.js"],
    "JavaScript": ["TypeScript"], "PHP": ["Laravel"], "Java": ["Kotlin"], "Kotlin": ["Java"],
    "Flutter": ["React Native"], "Power BI": ["Tableau"], "Excel": ["Google Sheets"],
    "Selenium": ["Playwright"], "Figma": ["Adobe XD"], "scikit-learn": ["TensorFlow", "PyTorch"],
    "Pandas": ["NumPy"], "Apache Spark": ["Hadoop"], "CI/CD": ["Jenkins", "GitHub Actions"],
}

SKILL_COUNTS = [2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 18, 20]


def related_of(role):
    return sorted({b for a, b in RELATED if a == role} | {a for a, b in RELATED if b == role})


def unique(items):
    return list(dict.fromkeys(items))


# ทักษะที่ใช้ได้ทั้งหมดในการจำลอง (ต้องมีอยู่ใน skill_catalog ทุกตัว)
POOL = unique([s for core, extra in ROLES.values() for s in core + extra]
              + [s for k, v in SUBSTITUTES.items() for s in [k, *v]])
missing = [s for s in POOL if s not in SKILLS]
if missing:
    raise SystemExit(f"ทักษะเหล่านี้ไม่มีใน skill_catalog.py: {missing}")


def generate():
    rng = random.Random(SEED)
    roles = list(ROLES)

    jobs = []
    for i in range(1, N_JOBS + 1):
        role = roles[(i - 1) % len(roles)]
        core, extra = ROLES[role]
        total = rng.randint(3, 10)
        n_must = rng.randint(1, min(4, len(core), total - 1))
        must = rng.sample(core, n_must)
        nice_pool = [s for s in core + extra if s not in must]
        nice_pool = unique(nice_pool + [s for s in rng.sample(POOL, 4) if s not in must])
        nice = rng.sample(nice_pool, min(total - n_must, len(nice_pool)))
        created = datetime(2026, 10, 1, 8, 0) + timedelta(days=rng.randint(0, 50), hours=rng.choice([0, 1, 2, 6]))
        start = date(2027, rng.choice([5, 6]), 1)
        end = start + timedelta(days=rng.choice([60, 90, 120]))
        jobs.append({"id": i, "role": role, "must": must, "nice": nice,
                     "created": created.isoformat(), "start": start.isoformat(), "end": end.isoformat()})

    students = []
    for sid in range(1, N_STUDENTS + 1):
        role = roles[(sid - 1) % len(roles)]
        core, extra = ROLES[role]
        target = rng.choice(SKILL_COUNTS)
        skills = []
        for s in rng.sample(core, len(core)):
            if rng.random() < 0.75:
                skills.append(s)
            elif s in SUBSTITUTES and rng.random() < 0.6:
                skills.append(rng.choice(SUBSTITUTES[s]))
        skills = unique(skills)[:target]
        near = [s for r in related_of(role) for s in ROLES[r][0]]
        for pool in (extra, unique(near), POOL):
            for s in rng.sample(pool, len(pool)):
                if len(skills) >= target:
                    break
                if s not in skills:
                    skills.append(s)
        start = date(2027, rng.choice([5, 6]), rng.choice([1, 15]))
        end = start + timedelta(days=rng.choice([60, 75, 90, 120]))
        students.append({"id": sid, "role": role, "skills": skills,
                         "gpa": rng.choice([2.50, 2.75, 3.00, 3.00, 3.25, 3.25, 3.50, 3.50, 3.75, 4.00]),
                         "start": start.isoformat(), "end": end.isoformat()})

    # ใบสมัคร: 2 ใน 3 เป็นงานสายตัวเองหรือใกล้เคียง ที่เหลือสุ่ม
    pairs = []
    for s in students:
        ok_roles = {s["role"], *related_of(s["role"])}
        related = [j["id"] for j in jobs if j["role"] in ok_roles]
        n_rel = min(len(related), APPS_PER_STUDENT * 2 // 3)
        chosen = set(rng.sample(related, n_rel))
        others = [j["id"] for j in jobs if j["id"] not in chosen]
        chosen |= set(rng.sample(others, APPS_PER_STUDENT - n_rel))
        pairs += [(s["id"], jid) for jid in sorted(chosen)]
    rng.shuffle(pairs)  # id น้อย = สมัครก่อน
    applications = [{"id": i, "student": sid, "job": jid} for i, (sid, jid) in enumerate(pairs, start=1)]

    return {"seed": SEED, "related_roles": RELATED, "jobs": jobs,
            "students": students, "applications": applications}


if __name__ == "__main__":
    data = generate()
    out = Path(__file__).with_name("e1_data.json")
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    per_job = Counter(a["job"] for a in data["applications"])
    n_skills = [len(s["skills"]) for s in data["students"]]
    full = sum(1 for a in data["applications"]
               if set(data["jobs"][a["job"] - 1]["must"]) <= set(data["students"][a["student"] - 1]["skills"]))
    total = len(data["applications"])
    print(f"ประกาศงาน {len(data['jobs'])} | นักศึกษา {len(data['students'])} | ใบสมัคร {total}")
    print(f"ผู้สมัครต่องาน: ต่ำสุด {min(per_job.values())} | เฉลี่ย {total / len(data['jobs']):.1f} | สูงสุด {max(per_job.values())}")
    print(f"ทักษะต่อคน: ต่ำสุด {min(n_skills)} | เฉลี่ย {sum(n_skills) / len(n_skills):.1f} | สูงสุด {max(n_skills)}")
    print(f"ใบสมัครที่มี Must-have ครบ: {full} ({full / total:.1%})")
    print(f"บันทึกแล้ว: {out.name}")
