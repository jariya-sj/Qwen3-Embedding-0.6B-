from sentence_transformers import SentenceTransformer

model = SentenceTransformer(r"D:\Dek\Qwen3\models\Qwen3-Embedding-0.6B")

task = "Given a job skill, retrieve the same or an interchangeable skill"

def with_instruction(x):
    return f"Instruct: {task}\nQuery:{x}"

# def sim(a, b, use_instruction):
#     ta = with_instruction(b) if use_instruction else b   # ใส่ instruction ฝั่งแรกฝั่งเดียว
#     va, vb = model.encode([a, ta], normalize_embeddings=True)
#     return model.similarity(va, vb).item()

def sim(a, b, use_instruction):
    ta = with_instruction(a) if use_instruction else a
    tb = with_instruction(b) if use_instruction else b
    va, vb = model.encode([ta, tb], normalize_embeddings=True)
    return model.similarity(va, vb).item()

groups = {
    "ควรใกล้": [
        ("React", "Vue"), ("Python", "Django"),
        ("Node", "Node.js"), ("MySQL", "PostgreSQL"),
    ],
    "ควรไกล": [
        ("Python", "การตลาด"), ("Excel", "Photoshop"),
        ("React", "การบัญชี"), ("MySQL", "ถ่ายภาพ"),
    ],
    "ไทย/คำแปล": [
        ("การบัญชี", "Accounting"), ("การตลาด", "Marketing"),
    ],
    "ทับศัพท์": [
        ("ไพทอน", "Python"), ("จาวาสคริปต์", "JavaScript"),
        ("เอ็กเซล", "Excel"), ("ฟอโตชอป", "Photoshop"),
    ],
    "เขียนต่างกัน": [
        ("JS", "JavaScript"), ("ms excel", "Excel"),
        ("Node", "NodeJS"), ("ไลน์", "LINE"),
    ],
}

result = {}
for name, pairs in groups.items():
    print(f"\n== {name} ==")
    before, after = [], []
    for a, b in pairs:
        s0, s1 = sim(a, b, False), sim(a, b, True)
        before.append(s0)
        after.append(s1)
        print(f"{a} - {b}: {s0:.3f} -> {s1:.3f} ({s1 - s0:+.3f})")
    result[name] = (before, after)
    print(f"ต่ำสุด {min(before):.3f} -> {min(after):.3f} | "
          f"สูงสุด {max(before):.3f} -> {max(after):.3f}")

# # ตัวชี้วัดหลัก: ช่องว่างระหว่าง "ใกล้ที่แย่สุด" กับ "ไกลที่สูงสุด" (บวก = แยกได้)
# for label, i in (("ก่อน", 0), ("หลัง", 1)):
#     gap_near = min(result["ควรใกล้"][i]) - max(result["ควรไกล"][i])
#     gap_translit = min(result["ทับศัพท์"][i]) - max(result["ควรไกล"][i])
#     print(f"\n[{label}] ช่องว่าง ควรใกล้-ควรไกล = {gap_near:+.3f} | "
#           f"ทับศัพท์-ควรไกล = {gap_translit:+.3f}")


near = result["ควรใกล้"]
far = result["ควรไกล"]
for label, i in (("ก่อน", 0), ("หลัง", 1)):
    ok = sum(n > f for n in near[i] for f in far[i])
    total = len(near[i]) * len(far[i])
    mean_gap = sum(near[i]) / len(near[i]) - sum(far[i]) / len(far[i])
    print(f"[{label}] เรียงถูก {ok}/{total} | ค่าเฉลี่ยห่างกัน {mean_gap:.3f}")