<div align="center">

<img src="icon.ico" width="80" alt="GarantiMaster">

🛡️ GarantiMaster

Çevrimdışı Garanti Takip Uygulaması | Offline Warranty Tracker

Release (https://github.com/Efe902/GarantiMaster/releases/latest)
License (LICENSE)
Python (https://www.python.org/)
Platform (https://github.com/Efe902/GarantiMaster/releases/latest)

TR: Satın aldığınız ürünlerin garanti sürelerini takip etmenizi sağlayan, tamamen çevrimdışı çalışan, hafif ve modern bir masaüstü uygulaması.

EN: A completely offline, lightweight and modern desktop application that helps you track the warranty periods of your purchased products.

⬇️ Windows için indir / Download for Windows (https://github.com/Efe902/GarantiMaster/releases/latest)

</div>

✨ Özellikler | Features

	Özellik (TR)	Feature (EN)
:--:	---	---
📄	Akıllı Fatura Okuma: e-Arşiv, Trendyol, Amazon, Hepsiburada gibi birçok fatura formatından ürün adını ve tarihi otomatik çıkarır.	Smart Invoice Reader: Automatically extracts product name and date from many invoice formats.
📊	Özet Paneli: Toplam, süresi dolmuş, yaklaşan ve aktif garanti sayılarını anlık gösterir.	Dashboard: Shows total, expired, approaching and active warranty counts in real time.
📁	Toplu Fatura Yükleme: Bir klasördeki tüm PDF'leri tek seferde işler.	Batch Import: Processes all PDFs in a folder at once.
💾	Yedekleme & Geri Yükleme: JSON, CSV veya ZIP olarak dışa aktarma ve geri yükleme.	Backup & Restore: Export and restore as JSON, CSV or ZIP.
🔔	Bildirimler: Program açılışında yaklaşan garantileri hatırlatır.	Notifications: Reminds you of expiring warranties on startup.
🌐	Çoklu Dil: Türkçe ve İngilizce arayüz.	Multi-language: Turkish and English interface.
🎨	Tema Desteği: Cyborg, Darkly ve Litera temaları.	Themes: Cyborg, Darkly and Litera.
🧳	Taşınabilir Mod: portable.txt ile verileri exe'nin yanında taşıyın.	Portable Mode: Keep data next to the exe with portable.txt.
🔍	Arama & Sıralama: Ürün adı ve tarihlere göre arama ve sıralama.	Search & Sort: Search and sort by product name and dates.
⚙️	Düzenleme & Silme: Sağ tık menüsü ile kayıtları yönetin.	Edit & Delete: Manage records via the right-click menu.
🖱️	Çift Tıkla Aç: Listeden ürüne çift tıklayarak faturasını açın.	Double-click to Open: Open the invoice PDF by double-clicking a record.

🚀 Kurulum | Installation

Yöntem 1: EXE ile kullanım (önerilen) | Method 1: Use the EXE (recommended)

1. TR: Releases (https://github.com/Efe902/GarantiMaster/releases/latest) sayfasından GarantiMaster.exe dosyasını indirin.
   EN: Download GarantiMaster.exe from the Releases (https://github.com/Efe902/GarantiMaster/releases/latest) page.
2. TR: Çift tıklayarak çalıştırın. Kurulum gerekmez.
   EN: Double-click to run. No installation required.
3. TR: Taşınabilir mod için exe'nin yanına boş bir portable.txt oluşturun.
   EN: For portable mode, create an empty portable.txt next to the exe.

TR: Windows SmartScreen uyarı verirse Ek bilgi → Yine de çalıştır seçin. Uygulama imzalı olmadığı için bu uyarı normaldir.
EN: If Windows SmartScreen warns you, choose More info → Run anyway. This is expected because the app is not code-signed.

Yöntem 2: Kaynak koddan çalıştırma | Method 2: Run from source

TR: Python 3.8 veya üzeri gereklidir. EN: Python 3.8 or higher is required.

git clone https://github.com/Efe902/GarantiMaster.git
cd GarantiMaster
pip install -r requirements.txt
python garanti_master.py

TR: Kendi EXE dosyanızı oluşturmak için: EN: To build your own EXE:

pyinstaller --noconfirm --clean GarantiMaster.spec

TR: Çıktı dist/GarantiMaster.exe konumunda oluşur. EN: The output is created at dist/GarantiMaster.exe.

🔒 Gizlilik | Privacy

TR: GarantiMaster tamamen çevrimdışı çalışır. Faturalarınız ve kayıtlarınız yalnızca kendi bilgisayarınızda saklanır, hiçbir sunucuya gönderilmez, internet bağlantısı gerektirmez.

EN: GarantiMaster works completely offline. Your invoices and records are stored only on your own computer, are never sent to any server, and no internet connection is required.

🗺️ Yol Haritası | Roadmap

• TR: Ayarlanabilir bildirim süresi (7/15/30/60 gün) · EN: Configurable reminder period
• TR: Satıcı, kategori ve not alanları · EN: Seller, category and note fields
• TR: Gelişmiş fatura okuyucu · EN: Improved invoice reader
• TR: Çok ürünlü fatura desteği · EN: Multi-product invoice support

🤝 Katkı | Contributing

TR: Hata bildirimi ve öneriler için Issues (https://github.com/Efe902/GarantiMaster/issues) bölümünü kullanabilirsiniz.
EN: Please use the Issues (https://github.com/Efe902/GarantiMaster/issues) page for bug reports and suggestions.

📄 Lisans | License

Copyright © 2024 Efe902

TR: MIT Lisansı altında dağıtılmaktadır. Ayrıntılar için LICENSE (LICENSE) dosyasına bakın.
EN: Distributed under the MIT License. See LICENSE (LICENSE) for details.
