<div align="center">

<img src="icon.ico" width="80" alt="GarantiMaster icon">

# 🛡️ GarantiMaster

### Çevrimdışı Garanti Takip Uygulaması | Offline Warranty Tracker

[![Latest Release](https://img.shields.io/github/v/release/Efe902/GarantiMaster?style=for-the-badge&label=Download)](https://github.com/Efe902/GarantiMaster/releases/latest)
[![License](https://img.shields.io/github/license/Efe902/GarantiMaster?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/Efe902/GarantiMaster/releases/latest)

**TR:** Satın aldığınız ürünlerin garanti sürelerini takip etmenizi sağlayan, tamamen çevrimdışı çalışan, hafif ve modern bir masaüstü uygulaması.

**EN:** A lightweight and modern offline desktop application that helps you track the warranty periods of your purchased products.

## [⬇️ Windows için indir | Download for Windows](https://github.com/Efe902/GarantiMaster/releases/latest)

</div>

---

## ✨ Özellikler | Features

| | Özellik (TR) | Feature (EN) |
|:---:|---|---|
| 📄 | **Akıllı Fatura Okuma:** e-Arşiv, Trendyol, Amazon ve Hepsiburada gibi farklı fatura biçimlerinden ürün adı ile tarihi otomatik çıkarır. | **Smart Invoice Reader:** Automatically extracts the product name and date from different invoice formats, including e-Archive, Trendyol, Amazon and Hepsiburada. |
| 📊 | **Özet Paneli:** Toplam, süresi dolmuş, yaklaşan ve aktif garanti sayılarını gösterir. | **Dashboard:** Shows total, expired, approaching and active warranty counts. |
| 📁 | **Toplu Fatura Yükleme:** Bir klasördeki PDF faturaları tek seferde işler. | **Batch Import:** Processes PDF invoices from a selected folder. |
| 💾 | **Yedekleme ve Geri Yükleme:** Kayıtları JSON, CSV veya ZIP biçiminde dışa aktarır ve geri yükler. | **Backup and Restore:** Exports and restores records in JSON, CSV or ZIP format. |
| 🔔 | **Bildirimler:** Program açıldığında yaklaşan garantileri hatırlatır. | **Notifications:** Reminds you about approaching warranty expirations at startup. |
| 🌐 | **Çoklu Dil:** Türkçe ve İngilizce arayüz sunar. | **Multiple Languages:** Provides Turkish and English interfaces. |
| 🎨 | **Tema Desteği:** Cyborg, Darkly ve Litera temalarını içerir. | **Theme Support:** Includes Cyborg, Darkly and Litera themes. |
| 🧳 | **Taşınabilir Mod:** `portable.txt` dosyasıyla verileri EXE'nin yanında saklar. | **Portable Mode:** Stores application data next to the EXE when `portable.txt` is present. |
| 🔍 | **Arama ve Sıralama:** Ürün adına, başlangıç tarihine ve bitiş tarihine göre arama ve sıralama yapar. | **Search and Sort:** Searches and sorts by product name, start date and end date. |
| ⚙️ | **Düzenleme ve Silme:** Sağ tık menüsüyle kayıtları düzenler veya siler. | **Edit and Delete:** Edits or deletes records through the right-click menu. |
| 🖱️ | **Çift Tıklayarak Açma:** Bir kayda çift tıklayarak ilgili faturayı açar. | **Double-click to Open:** Opens the associated invoice by double-clicking a record. |

---

## 🚀 Kurulum | Installation

### Yöntem 1: EXE dosyasını kullanma | Method 1: Use the EXE

1. [Releases](https://github.com/Efe902/GarantiMaster/releases/latest) sayfasından **GarantiMaster.exe** dosyasını indirin.  
   Download **GarantiMaster.exe** from the [Releases](https://github.com/Efe902/GarantiMaster/releases/latest) page.

2. Dosyaya çift tıklayarak uygulamayı çalıştırın. Kurulum gerekmez.  
   Double-click the file to run the application. No installation is required.

3. Taşınabilir mod için EXE'nin yanına boş bir `portable.txt` dosyası oluşturun.  
   For portable mode, create an empty `portable.txt` file next to the EXE.

> [!NOTE]
> Windows SmartScreen uyarısı çıkarsa **Ek bilgi → Yine de çalıştır** seçeneğini kullanabilirsiniz. Uygulama dijital olarak imzalanmadığı için bu uyarı görülebilir.
>
> If Windows SmartScreen displays a warning, select **More info → Run anyway**. This warning may appear because the application is not digitally signed.

### Yöntem 2: Kaynak koddan çalıştırma | Method 2: Run from source

Python **3.8 veya üzeri** gereklidir.  
Python **3.8 or later** is required.

```bash
git clone https://github.com/Efe902/GarantiMaster.git
cd GarantiMaster
pip install -r requirements.txt
python garanti_master.py
```

### EXE oluşturma | Building the EXE

PyInstaller ve proje bağımlılıklarını yükledikten sonra şu komutu çalıştırın:

After installing PyInstaller and the project dependencies, run:

```bash
pyinstaller --noconfirm --clean GarantiMaster.spec
```

Oluşturulan dosya:

```text
dist/GarantiMaster.exe
```

---

## 🧳 Taşınabilir Mod | Portable Mode

Normal kullanımda ayarlar ve veritabanı Windows uygulama verileri klasöründe saklanır.

Taşınabilir modu etkinleştirmek için:

1. `GarantiMaster.exe` dosyasının bulunduğu klasörü açın.
2. Aynı klasörde boş bir `portable.txt` dosyası oluşturun.
3. GarantiMaster'ı yeniden başlatın.

Bu modda uygulama verileri EXE'nin bulunduğu klasörde tutulur.

In normal mode, settings and the database are stored in the Windows application data directory. To enable portable mode, create an empty `portable.txt` file next to `GarantiMaster.exe` and restart the application.

---

## 🔒 Gizlilik | Privacy

**TR:** GarantiMaster tamamen çevrimdışı çalışır. Faturalarınız ve garanti kayıtlarınız kendi bilgisayarınızda saklanır. Verileriniz herhangi bir sunucuya gönderilmez ve uygulama internet bağlantısı gerektirmez.

**EN:** GarantiMaster works completely offline. Your invoices and warranty records are stored on your own computer. Your data is not sent to any server, and the application does not require an internet connection.

---

## 🛡️ Veri Güvenliği | Data Safety

GarantiMaster v1.2.0 ile birlikte:

- Aynı ada sahip faturalar benzersiz dosya adlarıyla saklanır.
- Fatura, ürün kaydedilmeden arşive kopyalanmaz.
- Başarısız kayıt işlemlerinde sahipsiz PDF dosyaları temizlenir.
- Başka bir kayıt tarafından kullanılan faturalar silinmez.
- JSON içe aktarmada geçersiz ve mükerrer kayıtlar atlanır.
- ZIP geri yüklemede güvenli dosya yolu kontrolleri uygulanır.
- Toplu yüklemede mükerrer kayıtlar atlanır.

GarantiMaster v1.2.0 includes unique invoice filenames, orphaned-file cleanup, duplicate-record checks, JSON validation and safer ZIP restoration.

> [!IMPORTANT]
> Büyük değişiklikler yapmadan veya yeni bir sürüme geçmeden önce kayıtlarınızı JSON ya da ZIP olarak yedeklemeniz önerilir.
>
> Backing up your records as JSON or ZIP is recommended before making major changes or upgrading.

---

## 🗺️ Yol Haritası | Roadmap

- [ ] Ayarlanabilir bildirim süresi | Configurable reminder period
- [ ] Satıcı, kategori ve not alanları | Seller, category and note fields
- [ ] Geliştirilmiş fatura okuyucu | Improved invoice reader
- [ ] Çok ürünlü fatura desteği | Multi-product invoice support
- [ ] Daha kapsamlı otomatik testler | More comprehensive automated tests

---

## 🐞 Hata Bildirimi ve Öneriler | Issues and Suggestions

Bir hata bulduysanız veya özellik önermek istiyorsanız [Issues](https://github.com/Efe902/GarantiMaster/issues) sayfasından yeni bir konu açabilirsiniz.

If you find a bug or want to suggest a feature, please open a new issue on the [Issues](https://github.com/Efe902/GarantiMaster/issues) page.

Hata bildirirken mümkünse şunları ekleyin:

- GarantiMaster sürümü
- Windows sürümü
- Hataya neden olan işlem
- Görünen hata mesajı
- Kişisel bilgiler temizlenmiş ekran görüntüsü

When reporting a bug, include the application version, Windows version, steps that caused the problem and the displayed error message when possible.

---

## 📄 Lisans | License

Copyright © 2024 Efe902

**TR:** GarantiMaster, MIT Lisansı altında dağıtılmaktadır. Ayrıntılar için [LICENSE](LICENSE) dosyasına bakın.

**EN:** GarantiMaster is distributed under the MIT License. See the [LICENSE](LICENSE) file for details.
