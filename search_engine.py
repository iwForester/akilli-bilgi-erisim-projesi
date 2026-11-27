import re  # Metinler üzerinde işlem için lib
from collections import defaultdict # Olmayan anahtara erişilebilen dict library

# Bölge ağırlıkları
WEIGHTS = {
    "title": 0.4,
    "brand": 0.3,
    "description": 0.2,
    "review": 0.1,
}

STOP_WORDS = {
    "a", "an", "the",
    "and", "or",
    "of", "for", "to",
    "in", "on", "at", "by"
}

# Tokenizasyon func
def tokenize(text):
    
    text = text.translate(str.maketrans({"I": "ı", "İ": "i"})).lower()
    tokens = set(re.findall(r"[^\W_]+", text))
    return tokens - STOP_WORDS

# her bölge için kelime -> ürün eşleştirmesi yapar

def build_index(urunler):
    index = {}
    for bolge in WEIGHTS:
        index[bolge] = defaultdict(set)

    for urun in urunler:
        for bolge in WEIGHTS:
            for terim in tokenize(urun[bolge]):
                index[bolge][terim].add(urun["id"])
                #print(f"Bölge: {bolge}")
                #print(f"Terim: {terim}")
                #print(f"ID'ler: {index[bolge][terim]}")
                #print("----------------")
    return index       

    


def search(sorgu, urunler, index):
    terms = tokenize(sorgu)


    if not terms:
        return []

    scores = defaultdict(float)
    aday = None

    for term in sorted(terms):
        matches = set()

        for bolge, weight in WEIGHTS.items():
            matched_ids = index[bolge].get(term, set())  # Eğer kelime bulunursa urun ID bulunmazsa set() dödür
            matches.update(matched_ids)

            for urun_id in matched_ids:  # kelime bulunmasın a göre score artışı
                scores[urun_id] += weight / len(terms)

        if aday is None:
            aday = matches
        else:
            aday = aday and matches  # kesişim - AND

    results = []
    for urun in urunler:
        if urun["id"] in aday:
            results.append(
                (urun, scores[urun["id"]])
            )

    return sorted(results, key=lambda item: item[1], reverse=True) # büyükten küçüğe sıralama
