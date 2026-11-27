import json
from pathlib import Path

from flask import Flask, render_template, request

from search_engine import build_index, search


app = Flask(
    __name__,
    template_folder="views/templates",
    static_folder="views/static",
)

data_path = Path(__file__).parent / "data" / "products.json"

with data_path.open("r", encoding="utf-8") as file:
    products = json.load(file)

index = build_index(products)

category_count = len({
    product["category"]
    for product in products
    if product.get("category")
})


@app.get("/")
def home():
    query = request.args.get("q", "").strip()

    if query:
        results = search(query, products, index)
    else:
        results = [(product, None) for product in products]

    return render_template(
        "home.html",
        query=query,
        results=results,
        total=len(results),
        catalog_count=len(products),
        category_count=category_count,
    )


if __name__ == "__main__":
    app.run(debug=True)
