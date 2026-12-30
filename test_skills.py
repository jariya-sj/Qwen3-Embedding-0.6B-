from sentence_transformers import SentenceTransformer

# โหลดโมเดลจากโฟลเดอร์ในเครื่อง ไม่ต้องใช้อินเทอร์เน็ต
model = SentenceTransformer(r"D:\Dek\Qwen3\models\Qwen3-Embedding-0.6B")

# skills = [
#     "React", "Vue",
#     "Python", "Django",
#     "Node", "Node.js",
#     "MySQL", "PostgreSQL",
# ]

# # แปลงข้อความเป็นเวกเตอร์
# vecs = model.encode(skills, normalize_embeddings=True)
# print("รูปร่างเวกเตอร์:", vecs.shape)   # ควรเป็น (5, 1024)

# # ความคล้ายกันของทุกคู่ (cosine)
# sim = model.similarity(vecs, vecs)
# for i, a in enumerate(skills):
#     for j, b in enumerate(skills):
#         if i < j:
#             print(f"{a} - {b}: {sim[i][j]:.3f}")


groups = {
    # "ควรใกล้": [
    #     ("React", "Vue"), ("Python", "Django"),
    #     ("Node", "Node.js"), ("MySQL", "PostgreSQL"),
    # ],
    # "ควรไกล": [
    #     ("Python", "การตลาด"), ("Excel", "Photoshop"),
    #     ("React", "การบัญชี"), ("MySQL", "ถ่ายภาพ"),
    # ],

    "ไทย/ปนภาษา": [
        ("การบัญชี", "Accounting"), ("ภาษาไพทอน", "Python"),
        ("ออกแบบกราฟิก", "Photoshop"), ("การตลาด", "Marketing"),
        ("ไพทอน","Python"),("จาวาสคริปต์","JavaScript"),
        ("เอ็กเซล","Excel"),("ฟอโตชอป","Photoshop"),
    ],

    "การเว้นช่องว่าง ภาษา":{
        ("ภาษา ไพทอน","Python"),
        ("ภาษา จาวาสคริปต์","JavaScript"),
    },


    "ทียบแบบเท่าเทียม":{
        ("ภาษาไพทอน","ภาษา Python"),
        ("ภาษาจาวาสคริปต์","ภาษา JavaScript"),
        
        ("ภาษาไพทอน","ภาษาPython"),
        ("ภาษาจาวาสคริปต์","ภาษาJavaScript"),
    },



    # "เขียนต่างกัน": [
    #     ("JS", "JavaScript"), ("ms excel", "Excel"),
    #     ("Node", "NodeJS"), ("ไลน์", "LINE"),
    # ],
}

for name, pairs in groups.items():
    print(f"\n== {name} ==")
    scores = []
    for a, b in pairs:
        va, vb = model.encode([a, b], normalize_embeddings=True)
        s = model.similarity(va, vb).item()
        scores.append(s)
        print(f"{a} - {b}: {s:.3f}")
    print(f"ต่ำสุด {min(scores):.3f} | สูงสุด {max(scores):.3f}")