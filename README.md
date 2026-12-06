KDEXT BookAi

Bir kitap PDF'ini okuyup çoktan seçmeli soruları kitaba dayanarak cevaplayan, çalışma ve alıştırma amaçlı küçük bir Python aracı.

Cevabı verirken kitaptaki dayanak cümleyi ve sayfa numarasını da gösterir. Kitapta bilgi bulamazsa uydurmak yerine düşük güven bildirir.

Durum: v0.1 (deneme sürümü). Küçük bir deneme metninde sınırlı testlerle denendi. Büyük kitaplarda doğruluk henüz ölçülmedi.

Nasıl çalışır?
PDF, sayfa numaralı küçük parçalara bölünür ve aranabilir hale getirilir (kelime araması + isteğe bağlı anlam araması).
Bir soru gelince kitaptan ilgili cümleler bulunur.
Yerel bir yapay zeka modeli (Ollama) her şıkkı bu cümlelere göre değerlendirir.
"Söylenemez", "değildir" gibi olumsuz sorular modele bırakılmaz, kodda çözülür.

Her şey bilgisayarında çalışır; internet sadece ilk kurulumda gerekir.

Gereksinimler
Windows, macOS veya Linux (Windows'ta denendi)
Python 3.11
Ollama ve bir model (qwen2.5:3b, yaklaşık 2 GB)
Metni seçilebilen (taranmış olmayan) bir PDF
Kurulum
powershell
git clone https://github.com/KULLANICI_ADIN/kdext-bookai.git
cd kdext-bookai

python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt

ollama pull qwen2.5:3b

PowerShell betik çalıştırmayı engellerse bir kez şunu çalıştır: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

Kullanım
Kitabın PDF'ini data klasörüne kitap.pdf adıyla koy (klasör yoksa oluştur).
Ollama uygulamasının açık olduğundan emin ol.
Komutlar:
powershell
python bookai.py durum      # kurulum kontrolü
python bookai.py indeksle   # kitabı hazırla (kitap değişince tekrar çalıştır)
python bookai.py sor        # soru sor

sor modunda soruyu şıklarıyla birlikte yapıştır ve boş satır bırak:

Saat kulesini kim inşa etti?
A) Hasan Usta
B) Kerim Efendi
C) İhsan Bey
D) Selim Bey

Örnek çıktı:

CEVAP: B) Kerim Efendi
Güven: yüksek
Dayanak: [sayfa 1] ...kitaptan ilgili cümle...
Ayarlar

bookai.py dosyasının başındaki AYARLAR bölümünden değiştirilir: model adı, ayrıntılı çıktı, anlam aramasını açma/kapama gibi.

Bilinen sınırlar
Küçük yerel model her zaman doğru bilmeyebilir. Önemli sonuçları dayanak cümlesine bakarak kontrol et.
Taranmış (resim) PDF'ler desteklenmiyor; OCR yok.
Soru başına yaklaşık 15-30 saniye sürebilir.
Deneysel: anlam araması (fastembed) ve bulut modeli seçeneği (MODEL_TURU = "claude") henüz yeterince test edilmedi.
Sorumlu kullanım

Bu araç kitaptan çalışmak ve alıştırma yapmak içindir. Sınav ve değerlendirme kurallarına uygun kullan. Kitap PDF'leri bu depoya dahil değildir; telif hakkı sana aittir ve sorumluluğundadır.

Lisans

MIT. Ayrıntı için LICENSE dosyasına bakın.

KDEXT Networks