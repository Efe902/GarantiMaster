# 🛡️ GarantiMaster | Warranty Tracker

**TR:** Satın aldığınız ürünlerin garanti sürelerini takip etmenizi sağlayan, tamamen çevrimdışı çalışan, hafif ve modern bir masaüstü uygulaması.  
**EN:** A completely offline, lightweight, and modern desktop application that helps you track the warranty periods of your purchased products.

---

## ✨ Özellikler | Features

| Özellik (TR) | Feature (EN) |
|-------------|-------------|
| 📄 **Akıllı Fatura Okuma:** e‑Arşiv, Trendyol, Amazon, Hepsiburada gibi birçok fatura formatından ürün adı ve tarihi otomatik olarak çıkarır. | 📄 **Smart Invoice Reader:** Automatically extracts product name and date from many invoice formats (e‑Archive, Trendyol, Amazon, Hepsiburada). |
| 📊 **Özet Paneli (Dashboard):** Toplam, süresi dolmuş, yaklaşan ve aktif garanti sayılarını anlık gösterir. | 📊 **Dashboard:** Displays total, expired, approaching, and active warranty counts in real time. |
| 📁 **Toplu Fatura Yükleme:** Bir klasördeki tüm PDF'leri tek seferde işleyip kaydeder. | 📁 **Batch Import:** Processes all PDFs in a folder at once and saves them. |
| 💾 **Yedekleme & Geri Yükleme:** JSON, CSV veya ZIP formatında dışa aktarma ve geri yükleme. | 💾 **Backup & Restore:** Export and restore in JSON, CSV, or ZIP formats. |
| 🔔 **Bildirimler:** Program açılışında yaklaşan garantileri hatırlatır (isteğe bağlı). | 🔔 **Notifications:** Reminds you of expiring warranties on startup (optional). |
| 🌐 **Çoklu Dil Desteği:** Türkçe ve İngilizce arayüz. | 🌐 **Multi-language Support:** Turkish and English interface. |
| 🎨 **Tema Desteği:** Cyborg, Darkly, Litera olmak üzere 3 tema. | 🎨 **Theme Support:** 3 themes: Cyborg, Darkly, Litera. |
| 🧳 **Taşınabilir Mod:** `portable.txt` ile verileri exe'nin yanında taşıyabilirsiniz. | 🧳 **Portable Mode:** Keep data next to the exe with `portable.txt`. |
| 🔍 **Arama & Sıralama:** Ürün adı, başlangıç ve bitiş tarihine göre arama ve sıralama. | 🔍 **Search & Sort:** Search and sort by product name, start and end dates. |
| ⚙️ **Düzenleme & Silme:** Sağ tık menüsü ile kayıtları düzenleyebilir veya silebilirsiniz. | ⚙️ **Edit & Delete:** Edit or delete records via right-click menu. |
| 🖱️ **Çift Tıkla Faturayı Aç:** Listeden ilgili ürüne çift tıklayarak faturayı görüntüleyin. | 🖱️ **Double-click to Open Invoice:** Double-click a product to view its invoice PDF. |

---

## 🚀 Kurulum ve Çalıştırma | Installation & Usage

### Yöntem 1: Exe Olarak Kullanım | Method 1: Use as Exe (Recommended)
1. **TR:** [Releases](https://github.com/Efe902/GarantiMaster/releases) sayfasından `GarantiMaster.exe` dosyasını indirin.  
   **EN:** Download `GarantiMaster.exe` from the [Releases](https://github.com/Efe902/GarantiMaster/releases) page.
2. **TR:** Çift tıklayarak çalıştırın.  
   **EN:** Double-click to run.
3. **TR:** **Taşınabilir mod** için: Exe'nin yanına boş bir `portable.txt` dosyası oluşturun.  
   **EN:** **Portable mode:** Create an empty `portable.txt` next to the exe.

Yöntem 2: Kaynak Koddan Çalıştırma | Method 2: Run from Source
TR: Python 3.8 veya üzeri yüklü olmalıdır.
EN: Python 3.8 or higher is required.
TR: Projeyi klonlayın ve bağımlılıkları kurun:
EN: Clone the project and install dependencies:
Bash

Copy
git clone https://github.com/Efe902/GarantiMaster.git
cd GarantiMaster
pip install -r requirements.txt
TR: Uygulamayı başlatın:
EN: Run the application:
Bash

Copy
python garanti_master.py
TR: Kendi EXE dosyanızı oluşturmak için:
EN: To build your own EXE:
Bash

Copy
pyinstaller --noconfirm --clean GarantiMaster.spec
TR: Çıktı dist/GarantiMaster.exe konumunda oluşur.
EN: The output is created at dist/GarantiMaster.exe.

   git clone https://github.com/Efe902/GarantiMaster.git
   cd GarantiMaster

   # Copyright (c) 2024 Efe902
# MIT Lisansı altında dağıtılmaktadır.
