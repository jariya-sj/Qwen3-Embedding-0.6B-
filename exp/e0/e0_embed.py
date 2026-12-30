import numpy as np
from sentence_transformers import SentenceTransformer
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # skill_catalog.py อยู่ใน exp/
VECTORS = Path(__file__).with_name("vectors_e0.npz")
from skill_catalog import SKILLS

MODEL = r"D:\Dek\Qwen3\models\Qwen3-Embedding-0.6B"

TASKS = {
    "related": "Given the name of a technical skill, retrieve technical skills that are related to it",
    "interchangeable": "Given a job skill, retrieve the same or an interchangeable skill",
}

model = SentenceTransformer(MODEL)

out = {}
for key, task in TASKS.items():
    # texts = [f"Instruct: {task}\nQuery: {s}" for s in SKILLS]
    texts = SKILLS if task is None else [f"Instruct: {task}\nQuery: {s}" for s in SKILLS]
    out[key] = model.encode(texts, normalize_embeddings=True,
                            batch_size=16, show_progress_bar=True)
    print(key, out[key].shape)

np.savez(VECTORS, skills=np.array(SKILLS), **out)
print("เก็บแล้ว: exp/e0/vectors_e0.npz")

    