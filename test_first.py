from sentence_transformers import SentenceTransformer

# โหลดโมเดลจากโฟลเดอร์ในเครื่อง ไม่ต้องใช้อินเทอร์เน็ต
model = SentenceTransformer(r"D:\Dek\Qwen3\models\Qwen3-Embedding-0.6B")

skills = ["Python", "Django", "การตลาด", "React", "Vue"]

# แปลงข้อความเป็นเวกเตอร์
vecs = model.encode(skills, normalize_embeddings=True)
print("รูปร่างเวกเตอร์:", vecs.shape)   # ควรเป็น (5, 1024)

# ความคล้ายกันของทุกคู่ (cosine)
sim = model.similarity(vecs, vecs)
for i, a in enumerate(skills):
    for j, b in enumerate(skills):
        if i < j:
            print(f"{a} - {b}: {sim[i][j]:.3f}")