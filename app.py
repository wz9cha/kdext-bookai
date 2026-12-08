"""KDEXT BookAi - web arayüzü (cam efektli, minimal tema).

Çalıştırmak için:  streamlit run app.py
"""
import os
import re
import traceback
from html import escape as esc

import streamlit as st

import bookai as b

MAKS_MB = 50              # yüklenebilecek en büyük PDF
MAKS_SAYFA = 700          # en fazla sayfa sayısı
MAKS_SORU_KARAKTER = 4000
HATA_AYRINTISI = os.environ.get("BOOKAI_DEBUG", "1") == "1"   # yayında 0 yap: teknik hata metni gizlenir

st.set_page_config(page_title="KDEXT BookAi", page_icon="📖", layout="centered",
                   initial_sidebar_state="collapsed")

TEMA = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');

:root { color-scheme: dark; }
html, body, .stApp, .stApp *:not([data-testid="stIconMaterial"]) { font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif; }

/* ---------- arka plan ---------- */
.stApp {
  background:
    radial-gradient(34rem 26rem at 12% 8%,  rgba(99,102,241,.50), transparent 66%),
    radial-gradient(30rem 24rem at 92% 22%, rgba(236,72,153,.34), transparent 64%),
    radial-gradient(34rem 26rem at 70% 62%, rgba(56,189,248,.22), transparent 66%),
    radial-gradient(38rem 28rem at 20% 92%, rgba(20,184,166,.34), transparent 66%),
    #07080d;
  background-attachment: fixed;
  color: rgba(255,255,255,.88);
}

/* Streamlit'in kendi çerçevesini gizle */
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], #MainMenu, footer, .stDeployButton { display: none !important; }

.block-container { max-width: 700px; padding: 4.5rem 1.4rem 4rem; }

/* ---------- yazılar ---------- */
.marka { font-size: .78rem; letter-spacing: .32em; text-transform: uppercase;
         color: rgba(255,255,255,.55); font-weight: 500; margin-bottom: .9rem; }
.marka b { color: #fff; font-weight: 600; }
.baslik { font-size: 2.15rem; line-height: 1.15; font-weight: 300; letter-spacing: -.02em;
          color: #fff; margin: 0 0 .5rem; }
.baslik b { font-weight: 600; }
.alt { color: rgba(255,255,255,.5); font-size: .98rem; font-weight: 300; margin-bottom: 2.6rem; }
.adim { display: flex; align-items: center; gap: .8rem; margin: 2.1rem 0 .85rem;
        font-size: .72rem; letter-spacing: .24em; text-transform: uppercase; color: rgba(255,255,255,.45); }
.adim span { color: rgba(255,255,255,.9); font-weight: 600; }
.adim::after { content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, rgba(255,255,255,.16), transparent); }

[data-testid="stWidgetLabel"] { display: none; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: rgba(255,255,255,.42) !important; font-size: .8rem; }

/* ---------- cam yüzeyler ---------- */
[data-testid="stFileUploaderDropzone"], [data-testid="stTextAreaRootElement"], [data-baseweb="textarea"], [data-baseweb="base-input"],
[data-testid="stExpander"] details, [data-testid="stAlert"] {
  background: rgba(255,255,255,.055) !important;
  border: 1px solid rgba(255,255,255,.13) !important;
  border-radius: 18px !important;
  -webkit-backdrop-filter: blur(26px) saturate(150%); backdrop-filter: blur(26px) saturate(150%);
  box-shadow: 0 10px 34px rgba(0,0,0,.32), inset 0 1px 0 rgba(255,255,255,.10);
}

/* dosya yükleme */
[data-testid="stFileUploaderDropzone"] { padding: 1.6rem 1.2rem; transition: border-color .2s, background .2s; }
[data-testid="stFileUploaderDropzone"]:hover { border-color: rgba(255,255,255,.28) !important; background: rgba(255,255,255,.08) !important; }
[data-testid="stFileUploaderDropzone"] *, [data-testid="stFileUploaderDropzoneInstructions"] * { color: rgba(255,255,255,.6) !important; }
[data-testid="stFileUploaderDropzone"] svg { color: rgba(255,255,255,.45) !important; }
[data-testid="stFileUploaderFile"] * { color: rgba(255,255,255,.8) !important; }
[data-testid="stFileUploaderDropzoneInstructions"] { display: none !important; }
[data-testid="stFileUploaderDropzone"] { display: flex; align-items: center; justify-content: space-between; gap: 1rem; }
[data-testid="stFileUploaderDropzone"]::before { content: "PDF dosyanı buraya bırak  ·  en fazla 50 MB";
    color: rgba(255,255,255,.55); font-size: .92rem; font-weight: 300; }
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"] { font-size: 0 !important; padding: .55rem 1.3rem; border-radius: 999px;
    background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.24); }
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"] > * { display: none !important; }
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"]::after { content: "Dosya seç"; font-size: .88rem; color: #fff; font-weight: 500; }
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"]:hover { background: rgba(255,255,255,.18); border-color: rgba(255,255,255,.4); }

[data-testid="stFileUploaderDropzone"]:has([data-testid="stFileChips"])::before { display: none; }
[data-testid="stFileChip"] { background: rgba(255,255,255,.07) !important; border-radius: 12px !important; }
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-borderlessIcon"],
[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-borderlessIcon"] * { color: rgba(255,255,255,.6) !important; background: transparent !important; box-shadow: none !important; }

/* soru kutusu */
[data-testid="stTextAreaRootElement"], [data-baseweb="textarea"] { padding: .35rem .5rem; transition: border-color .2s, box-shadow .2s; }
[data-testid="stTextAreaRootElement"]:focus-within, [data-baseweb="textarea"]:focus-within { border-color: rgba(165,180,252,.55) !important;
  box-shadow: 0 0 0 4px rgba(99,102,241,.16), 0 10px 34px rgba(0,0,0,.32) !important; }
[data-baseweb="textarea"] > div, [data-baseweb="base-input"] { background: transparent !important; border: 0 !important; box-shadow: none !important; }
textarea { background: transparent !important; color: rgba(255,255,255,.92) !important; font-size: 1rem !important;
           line-height: 1.6 !important; caret-color: #a5b4fc; }
textarea::placeholder { color: rgba(255,255,255,.3) !important; }
textarea:disabled { -webkit-text-fill-color: rgba(255,255,255,.4) !important; }

/* düğme */
.stButton > button {
  background: rgba(255,255,255,.12); color: #fff; border: 1px solid rgba(255,255,255,.26);
  border-radius: 999px; padding: .7rem 2.1rem; font-size: .95rem; font-weight: 500; letter-spacing: .02em;
  -webkit-backdrop-filter: blur(20px); backdrop-filter: blur(20px);
  box-shadow: 0 8px 26px rgba(0,0,0,.3), inset 0 1px 0 rgba(255,255,255,.2);
  transition: background .2s, transform .15s, border-color .2s;
}
.stButton > button:hover { background: rgba(255,255,255,.2); border-color: rgba(255,255,255,.42); transform: translateY(-1px); color: #fff; }
.stButton > button:active { transform: translateY(0); }
.stButton > button:disabled { opacity: .35; background: rgba(255,255,255,.06); border-color: rgba(255,255,255,.12); color: rgba(255,255,255,.7); transform: none; }
.stButton > button:focus-visible { outline: none; box-shadow: 0 0 0 4px rgba(99,102,241,.25); }

/* uyarı / hata kutuları */
[data-testid="stAlert"] { padding: .35rem .5rem; }
[data-testid="stAlert"] * { color: rgba(255,255,255,.82) !important; font-size: .92rem; }
[data-testid="stAlert"][kind="error"], div[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) { border-color: rgba(251,113,133,.45) !important; }

/* açılır bölüm */
[data-testid="stExpander"] { margin-top: .9rem; }
[data-testid="stExpander"] details summary { padding: .9rem 1.1rem; }
[data-testid="stExpander"] details summary p, [data-testid="stExpander"] details summary span { color: rgba(255,255,255,.62) !important; font-size: .88rem; letter-spacing: .04em; }
[data-testid="stExpander"] details summary svg { color: rgba(255,255,255,.5) !important; }

/* bekleme göstergesi */
[data-testid="stSpinner"] *, .stSpinner * { color: rgba(255,255,255,.6) !important; font-size: .9rem; }

/* ---------- özel kartlar ---------- */
.durum { display: inline-flex; align-items: center; gap: .6rem; margin-top: .9rem; padding: .5rem 1rem;
         border-radius: 999px; font-size: .82rem; color: rgba(255,255,255,.78);
         background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.12);
         -webkit-backdrop-filter: blur(18px); backdrop-filter: blur(18px); }
.nokta { width: 7px; height: 7px; border-radius: 50%; background: #5eead4; box-shadow: 0 0 10px #5eead4; }

.cevap { display: flex; align-items: center; gap: 1.2rem; margin-top: 1.7rem; padding: 1.3rem 1.5rem;
         border-radius: 22px; background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.16);
         -webkit-backdrop-filter: blur(30px) saturate(160%); backdrop-filter: blur(30px) saturate(160%);
         box-shadow: 0 16px 48px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.14); }
.harf { flex: none; width: 3.4rem; height: 3.4rem; border-radius: 50%; display: grid; place-items: center;
        font-size: 1.5rem; font-weight: 600; color: #fff;
        background: linear-gradient(135deg, rgba(129,140,248,.55), rgba(236,72,153,.4));
        border: 1px solid rgba(255,255,255,.3); box-shadow: 0 0 28px rgba(129,140,248,.35); }
.harf.bos { background: rgba(255,255,255,.08); box-shadow: none; color: rgba(255,255,255,.6); }
.metin { flex: 1; min-width: 0; }
.etiket { font-size: .68rem; letter-spacing: .24em; text-transform: uppercase; color: rgba(255,255,255,.45); margin-bottom: .25rem; }
.sik { font-size: 1.12rem; font-weight: 500; color: #fff; line-height: 1.4; overflow-wrap: anywhere; }
.chip { flex: none; padding: .3rem .8rem; border-radius: 999px; font-size: .74rem; letter-spacing: .06em;
        border: 1px solid rgba(255,255,255,.18); color: rgba(255,255,255,.8); background: rgba(255,255,255,.06); white-space: nowrap; }
.chip.yuksek { color: #99f6e4; border-color: rgba(94,234,212,.4); background: rgba(94,234,212,.08); }
.chip.orta   { color: #fde68a; border-color: rgba(251,191,36,.4); background: rgba(251,191,36,.08); }
.chip.dusuk  { color: #fda4af; border-color: rgba(251,113,133,.4); background: rgba(251,113,133,.08); }

.dayanak { margin-top: .9rem; padding: 1.1rem 1.4rem; border-radius: 18px;
           background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.1);
           -webkit-backdrop-filter: blur(22px); backdrop-filter: blur(22px); }
.dayanak p { margin: .35rem 0 0; color: rgba(255,255,255,.72); font-size: .95rem; line-height: 1.65; font-weight: 300; }

.satir { display: flex; gap: .8rem; align-items: baseline; padding: .7rem 0; border-bottom: 1px solid rgba(255,255,255,.07); }
.satir:last-child { border-bottom: 0; }
.satir .h { flex: none; width: 1.4rem; font-weight: 600; color: rgba(255,255,255,.9); }
.satir .t { flex: 1; color: rgba(255,255,255,.78); font-size: .93rem; overflow-wrap: anywhere; }
.satir .k { flex: none; font-size: .72rem; letter-spacing: .08em; color: rgba(255,255,255,.55); }
.kanit { margin: .1rem 0 .1rem 2.2rem; color: rgba(255,255,255,.4); font-size: .8rem; line-height: 1.5; font-weight: 300; }

.not { margin-top: 3.2rem; padding-top: 1.4rem; border-top: 1px solid rgba(255,255,255,.08);
       color: rgba(255,255,255,.34); font-size: .76rem; line-height: 1.7; font-weight: 300; }
.not b { color: rgba(255,255,255,.55); font-weight: 500; letter-spacing: .08em; }
</style>
"""
st.markdown(TEMA, unsafe_allow_html=True)


def adim(no, ad):
    st.markdown(f'<div class="adim"><span>{no}</span>{ad}</div>', unsafe_allow_html=True)


# ------------------------------ başlık ------------------------------
st.markdown(
    '<div class="marka"><b>KDEXT</b> Networks</div>'
    '<div class="baslik">Kitabına sor, <b>kitaptan</b> cevaplasın.</div>'
    '<div class="alt">Çoktan seçmeli soruları yüklediğin kitaba dayanarak cevaplar ve dayanağını gösterir.</div>',
    unsafe_allow_html=True,
)

if not hasattr(b, "indeks_olustur"):
    st.error("bookai.py dosyası eski sürüm. Yeni bookai.py'yi aynı klasöre koyup sayfayı yenile.")
    st.stop()

# ------------------------------ 1) Kitap ------------------------------
adim("01", "Kitap")
yuklenen = st.file_uploader("PDF yükle", type=["pdf"], label_visibility="collapsed")

if yuklenen is not None and st.session_state.get("kitap_anahtar") != (yuklenen.name, yuklenen.size):
    st.session_state.pop("idx", None)
    st.session_state.pop("uyarilar", None)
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
            if HATA_AYRINTISI:
                st.caption(f"Teknik ayrıntı: {type(e).__name__}: {str(e)[:160]}")

for u in st.session_state.get("uyarilar", []):
    st.warning(u)

idx = st.session_state.get("idx")
if idx is not None:
    st.markdown(
        f'<div class="durum"><span class="nokta"></span>Kitap hazır · '
        f'{st.session_state.get("sayfa_sayisi", "?")} sayfa</div>',
        unsafe_allow_html=True,
    )

# ------------------------------ 2) Soru ------------------------------
adim("02", "Soru")
soru_metni = st.text_area(
    "Soru ve şıklar",
    height=210,
    max_chars=MAKS_SORU_KARAKTER,
    placeholder="Soruyu ve şıkları buraya yapıştır…",
    label_visibility="collapsed",
)
if idx is None:
    st.caption("Cevaplamak için önce kitabını yükle.")

cevapla = st.button("Cevapla", type="primary", disabled=idx is None)

# ------------------------------ sonuç ------------------------------
if cevapla:
    govde, siklar = b.soru_ayristir(soru_metni.splitlines())
    if not govde.strip() or len(siklar) < 2:
        st.error("Şıkları bulamadım. Şıklar 'A) ...' biçiminde, her biri ayrı satırda olmalı.")
    else:
        try:
            with st.spinner("Kitapta aranıyor…"):
                sonuc = b.coz(idx, govde, siklar, rapor=False)
        except Exception as e:
            traceback.print_exc()
            st.error("Cevap üretilemedi. Model servisine ulaşılamıyor olabilir, biraz sonra tekrar dene.")
            if HATA_AYRINTISI:
                st.caption(f"Teknik ayrıntı: {type(e).__name__}: {str(e)[:160]}")
        else:
            guven = str(sonuc["guven"])
            sinif = {"yüksek": "yuksek", "orta": "orta", "düşük": "dusuk"}.get(guven, "")
            if sonuc["harf"]:
                harf_html = esc(sonuc["harf"])
                sik_html = esc(siklar[sonuc["harf"]])
                kutu = f'<div class="harf">{harf_html}</div>'
                etiket = "Cevap"
            else:
                sik_html = "Kitapta yeterli dayanak bulamadım"
                kutu = '<div class="harf bos">?</div>'
                etiket = "Emin değilim"
            st.markdown(
                f'<div class="cevap">{kutu}<div class="metin"><div class="etiket">{etiket}</div>'
                f'<div class="sik">{sik_html}</div></div>'
                f'<span class="chip {sinif}">Güven · {esc(guven)}</span></div>',
                unsafe_allow_html=True,
            )
            if sonuc["dayanak"]:
                m = re.match(r"^\[sayfa (\d+)\]\s*(.*)$", sonuc["dayanak"], re.S)
                baslik = f"Dayanak · sayfa {m.group(1)}" if m else "Dayanak"
                metin = m.group(2) if m else sonuc["dayanak"]
                st.markdown(
                    f'<div class="dayanak"><div class="etiket">{esc(baslik)}</div><p>{esc(metin)}</p></div>',
                    unsafe_allow_html=True,
                )
            with st.expander("Şık şık değerlendirme"):
                satirlar = ""
                for d in sonuc.get("detay", []):
                    satirlar += (f'<div class="satir"><span class="h">{esc(d["harf"])}</span>'
                                 f'<span class="t">{esc(d["sik"])}</span><span class="k">{esc(d["karar"])}</span></div>')
                    for sayfa, cumle in d.get("kanit", [])[:1]:
                        satirlar += f'<div class="kanit">sayfa {sayfa} · {esc(cumle[:180])}</div>'
                st.markdown(satirlar, unsafe_allow_html=True)

st.markdown(
    '<div class="not"><b>KDEXT BookAi</b><br>'
    'Kitaptan çalışmak ve alıştırma yapmak için bir araçtır; sınav ve değerlendirme kurallarına uygun kullan. '
    'Yüklediğin PDF yalnızca bu oturumda kullanılır, kalıcı olarak saklanmaz.</div>',
    unsafe_allow_html=True,
)
