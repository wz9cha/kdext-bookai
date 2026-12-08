# KDEXT BookAi

Yüklediğin kitap PDF'ine dayanarak çoktan seçmeli soruları cevaplayan, çalışma ve alıştırma amaçlı yerel bir araç. Cevabın yanında kitaptaki dayanak cümleyi ve sayfa numarasını da gösterir.

> **v0.2, deneme sürümü.** Küçük bir deneme metninde sınırlı olarak test edildi. Büyük kitaplarda doğruluk henüz ölçülmedi.

## Özellikler

- Tarayıcıda açılan sade web arayüzü
- İstediğin PDF'i yükle, otomatik indekslenir, her kitap için ayrı çalışır
- Her şıkkı kitaba göre değerlendirir, olumsuz kökleri ("söylenemez", "değildir") doğru ele alır
- Tamamen yerel çalışır (Ollama), verilerin bilgisayarından çıkmaz

## Kurulum

[Python 3.11](https://www.python.org/downloads/) ve [Ollama](https://ollama.com/download) gerekir.

```powershell
git clone https://github.com/wz9cha/kdext-bookai.git
cd kdext-bookai
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
ollama pull qwen2.5:3b
```

## Kullanım

Ollama açıkken:

```powershell
streamlit run app.py
```

Tarayıcıda açılan sayfada PDF'ini yükle, soruyu şıklarıyla yapıştır ve **Cevapla**'ya bas.

## Ayarlar

`bookai.py` dosyasının başındaki `OLLAMA_MODEL` ile modeli değiştirebilirsin (önce `ollama pull` ile indir). Bilgisayarının belleğine uygun, "instruct" türü bir model seç.

Komut satırı sürümü de var: PDF'i `data/kitap.pdf` olarak koyup `python bookai.py indeksle` ve `python bookai.py sor` komutlarını kullan.

## Sınırlar

- Metni seçilebilen PDF gerekir, taranmış (resim) PDF'ler desteklenmiyor.
- Web arayüzünde en fazla 50 MB ve 700 sayfa.
- Küçük modeller her zaman doğru bilmeyebilir, önemli sonuçları dayanak cümlesine bakarak kontrol et.

## Sorumlu kullanım

Kitaptan çalışmak ve alıştırma yapmak içindir. Sınav ve değerlendirme kurallarına uygun kullan. Kitap PDF'leri bu depoya dahil değildir.

## Lisans

MIT, ayrıntı için `LICENSE` dosyasına bak.

---

**KDEXT Networks**
