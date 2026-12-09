# Copyright (c) 2024 Efe902
# MIT Lisansı altında dağıtılmaktadır.
"""
GarantiMaster - Garanti Takip Uygulaması
Farklı satıcıların fatura PDF'lerinden otomatik ürün ve tarih çıkarımı,
veritabanı yönetimi, yedekleme ve tema desteği.
"""

import tkinter as tk
from tkinter import filedialog, LEFT, RIGHT, BOTTOM, END, NO, CENTER, BOTH, X, Y, ttk
import ttkbootstrap as tb
from ttkbootstrap.constants import *
import sqlite3
import os
import shutil
import re
import csv
from datetime import datetime
from dateutil.relativedelta import relativedelta
from pypdf import PdfReader
import webbrowser
import zipfile
import json
import pdfplumber
import ctypes
import sys
import uuid
import tempfile

# --- Windows görev çubuğu ve pencere kimliği ---
try:
    myappid = 'garantimaster.app.v1.2'
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except:
    pass

# --- Sabitler ve Ayar Yolları (Taşınabilir Mod Destekli) ---
APP_NAME = "GarantiMaster"

if getattr(sys, 'frozen', False):
    UYGULAMA_KLASORU = os.path.dirname(sys.executable)
else:
    UYGULAMA_KLASORU = os.path.dirname(os.path.abspath(__file__))

TASINABILIR_DOSYASI = os.path.join(UYGULAMA_KLASORU, 'portable.txt')

if os.path.exists(TASINABILIR_DOSYASI):
    GIZLI_KLASOR = UYGULAMA_KLASORU
else:
    APPDATA = os.getenv('APPDATA')
    GIZLI_KLASOR = os.path.join(APPDATA, APP_NAME)

DB_PATH = os.path.join(GIZLI_KLASOR, 'garanti_veritabani.db')
AYAR_DOSYASI = os.path.join(GIZLI_KLASOR, 'ayarlar.txt')
YEDEK_KLASOR = os.path.join(GIZLI_KLASOR, 'yedekler')
OTO_YEDEK_AYAR = os.path.join(GIZLI_KLASOR, 'oto_yedek.acik')
BILDIRIM_AYAR = os.path.join(GIZLI_KLASOR, 'bildirim.acik')
DIL_AYAR = os.path.join(GIZLI_KLASOR, 'dil.txt')
TEMA_AYAR = os.path.join(GIZLI_KLASOR, 'tema.txt')

for klasor in [GIZLI_KLASOR, YEDEK_KLASOR]:
    os.makedirs(klasor, exist_ok=True)

def get_db():
    return sqlite3.connect(DB_PATH)

def bugun_tarih():
    """Saat bilgisi olmadan bugünün tarihi (gece yarısı)."""
    return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

with get_db() as conn:
    conn.execute('''CREATE TABLE IF NOT EXISTS garantiler 
                    (id INTEGER PRIMARY KEY, urun TEXT, baslangic TEXT, bitis TEXT, dosya TEXT)''')

if os.path.exists(AYAR_DOSYASI):
    with open(AYAR_DOSYASI, 'r', encoding='utf-8') as f:
        CALISMA_ALANI = f.read().strip()
else:
    temp_root = tk.Tk()
    temp_root.withdraw()
    CALISMA_ALANI = filedialog.askdirectory(title="Arşiv Klasörünü Seçin")
    temp_root.destroy()
    if CALISMA_ALANI:
        with open(AYAR_DOSYASI, 'w', encoding='utf-8') as f:
            f.write(CALISMA_ALANI)
    else:
        exit()

FATURA_KLASORU = os.path.join(CALISMA_ALANI, 'faturalar')
os.makedirs(FATURA_KLASORU, exist_ok=True)

# --- Dil Yükleme ---
DIL_DOSYASI = os.path.join(GIZLI_KLASOR, 'dil.txt')
VARSAYILAN_DIL = "tr"
if os.path.exists(DIL_DOSYASI):
    with open(DIL_DOSYASI, 'r', encoding='utf-8') as f:
        SECILI_DIL = f.read().strip() or VARSAYILAN_DIL
else:
    SECILI_DIL = VARSAYILAN_DIL

DIL_SOZLUK = {
    "tr": {
        "pencere_baslik": "GarantiMaster",
        "tab_ekle": " ➕ Yeni Ürün Ekle ",
        "tab_liste": " 📋 Garanti Listesi ",
        "tab_ayarlar": " ⚙️ Ayarlar ",
        "urun_adi": "Ürün Adı:",
        "baslangic_tarih": "Başlangıç Tarihi (GG.AA.YYYY):",
        "garanti_suresi": "Garanti Süresi (1-180 Ay):",
        "fatura_sec": "📁 Faturayı Seç ve Oku",
        "fatura_yuklendi": "✅ Fatura Yüklendi",
        "urun_kaydet": "💾 Ürünü Kaydet",
        "urun_guncelle": "✏️ Güncelle",
        "arama_label": "🔍 Ara:",
        "dashboard_toplam": "📦 Toplam Ürün",
        "dashboard_dolmus": "⛔ Süresi Dolmuş",
        "dashboard_yaklasan": "⚠️ Yaklaşan (30 gün)",
        "dashboard_aktif": "✅ Aktif",
        "yedekleme_baslik": "💾 Yedekleme & Geri Yükleme",
        "disa_aktar": "🔽 Dışa Aktar",
        "json_kaydet": "📄 JSON Kaydet",
        "csv_kaydet": "📊 CSV Kaydet",
        "zip_paketle": "📦 ZIP Paketle",
        "ice_aktar": "🔼 İçe Aktar",
        "json_yukle": "📥 JSON Yükle",
        "zip_yukle": "📥 ZIP Geri Yükle",
        "toplu_ekle": "📁 Klasörden Toplu Ekle",
        "oto_yedek_baslik": "⚙️ Otomatik Yedekleme",
        "oto_yedek_metin": "Program kapanırken otomatik JSON yedeği al (son 5 saklanır)",
        "bildirim_baslik": "🔔 Bildirimler",
        "bildirim_metin": "Her açılışta yaklaşan garantileri göster",
        "gorunum_baslik": "🎨 Görünüm",
        "tema_degistir": "Temayı Değiştir (Cyborg / Darkly / Litera)",
        "dil_baslik": "🌐 Dil / Language",
        "dil_sec": "Dil Seçin:",
        "hata_doldur": "Tüm alanları doldurun!",
        "hata_tarih": "Tarih GG.AA.YYYY olmalı",
        "hata_sure_sayi": "Süre sayı olmalı",
        "hata_sure_aralik": "Garanti süresi 1 ile 180 ay (15 yıl) arasında olmalıdır.",
        "hata_pdf_okuma": "PDF okunamadı. Dosya şifreli, resim tabanlı veya bozuk olabilir.",
        "bilgi_fatura_bulunamadi": "Fatura okundu ancak ürün/tarih otomatik bulunamadı.\nLütfen manuel girin.",
        "toast_fatura_ok": "✅ Fatura bilgileri okundu.",
        "toast_kaydedildi": "✔️ Kayıt başarıyla kaydedildi.",
        "toast_silindi": "🗑️ Kayıt silindi.",
        "uyari_sil": "Kaydı silmek istediğinize emin misiniz?",
        "uyari_sil_baslik": "Sil",
        "evet": "Evet",
        "hayir": "Hayır",
        "uyari_fatura_yok": "Fatura dosyası bulunamadı!",
        "basari_json_dis": "JSON dışa aktarıldı.",
        "basari_csv_dis": "CSV dışa aktarıldı (Excel uyumlu).",
        "basari_json_ic": "JSON içe aktarıldı.",
        "basari_zip_dis": "ZIP paketi oluşturuldu.",
        "basari_zip_ic": "ZIP geri yüklendi.",
        "toplu_sonuc_baslik": "Toplu Yükleme Sonucu",
        "toplu_sonuc": "Toplu yükleme tamamlandı.\n\nBaşarılı: {}\nBaşarısız: {}",
        "toplu_sonuc_hata": "\n\nBaşarısız dosyalar:\n{}",
        "toplu_yok": "Klasörde hiç PDF dosyası bulunamadı.",
        "status_bar": "Toplam: {} | Yaklaşan: {} ürün",
        "github_link": "🌐 GitHub Proje Sayfası",
        "suresi_doldu": "Süresi Doldu",
        "hatali_tarih": "Hatalı Tarih",
        "goruntule": "👁️ Görüntüle",
        "yok": "❌ Yok",
        "treeview_urun": "Ürün",
        "treeview_baslangic": "Başlangıç",
        "treeview_bitis": "Bitiş",
        "treeview_kalan": "Kalan Süre",
        "treeview_fatura": "Fatura",
        "menu_duzenle": "✏️ Düzenle",
        "menu_sil": "🗑️ Sil",
        "uyari_duzenleme_baslik": "Düzenleme",
        "uyari_duzenleme": "Düzenlemeden çıkmak istiyor musunuz?\nDeğişiklikler kaydedilmeyecek.",
    },
    "en": {
        "pencere_baslik": "GarantiMaster",
        "tab_ekle": " ➕ Add Product ",
        "tab_liste": " 📋 Warranty List ",
        "tab_ayarlar": " ⚙️ Settings ",
        "urun_adi": "Product Name:",
        "baslangic_tarih": "Start Date (DD.MM.YYYY):",
        "garanti_suresi": "Warranty Period (1-180 Months):",
        "fatura_sec": "📁 Select & Read Invoice",
        "fatura_yuklendi": "✅ Invoice Loaded",
        "urun_kaydet": "💾 Save Product",
        "urun_guncelle": "✏️ Update",
        "arama_label": "🔍 Search:",
        "dashboard_toplam": "📦 Total Products",
        "dashboard_dolmus": "⛔ Expired",
        "dashboard_yaklasan": "⚠️ Approaching (30 days)",
        "dashboard_aktif": "✅ Active",
        "yedekleme_baslik": "💾 Backup & Restore",
        "disa_aktar": "🔽 Export",
        "json_kaydet": "📄 Save JSON",
        "csv_kaydet": "📊 Save CSV",
        "zip_paketle": "📦 Pack ZIP",
        "ice_aktar": "🔼 Import",
        "json_yukle": "📥 Load JSON",
        "zip_yukle": "📥 Load ZIP",
        "toplu_ekle": "📁 Batch Import",
        "oto_yedek_baslik": "⚙️ Auto Backup",
        "oto_yedek_metin": "Auto backup JSON on exit (keep last 5)",
        "bildirim_baslik": "🔔 Notifications",
        "bildirim_metin": "Show expiring warranties on startup",
        "gorunum_baslik": "🎨 Appearance",
        "tema_degistir": "Toggle Theme (Cyborg / Darkly / Litera)",
        "dil_baslik": "🌐 Language / Dil",
        "dil_sec": "Select Language:",
        "hata_doldur": "Please fill all fields!",
        "hata_tarih": "Date must be DD.MM.YYYY",
        "hata_sure_sayi": "Period must be a number",
        "hata_sure_aralik": "Warranty period must be between 1 and 180 months (15 years).",
        "hata_pdf_okuma": "PDF could not be read. It may be encrypted, image-based, or corrupted.",
        "bilgi_fatura_bulunamadi": "Invoice read but product/date not found automatically.\nPlease enter manually.",
        "toast_fatura_ok": "✅ Invoice information read.",
        "toast_kaydedildi": "✔️ Product saved successfully.",
        "toast_silindi": "🗑️ Record deleted.",
        "uyari_sil": "Are you sure you want to delete this record?",
        "uyari_sil_baslik": "Delete",
        "evet": "Yes",
        "hayir": "No",
        "uyari_fatura_yok": "Invoice file not found!",
        "basari_json_dis": "JSON exported successfully.",
        "basari_csv_dis": "CSV exported successfully (Excel compatible).",
        "basari_json_ic": "JSON imported successfully.",
        "basari_zip_dis": "ZIP package created successfully.",
        "basari_zip_ic": "ZIP restored successfully.",
        "toplu_sonuc_baslik": "Batch Import Result",
        "toplu_sonuc": "Batch import completed.\n\nSuccess: {}\nFailed: {}",
        "toplu_sonuc_hata": "\n\nFailed files:\n{}",
        "toplu_yok": "No PDF files found in the folder.",
        "status_bar": "Total: {} | Approaching: {} products",
        "github_link": "🌐 GitHub Project Page",
        "suresi_doldu": "Expired",
        "hatali_tarih": "Invalid Date",
        "goruntule": "👁️ View",
        "yok": "❌ None",
        "treeview_urun": "Product",
        "treeview_baslangic": "Start",
        "treeview_bitis": "End",
        "treeview_kalan": "Remaining",
        "treeview_fatura": "Invoice",
        "menu_duzenle": "✏️ Edit",
        "menu_sil": "🗑️ Delete",
        "uyari_duzenleme_baslik": "Edit",
        "uyari_duzenleme": "Do you want to cancel editing?\nChanges will not be saved.",
    }
}

def tr(text_key, *args):
    sozluk = DIL_SOZLUK.get(SECILI_DIL, DIL_SOZLUK["tr"])
    metin = sozluk.get(text_key, text_key)
    if args:
        metin = metin.format(*args)
    return metin

# --- Global Değişkenler ---
secilen_fatura_yolu = ""
mevcut_siralama = {"sutun": None, "yön": None}
duzenleme_id = None

SECILI_TEMA = "cyborg"
if os.path.exists(TEMA_AYAR):
    with open(TEMA_AYAR, 'r', encoding='utf-8') as f:
        t = f.read().strip()
    if t in ("cyborg", "darkly", "litera"):
        SECILI_TEMA = t

root = tb.Window(themename=SECILI_TEMA)
root.title(APP_NAME)
root.geometry("900x700")
root.minsize(800, 600)
style = tb.Style()

# --- LOGO (icon.ico) ---
try:
    if getattr(sys, 'frozen', False):
        root.iconbitmap(sys.executable)
    else:
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
        if os.path.exists(icon_path):
            root.iconbitmap(icon_path)
except:
    pass

# ===================== YARDIMCI FONKSİYONLAR =====================
def guvenli_dosya_adi(dosya_adi):
    """Dosya adını Windows için güvenli hâle getirir."""
    ad = os.path.basename(str(dosya_adi or "fatura.pdf"))
    ad = re.sub(r'[<>:"/\\|?*]', '_', ad).strip(" .")
    return ad or "fatura.pdf"


def benzersiz_fatura_yolu(kaynak_yol):
    """Fatura klasöründe çakışmayacak dosya yolu üretir."""
    dosya_adi = guvenli_dosya_adi(kaynak_yol)
    isim, uzanti = os.path.splitext(dosya_adi)

    if not uzanti:
        uzanti = ".pdf"

    while True:
        benzersiz_ad = f"{uuid.uuid4().hex[:10]}_{isim}{uzanti}"
        hedef = os.path.join(FATURA_KLASORU, benzersiz_ad)

        if not os.path.exists(hedef):
            return hedef


def faturayi_arsive_kopyala(kaynak_yol):
    """Seçilen faturayı benzersiz adla arşive kopyalar."""
    if not kaynak_yol or not os.path.isfile(kaynak_yol):
        return ""

    # Dosya zaten GarantiMaster fatura klasöründeyse tekrar kopyalama.
    try:
        kaynak_gercek = os.path.normcase(os.path.abspath(kaynak_yol))
        klasor_gercek = os.path.normcase(os.path.abspath(FATURA_KLASORU))

        if os.path.commonpath([kaynak_gercek, klasor_gercek]) == klasor_gercek:
            return kaynak_yol
    except (ValueError, OSError):
        pass

    hedef = benzersiz_fatura_yolu(kaynak_yol)
    shutil.copy2(kaynak_yol, hedef)
    return hedef


def tarih_gecerli_mi(tarih):
    try:
        datetime.strptime(str(tarih), "%d.%m.%Y")
        return True
    except (TypeError, ValueError):
        return False


def kayit_var_mi(conn, urun, baslangic, bitis, haric_id=None):
    """Ürün ve tarihlere göre aynı kaydın bulunup bulunmadığını kontrol eder."""
    if haric_id is None:
        sonuc = conn.execute(
            """SELECT 1 FROM garantiler
               WHERE urun=? AND baslangic=? AND bitis=?
               LIMIT 1""",
            (urun, baslangic, bitis)
        ).fetchone()
    else:
        sonuc = conn.execute(
            """SELECT 1 FROM garantiler
               WHERE urun=? AND baslangic=? AND bitis=? AND id!=?
               LIMIT 1""",
            (urun, baslangic, bitis, haric_id)
        ).fetchone()

    return sonuc is not None


def json_kaydi_gecerli_mi(kayit):
    if not isinstance(kayit, dict):
        return False

    urun = str(kayit.get("urun", "")).strip()
    baslangic = str(kayit.get("baslangic", "")).strip()
    bitis = str(kayit.get("bitis", "")).strip()

    return (
        bool(urun)
        and tarih_gecerli_mi(baslangic)
        and tarih_gecerli_mi(bitis)
    )


def zip_uyesi_guvenli_mi(uye_adi):
    """ZIP içindeki mutlak ve üst klasöre çıkan yolları reddeder."""
    uye_adi = str(uye_adi).replace("\\", "/")

    if not uye_adi or uye_adi.startswith("/") or ":" in uye_adi:
        return False

    parcalar = [p for p in uye_adi.split("/") if p not in ("", ".")]
    return ".." not in parcalar

def temaya_gore_tag_ayarla():
    tema = root.style.theme_use()
    if tema == "cyborg":
        bitti_bg, bitti_fg = '#d9534f', 'white'
        azaldi_bg, azaldi_fg = '#f0ad4e', 'black'
        hatali_bg, hatali_fg = '#d9534f', 'white'
        odd_bg, even_bg = '#2b3e50', '#3e5c76'
    elif tema == "darkly":
        bitti_bg, bitti_fg = '#ff9999', 'black'
        azaldi_bg, azaldi_fg = '#ffff99', 'black'
        hatali_bg, hatali_fg = '#ff6600', 'white'
        odd_bg, even_bg = '#2c2c2c', '#3a3a3a'
    elif tema == "litera":
        bitti_bg, bitti_fg = '#f5c6cb', '#721c24'
        azaldi_bg, azaldi_fg = '#ffeeba', '#856404'
        hatali_bg, hatali_fg = '#ffb347', '#7b3f00'
        odd_bg, even_bg = '#f8f9fa', '#e9ecef'
    else:
        bitti_bg, bitti_fg = '#ff9999', 'black'
        azaldi_bg, azaldi_fg = '#ffff99', 'black'
        hatali_bg, hatali_fg = '#ff6600', 'white'
        odd_bg, even_bg = '#2c2c2c', '#3a3a3a'

    tree.tag_configure('bitti', background=bitti_bg, foreground=bitti_fg)
    tree.tag_configure('azaldi', background=azaldi_bg, foreground=azaldi_fg)
    tree.tag_configure('hatali_veri', background=hatali_bg, foreground=hatali_fg)
    tree.tag_configure('oddrow', background=odd_bg)
    tree.tag_configure('evenrow', background=even_bg)

    style.configure("Treeview", rowheight=38, font=("Segoe UI", 10))
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

def ozel_uyari(baslik, mesaj):
    root.bell()
    pencere = tb.Toplevel(root)
    pencere.title(baslik)
    pencere.withdraw()
    tb.Label(pencere, text=mesaj, wraplength=380, justify=CENTER, font=("Segoe UI", 11)).pack(pady=(30,20), padx=25)
    tb.Button(pencere, text="Tamam", command=pencere.destroy, bootstyle="info").pack(pady=(0,25))
    pencere.update()
    w = max(pencere.winfo_width(), 420)
    h = pencere.winfo_height()
    x = (pencere.winfo_screenwidth()//2) - (w//2)
    y = (pencere.winfo_screenheight()//2) - (h//2)
    pencere.geometry(f"{w}x{h}+{x}+{y}")
    pencere.deiconify()
    pencere.attributes("-topmost", True)
    pencere.grab_set()
    pencere.wait_window(pencere)

def ozel_soru(baslik, mesaj):
    global cevabim
    root.bell()
    cevabim = False
    pencere = tb.Toplevel(root)
    pencere.title(baslik)
    pencere.geometry("350x200")
    x = (pencere.winfo_screenwidth()//2) - (350//2)
    y = (pencere.winfo_screenheight()//2) - (200//2)
    pencere.geometry(f"+{x}+{y}")
    pencere.attributes("-topmost", True)
    pencere.grab_set()
    tb.Label(pencere, text=mesaj, wraplength=300, font=("Segoe UI", 11)).pack(pady=30, padx=20)
    btn_frame = tb.Frame(pencere)
    btn_frame.pack()
    def evet():
        global cevabim
        cevabim = True
        pencere.destroy()
    tb.Button(btn_frame, text=tr("evet"), command=evet, bootstyle="danger").pack(side=LEFT, padx=10)
    tb.Button(btn_frame, text=tr("hayir"), command=pencere.destroy, bootstyle="secondary").pack(side=LEFT, padx=10)
    pencere.wait_window(pencere)
    return cevabim

def goster_toast(mesaj, sure=3000):
    toast = tb.Label(root, text=mesaj, bootstyle="success-inverse", padding=(10, 5))
    toast.place(relx=1.0, rely=1.0, anchor="se", x=-20, y=-40)
    toast.lift()
    root.after(sure, toast.destroy)

def duzenleme_iptal():
    """Düzenleme modundan çıkar, formu sıfırlar."""
    global duzenleme_id, secilen_fatura_yolu
    duzenleme_id = None
    secilen_fatura_yolu = ""
    entry_urun.delete(0, END)
    entry_tarih.delete(0, END)
    entry_ay.delete(0, END)
    btn_kaydet.config(text=tr("urun_kaydet"))
    lbl_durum.config(text="")

def sekme_degisim(event):
    """Notebook sekmesi değiştiğinde düzenleme modunu kontrol eder."""
    if duzenleme_id is None:
        return
    if notebook.select() != str(tab1):
        if ozel_soru(tr("uyari_duzenleme_baslik"), tr("uyari_duzenleme")):
            duzenleme_iptal()
        else:
            notebook.select(tab1)

# ===================== YEDEKLEME =====================
def yedek_json_disa_aktar():
    dosya = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
    if not dosya: return
    with get_db() as conn:
        veriler = [{"urun": r[0], "baslangic": r[1], "bitis": r[2], "dosya": r[3]}
                   for r in conn.execute("SELECT urun, baslangic, bitis, dosya FROM garantiler").fetchall()]
    with open(dosya, "w", encoding="utf-8") as f:
        json.dump(veriler, f, ensure_ascii=False, indent=4)
    ozel_uyari("Başarılı", tr("basari_json_dis"))

def yedek_csv_disa_aktar():
    dosya = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
    if not dosya: return
    with get_db() as conn:
        rows = conn.execute("SELECT urun, baslangic, bitis, dosya FROM garantiler").fetchall()
    with open(dosya, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Ürün", "Başlangıç", "Bitiş", "Fatura Yolu"])
        writer.writerows(rows)
    ozel_uyari("Başarılı", tr("basari_csv_dis"))

def yedek_json_ice_aktar():
    dosya = filedialog.askopenfilename(
        filetypes=[("JSON", "*.json")]
    )

    if not dosya:
        return

    try:
        with open(dosya, "r", encoding="utf-8") as f:
            veriler = json.load(f)

        if not isinstance(veriler, list):
            ozel_uyari(
                "Hata",
                "JSON dosyası geçerli bir kayıt listesi içermiyor."
            )
            return

        eklenen = 0
        atlanan = 0

        with get_db() as conn:
            for kayit in veriler:
                if not json_kaydi_gecerli_mi(kayit):
                    atlanan += 1
                    continue

                urun = str(kayit.get("urun", "")).strip()
                baslangic = str(kayit.get("baslangic", "")).strip()
                bitis = str(kayit.get("bitis", "")).strip()
                fatura_yolu = str(kayit.get("dosya", "") or "").strip()

                if kayit_var_mi(conn, urun, baslangic, bitis):
                    atlanan += 1
                    continue

                conn.execute(
                    """INSERT INTO garantiler
                       (urun, baslangic, bitis, dosya)
                       VALUES (?,?,?,?)""",
                    (urun, baslangic, bitis, fatura_yolu)
                )

                eklenen += 1

        liste_guncelle()

        ozel_uyari(
            "Başarılı",
            f"{tr('basari_json_ic')}\n\n"
            f"Eklenen: {eklenen}\n"
            f"Atlanan: {atlanan}"
        )

    except (OSError, json.JSONDecodeError) as e:
        ozel_uyari("Hata", f"JSON okunamadı:\n{e}")
    except Exception as e:
        ozel_uyari("Hata", f"Yükleme başarısız:\n{e}")

def yedek_zip_disa_aktar():
    dosya = filedialog.asksaveasfilename(defaultextension=".zip", filetypes=[("ZIP", "*.zip")])
    if not dosya: return
    try:
        with zipfile.ZipFile(dosya, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.write(DB_PATH, "garantiler.db")
            with get_db() as conn:
                for (yol,) in conn.execute("SELECT dosya FROM garantiler WHERE dosya IS NOT NULL AND dosya != ''"):
                    if os.path.exists(yol):
                        zf.write(yol, f"faturalar/{os.path.basename(yol)}")
        ozel_uyari("Başarılı", tr("basari_zip_dis"))
    except Exception as e:
        ozel_uyari("Hata", f"ZIP oluşturulamadı:\n{e}")

def yedek_zip_ice_aktar():
    zip_yolu = filedialog.askopenfilename(
        filetypes=[("ZIP", "*.zip")]
    )

    if not zip_yolu:
        return

    hedef = filedialog.askdirectory(
        title="Faturaların Çıkarılacağı Klasör"
    )

    if not hedef:
        return

    hedef_fatura_klasoru = os.path.join(hedef, "faturalar")
    os.makedirs(hedef_fatura_klasoru, exist_ok=True)

    gecici_klasor = tempfile.mkdtemp(prefix="garantimaster_")

    try:
        with zipfile.ZipFile(zip_yolu, "r") as zf:
            uyeler = zf.infolist()
            uye_adlari = [uye.filename for uye in uyeler]

            if "garantiler.db" not in uye_adlari:
                raise ValueError("ZIP içinde garantiler.db bulunamadı.")

            for uye in uyeler:
                if not zip_uyesi_guvenli_mi(uye.filename):
                    raise ValueError(
                        f"Güvensiz ZIP yolu engellendi: {uye.filename}"
                    )

                # Aşırı büyük açılmış dosyalara karşı temel sınır.
                if uye.file_size > 500 * 1024 * 1024:
                    raise ValueError(
                        f"ZIP içindeki dosya çok büyük: {uye.filename}"
                    )

            with zf.open("garantiler.db") as kaynak:
                gecici_db_yolu = os.path.join(
                    gecici_klasor,
                    "garantiler.db"
                )

                with open(gecici_db_yolu, "wb") as hedef_db:
                    shutil.copyfileobj(kaynak, hedef_db)

            cikarilan_faturalar = {}

            for uye in uyeler:
                ad = uye.filename.replace("\\", "/")

                if (
                    not ad.startswith("faturalar/")
                    or ad.endswith("/")
                ):
                    continue

                zip_dosya_adi = os.path.basename(ad)

                if not zip_dosya_adi:
                    continue

                guvenli_ad = guvenli_dosya_adi(zip_dosya_adi)
                hedef_yol = os.path.join(
                    hedef_fatura_klasoru,
                    guvenli_ad
                )

                if os.path.exists(hedef_yol):
                    isim, uzanti = os.path.splitext(guvenli_ad)
                    hedef_yol = os.path.join(
                        hedef_fatura_klasoru,
                        f"{uuid.uuid4().hex[:10]}_{isim}{uzanti}"
                    )

                with zf.open(uye) as kaynak:
                    with open(hedef_yol, "wb") as hedef_dosya:
                        shutil.copyfileobj(kaynak, hedef_dosya)

                # Eski yedek biçiminde veritabanı yalnızca dosyanın
                # eski yolunu içeriyor. Bu nedenle basename ile eşleştiriyoruz.
                cikarilan_faturalar.setdefault(
                    zip_dosya_adi,
                    hedef_yol
                )

        gecici_db = sqlite3.connect(gecici_db_yolu)

        try:
            rows = gecici_db.execute(
                """SELECT urun, baslangic, bitis, dosya
                   FROM garantiler"""
            ).fetchall()
        finally:
            gecici_db.close()

        eklenen = 0
        atlanan = 0

        with get_db() as conn:
            for urun, baslangic, bitis, eski_dosya in rows:
                urun = str(urun or "").strip()
                baslangic = str(baslangic or "").strip()
                bitis = str(bitis or "").strip()
                eski_dosya = str(eski_dosya or "").strip()

                if (
                    not urun
                    or not tarih_gecerli_mi(baslangic)
                    or not tarih_gecerli_mi(bitis)
                ):
                    atlanan += 1
                    continue

                if kayit_var_mi(conn, urun, baslangic, bitis):
                    atlanan += 1
                    continue

                yeni_fatura_yolu = ""

                if eski_dosya:
                    eski_ad = os.path.basename(eski_dosya)
                    yeni_fatura_yolu = cikarilan_faturalar.get(
                        eski_ad,
                        ""
                    )

                conn.execute(
                    """INSERT INTO garantiler
                       (urun, baslangic, bitis, dosya)
                       VALUES (?,?,?,?)""",
                    (
                        urun,
                        baslangic,
                        bitis,
                        yeni_fatura_yolu
                    )
                )

                eklenen += 1

        liste_guncelle()

        ozel_uyari(
            "Başarılı",
            f"{tr('basari_zip_ic')}\n\n"
            f"Eklenen: {eklenen}\n"
            f"Atlanan: {atlanan}"
        )

    except zipfile.BadZipFile:
        ozel_uyari("Hata", "Seçilen dosya geçerli bir ZIP değil.")
    except Exception as e:
        ozel_uyari("Hata", f"ZIP yükleme hatası:\n{e}")
    finally:
        shutil.rmtree(gecici_klasor, ignore_errors=True)

def otomatik_yedek_al():
    if not os.path.exists(OTO_YEDEK_AYAR):
        return
    try:
        with get_db() as conn:
            veriler = [{"urun": r[0], "baslangic": r[1], "bitis": r[2], "dosya": r[3]}
                       for r in conn.execute("SELECT urun, baslangic, bitis, dosya FROM garantiler")]
        zaman = datetime.now().strftime("%Y%m%d_%H%M%S")
        dosya = os.path.join(YEDEK_KLASOR, f"oto_yedek_{zaman}.json")
        with open(dosya, "w", encoding="utf-8") as f:
            json.dump(veriler, f, ensure_ascii=False, indent=4)
        yedekler = sorted([f for f in os.listdir(YEDEK_KLASOR) if f.endswith(".json")])
        while len(yedekler) > 5:
            os.remove(os.path.join(YEDEK_KLASOR, yedekler.pop(0)))
    except Exception as e:
        print(f"Otomatik yedekleme hatası: {e}")

def oto_yedek_ayar_kaydet():
    if oto_yedek_var.get():
        open(OTO_YEDEK_AYAR, 'w').write("aktif")
    elif os.path.exists(OTO_YEDEK_AYAR):
        os.remove(OTO_YEDEK_AYAR)

def bildirim_ayar_kaydet():
    if bildirim_var.get():
        open(BILDIRIM_AYAR, 'w').write("aktif")
    elif os.path.exists(BILDIRIM_AYAR):
        os.remove(BILDIRIM_AYAR)

def dil_degistir(event=None):
    global SECILI_DIL
    yeni_dil = combo_dil.get()
    if yeni_dil == "Türkçe":
        SECILI_DIL = "tr"
    else:
        SECILI_DIL = "en"
    with open(DIL_DOSYASI, 'w', encoding='utf-8') as f:
        f.write(SECILI_DIL)
    arayuz_guncelle()
    liste_guncelle()

def arayuz_guncelle():
    root.title(tr("pencere_baslik"))
    notebook.tab(tab1, text=tr("tab_ekle"))
    notebook.tab(tab2, text=tr("tab_liste"))
    notebook.tab(tab3, text=tr("tab_ayarlar"))
    lbl_urun_adi.config(text=tr("urun_adi"))
    lbl_baslangic_tarih.config(text=tr("baslangic_tarih"))
    lbl_garanti_suresi.config(text=tr("garanti_suresi"))
    btn_fatura.config(text=tr("fatura_sec"))
    btn_kaydet.config(text=tr("urun_kaydet"))
    lbl_arama.config(text=tr("arama_label"))
    toplam_kart.config(text=tr("dashboard_toplam"))
    dolmus_kart.config(text=tr("dashboard_dolmus"))
    yaklasan_kart.config(text=tr("dashboard_yaklasan"))
    aktif_kart.config(text=tr("dashboard_aktif"))
    yedek_kart.config(text=tr("yedekleme_baslik"))
    lbl_disa_aktar.config(text=tr("disa_aktar"))
    btn_json_dis.config(text=tr("json_kaydet"))
    btn_csv_dis.config(text=tr("csv_kaydet"))
    btn_zip_dis.config(text=tr("zip_paketle"))
    lbl_ice_aktar.config(text=tr("ice_aktar"))
    btn_json_ic.config(text=tr("json_yukle"))
    btn_zip_ic.config(text=tr("zip_yukle"))
    btn_toplu_ekle.config(text=tr("toplu_ekle"))
    oto_kart.config(text=tr("oto_yedek_baslik"))
    cb.config(text=tr("oto_yedek_metin"))
    bildirim_kart.config(text=tr("bildirim_baslik"))
    cb_bildirim.config(text=tr("bildirim_metin"))
    tema_kart.config(text=tr("gorunum_baslik"))
    btn_tema.config(text=tr("tema_degistir"))
    dil_kart.config(text=tr("dil_baslik"))
    lbl_dil_sec.config(text=tr("dil_sec"))
    github_label.config(text=tr("github_link"))
    
    menu.entryconfigure(0, label=tr("menu_duzenle"))
    menu.entryconfigure(1, label=tr("menu_sil"))
    
    tree.heading('Urun', text=tr("treeview_urun"))
    tree.heading('Tarih', text=tr("treeview_baslangic"))
    tree.heading('Bitis', text=tr("treeview_bitis"))
    tree.heading('Kalan', text=tr("treeview_kalan"))
    tree.heading('Fatura_Goster', text=tr("treeview_fatura"))

# ===================== TOPLU FATURA YÜKLEME =====================
def toplu_fatura_yukle():
    klasor = filedialog.askdirectory(
        title="Faturaların Bulunduğu Klasörü Seçin"
    )

    if not klasor:
        return

    pdf_dosyalari = [
        f for f in os.listdir(klasor)
        if f.lower().endswith(".pdf")
    ]

    if not pdf_dosyalari:
        ozel_uyari("Bilgi", tr("toplu_yok"))
        return

    basarili = 0
    basarisiz = 0
    atlanan = 0
    hatali = []

    for pdf_dosya in pdf_dosyalari:
        tam_yol = os.path.join(klasor, pdf_dosya)
        kopyalanan_yol = ""

        try:
            okuyucu = AkilliFaturaOkuyucu(tam_yol)

            if not okuyucu.okuma_basarili:
                basarisiz += 1
                hatali.append(f"{pdf_dosya} (okunamadı)")
                continue

            urun = okuyucu.urun_bul()
            tarih = okuyucu.tarih_bul()

            if not urun or not tarih:
                basarisiz += 1
                hatali.append(
                    f"{pdf_dosya} (ürün veya tarih bulunamadı)"
                )
                continue

            if not tarih_gecerli_mi(tarih):
                basarisiz += 1
                hatali.append(f"{pdf_dosya} (geçersiz tarih)")
                continue

            bitis_str = (
                datetime.strptime(tarih, "%d.%m.%Y")
                + relativedelta(months=24)
            ).strftime("%d.%m.%Y")

            with get_db() as conn:
                if kayit_var_mi(conn, urun, tarih, bitis_str):
                    atlanan += 1
                    continue

                kopyalanan_yol = faturayi_arsive_kopyala(tam_yol)

                if not kopyalanan_yol:
                    raise OSError("Fatura arşive kopyalanamadı.")

                conn.execute(
                    """INSERT INTO garantiler
                       (urun, baslangic, bitis, dosya)
                       VALUES (?,?,?,?)""",
                    (urun, tarih, bitis_str, kopyalanan_yol)
                )

            basarili += 1

        except Exception as e:
            if kopyalanan_yol and os.path.isfile(kopyalanan_yol):
                try:
                    os.remove(kopyalanan_yol)
                except OSError:
                    pass

            basarisiz += 1
            hatali.append(f"{pdf_dosya} (hata: {str(e)[:50]})")

    mesaj = tr("toplu_sonuc", basarili, basarisiz)
    mesaj += f"\nAtlanan/mükerrer: {atlanan}"

    if hatali:
        mesaj += tr("toplu_sonuc_hata", "\n".join(hatali))

    liste_guncelle()
    ozel_uyari(tr("toplu_sonuc_baslik"), mesaj)

# ===================== AKILLI FATURA OKUYUCU =====================
class AkilliFaturaOkuyucu:
    def __init__(self, pdf_yolu):
        self.metin = ""
        self.tablolar = []
        self.okuma_basarili = True
        try:
            reader = PdfReader(pdf_yolu)
            sayfalar = []
            for s in reader.pages:
                txt = s.extract_text()
                if txt:
                    sayfalar.append(txt)
            self.metin = "\n".join(sayfalar)

            with pdfplumber.open(pdf_yolu) as pdf:
                for sayfa in pdf.pages:
                    tbl = sayfa.extract_tables()
                    if tbl:
                        self.tablolar.extend(tbl)
            if not self.metin.strip() and not self.tablolar:
                self.okuma_basarili = False
        except Exception as e:
            self.okuma_basarili = False
            self.hata = str(e)

    def _temiz_urun(self, metin):
        if not metin:
            return None
        temiz = " ".join(metin.split())
        if len(temiz) < 3 or any(k in temiz.lower() for k in [
            'sayın', 'alıcı', 'müşteri', 'vergi', 'tc', 'no',
            'sıra', 'sı:', 'miktar', 'birim', 'tutar', 'kdv',
            'doğrulama', 'linki', 'e-arşiv', 'portal'
        ]):
            return None
        return temiz

    def tarih_bul(self):
        desenler = [
            r"Fatura\s*Tarihi[:\s]*(\d{2}[./-]\d{2}[./-]\d{4})",
            r"Tarih[:\s]*(\d{2}[./-]\d{2}[./-]\d{4})",
            r"Düzenleme\s*Tarihi[:\s]*(\d{2}[./-]\d{2}[./-]\d{4})",
            r"Satış\s*Tarihi[:\s]*(\d{2}[./-]\d{2}[./-]\d{4})",
            r"(\d{2}[./-]\d{2}[./-]\d{4})",
        ]
        for desen in desenler:
            m = re.search(desen, self.metin, re.DOTALL | re.IGNORECASE)
            if m:
                ham = m.group(1).replace('-', '.').replace('/', '.')
                if re.match(r"\d{2}\.\d{2}\.\d{4}", ham):
                    return ham
        return None

    def urun_bul(self):
        for tablo in self.tablolar:
            for satir in tablo:
                if not satir:
                    continue
                if len(satir) >= 2 and satir[0] and satir[0].strip().isdigit():
                    urun = self._temiz_urun(satir[1]) if len(satir) > 1 else None
                    if urun:
                        return urun
                    urun = self._temiz_urun(satir[2]) if len(satir) > 2 else None
                    if urun:
                        return urun

        urun = self._platform_regex_urun()
        if urun:
            return urun
        urun = self._mal_hizmet_regex_urun()
        if urun:
            return urun
        return self._en_uygun_satir_urun()

    def _platform_regex_urun(self):
        desenler = [
            r"Ürün\s*Adı[:\s]*(.*?)(?:\n|$)",
            r"Ürün\s*Adı\s*:\s*(.*)",
            r"Ürün[:\s]*(.*?)(?:\n|$)",
            r"Teslimat\s*İçeriği[:\s]*(.*)",
            r"Ürün\s*Açıklaması[:\s]*(.*?)(?:\n|$)",
            r"Ürün\s*Bilgisi[:\s]*(.*?)(?:\n|$)",
        ]
        for desen in desenler:
            m = re.search(desen, self.metin, re.DOTALL | re.IGNORECASE)
            if m:
                aday = self._temiz_urun(m.group(1))
                if aday:
                    return aday
        return None

    def _mal_hizmet_regex_urun(self):
        desenler = [
            r"Mal\s*Hizmet\s*Cinsi[:\s]*[\n\r]*(.*?)(?:\n|$)",
            r"Mal\s*Hizmet\s*Tanımı[:\s]*[\n\r]*(.*?)(?:\n|$)",
            r"Cinsi[:\s]*[\n\r]*(.*?)(?:\n|$)",
        ]
        for desen in desenler:
            m = re.search(desen, self.metin, re.DOTALL | re.IGNORECASE)
            if m:
                aday = self._temiz_urun(m.group(1))
                if aday:
                    return aday
        return None

    def _en_uygun_satir_urun(self):
        satirlar = self.metin.split('\n')
        for satir in satirlar:
            s = satir.strip()
            if not s:
                continue
            kucuk = s.lower()
            if any(x in kucuk for x in [
                'fatura', 'tarih', 'sayfa', 'no', 'telefon', 'adres',
                'doğrulama', 'linki', 'e-arşiv', 'izni', 'kapsamında',
                'elektronik', 'ortamda', 'iletilmiştir', 'portal',
                'vergi', 'müşteri', 'alıcı', 'unvan',
                'toplam', 'kdv', 'tutar', 'iskonto', 'sayın',
                'sıra', 'sı:', 'miktar', 'birim'
            ]):
                continue
            if s[0].isdigit() and len(s) < 10:
                continue
            if re.match(r'^(sıra|no|sı)\b', kucuk):
                continue
            if len(s) > 3:
                return self._temiz_urun(s)
        return None

# ===================== ANA FONKSİYONLAR =====================
def tema_degistir():
    """3 tema arasında döngü: cyborg -> darkly -> litera -> cyborg"""
    mevcut = root.style.theme_use()
    if mevcut == "cyborg":
        root.style.theme_use("darkly")
    elif mevcut == "darkly":
        root.style.theme_use("litera")
    else:
        root.style.theme_use("cyborg")

    with open(TEMA_AYAR, 'w', encoding='utf-8') as f:
        f.write(root.style.theme_use())

    temaya_gore_tag_ayarla()
    dashboard_guncelle()

def fatura_sec():
    global secilen_fatura_yolu

    dosya = filedialog.askopenfilename(
        title="Fatura Seç",
        filetypes=[("PDF", "*.pdf")]
    )

    if not dosya:
        return

    # Dosya artık seçim sırasında kopyalanmıyor.
    # Kullanıcı kaydettiğinde arşive alınacak.
    secilen_fatura_yolu = dosya

    okuyucu = AkilliFaturaOkuyucu(dosya)

    if not okuyucu.okuma_basarili:
        secilen_fatura_yolu = ""
        ozel_uyari("Hata", tr("hata_pdf_okuma"))
        return

    urun = okuyucu.urun_bul()
    tarih = okuyucu.tarih_bul()

    entry_urun.delete(0, END)
    entry_tarih.delete(0, END)

    if urun:
        entry_urun.insert(0, urun)

    if tarih:
        entry_tarih.insert(0, tarih)

    btn_fatura.config(
        text=tr("fatura_yuklendi"),
        bootstyle="success"
    )

    root.after(
        3000,
        lambda: btn_fatura.config(
            text=tr("fatura_sec"),
            bootstyle="secondary"
        )
    )

    if not urun and not tarih:
        ozel_uyari("Bilgi", tr("bilgi_fatura_bulunamadi"))
    else:
        goster_toast(tr("toast_fatura_ok"))

def kaydet():
    global secilen_fatura_yolu, duzenleme_id

    urun = entry_urun.get().strip()
    tarih = entry_tarih.get().strip()
    ay_metni = entry_ay.get().strip()

    if not all([urun, tarih, ay_metni]):
        ozel_uyari("Hata", tr("hata_doldur"))
        return

    if not re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", tarih):
        ozel_uyari("Hata", tr("hata_tarih"))
        return

    try:
        ay = int(ay_metni)
    except ValueError:
        ozel_uyari("Hata", tr("hata_sure_sayi"))
        return

    if not 1 <= ay <= 180:
        ozel_uyari("Hata", tr("hata_sure_aralik"))
        return

    try:
        baslangic_dt = datetime.strptime(tarih, "%d.%m.%Y")
    except ValueError:
        ozel_uyari("Hata", tr("hata_tarih"))
        return

    bitis_str = (
        baslangic_dt + relativedelta(months=ay)
    ).strftime("%d.%m.%Y")

    yeni_kopyalanan_dosya = ""

    try:
        with get_db() as conn:
            if duzenleme_id is not None:
                mevcut = conn.execute(
                    "SELECT dosya FROM garantiler WHERE id=?",
                    (duzenleme_id,)
                ).fetchone()

                if mevcut is None:
                    ozel_uyari("Hata", "Düzenlenen kayıt bulunamadı.")
                    return

                eski_fatura_yolu = mevcut[0] or ""
                kaydedilecek_fatura = eski_fatura_yolu

                # Düzenleme sırasında başka bir PDF seçilmişse kopyala.
                if (
                    secilen_fatura_yolu
                    and os.path.normcase(os.path.abspath(secilen_fatura_yolu))
                    != os.path.normcase(os.path.abspath(eski_fatura_yolu or "."))
                ):
                    yeni_kopyalanan_dosya = faturayi_arsive_kopyala(
                        secilen_fatura_yolu
                    )

                    if not yeni_kopyalanan_dosya:
                        raise OSError("Yeni fatura arşive kopyalanamadı.")

                    kaydedilecek_fatura = yeni_kopyalanan_dosya

                conn.execute(
                    """UPDATE garantiler
                       SET urun=?, baslangic=?, bitis=?, dosya=?
                       WHERE id=?""",
                    (
                        urun,
                        tarih,
                        bitis_str,
                        kaydedilecek_fatura,
                        duzenleme_id
                    )
                )

                # Güncelleme tamamlandıktan sonra kullanılmayan eski faturayı sil.
                if (
                    yeni_kopyalanan_dosya
                    and eski_fatura_yolu
                    and eski_fatura_yolu != yeni_kopyalanan_dosya
                ):
                    kullanim = conn.execute(
                        """SELECT COUNT(*) FROM garantiler
                           WHERE dosya=? AND id!=?""",
                        (eski_fatura_yolu, duzenleme_id)
                    ).fetchone()[0]

                    if kullanim == 0 and os.path.isfile(eski_fatura_yolu):
                        try:
                            os.remove(eski_fatura_yolu)
                        except OSError:
                            pass

                duzenleme_id = None
                btn_kaydet.config(text=tr("urun_kaydet"))
                lbl_durum.config(text="")

            else:
                # Aynı ürün ve tarihler zaten varsa önce dur.
                # Böylece gereksiz PDF kopyası oluşmaz.
                if kayit_var_mi(conn, urun, tarih, bitis_str):
                    ozel_uyari("Bilgi", "Bu kayıt zaten mevcut.")
                    return

                kaydedilecek_fatura = ""

                if secilen_fatura_yolu:
                    yeni_kopyalanan_dosya = faturayi_arsive_kopyala(
                        secilen_fatura_yolu
                    )

                    if not yeni_kopyalanan_dosya:
                        raise OSError("Fatura arşive kopyalanamadı.")

                    kaydedilecek_fatura = yeni_kopyalanan_dosya

                conn.execute(
                    """INSERT INTO garantiler
                       (urun, baslangic, bitis, dosya)
                       VALUES (?,?,?,?)""",
                    (
                        urun,
                        tarih,
                        bitis_str,
                        kaydedilecek_fatura
                    )
                )

    except Exception as e:
        # Veritabanı işlemi başarısızsa yeni oluşturulan sahipsiz dosyayı temizle.
        if yeni_kopyalanan_dosya and os.path.isfile(yeni_kopyalanan_dosya):
            try:
                os.remove(yeni_kopyalanan_dosya)
            except OSError:
                pass

        ozel_uyari("Hata", f"Kayıt işlemi başarısız:\n{e}")
        return

    entry_urun.delete(0, END)
    entry_tarih.delete(0, END)
    entry_ay.delete(0, END)

    secilen_fatura_yolu = ""

    btn_fatura.config(
        text=tr("fatura_sec"),
        bootstyle="secondary"
    )

    liste_guncelle()
    goster_toast(tr("toast_kaydedildi"))

def kayit_duzenle():
    global duzenleme_id, secilen_fatura_yolu
    secilen = tree.selection()
    if not secilen: return
    vals = tree.item(secilen[0])['values']
    duzenleme_id = vals[0]
    entry_urun.delete(0, END); entry_urun.insert(0, vals[2])
    entry_tarih.delete(0, END); entry_tarih.insert(0, vals[3])
    try:
        bas = datetime.strptime(vals[3], "%d.%m.%Y")
        bit = datetime.strptime(vals[4], "%d.%m.%Y")
        rd = relativedelta(bit, bas)
        sure = rd.years * 12 + rd.months + (1 if rd.days > 0 else 0)
    except:
        sure = "?"
    entry_ay.delete(0, END); entry_ay.insert(0, str(sure))
    secilen_fatura_yolu = vals[7] if vals[7] else ""
    btn_kaydet.config(text=tr("urun_guncelle"))
    lbl_durum.config(text=f"Kayıt düzenleniyor (ID: {duzenleme_id})")
    notebook.select(tab1)

def sil():
    secilen = tree.selection()

    if not secilen:
        return

    vals = tree.item(secilen[0])["values"]
    kayit_id = vals[0]
    fatura_yolu = vals[7] if len(vals) > 7 else ""

    if not ozel_soru(tr("uyari_sil_baslik"), tr("uyari_sil")):
        return

    try:
        with get_db() as conn:
            conn.execute(
                "DELETE FROM garantiler WHERE id=?",
                (kayit_id,)
            )

            kalan_kullanim = 0

            if fatura_yolu:
                kalan_kullanim = conn.execute(
                    "SELECT COUNT(*) FROM garantiler WHERE dosya=?",
                    (fatura_yolu,)
                ).fetchone()[0]

        # Dosyayı yalnızca başka hiçbir kayıt kullanmıyorsa sil.
        if (
            fatura_yolu
            and kalan_kullanim == 0
            and os.path.isfile(fatura_yolu)
        ):
            try:
                os.remove(fatura_yolu)
            except OSError:
                pass

        liste_guncelle()
        goster_toast(tr("toast_silindi"))

    except Exception as e:
        ozel_uyari("Hata", f"Silme işlemi başarısız:\n{e}")

def fatura_ac(event=None):
    secilen = tree.selection()
    if secilen:
        yol = tree.item(secilen[0])['values'][7]
        if yol and os.path.exists(yol):
            os.startfile(yol)
        else:
            ozel_uyari("Uyarı", tr("uyari_fatura_yok"))

def dashboard_guncelle():
    with get_db() as conn:
        rows = conn.execute("SELECT bitis FROM garantiler").fetchall()
    bugun = bugun_tarih()
    toplam = len(rows)
    dolmus = 0
    yaklasan = 0
    aktif = 0
    for (bitis,) in rows:
        try:
            bitis_dt = datetime.strptime(bitis, "%d.%m.%Y")
            kalan = (bitis_dt - bugun).days
            if kalan < 0:
                dolmus += 1
            elif kalan <= 30:
                yaklasan += 1
            else:
                aktif += 1
        except:
            pass
    lbl_toplam.config(text=str(toplam))
    lbl_dolmus.config(text=str(dolmus))
    lbl_yaklasan.config(text=str(yaklasan))
    lbl_aktif.config(text=str(aktif))

def liste_guncelle(event=None):
    for row in tree.get_children():
        tree.delete(row)
    arama = entry_arama.get().strip()
    with get_db() as conn:
        if arama:
            rows = conn.execute(
                "SELECT * FROM garantiler WHERE urun LIKE ? OR baslangic LIKE ? OR bitis LIKE ?",
                (f'%{arama}%', f'%{arama}%', f'%{arama}%')
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM garantiler").fetchall()
    bugun = bugun_tarih()
    yakin = 0
    for i, row in enumerate(rows):
        fatura_yol = row[4]
        fatura_ikon = tr("goruntule") if fatura_yol and os.path.exists(fatura_yol) else tr("yok")
        try:
            bitis_dt = datetime.strptime(row[3], "%d.%m.%Y")
            kalan_gun = (bitis_dt - bugun).days
            if kalan_gun < 0:
                metin = tr("suresi_doldu")
                tag = "bitti"
                kalan_sayi = -1
            else:
                y, artan = divmod(kalan_gun, 365)
                a, g = divmod(artan, 30)
                parcalar = []
                if y: parcalar.append(f"{y} Yıl" if SECILI_DIL == "tr" else f"{y} Year(s)")
                if a: parcalar.append(f"{a} Ay" if SECILI_DIL == "tr" else f"{a} Month(s)")
                if g or not parcalar: parcalar.append(f"{g} Gün" if SECILI_DIL == "tr" else f"{g} Day(s)")
                metin = " ".join(parcalar)
                kalan_sayi = kalan_gun
                tag = "azaldi" if kalan_gun <= 30 else ""
                if tag: yakin += 1
        except:
            metin = tr("hatali_tarih")
            tag = "hatali_veri"
            kalan_sayi = -2
        tree.insert("", END, iid=row[0],
                    values=(row[0], i+1, row[1], row[2], row[3], metin, fatura_ikon, fatura_yol, kalan_sayi),
                    tags=(tag, 'oddrow' if i % 2 == 0 else 'evenrow'))
    status_bar.config(text="  " + tr("status_bar", len(rows), yakin))
    dashboard_guncelle()

def bildirim_goster():
    if not os.path.exists(BILDIRIM_AYAR):
        return
    bugun = bugun_tarih()
    bitenler = []
    with get_db() as conn:
        for urun, bitis in conn.execute("SELECT urun, bitis FROM garantiler"):
            try:
                kalan = (datetime.strptime(bitis, "%d.%m.%Y") - bugun).days
            except ValueError:
                continue
            if 0 <= kalan <= 30:
                bitenler.append(f"{urun} ({bitis})")
    if bitenler:
        ozel_uyari("Garanti Takip Asistanı", "⚠️ Süresi yaklaşanlar:\n\n" + "\n".join(bitenler))

def sort_column(tv, col, reverse):
    global mevcut_siralama
    sort_col = 'Kalan_Gun' if col == 'Kalan' else col
    l = [(tv.set(k, sort_col), k) for k in tv.get_children("")]
    def sort_key(item):
        val = item[0]
        try: return (0, int(val))
        except: pass
        try: return (1, datetime.strptime(val, "%d.%m.%Y"))
        except: pass
        return (2, val.lower())
    l.sort(key=sort_key, reverse=reverse)
    for idx, (_, k) in enumerate(l):
        tv.move(k, "", idx)
    baslik = {
        'Urun': tr("treeview_urun"),
        'Tarih': tr("treeview_baslangic"),
        'Bitis': tr("treeview_bitis"),
        'Kalan': tr("treeview_kalan")
    }
    if mevcut_siralama["sutun"] and mevcut_siralama["sutun"] in baslik:
        tv.heading(mevcut_siralama["sutun"], text=baslik[mevcut_siralama["sutun"]])
    ok = " ▼" if reverse else " ▲"
    tv.heading(col, text=baslik[col] + ok)
    mevcut_siralama["sutun"] = col
    mevcut_siralama["yön"] = reverse
    tv.heading(col, command=lambda _col=col: sort_column(tv, _col, not reverse))

def sag_tik_menu(event):
    satir = tree.identify_row(event.y)
    if satir:
        tree.selection_set(satir)
        menu.post(event.x_root, event.y_root)

def kapat():
    otomatik_yedek_al()
    root.destroy()

# ===================== ARAYÜZ =====================
header = tb.Frame(root, bootstyle="secondary")
header.pack(fill=X, pady=(0,10))
tb.Label(header, text=APP_NAME, font=("Segoe UI", 16, "bold"), bootstyle="inverse-secondary").pack(side=LEFT, padx=15, pady=10)

notebook = tb.Notebook(root)
notebook.pack(expand=True, fill=BOTH, padx=15, pady=5)
tab1 = tb.Frame(notebook)
tab2 = tb.Frame(notebook)
tab3 = tb.Frame(notebook)
notebook.add(tab1, text=tr("tab_ekle"))
notebook.add(tab2, text=tr("tab_liste"))
notebook.add(tab3, text=tr("tab_ayarlar"))

# Düzenleme uyarısı için notebook olayını bağla
notebook.bind("<<NotebookTabChanged>>", sekme_degisim)

# ----- TAB 1: Form -----
center = tb.Frame(tab1)
center.place(relx=0.5, rely=0.5, anchor="center")
form = tb.Frame(center, padding=30)
form.pack()
lbl_urun_adi = tb.Label(form, text=tr("urun_adi"), font=("Segoe UI", 10))
lbl_urun_adi.grid(row=0, column=0, sticky="w", pady=(0,5))
entry_urun = tb.Entry(form, width=40, font=("Segoe UI", 10))
entry_urun.grid(row=1, column=0, pady=(0,18))
lbl_baslangic_tarih = tb.Label(form, text=tr("baslangic_tarih"), font=("Segoe UI", 10))
lbl_baslangic_tarih.grid(row=2, column=0, sticky="w", pady=(0,5))
entry_tarih = tb.Entry(form, width=40, font=("Segoe UI", 10))
entry_tarih.grid(row=3, column=0, pady=(0,18))
lbl_garanti_suresi = tb.Label(form, text=tr("garanti_suresi"), font=("Segoe UI", 10))
lbl_garanti_suresi.grid(row=4, column=0, sticky="w", pady=(0,5))
entry_ay = tb.Entry(form, width=40, font=("Segoe UI", 10))
entry_ay.grid(row=5, column=0, pady=(0,18))
btn_fatura = tb.Button(form, text=tr("fatura_sec"), command=fatura_sec, bootstyle="secondary", width=38)
btn_fatura.grid(row=6, column=0, pady=12)
btn_kaydet = tb.Button(form, text=tr("urun_kaydet"), command=kaydet, bootstyle="success", width=38)
btn_kaydet.grid(row=7, column=0, pady=5)
lbl_durum = tb.Label(form, text="", font=("Segoe UI", 9))
lbl_durum.grid(row=8, column=0, pady=5)

# ----- TAB 2: Liste + Dashboard -----
dashboard_frame = tb.Frame(tab2)
dashboard_frame.pack(fill=X, padx=10, pady=(10,5))

kart_stili = {"padding": 20, "width": 22, "borderwidth": 2, "relief": "ridge"}
toplam_kart = tb.Labelframe(dashboard_frame, text=tr("dashboard_toplam"), bootstyle="info", **kart_stili)
toplam_kart.pack(side=LEFT, expand=True, fill=X, padx=6)
lbl_toplam = tb.Label(toplam_kart, text="0", font=("Segoe UI", 26, "bold"), bootstyle="inverse-info")
lbl_toplam.pack()

dolmus_kart = tb.Labelframe(dashboard_frame, text=tr("dashboard_dolmus"), bootstyle="danger", **kart_stili)
dolmus_kart.pack(side=LEFT, expand=True, fill=X, padx=6)
lbl_dolmus = tb.Label(dolmus_kart, text="0", font=("Segoe UI", 26, "bold"), bootstyle="inverse-danger")
lbl_dolmus.pack()

yaklasan_kart = tb.Labelframe(dashboard_frame, text=tr("dashboard_yaklasan"), bootstyle="warning", **kart_stili)
yaklasan_kart.pack(side=LEFT, expand=True, fill=X, padx=6)
lbl_yaklasan = tb.Label(yaklasan_kart, text="0", font=("Segoe UI", 26, "bold"), bootstyle="inverse-warning")
lbl_yaklasan.pack()

aktif_kart = tb.Labelframe(dashboard_frame, text=tr("dashboard_aktif"), bootstyle="success", **kart_stili)
aktif_kart.pack(side=LEFT, expand=True, fill=X, padx=6)
lbl_aktif = tb.Label(aktif_kart, text="0", font=("Segoe UI", 26, "bold"), bootstyle="inverse-success")
lbl_aktif.pack()

arama_frame = tb.Frame(tab2)
arama_frame.pack(fill=X, padx=10, pady=(12,0))
arama_inner = tb.Frame(arama_frame)
arama_inner.pack(anchor="center")
lbl_arama = tb.Label(arama_inner, text=tr("arama_label"), font=("Segoe UI", 10))
lbl_arama.pack(side=LEFT, padx=5)
entry_arama = tb.Entry(arama_inner, width=40, font=("Segoe UI", 10))
entry_arama.pack(side=LEFT, padx=5)
entry_arama.bind("<KeyRelease>", liste_guncelle)

tree = tb.Treeview(tab2, columns=('ID','No','Urun','Tarih','Bitis','Kalan','Fatura_Goster','Fatura_Yol','Kalan_Gun'), show='headings')
for c, metin in [('ID','ID'),('No','No'),('Urun', tr("treeview_urun")),('Tarih', tr("treeview_baslangic")),('Bitis', tr("treeview_bitis")),('Kalan', tr("treeview_kalan")),('Fatura_Goster', tr("treeview_fatura")),('Fatura_Yol','GizliYol'),('Kalan_Gun','GizliGün')]:
    tree.heading(c, text=metin)
    if c in ['Urun','Tarih','Bitis','Kalan']:
        tree.heading(c, command=lambda _c=c: sort_column(tree, _c, False))
tree.column('ID', width=0, stretch=NO)
tree.column('No', width=40, anchor=CENTER)
tree.column('Urun', width=220)
tree.column('Tarih', width=100, anchor=CENTER)
tree.column('Bitis', width=100, anchor=CENTER)
tree.column('Kalan', width=120, anchor=CENTER)
tree.column('Fatura_Goster', width=100, anchor=CENTER)
tree.column('Fatura_Yol', width=0, stretch=NO)
tree.column('Kalan_Gun', width=0, stretch=NO)
tree.pack(expand=True, fill=BOTH, pady=10)
tree.bind("<Double-1>", fatura_ac)

menu = tk.Menu(root, tearoff=0)
menu.add_command(label=tr("menu_duzenle"), command=kayit_duzenle)
menu.add_command(label=tr("menu_sil"), command=sil)
tree.bind("<Button-3>", sag_tik_menu)

# ----- TAB 3: Ayarlar (Scroll + MouseWheel) -----
tab3_canvas = tb.Canvas(tab3, highlightthickness=0)
tab3_scrollbar = tb.Scrollbar(tab3, orient="vertical", command=tab3_canvas.yview)
tab3_scroll_frame = tb.Frame(tab3_canvas)

tab3_scroll_frame.bind(
    "<Configure>",
    lambda e: tab3_canvas.configure(scrollregion=tab3_canvas.bbox("all"))
)

tab3_canvas.create_window((0, 0), window=tab3_scroll_frame, anchor="nw")
tab3_canvas.configure(yscrollcommand=tab3_scrollbar.set)

def _on_mousewheel(event):
    tab3_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

def _bound_to_mousewheel(event):
    tab3_canvas.bind_all("<MouseWheel>", _on_mousewheel)

def _unbound_to_mousewheel(event):
    tab3_canvas.unbind_all("<MouseWheel>")

tab3_canvas.bind("<Enter>", _bound_to_mousewheel)
tab3_canvas.bind("<Leave>", _unbound_to_mousewheel)

tab3_canvas.pack(side="left", fill="both", expand=True)
tab3_scrollbar.pack(side="right", fill="y")

# Yedekleme Kartı
yedek_kart = tb.Labelframe(tab3_scroll_frame, text=tr("yedekleme_baslik"), padding=20, bootstyle="info")
yedek_kart.pack(fill=X, pady=15, padx=10)
lbl_disa_aktar = tb.Label(yedek_kart, text=tr("disa_aktar"), font=("Segoe UI", 12, "bold"))
lbl_disa_aktar.pack(anchor="w", pady=(0,5))
exp_frm = tb.Frame(yedek_kart); exp_frm.pack(fill=X, pady=5)
btn_json_dis = tb.Button(exp_frm, text=tr("json_kaydet"), command=yedek_json_disa_aktar, bootstyle="outline-info", width=20)
btn_json_dis.pack(side=LEFT, padx=5)
btn_csv_dis = tb.Button(exp_frm, text=tr("csv_kaydet"), command=yedek_csv_disa_aktar, bootstyle="outline-info", width=20)
btn_csv_dis.pack(side=LEFT, padx=5)
btn_zip_dis = tb.Button(exp_frm, text=tr("zip_paketle"), command=yedek_zip_disa_aktar, bootstyle="outline-success", width=20)
btn_zip_dis.pack(side=LEFT, padx=5)
tb.Separator(yedek_kart, orient='horizontal').pack(fill=X, pady=15)
lbl_ice_aktar = tb.Label(yedek_kart, text=tr("ice_aktar"), font=("Segoe UI", 12, "bold"))
lbl_ice_aktar.pack(anchor="w", pady=(0,5))
imp_frm = tb.Frame(yedek_kart); imp_frm.pack(fill=X, pady=5)
btn_json_ic = tb.Button(imp_frm, text=tr("json_yukle"), command=yedek_json_ice_aktar, bootstyle="outline-primary", width=20)
btn_json_ic.pack(side=LEFT, padx=5)
btn_zip_ic = tb.Button(imp_frm, text=tr("zip_yukle"), command=yedek_zip_ice_aktar, bootstyle="outline-primary", width=20)
btn_zip_ic.pack(side=LEFT, padx=5)
btn_toplu_ekle = tb.Button(imp_frm, text=tr("toplu_ekle"), command=toplu_fatura_yukle, bootstyle="outline-warning", width=20)
btn_toplu_ekle.pack(side=LEFT, padx=5)

# Otomatik yedekleme kartı
oto_kart = tb.Labelframe(tab3_scroll_frame, text=tr("oto_yedek_baslik"), padding=20, bootstyle="success")
oto_kart.pack(fill=X, pady=15, padx=10)
oto_yedek_var = tk.BooleanVar(value=os.path.exists(OTO_YEDEK_AYAR))
cb = tb.Checkbutton(oto_kart, text=tr("oto_yedek_metin"),
                    variable=oto_yedek_var, command=oto_yedek_ayar_kaydet, bootstyle="success-round-toggle")
cb.pack(anchor="w", pady=5)

# Bildirim ayarı
bildirim_kart = tb.Labelframe(tab3_scroll_frame, text=tr("bildirim_baslik"), padding=20, bootstyle="danger")
bildirim_kart.pack(fill=X, pady=15, padx=10)
bildirim_var = tk.BooleanVar(value=os.path.exists(BILDIRIM_AYAR))
cb_bildirim = tb.Checkbutton(bildirim_kart, text=tr("bildirim_metin"),
                             variable=bildirim_var, command=bildirim_ayar_kaydet, bootstyle="danger-round-toggle")
cb_bildirim.pack(anchor="w", pady=5)

# Dil seçimi
dil_kart = tb.Labelframe(tab3_scroll_frame, text=tr("dil_baslik"), padding=20, bootstyle="secondary")
dil_kart.pack(fill=X, pady=15, padx=10)
lbl_dil_sec = tb.Label(dil_kart, text=tr("dil_sec"), font=("Segoe UI", 10))
lbl_dil_sec.pack(side=LEFT, padx=5)
combo_dil = ttk.Combobox(dil_kart, values=["Türkçe", "English"], state="readonly", width=12, font=("Segoe UI", 10))
combo_dil.pack(side=LEFT, padx=5)
combo_dil.set("Türkçe" if SECILI_DIL == "tr" else "English")
combo_dil.bind("<<ComboboxSelected>>", dil_degistir)

# Görünüm kartı
tema_kart = tb.Labelframe(tab3_scroll_frame, text=tr("gorunum_baslik"), padding=20, bootstyle="warning")
tema_kart.pack(fill=X, pady=15, padx=10)
btn_tema = tb.Button(tema_kart, text=tr("tema_degistir"), command=tema_degistir, bootstyle="secondary", width=30)
btn_tema.pack(pady=5)

status_bar = tb.Label(root, text="Başlatılıyor...", bootstyle="inverse-secondary", anchor="w", font=("Segoe UI", 9))
status_bar.pack(side=BOTTOM, fill=X)
github_label = tb.Label(root, text=tr("github_link"), foreground="#3498db", cursor="hand2", font=("Segoe UI", 9))
github_label.pack(side=BOTTOM, pady=5)
github_label.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/Efe902/GarantiMaster"))

root.protocol("WM_DELETE_WINDOW", kapat)

#Başlangıç
temaya_gore_tag_ayarla()
liste_guncelle()
bildirim_goster()
root.mainloop()