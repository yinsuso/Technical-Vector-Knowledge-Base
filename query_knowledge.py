import os
import sys
import json
from pathlib import Path
import lancedb
from sentence_transformers import SentenceTransformer

_SCRIPT_DIR = Path(__file__).resolve().parent
DB_PATH = os.environ.get("KNOWLEDGE_DB_PATH", str(_SCRIPT_DIR / "lancedb_knowledge"))
_MODEL_CANDIDATES = [
    os.environ.get("KNOWLEDGE_MODEL_PATH", ""),
    str(_SCRIPT_DIR / "bge-small-zh-v1___5"),
    r"/www/wwwroot/bge-small-zh-v1___5",
    "BAAI/bge-small-zh-v1.5",
]
MODEL_PATH = next((p for p in _MODEL_CANDIDATES if p and Path(p).exists()), _MODEL_CANDIDATES[-1])
TOP_K = 5

_model = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_PATH, device="cpu")
    return _model


def search(query: str, top_k: int = TOP_K) -> list:
    model = _get_model()
    db = lancedb.connect(DB_PATH)
    table = db.open_table("knowledge")

    query_emb = model.encode([query], normalize_embeddings=True)[0].tolist()
    results = table.search(query_emb).limit(top_k).to_list()

    return results


def search_raw(query: str, top_k: int = TOP_K) -> str:
    results = search(query, top_k)
    lines = []
    for i, r in enumerate(results):
        lines.append(
            f"[来源: {r['skill_name']}] (chunk {r['chunk_index']+1}/{r['total_chunks']})\n"
            f"{r['content']}"
        )
    return "\n\n---\n\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python query_knowledge.py <query> [top_k]")
        print("  python query_knowledge.py --json <query> [top_k]")
        print()
        print(f"DB path: {DB_PATH}")
        print(f"Model path: {MODEL_PATH}")
        sys.exit(1)

    json_mode = sys.argv[1] == "--json"
    if json_mode:
        if len(sys.argv) < 3:
            print("Usage: python query_knowledge.py --json <query> [top_k]")
            sys.exit(1)
        query = sys.argv[2]
        top_k = int(sys.argv[3]) if len(sys.argv) > 3 else TOP_K
    else:
        query = sys.argv[1]
        top_k = int(sys.argv[2]) if len(sys.argv) > 2 else TOP_K

    results = search(query, top_k)

    if json_mode:
        output = []
        for r in results:
            output.append({
                "skill_name": r["skill_name"],
                "skill_description": r["skill_description"],
                "content": r["content"],
                "chunk_index": r["chunk_index"],
                "total_chunks": r["total_chunks"],
            })
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        print(f"Query: {query}")
        print("-" * 60)
        for i, r in enumerate(results):
            print(f"\nResult {i+1}: [{r['skill_name']}] (chunk {r['chunk_index']+1}/{r['total_chunks']})")
            print(f"  Description: {r['skill_description']}")
            print(f"  Content:\n{r['content'][:500]}")
            if len(r["content"]) > 500:
                print("  ...")