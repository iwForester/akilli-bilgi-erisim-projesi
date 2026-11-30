import json
from pathlib import Path
from search_engine import ZoneSearchEngine 


def main():
    data_path = Path(__file__).parent / "data" / "products.json"

    with data_path.open("r", encoding="utf-8") as file:
        products = json.load(file)

    engine = ZoneSearchEngine(products)
 
    print(f"{len(products)} ürün yüklendi ve indekslendi.")
    print("Çıkmak için q yaz.") 
  
    while True:
        sorgu = input("\nArama: ").strip() 

        if sorgu.lower() in {"q", "quit","exit"} :
            break

        results = engine.search(sorgu) 

        if not results:
            print("Sonuç bulunamadı.")
            continue  

        for urun, score in results:
            print(
                f"{urun['title']} | " 
                f"{urun.get('brand') or '-'} | "
                f"{urun['price']} TL | " 
                f"Skor: {score:.2f}"
            ) 


if __name__ == "__main__":
    main()
