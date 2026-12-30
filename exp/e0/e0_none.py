import numpy as np
from sentence_transformers import SentenceTransformer
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # skill_catalog.py อยู่ใน exp/
VECTORS = Path(__file__).with_name("vectors_e0.npz")
from skill_catalog import SKILLS

model = SentenceTransformer(r"D:\Dek\Qwen3\models\Qwen3-Embedding-0.6B")

# เข้ารหัสแต่ชื่อทักษะ ไม่ใส่ instruction
none = model.encode(SKILLS, normalize_embeddings=True,
                    batch_size=16, show_progress_bar=True)

# อ่านของเดิม แล้วเพิ่มคีย์ none เข้าไป (ไม่ทับ related / interchangeable)
d = np.load(VECTORS)
np.savez(VECTORS, skills=d["skills"],
         related=d["related"], interchangeable=d["interchangeable"], none=none)
print("เพิ่มคีย์ none แล้ว", none.shape)