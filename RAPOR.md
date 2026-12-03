# Akıllı Bilgi Erişim Sistemleri Proje Raporu

**Proje Konusu:** Çok Alanlı (Zone / Parametric) E-Ticaret Ürün Arama Motoru  
**Kategori:** Arama Motoru Geliştirme  
**Geliştirici:** Furkan Gökbayrak  

---

## 1. Proje Özeti ve Amaç

E-ticaret sitelerinde arama yaparken genelde ürünün adını, markasını ya da uyumlu olduğu cihazı yazarız (*"wireless mouse"*, *"ipad case"*, *"ethernet cable"* gibi). Eğer arama motoru ürünün başlığına, açıklamasına ve kullanıcı yorumlarına aynı önemi verirse, yorumlarda alakasız bir yerde geçen kelimeler yüzünden yanlış ürünler üst sıralara çıkabiliyor.

Bu projede ürünleri **başlık (title)**, **marka (brand)**, **açıklama (description)**, **kategori (category)** ve **yorumlar (reviews)** olarak farklı alanlara bölen ve her alana farklı ağırlık veren bir arama motoru geliştirdim. Böylece arama sonuçlarını hem daha isabetli sıralamayı hem de kategori, fiyat ve puan filtreleriyle daraltabilmeyi amaçladım.

---

## 2. Veri Seti ve Proje Yapısı

* **Veri Seti:** [Amazon Reviews 2023](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023) veri setinden alınan ürün verileri kullanıldı.
* **`main.py`:** Terminal (komut satırı) üzerinden arama yapıp puanlanmış sonuçları görmemizi sağlar.
* **`web_app.py`:** Flask ile hazırlanan basit web arayüzüdür. Arama yaparken kategori, fiyat aralığı ve minimum puan filtreleri uygulanabilir.
* **`experiment.py`:** Farklı alan ağırlıklarının arama başarısını ve hızını test edip karşılaştırma grafiği çizer.

---

## 3. Yapılan Deneyler ve Karşılaştırma

Farklı alan ağırlıklarının sonucu nasıl etkilediğini görmek için 4 farklı ayar denedim:

**`Default`:** Tüm alanlara dengeli puan veren standart ayar.

**`TitleHeavy`:** Ürün başlığına (title) daha fazla ağırlık veren ayar.

**`BrandHeavy`:** Marka ismine (brand) daha fazla ağırlık veren ayar.

**`ReviewDesc`:** Açıklama ve müşteri yorumlarına daha fazla ağırlık veren ayar.

### Test Sorguları ve Puanlama
Sistemin doğruluğunu ölçmek için farklı kategorilerden örnek sorgular (*"verbatim cd"*, *"fitbit band"*, *"wireless mouse"*, *"ipad case"*, *"ethernet cable"*, *"bluetooth speaker"*, *"security camera"*, *"lightning cable"*) belirledim ve ürünlere alaka puanı verdim:
* **2 Puan:** Sorguda aranan ürünün tam kendisi.
* **1 Puan:** Tam o ürün olmasa da aynı marka veya kullanım alanındaki yakın ürünler
* **0 Puan:** Sorguyla alakasız ürünler.

---

## 4. Sonuçlar ve Yorum

`experiment.py` çalıştırıldığında elde edilen **NDCG@5** (ilk 5 sonucun sıralama kalitesi) ve **Latency** (sorgu yanıt süresi) sonuçları şu şekilde çıktı:

| Ağırlık Ayarı | Açıklama | NDCG@5 | Hız / Latency (ms) |
| :--- | :--- | :---: | :---: |
| **Default** | Dengeli ağırlıklar | ~0.35 | ~0.132 ms |
| **TitleHeavy** | Başlık ağırlıklı | **~0.36** | ~0.120 ms |
| **BrandHeavy** | Marka ağırlıklı | **~0.36** | ~0.115 ms |
| **ReviewDesc** | Yorum ve açıklama ağırlıklı | ~0.33 | **~0.114 ms** |


---
<br></br>
**Deney Sonucu Görseli**:

![Deney Sonuçları](deney_grafigi.png)

---

### Gözlemler
* **Başlık ve Marka Ağırlığı Daha İyi Çalıştı:** "TitleHeavy" ve "BrandHeavy" ayarları **~0.36 NDCG@5** skoru ile en iyi sonucu verdi. Çünkü kullanıcılar arama yaparken genelde doğrudan marka veya ürün adını yazıyor ve bu bilgiler en net ürün başlığında geçiyor.

* **Yorumlar Sıralamayı Biraz Bozdu:** "ReviewDesc" ayarında skor **~0.33** seviyesine düştü. Bunun sebebi müşteri yorumlarında çok fazla farklı kelime geçmesi; örneğin bir kılıf yorumunda geçen tablet adı yüzünden o ürünün gereksiz yere üst sıraya çıkması.

* **Hız Farkı Önemsiz:** Tüm ayarlar **0.11 - 0.13 ms** gibi çok kısa sürelerde sonuç döndürdü. Hız açısından fark neredeyse olmadığı için kaliteyi artıran "TitleHeavy" veya "BrandHeavy" ayarlarını kullanmak daha mantıklı.
