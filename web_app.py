import json 
import math
import re
 
from pathlib import Path
from flask import Flask, render_template, request, url_for
from markupsafe import Markup, escape
from search_engine import ZoneSearchEngine

app = Flask(
    __name__,
    template_folder="views/",
    static_folder="views/"
)
 

@app.template_filter("highlight")
def highlight(text, query):
    text = str(text or "")
    words = ZoneSearchEngine.tokenize(query)

    if not words:
        return escape(text)

    pattern = r"\b(" + "|".join(re.escape(word) for word in words) + r")\b"
    parts = re.split(pattern, text, flags=re.IGNORECASE)

    return Markup("").join(
        Markup("<mark>{}</mark>").format(part)
        if i % 2 == 1 else escape(part)
        for i, part in enumerate(parts)
    )


data_path = Path(__file__).parent / "data" / "products.json"

with data_path.open("r", encoding="utf-8") as file:
    products = json.load(file)

# OOP Arama Motoru nesnesini başlat
engine = ZoneSearchEngine(products)
WEIGHTS = engine.DEFAULT_WEIGHTS
categories = sorted({product["category"] for product in products})

PAGE_SIZE = 50

# Her sütuna ilk tıklandığında kullanılacak yön.
SORT_DEFAULTS = { 
    "title": "asc",
    "brand": "asc", 
    "category": "asc",
    "price": "asc", 
    "rating": "desc",
    "score": "desc", 
}
 


@app.get("/")
def home():
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    errors = []
 
    # Boş filtre alanı sınır olmadığı anlamına gelir.
    def read_number(name, label, default=None, minimum=0, maximum=None):
        raw = request.args.get(name)
 
        if raw is None or (not raw.strip() and default is None):
            return default

        try:
            value = float(raw.replace(",", "."))

            if not math.isfinite(value) or value < minimum:
                raise ValueError

            if maximum is not None and value > maximum:
                raise ValueError

            return  value

        except ValueError:
            errors.append(f"{label} için geçerli bir sayı gir.")
            return default

    min_price =  read_number("min_price", "Minimum fiyat")
    max_price =  read_number("max_price", "Maksimum fiyat")
    min_rating = read_number(
        "min_rating", "Minimum puan (1–5)",
        minimum=1, maximum=5
    )

    # Formdaki ağırlıkları oku. Global WEIGHTS sözlüğünü değiştirme.
    weights = { 
        field: read_number(
            "weight_" + field,
            field + " ağırlığı (0–1)",
            default=default,
            maximum=1
        )
        for  field, default in WEIGHTS.items()
    }

    if not math.isclose(
        sum(weights.values()), 1.0,
        rel_tol=0, abs_tol=0.000001
    ):
        errors.append("Ağırlıkların toplamı 1 olmalıdır.")

    if min_price is not None and max_price is not None:
        if min_price > max_price:
            errors.append(
                "Minimum fiyat, maksimum fiyattan büyük olamaz."
            )

    if category and category not in categories:
        errors.append("Geçerli bir kategori seç.")
 
    sort = request.args.get("sort", "score")
    if sort not in SORT_DEFAULTS:
        sort =  "score"

    order  = request.args.get("order", SORT_DEFAULTS[sort])
    if order not in ("asc", "desc"):
        order = SORT_DEFAULTS[sort]

    # Arama
    if errors: 
        results =  [] 
    elif query: 
        results = engine.search(query, weights=weights)
    else:
        results = [(product, None) for product in products]

    # Filtreler: sorgu boş olsa da uygulanır.
    results = [
        (product, score)
        for product, score in results 
        if (not category or product["category"] == category)
        and (min_price is None or product["price"] >= min_price)
        and (max_price is None or product["price"] <= max_price)
        and (min_rating is None or product["rating"] >= min_rating)
    ]  

    # Sıralama
    def sort_key(item):
        product, score = item

        if sort == "score":
            return score if score is not None else 0
 
        if sort in ("price", "rating"):
            return product.get(sort) or 0

        return (product.get(sort) or "").lower()

    results = sorted(
        results,
        key=sort_key,
        reverse=(order == "desc")
    )
 
    # Sayfalama
    total = len(results)
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)

    page = request.args.get("page", default=1, type=int)
    page = max(1, min(page, total_pages))
    start = (page - 1) * PAGE_SIZE

    # Bağlantılarda mevcut filtreleri ve ağırl ıkları koru.
    def result_url(**changes):
        names = [
            "q", "category", "min_price", "max_price", "min_rating"
        ]
        names += ["weight_" + field for field in WEIGHTS]

        params = { 
            name: request.args[name]
            for name in names
            if name in request.args
        }

        params.update(q=query, sort=sort, order=order, page=page)
        params.update(changes)

        return url_for("home", **params)

    def sort_url(column):
        next_order = SORT_DEFAULTS[column]

        if column == sort:
            next_order = "desc" if order == "asc"  else "asc"

        return result_url(
            sort=column,
            order=next_order,
            page=1
        )

    return render_template(
        "home.html",
        query=query,
        results=results[start:start + PAGE_SIZE],
        total=total,
        page=page, 
        total_pages=total_pages,
        sort=sort,
        order=order,
        sort_url=sort_url,
        page_url=result_url,
        categories=categories,
        default_weights=WEIGHTS,
        errors=errors
    )


if __name__ == "__main__":
    app.run(debug=True)



  