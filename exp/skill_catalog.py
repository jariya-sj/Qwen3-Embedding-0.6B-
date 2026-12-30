"""รายการทักษะแบบแยกประเภท สำหรับการทดลอง E0 (เทียบทักษะกับทักษะ)

โครงสร้าง: หมวด -> กลุ่มย่อย -> รายชื่อทักษะ
  - กลุ่มย่อยเดียวกัน = ทักษะที่ใช้แทนกันได้ (ชั้น 1)   เช่น MySQL กับ PostgreSQL
  - หมวดเดียวกันคนละกลุ่มย่อย หรือเป็นคู่ที่ใช้ร่วมกัน (LINKS) = เกี่ยวข้องกัน (ชั้น 2)
  - นอกนั้น = ไกล (ชั้น 3)

หมายเหตุ
  - เฉลยแบบนี้เป็น "ข้อสมมติของเรา" ไม่ใช่ความจริงตายตัว (ดู DOUBTFUL)
  - ทักษะ 40 ตัวเดิมของโปรเจกต์ Dek-intern-matching อยู่ครบ (เพื่อเทียบกับของเดิมได้)
  - หมวดใน NON_TECH ไม่ใช่ทักษะไอทีโดยตรง (ภาษา, soft skills, บัญชี, การตลาด)
    ใช้ทดสอบว่าโมเดลแยกทักษะนอกสายไอทีได้ไหม ถ้าไม่ต้องการให้เรียก include_non_tech=False

ลองรันเพื่อตรวจไฟล์:   python exp\\skill_catalog.py
"""
from itertools import combinations

CATALOG = {
    "ภาษาโปรแกรม": {
        "สคริปต์/เว็บ": ["Python", "JavaScript", "TypeScript", "PHP", "R", "Ruby"],
        "คอมไพล์/องค์กร": ["Java", "Kotlin", "C", "C++", "C#", "Go", "Swift", "Dart", "Rust", "Scala"],
        "สคริปต์ระบบ": ["Bash", "PowerShell"],
    },
    "เว็บหน้าบ้าน": {
        "มาร์กอัป/สไตล์": ["HTML", "CSS", "Tailwind CSS", "Bootstrap", "Sass"],
        "เฟรมเวิร์ก JS": ["React", "Vue.js", "Angular", "Next.js", "Svelte", "Nuxt.js"],
        "เครื่องมือ build": ["Webpack", "Vite"],
        "ไลบรารีรุ่นเก่า": ["jQuery"],
    },
    "เว็บหลังบ้านและ API": {
        "เฟรมเวิร์ก Python": ["Django", "Flask", "FastAPI"],
        "เฟรมเวิร์ก JS": ["Node.js", "Express.js", "NestJS"],
        "เฟรมเวิร์ก PHP": ["Laravel", "CodeIgniter"],
        "Java": ["Spring Boot"],
        "ระบบนิเวศ .NET": [".NET", "ASP.NET Core"],
        "Ruby": ["Ruby on Rails"],
        "สไตล์ API": ["REST API", "GraphQL"],
        "ยืนยันตัวตน": ["JWT", "OAuth"],
    },
    "ฐานข้อมูล": {
        "ตาราง (relational)": ["SQL", "MySQL", "PostgreSQL", "SQL Server", "SQLite", "MariaDB", "Oracle Database"],
        "เอกสาร/คีย์ค่า": ["MongoDB", "Firebase", "DynamoDB"],
        "แคช": ["Redis", "Memcached"],
        "ค้นหา": ["Elasticsearch"],
    },
    "มือถือ": {
        "ข้ามแพลตฟอร์ม": ["Flutter", "React Native", "Ionic"],
        "Android": ["Android Studio", "Jetpack Compose"],
        "iOS": ["Xcode", "SwiftUI"],
    },
    "ข้อมูลและวิเคราะห์": {
        "เครื่องมือ BI": ["Power BI", "Tableau", "Looker Studio", "Metabase"],
        "ไลบรารี Python": ["Pandas", "NumPy", "Matplotlib", "Seaborn", "Plotly"],
        "สเปรดชีต": ["Excel", "Google Sheets"],
        "โน้ตบุ๊ก": ["Jupyter Notebook", "Google Colab"],
        "โปรแกรมสถิติ": ["SPSS", "SAS", "Stata"],
        "คำนวณเชิงตัวเลข": ["MATLAB"],
        "สถิติ": ["Statistics"],
        "การทำภาพข้อมูล": ["Data Visualization"],
        "เตรียมข้อมูล": ["Data Cleaning"],
    },
    "วิศวกรรมข้อมูล": {
        "ประมวลผลข้อมูลใหญ่": ["Apache Spark", "Hadoop"],
        "สตรีมมิง": ["Kafka"],
        "ไปป์ไลน์": ["Apache Airflow", "dbt"],
        "คลังข้อมูล": ["BigQuery", "Snowflake", "Redshift"],
        "แนวคิด ETL": ["ETL"],
    },
    "ML/AI": {
        "ดีปเลิร์นนิง": ["TensorFlow", "PyTorch", "Keras"],
        "ML คลาสสิก": ["scikit-learn", "XGBoost"],
        "คอมพิวเตอร์วิชัน": ["OpenCV"],
        "NLP": ["spaCy", "NLTK", "Hugging Face"],
        "เฟรมเวิร์ก LLM": ["LangChain"],
        "เทคนิค LLM": ["Prompt Engineering"],
        "MLOps": ["MLflow"],
    },
    "DevOps/คลาวด์": {
        "ควบคุมเวอร์ชัน": ["Git", "GitHub", "GitLab", "Bitbucket"],
        "คลาวด์": ["AWS", "Google Cloud", "Azure"],
        "คอนเทนเนอร์": ["Docker", "Kubernetes"],
        "ระบบปฏิบัติการ": ["Linux"],
        "เว็บเซิร์ฟเวอร์": ["Nginx", "Apache HTTP Server"],
        "CI/CD": ["CI/CD", "Jenkins", "GitHub Actions"],
        "โครงสร้างพื้นฐานเป็นโค้ด": ["Terraform", "Ansible"],
        "มอนิเตอร์": ["Prometheus", "Grafana"],
    },
    "ออกแบบและมัลติมีเดีย": {
        "ออกแบบ UI": ["Figma", "Adobe XD", "Sketch"],
        "กราฟิก": ["Photoshop", "Illustrator", "Canva", "GIMP"],
        "ตัดต่อวิดีโอ": ["Premiere Pro", "DaVinci Resolve"],
        "แอนิเมชัน/3D": ["After Effects", "Blender"],
        "วิจัยผู้ใช้": ["UX Research"],
        "ต้นแบบ": ["Wireframing", "Prototyping"],
    },
    "ทดสอบ": {
        "ทดสอบ API/โหลด": ["Postman", "JMeter"],
        "ทดสอบเว็บอัตโนมัติ": ["Selenium", "Cypress", "Playwright"],
        "ทดสอบยูนิต": ["Jest", "JUnit", "PyTest"],
        "ทดสอบด้วยมือ": ["Manual Testing"],
        "ออกแบบเทสต์": ["Test Case Design"],
    },
    "เครื่องมือพัฒนา/ทำงานร่วม": {
        "ตัวแก้ไขโค้ด": ["VS Code", "IntelliJ IDEA", "PyCharm"],
        "จัดการงาน": ["Jira", "Trello", "Asana"],
        "สื่อสาร": ["Slack", "Microsoft Teams"],
        "เอกสารทีม": ["Confluence", "Notion"],
    },
    "ระบบและเครือข่าย": {
        "เครือข่าย": ["Computer Networking", "Wireshark"],
        "เซิร์ฟเวอร์": ["Windows Server", "Active Directory"],
        "เวอร์ชวลไลเซชัน": ["VMware", "VirtualBox", "Hyper-V"],
    },
    "ความปลอดภัยไซเบอร์": {
        "พื้นฐาน": ["Cybersecurity Basics"],
        "ช่องโหว่เว็บ": ["OWASP Top 10"],
        "ทดสอบเจาะระบบ": ["Penetration Testing", "Kali Linux"],
        "ความปลอดภัยเครือข่าย": ["Network Security"],
    },
    "IoT/ระบบฝังตัว": {
        "ไมโครคอนโทรลเลอร์": ["Arduino", "ESP32"],
        "คอมพิวเตอร์บอร์ดเดียว": ["Raspberry Pi"],
        "โปรโตคอล IoT": ["MQTT"],
        "เซนเซอร์": ["Sensor Integration"],
    },
    "เกม": {
        "เกมเอนจิน": ["Unity", "Unreal Engine", "Godot"],
    },
    "วิเคราะห์ระบบและบริหารโครงการ": {
        "ระเบียบวิธี Agile": ["Agile", "Scrum", "Kanban"],
        "แผนภาพออกแบบระบบ": ["UML", "ER Diagram"],
        "วิเคราะห์ความต้องการ": ["Requirement Analysis", "Business Analysis"],
        "บริหารโครงการ": ["Project Management"],
    },
    "IT Support และสำนักงาน": {
        "สนับสนุนผู้ใช้": ["Help Desk", "Troubleshooting"],
        "ฮาร์ดแวร์": ["Hardware Maintenance"],
        "เอกสาร": ["Microsoft Word", "Google Docs"],
        "นำเสนอ": ["Microsoft PowerPoint", "Google Slides"],
    },
    "CMS และอีคอมเมิร์ซ": {
        "CMS": ["WordPress", "Wix"],
        "ร้านค้าออนไลน์": ["Shopify", "WooCommerce"],
    },
    # ---- หมวดนอกสายไอที (NON_TECH) ----
    "การตลาดดิจิทัล": {
        "โฆษณาออนไลน์": ["Google Ads", "Facebook Ads"],
        "SEO": ["SEO"],
        "วิเคราะห์เว็บ": ["Google Analytics"],
        "คอนเทนต์": ["Content Writing", "Copywriting"],
        "โซเชียล": ["Social Media Management"],
    },
    "บัญชีและการเงิน": {
        "บัญชีพื้นฐาน": ["Accounting", "Bookkeeping"],
        "วิเคราะห์การเงิน": ["Financial Analysis"],
        "งบประมาณ": ["Budgeting"],
    },
    "ภาษาต่างประเทศ": {
        "อังกฤษ": ["English"],
        "จีน": ["Chinese"],
        "ญี่ปุ่น": ["Japanese"],
    },
    "ทักษะการทำงาน (Soft skills)": {
        "การสื่อสาร": ["Communication", "Presentation Skills"],
        "ทำงานเป็นทีม": ["Teamwork", "Collaboration"],
        "การคิด": ["Problem Solving", "Critical Thinking"],
        "บริหารตนเอง": ["Time Management", "Adaptability"],
    },
}

NON_TECH = {"การตลาดดิจิทัล", "บัญชีและการเงิน", "ภาษาต่างประเทศ", "ทักษะการทำงาน (Soft skills)"}

# คู่ที่ "ใช้ร่วมกัน" แต่ไม่ใช่ของทดแทนกัน (ภาษา <-> เฟรมเวิร์ก/เครื่องมือของมัน) นับเป็นชั้น 2
LINKS = [
    # Python กับระบบนิเวศ
    ("Python", "Django"), ("Python", "Flask"), ("Python", "FastAPI"),
    ("Python", "Pandas"), ("Python", "NumPy"), ("Python", "Matplotlib"),
    ("Python", "Seaborn"), ("Python", "Plotly"), ("Python", "scikit-learn"),
    ("Python", "XGBoost"), ("Python", "TensorFlow"), ("Python", "PyTorch"),
    ("Python", "Keras"), ("Python", "OpenCV"), ("Python", "Jupyter Notebook"),
    ("Python", "Google Colab"), ("Python", "spaCy"), ("Python", "NLTK"),
    ("Python", "Hugging Face"), ("Python", "LangChain"), ("Python", "MLflow"),
    ("Python", "PyTest"), ("Python", "Apache Airflow"), ("Python", "Raspberry Pi"),
    # JavaScript / TypeScript
    ("JavaScript", "React"), ("JavaScript", "Vue.js"), ("JavaScript", "Angular"),
    ("JavaScript", "Next.js"), ("JavaScript", "Svelte"), ("JavaScript", "Nuxt.js"),
    ("JavaScript", "Node.js"), ("JavaScript", "Express.js"), ("JavaScript", "NestJS"),
    ("JavaScript", "React Native"), ("JavaScript", "Ionic"), ("JavaScript", "HTML"),
    ("JavaScript", "CSS"), ("JavaScript", "jQuery"), ("JavaScript", "Webpack"),
    ("JavaScript", "Vite"), ("JavaScript", "Jest"),
    ("TypeScript", "React"), ("TypeScript", "Angular"), ("TypeScript", "Next.js"),
    ("TypeScript", "Node.js"), ("TypeScript", "NestJS"),
    ("Vue.js", "Nuxt.js"), ("MongoDB", "Node.js"),
    # ภาษาอื่นกับเฟรมเวิร์กของมัน
    ("PHP", "Laravel"), ("PHP", "CodeIgniter"), ("PHP", "WordPress"), ("PHP", "MySQL"),
    ("Java", "Spring Boot"), ("Java", "Android Studio"), ("Java", "JUnit"), ("Java", "IntelliJ IDEA"),
    ("Kotlin", "Android Studio"), ("Kotlin", "Jetpack Compose"),
    ("C#", ".NET"), ("C#", "ASP.NET Core"), ("C#", "Unity"),
    ("C++", "Unreal Engine"), ("C++", "Arduino"),
    ("Dart", "Flutter"), ("Swift", "Xcode"), ("Swift", "SwiftUI"),
    ("Ruby", "Ruby on Rails"), ("Scala", "Apache Spark"),
    ("R", "Statistics"), ("R", "SPSS"), ("Bash", "Linux"), ("PowerShell", "Windows Server"),
    # DevOps / คลาวด์ / ระบบ
    ("Linux", "Docker"), ("Linux", "Nginx"), ("Linux", "Apache HTTP Server"),
    ("Linux", "Kali Linux"), ("Linux", "Raspberry Pi"), ("Linux", "Ansible"),
    ("Kubernetes", "Prometheus"), ("GitHub", "GitHub Actions"), ("Terraform", "AWS"),
    ("AWS", "Redshift"), ("AWS", "DynamoDB"), ("Google Cloud", "BigQuery"),
    ("Windows Server", "Hyper-V"),
    # API / ฐานข้อมูล / ข้อมูล
    ("Postman", "REST API"), ("REST API", "JWT"), ("REST API", "OAuth"),
    ("SQL", "ER Diagram"), ("Power BI", "Excel"), ("Power BI", "Data Visualization"),
    ("Tableau", "Data Visualization"), ("Matplotlib", "Data Visualization"),
    ("Pandas", "Data Cleaning"), ("SPSS", "Statistics"),
    ("Kafka", "Apache Spark"), ("Apache Airflow", "ETL"), ("dbt", "ETL"),
    # ออกแบบ / ทดสอบ / บริหารโครงการ
    ("Figma", "Prototyping"), ("Figma", "Wireframing"), ("Adobe XD", "Prototyping"),
    ("UX Research", "Wireframing"), ("After Effects", "Premiere Pro"),
    ("Manual Testing", "Test Case Design"),
    ("Jira", "Scrum"), ("Jira", "Agile"), ("Trello", "Kanban"),
    ("UML", "Requirement Analysis"), ("Business Analysis", "Project Management"),
    ("Scrum", "Project Management"),
    # IoT / ความปลอดภัย
    ("Arduino", "Sensor Integration"), ("ESP32", "MQTT"),
    ("Network Security", "Computer Networking"), ("Network Security", "Wireshark"),
    ("Cybersecurity Basics", "OWASP Top 10"), ("Cybersecurity Basics", "Network Security"),
    ("Cybersecurity Basics", "Penetration Testing"),
    # นอกสายไอที
    ("Google Analytics", "SEO"), ("Google Ads", "SEO"), ("WordPress", "WooCommerce"),
    ("Social Media Management", "Content Writing"),
    ("Excel", "Accounting"), ("Excel", "Financial Analysis"),
    ("Accounting", "Financial Analysis"), ("Financial Analysis", "Budgeting"),
    ("English", "Communication"),
]

# คู่ที่เฉลยของเรา "ยังไม่แน่ใจ" ไว้ใช้ตอนวิเคราะห์ผล (ไม่ใช่ทักษะที่ผิด แต่เฉลยอาจไม่เป็นธรรม)
DOUBTFUL = [
    ("Git", "GitHub"), ("Git", "GitLab"), ("Docker", "Kubernetes"),
    ("SQL", "MySQL"), ("SQL", "PostgreSQL"), ("SQL", "SQL Server"), ("SQL", "SQLite"),
    ("Postman", "JMeter"), ("Prometheus", "Grafana"), ("Jenkins", "CI/CD"),
    ("Hadoop", "Apache Spark"), ("Communication", "Presentation Skills"),
    ("Android Studio", "Jetpack Compose"), ("Xcode", "SwiftUI"), (".NET", "ASP.NET Core"),
    ("Python", "R"), ("Wireframing", "Prototyping"), ("Teamwork", "Collaboration"),
]


def _build_info():
    info = {}
    for cat, groups in CATALOG.items():
        for sub, skills in groups.items():
            for s in skills:
                if s in info:
                    raise ValueError(f"ทักษะซ้ำในรายการ: {s}")
                info[s] = (cat, sub)
    return info


INFO = _build_info()          # ทักษะ -> (หมวด, กลุ่มย่อย)
SKILLS = list(INFO)           # รายชื่อทักษะทั้งหมด
_LINKS = {frozenset(p) for p in LINKS}
_DOUBTFUL = {frozenset(p) for p in DOUBTFUL}

for _p in LINKS + DOUBTFUL:   # กันพิมพ์ชื่อผิดใน LINKS/DOUBTFUL
    for _s in _p:
        if _s not in INFO:
            raise ValueError(f"ไม่พบทักษะ '{_s}' ในรายการ")


def skills_of(include_non_tech=True):
    """รายชื่อทักษะ (ตัดหมวดนอกสายไอทีออกได้)"""
    return [s for s in SKILLS if include_non_tech or INFO[s][0] not in NON_TECH]


def tier(a, b):
    """1 = ทดแทนกันได้, 2 = เกี่ยวข้อง, 3 = ไกล"""
    if INFO[a] == INFO[b]:
        return 1
    if frozenset((a, b)) in _LINKS or INFO[a][0] == INFO[b][0]:
        return 2
    return 3


def all_pairs(include_non_tech=True):
    """ทุกคู่ของทักษะ (a, b, ชั้น)"""
    names = skills_of(include_non_tech)
    return [(a, b, tier(a, b)) for a, b in combinations(names, 2)]


def is_doubtful(a, b):
    return frozenset((a, b)) in _DOUBTFUL


if __name__ == "__main__":
    print(f"ทักษะทั้งหมด {len(SKILLS)} ตัว (ไอที {len(skills_of(False))} ตัว) "
          f"ใน {len(CATALOG)} หมวด\n")
    for cat, groups in CATALOG.items():
        n = sum(len(v) for v in groups.values())
        mark = "  (นอกสายไอที)" if cat in NON_TECH else ""
        print(f"{cat}: {n} ตัว ({len(groups)} กลุ่มย่อย){mark}")
    for label, flag in (("ทุกหมวด", True), ("เฉพาะสายไอที", False)):
        pairs = all_pairs(flag)
        print(f"\n[{label}] จำนวนคู่ {len(pairs)}")
        for t, name in ((1, "ชั้น 1 ทดแทนกันได้"), (2, "ชั้น 2 เกี่ยวข้อง"), (3, "ชั้น 3 ไกล")):
            print(f"  {name}: {sum(1 for p in pairs if p[2] == t)} คู่")
