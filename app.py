"""KDEXT BookAi - web arayüzü (açık tema, cam efekti).

Çalıştırmak için:  streamlit run app.py
"""
import base64
import csv
import io
import os
import re
import time
import traceback
from html import escape as esc

import streamlit as st

import bookai as b

LOGO_B64 = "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"

MAKS_MB = 50              # yüklenebilecek en büyük PDF
MAKS_SAYFA = 700          # en fazla sayfa sayısı
MAKS_SORU_KARAKTER = 4000
MAKS_TOPLU = 40           # toplu modda en fazla soru
HATA_AYRINTISI = os.environ.get("BOOKAI_DEBUG", "1") == "1"   # yayında 0 yap: teknik hata metni gizlenir


def ikon():
    try:
        from PIL import Image
        return Image.open(io.BytesIO(base64.b64decode(LOGO_B64)))
    except Exception:
        return "📖"


st.set_page_config(page_title="KDEXT BookAi", page_icon=ikon(), layout="centered",
                   initial_sidebar_state="collapsed")

TEMA = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

:root { color-scheme: light; --yazi:#1d1d1f; --ikinci:#6e6e73; --soluk:#8e8e93; --mavi:#0071e3; }
html, body, .stApp, .stApp *:not([data-testid="stIconMaterial"]) {
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", 'Inter', 'Segoe UI', system-ui, sans-serif;
  -webkit-font-smoothing: antialiased;
}

/* ---------- zemin ---------- */
.stApp {
  background:
    radial-gradient(40rem 30rem at 6% 4%,  rgba(0,113,227,.17), transparent 62%),
    radial-gradient(36rem 28rem at 96% 10%, rgba(175,130,255,.22), transparent 62%),
    radial-gradient(42rem 30rem at 80% 68%, rgba(52,211,153,.15), transparent 64%),
    radial-gradient(36rem 28rem at 8% 90%, rgba(255,159,10,.11), transparent 64%),
    #f5f5f7;
  background-attachment: fixed;
  color: var(--yazi);
}
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], #MainMenu, footer, .stDeployButton { display: none !important; }
.block-container { max-width: 760px; padding: 6.2rem 1.3rem 3rem; }
[data-testid="stWidgetLabel"] { display: none; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--ikinci) !important; font-size: .82rem; opacity: 1 !important; }
[data-testid="stCaptionContainer"] { margin-top: .5rem; }

/* ---------- üst çubuk ---------- */
.nav { position: fixed; top: 0; left: 0; right: 0; height: 54px; z-index: 1000; display: flex; align-items: center;
       justify-content: space-between; padding: 0 max(1.3rem, calc((100vw - 760px) / 2 + 1.3rem));
       background: rgba(245,245,247,.72); -webkit-backdrop-filter: saturate(180%) blur(22px); backdrop-filter: saturate(180%) blur(22px);
       border-bottom: 1px solid rgba(0,0,0,.06); }
.nav-sol { display: flex; align-items: center; gap: .6rem; }
.nav-logo { height: 24px; width: auto; display: block; }
.nav-ad { font-size: .98rem; font-weight: 600; letter-spacing: -.01em; color: var(--yazi); }
.nav-ad span { font-weight: 400; color: var(--ikinci); }
.pill { display: inline-flex; align-items: center; gap: .5rem; padding: .32rem .8rem; border-radius: 999px; font-size: .76rem;
        color: var(--ikinci); background: rgba(255,255,255,.7); border: 1px solid rgba(0,0,0,.07); }
.pill i { width: 7px; height: 7px; border-radius: 50%; background: #ff453a; box-shadow: 0 0 0 3px rgba(255,69,58,.15); }
.pill.ok i { background: #30d158; box-shadow: 0 0 0 3px rgba(48,209,88,.18); }

/* ---------- başlık ---------- */
.hero { text-align: center; padding: 1.2rem 0 2.2rem; }
.hero h1 { margin: 0; font-size: 3.1rem; line-height: 1.07; font-weight: 700; letter-spacing: -.035em; color: var(--yazi); }
.hero h1 em { font-style: normal; background: linear-gradient(100deg, #0071e3 0%, #8e5cf7 60%, #d946ef 100%);
              -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; color: transparent; }
.hero p { margin: 1.1rem auto 0; max-width: 34rem; font-size: 1.12rem; line-height: 1.5; color: var(--ikinci); font-weight: 400; }
.ozellik { display: flex; flex-wrap: wrap; justify-content: center; gap: .55rem; margin-top: 1.5rem; }
.ozellik span { padding: .38rem .9rem; border-radius: 999px; font-size: .8rem; color: #3a3a3c; font-weight: 500;
                background: rgba(255,255,255,.6); border: 1px solid rgba(255,255,255,.85);
                -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px); box-shadow: 0 2px 10px rgba(20,30,60,.05); }

/* ---------- cam kartlar ---------- */
.st-key-kart_kitap, .st-key-kart_soru {
  background: rgba(255,255,255,.55) !important;
  border: 1px solid rgba(255,255,255,.8) !important; border-radius: 28px !important;
  -webkit-backdrop-filter: blur(32px) saturate(180%); backdrop-filter: blur(32px) saturate(180%);
  box-shadow: inset 0 1px 0 rgba(255,255,255,.95), 0 24px 60px rgba(20,30,60,.09), 0 0 0 1px rgba(0,0,0,.03);
  padding: 1.5rem 1.6rem 1.6rem !important; margin-bottom: 1.4rem;
}
.kb { display: flex; align-items: center; gap: .8rem; margin-bottom: .9rem; }
.kb .no { width: 1.7rem; height: 1.7rem; border-radius: 50%; display: grid; place-items: center; font-size: .8rem; font-weight: 600;
          color: #fff; background: linear-gradient(180deg, #3395ff, #0071e3); box-shadow: 0 4px 10px rgba(0,113,227,.3); }
.kb .t { font-size: 1.15rem; font-weight: 600; letter-spacing: -.02em; color: var(--yazi); }
.kb .a { margin-left: auto; font-size: .8rem; color: var(--soluk); }

/* ---------- dosya yükleme ---------- */
[data-testid="stFileUploaderDropzone"] { background: rgba(255,255,255,.62) !important; border: 1.5px dashed rgba(0,0,0,.15) !important;
  border-radius: 18px !important; padding: 1.35rem 1.2rem; display: flex; align-items: center; justify-content: space-between; gap: 1rem;
  transition: border-color .2s, background .2s; }
[data-testid="stFileUploaderDropzone"]:hover { border-color: rgba(0,113,227,.55) !important; background: rgba(255,255,255,.85) !important; }
[data-testid="stFileUploaderDropzoneInstructions"] { display: none !important; }
[data-testid="stFileUploaderDropzone"]::before { content: "PDF dosyanı buraya bırak  ·  en fazla 50 MB"; color: var(--ikinci); font-size: .92rem; }
[data-testid="stFileUploaderDropzone"]:has([data-testid="stFileChips"])::before { display: none; }
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"] { font-size: 0 !important; padding: .55rem 1.3rem;
  border-radius: 999px; background: #fff; border: 1px solid rgba(0,0,0,.1); box-shadow: 0 2px 8px rgba(0,0,0,.06); }
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"] > * { display: none !important; }
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"]::after { content: "Dosya seç"; font-size: .88rem; color: var(--mavi); font-weight: 500; }
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"]:hover { background: #f5faff; border-color: rgba(0,113,227,.35); }
[data-testid="stFileChip"] { background: rgba(0,0,0,.04) !important; border-radius: 12px !important; }
[data-testid="stFileChip"] * { color: var(--yazi) !important; }
[data-testid="stFileChip"] > div:first-child { background: rgba(0,113,227,.1) !important; border-radius: 9px !important; }
[data-testid="stFileChip"] > div:first-child svg { color: var(--mavi) !important; }
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-borderlessIcon"],
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-borderlessIcon"] * { color: var(--soluk) !important; background: transparent !important; box-shadow: none !important; }
.durum { display: inline-flex; align-items: center; gap: .6rem; margin-top: .9rem; padding: .45rem .95rem; border-radius: 999px; font-size: .82rem;
         color: #3a3a3c; background: rgba(48,209,88,.1); border: 1px solid rgba(48,209,88,.28); }
.nokta { width: 7px; height: 7px; border-radius: 50%; background: #30d158; box-shadow: 0 0 0 3px rgba(48,209,88,.2); }

/* ---------- sekmeler ---------- */
[data-testid="stTabs"] [role="tablist"] { display: inline-flex; gap: 2px; padding: 4px; border-radius: 13px; background: rgba(0,0,0,.055);
  border-bottom: 0 !important; margin-bottom: 1.1rem; }
[data-testid="stTabs"] [role="tablist"]::after, [data-testid="stTabs"] [role="tablist"]::before { display: none !important; }
[data-testid="stTabs"] [role="tablist"] { width: fit-content !important; max-width: 100%; }
[data-testid="stTabs"] [role="tablist"] div:empty, [data-testid="stTab"] div:empty { display: none !important; }
[data-testid="stTab"] { padding: .42rem 1.15rem !important; border-radius: 10px !important; border-bottom: 0 !important; height: auto !important;
  background: transparent; transition: background .2s, box-shadow .2s; }
[data-testid="stTab"] * { color: var(--ikinci) !important; font-size: .88rem; font-weight: 500; }
[data-testid="stTab"][aria-selected="true"] { background: #fff !important; box-shadow: 0 1px 4px rgba(0,0,0,.14), 0 0 0 .5px rgba(0,0,0,.05); }
[data-testid="stTab"][aria-selected="true"] * { color: var(--yazi) !important; }
[data-testid="stTabPanel"] { padding-top: .1rem; }

/* ---------- soru kutusu ---------- */
[data-testid="stTextAreaRootElement"] { background: rgba(255,255,255,.8) !important; border: 1px solid rgba(0,0,0,.09) !important;
  border-radius: 18px !important; box-shadow: inset 0 1px 2px rgba(0,0,0,.04); padding: .3rem .45rem; transition: border-color .2s, box-shadow .2s; }
[data-testid="stTextAreaRootElement"]:focus-within { border-color: rgba(0,113,227,.6) !important; box-shadow: 0 0 0 4px rgba(0,113,227,.14) !important; }
[data-testid="stTextAreaRootElement"] > div { background: transparent !important; border: 0 !important; box-shadow: none !important; }
textarea { background: transparent !important; color: var(--yazi) !important; font-size: 1rem !important; line-height: 1.6 !important; caret-color: var(--mavi); }
textarea::placeholder { color: #a1a1a6 !important; }

/* ---------- düğmeler ---------- */
[data-testid="stBaseButton-primary"] { background: linear-gradient(180deg, #3395ff, #0071e3) !important; color: #fff !important; border: 0 !important;
  border-radius: 999px; padding: .65rem 1.5rem; font-weight: 500; font-size: .95rem; letter-spacing: -.005em;
  box-shadow: 0 8px 20px rgba(0,113,227,.3), inset 0 1px 0 rgba(255,255,255,.28); transition: transform .15s, box-shadow .2s, filter .2s; }
[data-testid="stBaseButton-primary"] * { color: #fff !important; }
[data-testid="stBaseButton-primary"]:hover { filter: brightness(1.06); transform: translateY(-1px); box-shadow: 0 12px 26px rgba(0,113,227,.36), inset 0 1px 0 rgba(255,255,255,.3); }
[data-testid="stBaseButton-primary"]:active { transform: translateY(0); }
[data-testid="stBaseButton-primary"]:disabled { opacity: .38; transform: none; box-shadow: none; filter: grayscale(.3); }
.stApp [data-testid="stBaseButton-secondary"]:not([data-testid^="stFileUploader"]), [data-testid="stDownloadButton"] button {
  background: rgba(255,255,255,.8); color: var(--yazi); border: 1px solid rgba(0,0,0,.1); border-radius: 999px; padding: .65rem 1.3rem; font-size: .93rem; font-weight: 500;
  box-shadow: 0 2px 8px rgba(0,0,0,.05); transition: background .2s, transform .15s; }
[data-testid="stDownloadButton"] button *, .stApp [data-testid="stBaseButton-secondary"] p { color: var(--yazi) !important; }
.stApp [data-testid="stBaseButton-secondary"]:hover, [data-testid="stDownloadButton"] button:hover { background: #fff; border-color: rgba(0,0,0,.18); transform: translateY(-1px); }

/* ---------- uyarılar ve ilerleme ---------- */
[data-testid="stAlert"] { background: rgba(255,255,255,.7) !important; border: 1px solid rgba(0,0,0,.07) !important; border-radius: 16px !important;
  box-shadow: 0 6px 20px rgba(20,30,60,.05); -webkit-backdrop-filter: blur(18px); backdrop-filter: blur(18px); }
[data-testid="stAlert"] * { color: var(--yazi) !important; font-size: .92rem; }
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) { border-color: rgba(255,59,48,.35) !important; background: rgba(255,59,48,.07) !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) { border-color: rgba(255,159,10,.4) !important; background: rgba(255,159,10,.08) !important; }
[data-testid="stProgress"] p { color: var(--ikinci) !important; font-size: .85rem; }
[data-testid="stProgressBarTrack"] { background: rgba(0,0,0,.08) !important; border-radius: 999px !important; height: 8px !important; }
[data-testid="stProgressBarTrack"] > div { background: linear-gradient(90deg, #3395ff, #8e5cf7) !important; border-radius: 999px !important; }
[data-testid="stSpinner"] *, .stSpinner * { color: var(--ikinci) !important; font-size: .9rem; }
[data-testid="stExpander"] details { background: rgba(255,255,255,.6) !important; border: 1px solid rgba(0,0,0,.07) !important; border-radius: 16px !important; box-shadow: none; }
[data-testid="stExpander"] details summary { padding: .85rem 1.1rem; }
[data-testid="stExpander"] details summary * { color: var(--ikinci) !important; font-size: .88rem; font-weight: 500; }
[data-testid="stExpander"] { margin-top: .8rem; }

/* ---------- sonuç ---------- */
.cevap { display: flex; align-items: center; gap: 1.2rem; margin-top: 1.4rem; padding: 1.25rem 1.45rem; border-radius: 22px;
         background: rgba(255,255,255,.85); border: 1px solid rgba(255,255,255,.9);
         box-shadow: 0 18px 44px rgba(20,30,60,.10), 0 0 0 1px rgba(0,0,0,.04); }
.harf { flex: none; width: 3.3rem; height: 3.3rem; border-radius: 50%; display: grid; place-items: center; font-size: 1.45rem; font-weight: 700; color: #fff;
        background: linear-gradient(160deg, #3395ff, #0a4fd6); box-shadow: 0 8px 20px rgba(0,113,227,.35), inset 0 1px 0 rgba(255,255,255,.35); }
.harf.bos { background: #d1d1d6; box-shadow: none; color: #fff; }
.metin { flex: 1; min-width: 0; }
.etiket { font-size: .68rem; letter-spacing: .16em; text-transform: uppercase; color: var(--soluk); font-weight: 600; margin-bottom: .22rem; }
.sik { font-size: 1.15rem; font-weight: 600; letter-spacing: -.015em; color: var(--yazi); line-height: 1.35; overflow-wrap: anywhere; }
.sik.duz { font-size: 1.02rem; font-weight: 500; line-height: 1.6; letter-spacing: -.005em; }
.cevap.acik { align-items: flex-start; }
.chip { flex: none; padding: .3rem .8rem; border-radius: 999px; font-size: .74rem; font-weight: 600; white-space: nowrap;
        color: #3a3a3c; background: rgba(0,0,0,.05); border: 1px solid rgba(0,0,0,.06); }
.chip.yuksek { color: #1a7f37; background: rgba(48,209,88,.13); border-color: rgba(48,209,88,.3); }
.chip.orta   { color: #9a5b00; background: rgba(255,159,10,.15); border-color: rgba(255,159,10,.35); }
.chip.dusuk  { color: #c62828; background: rgba(255,59,48,.1); border-color: rgba(255,59,48,.28); }
.dayanak { margin-top: .85rem; padding: 1rem 1.3rem; border-radius: 18px; background: rgba(255,255,255,.55); border: 1px solid rgba(0,0,0,.05);
           border-left: 3px solid rgba(0,113,227,.55); }
.dayanak p { margin: .3rem 0 0; color: #48484a; font-size: .96rem; line-height: 1.65; }
.satir { display: flex; gap: .8rem; align-items: baseline; padding: .65rem 0; border-bottom: 1px solid rgba(0,0,0,.06); }
.satir:last-child { border-bottom: 0; }
.satir .h { flex: none; width: 1.4rem; font-weight: 700; color: var(--yazi); }
.satir .t { flex: 1; color: #3a3a3c; font-size: .93rem; overflow-wrap: anywhere; }
.satir .k { flex: none; font-size: .72rem; letter-spacing: .08em; color: var(--ikinci); font-weight: 600; }
.kanit-satir { padding: .6rem 0; border-bottom: 1px solid rgba(0,0,0,.06); color: #3a3a3c; font-size: .92rem; line-height: 1.6; }
.kanit-satir:last-child { border-bottom: 0; }
.kanit-satir span { display: inline-block; margin-right: .6rem; padding: .05rem .5rem; border-radius: 6px; font-size: .72rem; font-weight: 600; color: var(--mavi); background: rgba(0,113,227,.1); }
.kanit { margin: .1rem 0 .3rem 2.2rem; color: var(--soluk); font-size: .8rem; line-height: 1.5; }

/* ---------- liste (toplu / geçmiş) ---------- */
.ozet { margin: 1rem 0 .6rem; font-size: .9rem; color: var(--ikinci); }
.ozet b { color: var(--yazi); font-weight: 600; }
.q-satir { display: flex; align-items: center; gap: .9rem; padding: .85rem 1rem; margin-bottom: .55rem; border-radius: 16px;
           background: rgba(255,255,255,.75); border: 1px solid rgba(0,0,0,.05); box-shadow: 0 4px 14px rgba(20,30,60,.04); }
.q-no { flex: none; width: 1.7rem; height: 1.7rem; border-radius: 50%; display: grid; place-items: center; font-size: .75rem; font-weight: 600; color: var(--ikinci); background: rgba(0,0,0,.05); }
.q-orta { flex: 1; min-width: 0; }
.q-soru { font-size: .86rem; color: var(--ikinci); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.q-cevap { font-size: .98rem; font-weight: 600; color: var(--yazi); letter-spacing: -.01em; overflow-wrap: anywhere; }
.q-cevap b { display: inline-grid; place-items: center; min-width: 1.4rem; height: 1.4rem; margin-right: .5rem; border-radius: 7px; font-size: .78rem; color: #fff;
             background: linear-gradient(160deg, #3395ff, #0a4fd6); }
.bos-not { padding: 1.6rem 0; text-align: center; color: var(--soluk); font-size: .92rem; }

/* ---------- alt bilgi ---------- */
.alt { margin-top: 2.4rem; padding-top: 2rem; text-align: center; border-top: 1px solid rgba(0,0,0,.07); }
.alt img { height: 42px; width: auto; display: block; margin: 0 auto .9rem; }
.alt .gel { font-size: .95rem; color: #3a3a3c; font-weight: 500; letter-spacing: -.005em; }
.alt .gel b { font-weight: 700; color: var(--yazi); }
.alt .not { margin: .8rem auto 0; max-width: 34rem; font-size: .76rem; line-height: 1.65; color: var(--soluk); }

@media (max-width: 640px) {
  .hero h1 { font-size: 2.25rem; } .hero p { font-size: 1rem; }
  .block-container { padding-top: 5.6rem; }
  .st-key-kart_kitap, .st-key-kart_soru { padding: 1.2rem 1rem 1.3rem !important; border-radius: 24px !important; }
  [data-testid="stFileUploaderDropzone"] { flex-direction: column; align-items: flex-start; }
  .cevap { flex-wrap: wrap; } .chip { margin-left: auto; }
  .nav-ad span { display: none; }
}
</style>
"""
st.markdown(TEMA, unsafe_allow_html=True)

if not (hasattr(b, "indeks_olustur") and hasattr(b, "sorulari_ayir") and hasattr(b, "model_hazir_mi")):
    st.error("bookai.py dosyası eski sürüm. Yeni bookai.py'yi aynı klasöre koyup sayfayı yenile.")
    st.stop()

for anahtar, varsayilan in (("gecmis", []), ("son", None), ("toplu", None)):
    st.session_state.setdefault(anahtar, varsayilan)


# ------------------------------ yardımcılar ------------------------------
@st.cache_data(ttl=15, show_spinner=False)
def model_durumu():
    return b.model_hazir_mi()


def kisalt(metin, n):
    metin = " ".join(str(metin).split())
    return metin if len(metin) <= n else metin[: n - 1].rstrip() + "…"


def sayfa_ve_metin(dayanak):
    m = re.match(r"^\[sayfa (\d+)\]\s*(.*)$", dayanak or "", re.S)
    return (m.group(1), m.group(2)) if m else ("", dayanak or "")


KAYNAK_ETIKET = {"kitap": "kitaptan", "cikarim": "tahmin", "tahmin": "tahmin", "yok": "bulunamadı"}


def guven_sinifi(guven):
    return {"yüksek": "yuksek", "orta": "orta", "düşük": "dusuk",
            "kitaptan": "yuksek", "tahmin": "orta", "bulunamadı": "dusuk"}.get(str(guven), "")


def kayit_olustur(govde, siklar, sonuc):
    sayfa, _ = sayfa_ve_metin(sonuc.get("dayanak"))
    harf = sonuc.get("harf")
    return {
        "soru": govde, "harf": harf or "", "cevap": siklar[harf] if harf else "",
        "guven": str(sonuc.get("guven", "")), "sayfa": sayfa, "dayanak": sayfa_ve_metin(sonuc.get("dayanak"))[1],
        "saat": time.strftime("%H:%M"),
    }


def kayit_acik(soru, sonuc):
    sayfa, metin = sayfa_ve_metin(sonuc.get("dayanak"))
    return {"tur": "acik", "soru": soru, "harf": "", "cevap": sonuc["cevap"], "guven": KAYNAK_ETIKET[sonuc["kaynak"]],
            "sayfa": sayfa, "dayanak": metin, "saat": time.strftime("%H:%M")}


def csv_uret(kayitlar):
    cikti = io.StringIO()
    yazici = csv.writer(cikti, delimiter=";")
    yazici.writerow(["No", "Soru", "Cevap", "Cevap metni", "Güven", "Sayfa", "Dayanak"])
    for i, k in enumerate(kayitlar, start=1):
        yazici.writerow([i, kisalt(k["soru"], 300), k["harf"], k["cevap"], k["guven"], k["sayfa"], kisalt(k["dayanak"], 300)])
    return ("\ufeff" + cikti.getvalue()).encode("utf-8")      # Excel'de Türkçe karakterler düzgün açılsın


def liste_html(kayitlar, numarala=True):
    parca = ""
    for i, k in enumerate(kayitlar, start=1):
        if k["harf"]:
            cevap = f'<b>{esc(k["harf"])}</b>{esc(kisalt(k["cevap"], 90))}'
        elif k.get("tur") == "acik" and k["cevap"]:
            cevap = esc(kisalt(k["cevap"], 110))
        else:
            cevap = "Emin değilim"
        parca += (f'<div class="q-satir"><span class="q-no">{i if numarala else esc(k["saat"])}</span>'
                  f'<div class="q-orta"><div class="q-soru">{esc(kisalt(k["soru"], 110))}</div><div class="q-cevap">{cevap}</div></div>'
                  f'<span class="chip {guven_sinifi(k["guven"])}">{esc(k["guven"])}</span></div>')
    return parca


def kart_basligi(no, baslik, aciklama=""):
    ac = f'<span class="a">{esc(aciklama)}</span>' if aciklama else ""
    st.markdown(f'<div class="kb"><span class="no">{no}</span><span class="t">{esc(baslik)}</span>{ac}</div>', unsafe_allow_html=True)


def temizle():
    st.session_state["soru_metni"] = ""
    st.session_state["son"] = None


def hata_ayrintisi(e):
    if HATA_AYRINTISI:
        st.caption(f"Teknik ayrıntı: {type(e).__name__}: {str(e)[:160]}")


def acik_sonucu_goster(sonuc):
    kaynak = sonuc["kaynak"]
    etiket = {"kitap": "Kitaptan", "cikarim": "Kitaba göre tahmin", "tahmin": "Kitap dışı tahmin", "yok": "Kitapta bulunamadı"}[kaynak]
    sinif = guven_sinifi(KAYNAK_ETIKET[kaynak])
    cevap_html = esc(sonuc["cevap"]).replace("\n", "<br>")
    st.markdown(f'<div class="cevap acik"><div class="metin"><div class="etiket">Cevap</div><div class="sik duz">{cevap_html}</div></div>'
                f'<span class="chip {sinif}">{etiket}</span></div>', unsafe_allow_html=True)
    if kaynak == "cikarim":
        st.caption("Kitapta bu bilgi açıkça yazmıyor. Yukarıdaki cevap, kitaptaki bilgilerden çıkarılan bir tahmindir.")
    elif kaynak == "tahmin":
        st.caption("Kitapta bu bilgiyi bulamadım. Yukarıdaki, genel bilgiye dayanan kısa bir tahmindir, doğrulamadan güvenme.")
    if sonuc["dayanak"]:
        sayfa, metin = sayfa_ve_metin(sonuc["dayanak"])
        baslik = f"Dayanak · sayfa {sayfa}" if sayfa else "Dayanak"
        st.markdown(f'<div class="dayanak"><div class="etiket">{esc(baslik)}</div><p>{esc(metin)}</p></div>', unsafe_allow_html=True)
    if kaynak in ("kitap", "cikarim") and sonuc.get("kanitlar"):
        with st.expander("Kitapta geçen ilgili cümleler"):
            satirlar = ""
            for sayfa, cumle in sonuc["kanitlar"]:
                satirlar += f'<div class="kanit-satir"><span>sayfa {esc(str(sayfa))}</span>{esc(cumle)}</div>'
            st.markdown(satirlar, unsafe_allow_html=True)


def sonucu_goster(son):
    if son.get("tur") == "acik":
        acik_sonucu_goster(son["sonuc"])
        return
    sonuc, siklar = son["sonuc"], son["siklar"]
    sinif = guven_sinifi(sonuc["guven"])
    if sonuc["harf"]:
        kutu, etiket, sik_html = f'<div class="harf">{esc(sonuc["harf"])}</div>', "Cevap", esc(siklar[sonuc["harf"]])
    else:
        kutu, etiket, sik_html = '<div class="harf bos">?</div>', "Emin değilim", "Kitapta yeterli dayanak bulamadım"
    st.markdown(f'<div class="cevap">{kutu}<div class="metin"><div class="etiket">{etiket}</div><div class="sik">{sik_html}</div></div>'
                f'<span class="chip {sinif}">Güven · {esc(str(sonuc["guven"]))}</span></div>', unsafe_allow_html=True)
    if sonuc["dayanak"]:
        sayfa, metin = sayfa_ve_metin(sonuc["dayanak"])
        baslik = f"Dayanak · sayfa {sayfa}" if sayfa else "Dayanak"
        st.markdown(f'<div class="dayanak"><div class="etiket">{esc(baslik)}</div><p>{esc(metin)}</p></div>', unsafe_allow_html=True)
    with st.expander("Şık şık değerlendirme"):
        satirlar = ""
        for d in sonuc.get("detay", []):
            satirlar += (f'<div class="satir"><span class="h">{esc(d["harf"])}</span><span class="t">{esc(d["sik"])}</span>'
                         f'<span class="k">{esc(d["karar"])}</span></div>')
            for sayfa, cumle in d.get("kanit", [])[:1]:
                satirlar += f'<div class="kanit">sayfa {sayfa} · {esc(cumle[:180])}</div>'
        st.markdown(satirlar, unsafe_allow_html=True)


# ------------------------------ üst çubuk ve başlık ------------------------------
model_ok, model_ad = model_durumu()
durum_html = (f'<span class="pill {"ok" if model_ok else ""}"><i></i>{esc(model_ad)} · {"hazır" if model_ok else "bulunamadı"}</span>')
st.markdown(
    f'<div class="nav"><div class="nav-sol"><img class="nav-logo" src="data:image/png;base64,{LOGO_B64}" alt="KDEXT">'
    f'<span class="nav-ad">BookAi <span>by KDEXT</span></span></div>{durum_html}</div>'
    '<div class="hero"><h1>Kitabına sor.<br><em>Cevabı kitaptan gelsin.</em></h1>'
    '<p>PDF\'ini yükle, soruyu yapıştır, şıklı ya da şıksız. Cevabı kitaptaki dayanağıyla birlikte al.</p>'
    '<div class="ozellik"><span>Yerel ve gizli</span><span>Dayanağı gösterir</span><span>Şıklı ve şıksız soru</span><span>Toplu soru</span></div></div>',
    unsafe_allow_html=True,
)

# ------------------------------ 1) Kitap ------------------------------
with st.container(border=True, key="kart_kitap"):
    kart_basligi("1", "Kitabını yükle", "PDF · metni seçilebilen")
    yuklenen = st.file_uploader("PDF yükle", type=["pdf"], label_visibility="collapsed")

    if yuklenen is not None and st.session_state.get("kitap_anahtar") != (yuklenen.name, yuklenen.size):
        for k in ("idx", "uyarilar", "son", "toplu"):
            st.session_state.pop(k, None)
        st.session_state["gecmis"] = []
        if yuklenen.size > MAKS_MB * 1024 * 1024:
            st.error(f"Dosya çok büyük. En fazla {MAKS_MB} MB yüklenebilir.")
        else:
            try:
                with st.spinner("Kitap okunuyor ve hazırlanıyor, birkaç dakika sürebilir…"):
                    sayfalar = b.sayfa_metinleri(yuklenen.getvalue())
                    if len(sayfalar) > MAKS_SAYFA:
                        st.error(f"Kitap çok uzun ({len(sayfalar)} sayfa). En fazla {MAKS_SAYFA} sayfa desteklenir.")
                    else:
                        idx, uyarilar = b.indeks_olustur(sayfalar)
                        st.session_state["uyarilar"] = uyarilar
                        if idx is not None:
                            st.session_state["idx"] = idx
                            st.session_state["sayfa_sayisi"] = len(sayfalar)
                            st.session_state["kitap_anahtar"] = (yuklenen.name, yuklenen.size)
            except Exception as e:
                traceback.print_exc()          # tam hata PowerShell penceresine yazılır
                st.error("PDF okunamadı veya hazırlanırken bir sorun çıktı.")
                hata_ayrintisi(e)

    for u in st.session_state.get("uyarilar", []):
        st.warning(u)

    idx = st.session_state.get("idx")
    if idx is not None:
        ad = kisalt(st.session_state.get("kitap_anahtar", ("kitap",))[0], 34)
        anlam = " · anlam araması açık" if idx.get("vek") is not None else ""
        st.markdown(f'<div class="durum"><span class="nokta"></span>{esc(ad)} · {st.session_state.get("sayfa_sayisi", "?")} sayfa{anlam}</div>',
                    unsafe_allow_html=True)

# ------------------------------ 2) Sorular ------------------------------
with st.container(border=True, key="kart_soru"):
    kart_basligi("2", "Soru sor")
    sekme_tek, sekme_toplu, sekme_gecmis = st.tabs(["Soru", "Toplu soru", "Geçmiş"])

    # ---- tek soru ----
    with sekme_tek:
        st.text_area("Soru ve şıklar", key="soru_metni", height=190, max_chars=MAKS_SORU_KARAKTER,
                     placeholder="Soruyu buraya yapıştır. Şıklı ya da şıksız olabilir…", label_visibility="collapsed")
        c1, c2, _ = st.columns([1.15, 1, 2.6])
        cevapla = c1.button("Cevapla", type="primary", disabled=idx is None, key="btn_cevapla", use_container_width=True)
        c2.button("Temizle", key="btn_temizle", on_click=temizle, use_container_width=True)
        if idx is None:
            st.caption("Cevaplamak için önce kitabını yükle.")
        else:
            st.caption("Şıklı soruda cevabı şıkla birlikte, şıksız soruda kısa bir açıklamayla verir.")

        if cevapla:
            satirlar = st.session_state.get("soru_metni", "").splitlines()
            govde, siklar = b.soru_ayristir(satirlar)
            sikli = len(siklar) >= 2
            if not sikli:                                   # şık yok: tüm metin açık uçlu soru
                govde = " ".join(s.strip() for s in satirlar if s.strip())
            if not govde.strip():
                st.error("Önce bir soru yaz ya da yapıştır.")
            else:
                try:
                    with st.spinner("Kitapta aranıyor…"):
                        sonuc = b.coz(idx, govde, siklar, rapor=False) if sikli else b.acik_soru_coz(idx, govde)
                except Exception as e:
                    traceback.print_exc()
                    st.error("Cevap üretilemedi. Model servisine ulaşılamıyor olabilir, biraz sonra tekrar dene.")
                    hata_ayrintisi(e)
                else:
                    if sikli:
                        st.session_state["son"] = {"tur": "sik", "sonuc": sonuc, "siklar": siklar}
                        st.session_state["gecmis"].append(kayit_olustur(govde, siklar, sonuc))
                    else:
                        st.session_state["son"] = {"tur": "acik", "sonuc": sonuc}
                        st.session_state["gecmis"].append(kayit_acik(govde, sonuc))
        if st.session_state.get("son"):
            sonucu_goster(st.session_state["son"])

    # ---- toplu soru ----
    with sekme_toplu:
        st.text_area("Toplu sorular", key="toplu_metni", height=260, max_chars=MAKS_SORU_KARAKTER * 10,
                     placeholder="Birden fazla soruyu şıklarıyla birlikte yapıştır…", label_visibility="collapsed")
        st.caption(f"Her sorunun şıkları bittikten sonra bir boş satır bırak. En fazla {MAKS_TOPLU} soru.")
        toplu_btn = st.button("Hepsini cevapla", type="primary", disabled=idx is None, key="btn_toplu")

        if toplu_btn:
            sorular = b.sorulari_ayir(st.session_state.get("toplu_metni", ""))
            if not sorular:
                st.error("Soru bulamadım. Şıklar 'A) ...' biçiminde olmalı ve sorular boş satırla ayrılmalı.")
            else:
                if len(sorular) > MAKS_TOPLU:
                    st.warning(f"İlk {MAKS_TOPLU} soru cevaplanacak ({len(sorular)} soru bulundu).")
                    sorular = sorular[:MAKS_TOPLU]
                kayitlar, bar = [], st.progress(0.0, text="Başlıyor…")
                try:
                    for i, (govde, siklar) in enumerate(sorular, start=1):
                        bar.progress((i - 1) / len(sorular), text=f"Soru {i} / {len(sorular)} cevaplanıyor…")
                        kayitlar.append(kayit_olustur(govde, siklar, b.coz(idx, govde, siklar, rapor=False)))
                except Exception as e:
                    traceback.print_exc()
                    st.error(f"{len(kayitlar)} soru cevaplandı, sonra model servisine ulaşılamadı.")
                    hata_ayrintisi(e)
                bar.empty()
                if kayitlar:
                    st.session_state["toplu"] = kayitlar
                    st.session_state["gecmis"].extend(kayitlar)

        toplu = st.session_state.get("toplu")
        if toplu:
            yuksek = sum(1 for k in toplu if k["guven"] == "yüksek")
            st.markdown(f'<div class="ozet"><b>{len(toplu)} soru</b> cevaplandı · {yuksek} tanesi yüksek güvenle</div>' + liste_html(toplu),
                        unsafe_allow_html=True)
            st.download_button("Sonuçları indir (.csv)", data=csv_uret(toplu), file_name="bookai_sonuclar.csv",
                               mime="text/csv", key="indir_toplu")

    # ---- geçmiş ----
    with sekme_gecmis:
        gecmis = st.session_state["gecmis"]
        if not gecmis:
            st.markdown('<div class="bos-not">Cevapladığın sorular burada listelenir.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="ozet"><b>{len(gecmis)} soru</b> · en yeni üstte</div>' + liste_html(list(reversed(gecmis)), numarala=False),
                        unsafe_allow_html=True)
            g1, g2, _ = st.columns([1.5, 1.2, 1.5])
            g1.download_button("Geçmişi indir (.csv)", data=csv_uret(gecmis), file_name="bookai_gecmis.csv",
                               mime="text/csv", key="indir_gecmis", use_container_width=True)
            if g2.button("Temizle", key="gecmis_temizle", use_container_width=True):
                st.session_state["gecmis"] = []
                st.rerun()

# ------------------------------ alt bilgi ------------------------------
st.markdown(
    f'<div class="alt"><img src="data:image/png;base64,{LOGO_B64}" alt="KDEXT logosu">'
    '<div class="gel"><b>KDEXT Networks</b> tarafından geliştirilmiştir.</div>'
    '<div class="not">Kitaptan çalışmak ve alıştırma yapmak için bir araçtır; sınav ve değerlendirme kurallarına uygun kullan. '
    'Yüklediğin PDF yalnızca bu oturumda kullanılır, kalıcı olarak saklanmaz.</div></div>',
    unsafe_allow_html=True,
)
