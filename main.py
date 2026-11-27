import json
from pathlib import Path

from search_engine import build_index, search, tokenize  # Search engine .py


def main():
    data_path = Path(__file__).parent / "data" / "products.json"

    with data_path.open("r", encoding="utf-8") as file:
        products = json.load(file)
    
    index = build_index(products)

    print(f"{len(products)} ürün yüklendi.")
    print("Çıkmak için q yaz.")

    while True:
        sorgu = input("\nArama: ").strip()

        if sorgu.lower() == "q":
            break

        results = search(sorgu, products, index)

        if not results:
            print("Sonuç bulunamadı.")
            continue

        for urun, score in results:
            print(
                f"{urun['title']} | "
                f"{urun['brand']} | "
                f"{urun['price']} TL | "
                f"Skor: {score:.2f}"
            )


if __name__ == "__main__":
    main()
