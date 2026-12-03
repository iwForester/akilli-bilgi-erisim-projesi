# Akıllı Bilgi Erişim Sistemleri Projesi

## Proje konusu
Çok Alanlı (Zone / Parametric) E-Ticaret Ürün Arama Motoru

## Kategori
Arama Motoru Geliştirme

## Geliştirici
Furkan Gökbayrak
 
## Proje Hakkında
Bu projede ürün başlığı, marka, açıklama, kategori ve müşteri yorumları gibi alanlarda arama yapabilen bir e-ticaret ürün arama motoru geliştirilecektir. Alanlara farklı ağırlıklar verilerek ürünlerin sorguya uygunluk puanları hesaplanacak ve sonuçlar bu puanlara göre sıralanacaktır.

Flask ile hazırlanacak basit web arayüzünde kategori, fiyat ve ürün puanı filtreleri kullanılabilecektir. Farklı alan ağırlıklarının arama sonuçlarına etkisi örnek sorgularla karşılaştırılacak, arama hassasiyeti ve basit bir simülasyonla tahmini tıklama oranı değerlendirilecektir. 

Veri kaynağı olarak [Amazon Reviews 2023](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023) veri setinden alınan, 5 farklı kategoriden toplam 5.000 ürünlük bir alt küme kullanılması planlanmaktadır..

## Kurulum ve Çalıştırma
Gerekli kütüphaneyi yüklemek için:
```bash
pip install flask
pip install flask matplotlib
```

Web arayüzünü başlatmak için:
```bash
python web_app.py
```

Komut satırı (CLI) üzerinden arama yapmak için:
```bash
python main.py
```

Farklı alan ağırlıklarının arama performansını ve gecikme sürelerini karşılaştıran deneyi çalıştırmak için:
```bash
python experiment.py
```

## Proje Raporu
Deney sonuçları, ağırlık karşılaştırmaları ve değerlendirme notları için [RAPOR.md](RAPOR.md) dosyasına göz atabilirsiniz.
