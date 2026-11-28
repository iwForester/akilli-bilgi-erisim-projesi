import json
from pathlib import Path

import re
from markupsafe import Markup, escape
from search_engine import tokenize

from flask import Flask, render_template, request, url_for
from search_engine import build_index, search


app = Flask(
    __name__,
    template_folder="views/templates",
    static_folder="views/static"
)

@app.template_filter("highlight")
def highlight(text, query):
    text = str(text or "")
    words = tokenize(query)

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

index = build_index(products)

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

    sort = request.args.get("sort", "score")
    if sort not in SORT_DEFAULTS:
        sort = "score"

    order = request.args.get("order", SORT_DEFAULTS[sort])
    if order not in ("asc", "desc"):
        order = SORT_DEFAULTS[sort]

    # Önce bütün ürünlerde arama yap.
    if query:
        results = search(query, products, index)
    else:
        results = [(product, None) for product in products]

    # Ardından bütün sonuçları sırala.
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

    # Son olarak yalnızca istenen sayfayı al.
    total = len(results)
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)

    page = request.args.get("page", default=1, type=int)
    page = max(1, min(page, total_pages))

    start = (page - 1) * PAGE_SIZE
    page_results = results[start:start + PAGE_SIZE]

    # Başlığa tekrar tıklanınca sıralama yönünü değiştir.
    def sort_url(column):
        if column == sort:
            next_order = "desc" if order == "asc" else "asc"
        else:
            next_order = SORT_DEFAULTS[column]

        return url_for(
            "home",
            q=query,
            sort=column,
            order=next_order,
            page=1
        )

    return render_template(
        "home.html",
        query=query,
        results=page_results,
        total=total,
        page=page,
        total_pages=total_pages,
        sort=sort,
        order=order,
        sort_url=sort_url
    )


if __name__ == "__main__":
    app.run(debug=True)
