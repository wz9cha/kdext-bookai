"""
BookAi - kitap PDF'ine dayanarak çoktan seçmeli soruları cevaplar. Tek dosya.

Komutlar (venv açıkken):
    python bookai.py durum              Kurulum kontrolü (önce bunu çalıştır)
    python bookai.py indeksle           PDF'i okuyup arama indeksini hazırlar
    python bookai.py sor                Soru-cevap modu (soruyu şıklarıyla yapıştır)
    python bookai.py test               testseti.py içindeki soruları toplu ölçer

Nasıl çalışır:
    1) PDF -> sayfa numaralı küçük parçalar. Kelime araması (BM25) + anlam araması
       (embedding) birlikte kullanılır.
    2) Soru çözülürken kitaptan ilgili parçalar bulunur.
    3) Cevap veren model bu parçaları okuyup şıkkı seçer. Olumsuz kök ("söylenemez",
       "değildir") mantığı modele bırakılmaz, kodda çözülür.
"""
import json
import os
import pickle
import re
import sys
import time
from collections import Counter, defaultdict

# =============================== AYARLAR ===============================
PDF_YOLU = "data/kitap.pdf"
INDEKS_YOLU = "data/indeks.pkl"

MODEL_TURU = os.environ.get("BOOKAI_MODEL", "ollama")   # "ollama" (yerel) veya "claude" (bulut API)
OLLAMA_MODEL = "qwen2.5:3b"
CLAUDE_MODEL = "claude-haiku-5-5"     # daha güçlüsü için: "claude-sonnet-5-5"

# "sik_sik": her şık ayrı sorgulanır (küçük yerel modeller için daha güvenli)
# "toplu"  : tüm şıklar tek seferde değerlendirilir (güçlü modeller için)
# "otomatik": ollama -> sik_sik, claude -> toplu
STRATEJI = "otomatik"

EMBEDDING_KULLAN = os.environ.get("BOOKAI_EMBEDDING", "1") != "0"   # 0 yazarsan anlam araması kapanır
EMBEDDING_MODELI = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

PARCA_KELIME = 60        # bir parçanın yaklaşık kelime sayısı
GETIRILEN_PARCA = 6      # her aramada modele giden parça sayısı
KANIT_CUMLE = 3          # sik_sik modunda her şık için gösterilen kanıt cümlesi
DETAYLI = True           # True: her şık için kanıtları da yazdır
# ======================================================================

OLUMSUZ = ["söylenemez", "söylenmez", "değildir", "değil", "yanlıştır", "yanlış",
           "yoktur", "olamaz", "olmaz", "bulunmaz", "yer almaz", "doğru olmayan"]
GEREKSIZ = set(OLUMSUZ + ["aşağıdakilerden", "aşağıdakiler", "aşağıdaki", "ifadelerden",
                          "yargılardan", "hangisi", "hangisidir", "hangileri",
                          "doğrudur", "için"])
CUMLE_BOLEN = re.compile(r"(?<=[.!?…])\s+(?=[\"'“‘(\[]?[A-ZÇĞİÖŞÜ0-9])")
SIK_RE = re.compile(r"^\(?([A-Ea-e])[\)\.\-:]\s*(.+)")

_SAPKA = str.maketrans("âîû", "aiu")
_emb_modeli = None
_emb_denendi = False
_claude = None


# ------------------------------ yardımcılar ------------------------------
def kucuk(metin):
    return metin.replace("İ", "i").replace("I", "ı").lower()


def tokenize(metin):
    """Kelimeleri küçültür, ilk 5 harfe kısaltır (Türkçe ekler yüzünden)."""
    # â, î, û -> a, i, u  (hikâye = hikaye, kâr = kar gibi yazım farklarını eşitler)
    kelimeler = re.findall(r"\w+", kucuk(metin).translate(_SAPKA))
    # 2 harfli ama anlamlı kelimeler (üç, on) ve rakamlar (15, 50) atılmaz
    return [k[:5] for k in kelimeler if len(k) > 2 or k.isdigit() or k in ("üç", "on")]


def temizle(metin):
    """Soru kalıplarını ve olumsuzluk kelimelerini çıkarır (arama için)."""
    kelimeler = re.findall(r"[\w']+", metin)
    return " ".join(k for k in kelimeler if kucuk(k) not in GEREKSIZ)


def olumsuz_mu(govde):
    return any(k in kucuk(govde) for k in OLUMSUZ)


def cumlelere_bol(metin):
    return [c.strip() for c in CUMLE_BOLEN.split(metin) if c.strip()]


# ------------------------------ PDF ve indeks ------------------------------
def sayfa_metinleri(kaynak):
    """PDF'ten sayfa metinlerini çıkarır. kaynak: dosya yolu veya PDF baytları (web yüklemesi)."""
    import pymupdf
    if isinstance(kaynak, (bytes, bytearray)):
        doc = pymupdf.open(stream=bytes(kaynak), filetype="pdf")
    else:
        doc = pymupdf.open(kaynak)
    ham = [s.get_text() for s in doc]

    # Her sayfada tekrar eden üst/alt bilgileri ("Sayfa 3 / 15", sayfa no) at
    sayac = Counter()
    for m in ham:
        gorulen = set()
        for satir in m.splitlines():
            anahtar = re.sub(r"\d+", "#", satir.strip())
            if anahtar and anahtar not in gorulen:
                gorulen.add(anahtar)
                sayac[anahtar] += 1
    esik = max(3, int(0.4 * len(ham)))
    tekrar = {k for k, v in sayac.items() if v >= esik and len(k) < 60}

    sayfalar = []
    for m in ham:
        satirlar = [s for s in m.splitlines()
                    if re.sub(r"\d+", "#", s.strip()) not in tekrar]
        metin = "\n".join(satirlar)
        metin = re.sub(r"(\w)-\n(\w)", r"\1\2", metin)   # satır sonu tire birleştirme
        sayfalar.append(" ".join(metin.split()))
    return sayfalar


def parcala(sayfalar):
    parcalar = []
    for no, metin in enumerate(sayfalar, start=1):
        mevcut, kelime, yeni = [], 0, 0
        for c in cumlelere_bol(metin):
            mevcut.append(c)
            kelime += len(c.split())
            yeni += 1
            if kelime >= PARCA_KELIME:
                parcalar.append({"sayfa": no, "metin": " ".join(mevcut)})
                mevcut = mevcut[-1:]                      # 1 cümle örtüşme
                kelime = len(mevcut[0].split())
                yeni = 0
        if yeni > 0 and mevcut:
            parcalar.append({"sayfa": no, "metin": " ".join(mevcut)})
    return parcalar


def embedding_modeli():
    """Embedding modelini yükler; olmazsa None döner (sistem kelime aramasıyla sürer)."""
    global _emb_modeli, _emb_denendi
    if _emb_denendi:
        return _emb_modeli
    _emb_denendi = True
    if not EMBEDDING_KULLAN:
        return None
    try:
        from fastembed import TextEmbedding
        _emb_modeli = TextEmbedding(EMBEDDING_MODELI)
    except Exception as e:
        print(f"[uyarı] Embedding modeli yüklenemedi ({type(e).__name__}). "
              "Sadece kelime araması kullanılacak.")
        _emb_modeli = None
    return _emb_modeli


def vektorle(model, metinler):
    import numpy as np
    v = np.array(list(model.embed(metinler)), dtype="float32")
    v /= (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)
    return v


def indeks_olustur(sayfalar):
    """Sayfa metinlerinden arama indeksi üretir. Döner: (indeks, uyarılar). Hiçbir yere kaydetmez."""
    from rank_bm25 import BM25Okapi
    uyarilar = []
    bos = [i + 1 for i, s in enumerate(sayfalar) if len(s) < 50]
    if bos:
        uyarilar.append(f"{len(bos)} sayfada metin yok veya çok az (taranmış sayfa olabilir), "
                        f"bu sayfalar atlandı: {bos[:15]}{' ...' if len(bos) > 15 else ''}")
    parcalar = parcala(sayfalar)
    if not parcalar:
        return None, uyarilar + ["Hiç metin çıkarılamadı. PDF taranmış görüntü olabilir."]
    bm25 = BM25Okapi([tokenize(p["metin"]) for p in parcalar])
    vek = None
    model = embedding_modeli()
    if model is not None:
        try:
            vek = vektorle(model, [p["metin"] for p in parcalar])
        except Exception as e:
            vek = None
            uyarilar.append(f"Anlam araması çalışmadı ({type(e).__name__}), sadece kelime araması kullanılacak.")
    return {"parcalar": parcalar, "bm25": bm25, "vek": vek}, uyarilar


def indeksle():
    if not os.path.exists(PDF_YOLU):
        print(f"PDF bulunamadı: {PDF_YOLU}")
        return
    t0 = time.time()
    sayfalar = sayfa_metinleri(PDF_YOLU)
    print("Kitap indeksleniyor (ilk seferde anlam modeli indirilir, birkaç dakika sürebilir)...")
    idx, uyarilar = indeks_olustur(sayfalar)
    for u in uyarilar:
        print(f"[uyarı] {u}")
    if idx is None:
        return
    os.makedirs(os.path.dirname(INDEKS_YOLU) or ".", exist_ok=True)
    with open(INDEKS_YOLU, "wb") as f:
        pickle.dump(idx, f)
    print(f"Hazır: {len(sayfalar)} sayfa, {len(idx['parcalar'])} parça, "
          f"anlam araması: {'AÇIK' if idx['vek'] is not None else 'KAPALI'}, {time.time() - t0:.0f} sn")


def indeks_yukle():
    """Diske kaydedilmiş indeksi okur (komut satırı kullanımı için)."""
    if not os.path.exists(INDEKS_YOLU):
        raise SystemExit("İndeks yok. Önce çalıştır:  python bookai.py indeksle")
    with open(INDEKS_YOLU, "rb") as f:
        idx = pickle.load(f)
    if idx.get("vek") is not None and embedding_modeli() is None:
        idx["vek"] = None
    return idx


# ------------------------------ arama ------------------------------
def ara(idx, sorgular, k=GETIRILEN_PARCA):
    """Sorguları BM25 ve (varsa) embedding ile arar, sıralamaları birleştirir (RRF)."""
    puan = defaultdict(float)
    sorgular = [s for s in sorgular if s and s.strip()]
    for s in sorgular:
        bm = idx["bm25"].get_scores(tokenize(s))
        sirali = sorted(range(len(bm)), key=lambda i: bm[i], reverse=True)[:20]
        for r, i in enumerate(sirali):
            if bm[i] > 0:
                puan[i] += 1.0 / (60 + r)
    if idx.get("vek") is not None and sorgular:
        try:
            qv = vektorle(embedding_modeli(), sorgular)
            sims = idx["vek"] @ qv.T
            for j in range(sims.shape[1]):
                sirali = sims[:, j].argsort()[::-1][:20]
                for r, i in enumerate(sirali):
                    puan[int(i)] += 1.0 / (60 + r)
        except Exception:
            pass                      # anlam araması bozulursa kelime aramasıyla devam
    en_iyi = sorted(puan, key=lambda i: puan[i], reverse=True)[:k]
    return [idx["parcalar"][i] for i in en_iyi]


def kanit_cumleleri(idx, konu, sik, parcalar, adet=KANIT_CUMLE):
    """Parçalardaki cümleleri şık + konuyla örtüşmeye göre puanlar."""
    konu_tok, sik_tok = set(tokenize(konu)), set(tokenize(sik))
    gorulen, adaylar = set(), []
    for p in parcalar:
        for c in cumlelere_bol(p["metin"]):
            if c in gorulen:
                continue
            gorulen.add(c)
            tok = set(tokenize(c))
            pay = 2 * len(sik_tok & tok) + len(konu_tok & tok)
            payda = 2 * len(sik_tok) + len(konu_tok) + 1e-9
            adaylar.append([pay / payda, p["sayfa"], c])
    if not adaylar:
        return []
    model = embedding_modeli() if idx.get("vek") is not None else None
    if model is not None:
        try:
            qv = vektorle(model, [konu + " " + sik])[0]
            sv = vektorle(model, [a[2] for a in adaylar])
            for a, cos in zip(adaylar, sv @ qv):
                a[0] = 0.5 * a[0] + 0.5 * float(cos)
        except Exception:
            pass
    adaylar.sort(key=lambda a: a[0], reverse=True)
    return [tuple(a) for a in adaylar[:adet]]


# ------------------------------ model ------------------------------
def model_cagir(istek, json_mod=False, token=300):
    if MODEL_TURU == "claude":
        global _claude
        import anthropic
        if _claude is None:
            _claude = anthropic.Anthropic()          # ANTHROPIC_API_KEY ortam değişkenini kullanır
        r = _claude.messages.create(model=CLAUDE_MODEL, max_tokens=token,
                                    messages=[{"role": "user", "content": istek}])
        return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    import ollama
    kw = {"model": OLLAMA_MODEL,
          "messages": [{"role": "user", "content": istek}],
          "options": {"temperature": 0, "num_predict": token}}
    if json_mod:
        kw["format"] = "json"
    return ollama.chat(**kw)["message"]["content"]


def sik_karari(konu, sik, kanit):
    metin = "\n".join(c for _, _, c in kanit)
    istek = (
        "Aşağıdaki METİN'e bakarak soruyu cevapla. Sadece METİN'de yazanı esas al, "
        "kendi bilgini kullanma. Metindeki cümleler başka bir kişiden söz ediyorsa, "
        "o kişinin özelliğini konudaki kişiye atfetme.\n\n"
        f"METİN:\n{metin}\n\n"
        f"KONU: {konu}\n"
        f"İFADE: {sik}\n\n"
        "METİN'e göre bu İFADE, KONU hakkında doğru mu? Sadece EVET veya HAYIR yaz."
    )
    ham = model_cagir(istek, token=4).strip().upper()
    if "EVET" in ham:
        return True
    if "HAYIR" in ham:
        return False
    return None


def strateji():
    if STRATEJI != "otomatik":
        return STRATEJI
    return "toplu" if MODEL_TURU == "claude" else "sik_sik"


# ------------------------------ soru ayrıştırma ------------------------------
def soru_ayristir(satirlar):
    govde, siklar, son = [], {}, None
    for s in satirlar:
        s = s.strip()
        if not s:
            continue
        m = SIK_RE.match(s)
        if m:
            son = m.group(1).upper()
            siklar[son] = m.group(2).strip()
        elif son:
            siklar[son] += " " + s                  # şıkkın ikinci satırı
        else:
            govde.append(s)
    return " ".join(govde), siklar


def konu_hazirla(govde):
    cumleler = cumlelere_bol(govde) or [govde]
    son_t = temizle(cumleler[-1])
    govde_t = " ".join(temizle(govde).split()[-60:])
    return son_t or govde_t, govde_t


# ------------------------------ çözüm stratejileri ------------------------------
def coz_sik_sik(idx, govde, siklar, olumsuz, rapor):
    son_t, govde_t = konu_hazirla(govde)
    sonuc, detay = {}, []
    for harf, sik in siklar.items():
        sorgular = [son_t + " " + sik + " " + sik]
        if govde_t != son_t:
            sorgular.append(govde_t + " " + sik)
        parcalar = ara(idx, sorgular)
        kanit = kanit_cumleleri(idx, govde_t if len(govde_t.split()) <= 25 else son_t, sik, parcalar)
        skor = kanit[0][0] if kanit else 0.0
        karar = sik_karari(son_t, sik, kanit) if kanit else None
        sonuc[harf] = (karar, skor, kanit)
        detay.append({"harf": harf, "sik": sik, "karar": {True: "EVET", False: "HAYIR", None: "?"}[karar],
                      "kanit": [(sayfa, c) for _, sayfa, c in kanit[:2]]})
        if rapor and DETAYLI:
            etiket = {True: "EVET", False: "HAYIR", None: "?"}[karar]
            print(f"\n{harf}) {sik}  ->  {etiket}   (kanıt puanı: {skor:.2f})")
            for _, sayfa, c in kanit[:2]:
                print(f"     [sayfa {sayfa}] {c[:120]}")

    aranan = False if olumsuz else True
    adaylar = [h for h, (k, s, _) in sonuc.items() if k is aranan]
    guven = "yüksek"
    if len(adaylar) != 1:
        guven = "düşük"
        havuz = adaylar if adaylar else list(sonuc)
        secici = min if olumsuz else max
        en = secici(sonuc[h][1] for h in havuz)
        adaylar = [h for h in havuz if sonuc[h][1] == en]
    harf = adaylar[0] if len(adaylar) == 1 else None
    dayanak = ""
    if harf and sonuc[harf][2]:
        _, sayfa, c = sonuc[harf][2][0]
        dayanak = f"[sayfa {sayfa}] {c[:160]}"
    return {"harf": harf, "guven": guven, "dayanak": dayanak, "detay": detay}


def json_ayikla(ham):
    m = re.search(r"\{.*\}", ham, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except Exception:
        return None


def coz_toplu(idx, govde, siklar, olumsuz, rapor):
    son_t, govde_t = konu_hazirla(govde)
    sorgular = [son_t, govde_t] + [son_t + " " + s + " " + s for s in siklar.values()]
    parcalar = sorted(ara(idx, sorgular, k=8), key=lambda p: p["sayfa"])
    kitap = "\n".join(f"[Sayfa {p['sayfa']}] {p['metin']}" for p in parcalar)
    sik_metni = "\n".join(f"{h}) {t}" for h, t in siklar.items())
    harfler = ", ".join(f'"{h}": "DOĞRU|YANLIŞ|YOK"' for h in siklar)
    istek = (
        "Sen, kitap içeriğine dayalı çoktan seçmeli soruları çözen bir asistansın. "
        "Cevabı SADECE aşağıdaki KİTAP PARÇALARI'na dayanarak ver; kendi genel bilgini kullanma.\n\n"
        f"KİTAP PARÇALARI:\n{kitap}\n\n"
        f"SORU:\n{govde}\n{sik_metni}\n\n"
        "Yöntem:\n"
        "1. Her şık için parçalara göre durumu belirle: DOĞRU (parçalar destekliyor), "
        "YANLIŞ (parçalar çelişiyor veya bilgi başka bir kişi/olay için geçerli), "
        "YOK (parçalarda dayanak yok).\n"
        "2. Soru olumluysa cevap DOĞRU olan şıktır. Soru olumsuzsa (söylenemez, değildir, "
        "yanlıştır, yoktur gibi) cevap DOĞRU OLMAYAN şıktır.\n"
        "3. Başka bir kişi veya olay hakkındaki bilgiyi soruda geçen kişiye atfetme.\n\n"
        "Sadece şu JSON'u yaz, başka hiçbir şey yazma:\n"
        '{"siklar": {' + harfler + '}, "cevap": "<tek harf>", '
        '"dayanak": "<kısa kanıt ve sayfa>", "guven": "yüksek|orta|düşük"}'
    )
    veri = json_ayikla(model_cagir(istek, json_mod=True, token=500))
    if not veri or not isinstance(veri.get("siklar"), dict):
        return None
    durum = {h: str(v).upper() for h, v in veri["siklar"].items() if h in siklar}
    if olumsuz:
        adaylar = [h for h, v in durum.items() if v.startswith("YANLI") or v.startswith("YOK")]
    else:
        adaylar = [h for h, v in durum.items() if v.startswith("DO")]
    modelin = str(veri.get("cevap", "")).strip().upper()[:1]
    if len(adaylar) == 1:
        harf = adaylar[0]
    elif modelin in siklar:
        harf = modelin
    else:
        return None
    if rapor and DETAYLI:
        for h, v in durum.items():
            print(f"{h}) {siklar[h]}  ->  {v}")
    guven = str(veri.get("guven", "orta")).lower()
    if len(adaylar) != 1:
        guven = "düşük"
    detay = [{"harf": h, "sik": siklar[h], "karar": v, "kanit": []} for h, v in durum.items()]
    return {"harf": harf, "guven": guven, "dayanak": str(veri.get("dayanak", "")), "detay": detay}


def coz(idx, govde, siklar, rapor=True):
    olumsuz = olumsuz_mu(govde)
    if rapor:
        print(f"\nSoru türü: {'OLUMSUZ (doğru olmayan şık aranıyor)' if olumsuz else 'olumlu (doğru şık aranıyor)'}"
              f"  |  yöntem: {strateji()}  |  model: "
              f"{CLAUDE_MODEL if MODEL_TURU == 'claude' else OLLAMA_MODEL}")
    sonuc = None
    if strateji() == "toplu":
        try:
            sonuc = coz_toplu(idx, govde, siklar, olumsuz, rapor)
        except Exception as e:
            if rapor:
                print(f"[uyarı] toplu yöntem çalışmadı ({type(e).__name__}: {e}); şık şık yönteme geçiliyor")
        if sonuc is None and rapor:
            print("[uyarı] model geçerli bir cevap üretmedi; şık şık yönteme geçiliyor")
    if sonuc is None:
        sonuc = coz_sik_sik(idx, govde, siklar, olumsuz, rapor)
    return sonuc


# ------------------------------ komutlar ------------------------------
def sor_modu():
    idx = indeks_yukle()
    print(f"BookAi hazır. Model: {CLAUDE_MODEL if MODEL_TURU == 'claude' else OLLAMA_MODEL}")
    while True:
        print("\nSoruyu ve şıkları yapıştır. Bitince boş satır bırak (çıkmak için sadece boş satır):")
        satirlar = []
        while True:
            s = input()
            if not s.strip():
                break
            satirlar.append(s)
        if not satirlar:
            break
        govde, siklar = soru_ayristir(satirlar)
        if len(siklar) < 2:
            print("Şıkları bulamadım. Şıklar 'A) ...' biçiminde olmalı.")
            continue
        t0 = time.time()
        try:
            sonuc = coz(idx, govde, siklar)
        except Exception as e:
            print(f"Hata: {type(e).__name__}: {e}")
            print("Kurulumu kontrol etmek için:  python bookai.py durum")
            continue
        print("\n" + "=" * 55)
        if sonuc["harf"]:
            print(f"CEVAP: {sonuc['harf']}) {siklar[sonuc['harf']]}")
        else:
            print("CEVAP: emin değilim (şıklar eşit çıktı)")
        print(f"Güven: {sonuc['guven']}")
        if sonuc["dayanak"]:
            print(f"Dayanak: {sonuc['dayanak']}")
        print(f"Süre: {time.time() - t0:.1f} sn")


def test_modu():
    idx = indeks_yukle()
    sys.path.insert(0, os.getcwd())
    try:
        from testseti import SORULAR
    except ImportError:
        raise SystemExit("testseti.py bulunamadı (bookai.py ile aynı klasörde olmalı).")
    dogru, tur_sayac, tur_dogru, yanlislar = 0, Counter(), Counter(), []
    t0 = time.time()
    for n, q in enumerate(SORULAR, start=1):
        try:
            sonuc = coz(idx, q["soru"], q["siklar"], rapor=False)
        except Exception as e:
            print(f"Soru {n}: hata {type(e).__name__}: {e}")
            continue
        ok = sonuc["harf"] == q["cevap"]
        dogru += ok
        tur_sayac[q["tip"]] += 1
        tur_dogru[q["tip"]] += ok
        isaret = "✓" if ok else "✗"
        print(f"{isaret} Soru {n:2d} ({q['tip']}): beklenen {q['cevap']}, bulunan {sonuc['harf']} (güven: {sonuc['guven']})")
        if not ok:
            yanlislar.append(n)
    print(f"\nSONUÇ: {dogru}/{len(SORULAR)} doğru  ({100 * dogru / max(1, len(SORULAR)):.0f}%)  |  {time.time() - t0:.0f} sn")
    for t in tur_sayac:
        print(f"   {t}: {tur_dogru[t]}/{tur_sayac[t]}")
    if yanlislar:
        print("Yanlış olan sorular:", yanlislar)


def durum():
    print("=== BookAi kurulum kontrolü ===")
    print(f"PDF            : {'var' if os.path.exists(PDF_YOLU) else 'YOK'} ({PDF_YOLU})")
    if os.path.exists(INDEKS_YOLU):
        with open(INDEKS_YOLU, "rb") as f:
            d = pickle.load(f)
        sayfalar = len({p["sayfa"] for p in d["parcalar"]})
        print(f"İndeks         : var, {len(d['parcalar'])} parça, {sayfalar} sayfa, "
              f"anlam araması {'AÇIK' if d.get('vek') is not None else 'KAPALI'}")
    else:
        print("İndeks         : YOK -> python bookai.py indeksle")
    print(f"Model türü     : {MODEL_TURU}  | yöntem: {strateji()}")
    if MODEL_TURU == "ollama":
        try:
            import ollama
            liste = ollama.list()
            kayitlar = getattr(liste, "models", None) or liste["models"]
            adlar = [getattr(m, "model", None) or m.get("model") for m in kayitlar]
            print(f"Ollama         : çalışıyor, modeller: {', '.join(adlar) or '(yok)'}")
            if not any(a and a.startswith(OLLAMA_MODEL.split(":")[0]) and OLLAMA_MODEL in a for a in adlar):
                print(f"   !! {OLLAMA_MODEL} indirilmemiş -> ollama pull {OLLAMA_MODEL}")
        except Exception as e:
            print(f"Ollama         : ÇALIŞMIYOR ({type(e).__name__}). Ollama uygulamasını aç.")
    else:
        print(f"Claude API     : anahtar {'var' if os.environ.get('ANTHROPIC_API_KEY') else 'YOK (ANTHROPIC_API_KEY ayarlanmamış)'}")
        try:
            import anthropic  # noqa: F401
            print("anthropic      : kurulu")
        except ImportError:
            print("anthropic      : KURULU DEĞİL -> pip install anthropic")
    try:
        import fastembed  # noqa: F401
        print("fastembed      : kurulu (anlam araması kullanılabilir)")
    except ImportError:
        print("fastembed      : kurulu değil -> pip install fastembed (isteğe bağlı, aramayı güçlendirir)")


if __name__ == "__main__":
    komut = sys.argv[1] if len(sys.argv) > 1 else ""
    if komut == "indeksle":
        indeksle()
    elif komut == "sor":
        sor_modu()
    elif komut == "test":
        test_modu()
    elif komut == "durum":
        durum()
    else:
        print(__doc__)
