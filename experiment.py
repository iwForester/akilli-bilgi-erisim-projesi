import json
import math 
import time
from pathlib import Path
import matplotlib 
matplotlib.use("Agg") 
import matplotlib.pyplot as plt
from search_engine import ZoneSearchEngine


WEIGHT_SETS = {
    "Normal": {
        "title": 0.35,  
        "brand": 0.25,
        "description": 0.20,
        "category": 0.10,
        "review": 0.10,
    },
    "TitleHeavy": { 
        "title": 0.55, 
        "brand": 0.15,
        "description": 0.15,
        "category": 0.10,
        "review": 0.05,
    }, 
    "BrandHeavy": {
        "title": 0.25,
        "brand": 0.45,
        "description": 0.15,
        "category": 0.05,
        "review": 0.10,
    },
    "ReviewDesc": {
        "title": 0.25,
        "brand": 0.10,
        "description": 0.30, 
        "category": 0.10,
        "review": 0.25,  
    },
} 
 
# Kendi products.json içindeki ID'lere göre düzenle
QUERIES = [ 
    ("verbatim cd", {206: 2, 252: 1}),                
    ("fitbit band", {207: 2, 324: 2, 329: 2, 306: 1}),  
    ("wireless mouse", {291: 2, 314: 2, 201: 2}),      
    ("ipad case", {203: 2, 224: 2, 244: 2, 258: 2, 260: 2, 266: 2, 278: 2, 279: 2, 286: 2, 294: 2, 348: 2, 351: 2, 359: 2, 302: 1}),
    ("ethernet cable", {222: 2, 235: 2, 263: 2, 271: 2, 295: 2, 305: 2, 332: 2, 341: 1}), 
    ("bluetooth speaker", {214: 2, 254: 2, 273: 2, 301: 2, 311: 2, 344: 2, 330: 1}), 
    ("security camera", {196: 2, 334: 2, 346: 2, 356: 2, 358: 2, 246: 1 , 331: 1, 340: 1}),
    ("lightning cable", {236: 2, 237: 2, 240: 2, 265: 2, 337: 2}), 
]

def ndcg_at_k(ranked_ids, rel_grades, k):
    dcg = 0.0
    for rank, pid in enumerate(ranked_ids[:k], start=1):
        rel = rel_grades.get(pid, 0)
        if rel > 0:
            dcg += (2 ** rel - 1) / math.log2(rank + 1)

    ideal = sorted(rel_grades.values(), reverse=True)
    idcg = 0.0
    for rank, rel in enumerate(ideal[:k], start=1):
        if rel > 0:  
            idcg += (2 ** rel - 1) / math.log2(rank + 1)

    return (dcg / idcg) if idcg > 0 else 0.0


def main():
    data_path = Path(__file__).parent / "data" / "products.json"
    with data_path.open("r", encoding="utf-8") as file:
        products = json.load(file)  

    engine = ZoneSearchEngine(products)

    names = []
    ndcg_scores = [] 
    latencies = [] 

    for name, weights in WEIGHT_SETS.items():
        q_ndcg = []
        q_lat = []

        for q, rel_grades in QUERIES: 
            t0 = time.perf_counter() 
            results = engine.search(q, weights=weights)
            t1 = time.perf_counter()

            ranked_ids = [u["id"] for u, _ in results]
            q_ndcg.append(ndcg_at_k(ranked_ids, rel_grades, 5))
            q_lat.append((t1 - t0) * 1000) 

        avg_ndcg = sum(q_ndcg) / len(q_ndcg)
        avg_lat = sum(q_lat) / len(q_lat)

        names.append(name)
        ndcg_scores.append(avg_ndcg)
        latencies.append(avg_lat)

        print(f"{name:11s} | NDCG@5: {avg_ndcg:.4f} | Latency: {avg_lat:.4f} ms")
 
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.5))
    ax1.bar(names, ndcg_scores)
    ax1.set_title("NDCG@5")
    ax1.set_ylim(0, 1) 

    ax2.bar(names, latencies)
    ax2.set_title("Latency (ms)") 
 
    plt.tight_layout()
    plt.savefig(Path(__file__).parent / "deney_grafigi.png", dpi=150)


if __name__ == "__main__": 
    main()



 