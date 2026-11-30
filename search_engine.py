import re
from collections import defaultdict


class ZoneSearchEngine:
    """ Çok Alanlı (Zone / Parametric) E-Ticaret Ürün Arama Motoru"""

    DEFAULT_WEIGHTS = {
        "title": 0.35,
        "brand": 0.25,
        "description": 0.20,
        "category": 0.10,
        "review": 0.10,
    }

    STOP_WORDS = {
        "a", "an", "the","and", "or", "of", "for", "to","in", "on", "at", "by"
    }

    def __init__(self, products, weights=None):
        if not products:
            raise ValueError("Ürün listesi boş olamaz.")

        self.products = products
        # ID üzerinden ürüne hızlı erişim için sözlük yapısı
        self.product_map = {urun["id"]: urun for urun in products}
        self.weights = weights if weights is not None else self.DEFAULT_WEIGHTS.copy()
        self.index = self._build_index()

    @classmethod
    def tokenize(cls, text):
        """ Tokenizasyon işlemi """
        if not text:
            return set()
        text = str(text).lower()
        tokens = set(re.findall(r"[^\W_]+", text))
        return tokens - cls.STOP_WORDS

    def _build_index(self):
        """ Her bölge (zone) için kelime -> ürün ID'leri ters indeksini oluşturur. """
        index = {bolge: defaultdict(set) for bolge in self.weights}

        for urun in self.products:
            urun_id = urun["id"]
            for bolge in self.weights:
                alan_metni = urun.get(bolge) or ""
                for terim in self.tokenize(alan_metni):
                    index[bolge][terim].add(urun_id)

        return index

    def search(self, query, weights=None, match_all=True):
        """
        > query (str): Arama sorgusu  
        > weights (dict, optional): özel bölge ağırlıkları
        > match_all (bool): True ise AND / False ise OR eşleştirmesi ile getirir 
        """

        active_weights = weights if weights is not None else self.weights
        terms = self.tokenize(query)

        if not terms:
            return []

        scores = defaultdict(float)
        candidate_ids = None

        for term in sorted(terms):
            term_matches = set() # boş

            for bolge, weight in active_weights.items():
                if weight <= 0 or bolge not in self.index:
                    continue

                matched_ids = self.index[bolge].get(term, set())
                term_matches.update(matched_ids)

                for urun_id in matched_ids:
                    scores[urun_id] += weight / len(terms)

            if candidate_ids is None:
                candidate_ids = term_matches
            elif match_all:
                candidate_ids &= term_matches
            else:
                candidate_ids |= term_matches

        if not candidate_ids:
            return []

        results = [
            (self.product_map[urun_id], scores[urun_id])
            for urun_id in candidate_ids
            if urun_id in self.product_map
        ]

        return sorted(results, key=lambda item: item[1], reverse=True)
