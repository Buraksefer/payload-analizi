# Payload ve Dosya Biçimlerinin Kavramsal Analizi

**Amaç:** Çalıştırılabilir dosya risklerini anlamak.
**Yöntem:** Payload kavramlarını incelemek; yalnızca zararsız örnek dosyaların tür, boyut ve özet (hash) değerlerini karşılaştırmak.

> Bu çalışmada gerçek zararlı yazılım, payload üretici araç veya exploit kullanılmamıştır. Tüm örnekler proje betikleriyle sıfırdan üretilmiş zararsız dosyalardır.

---

## 1. Kavramsal Çerçeve

### 1.1 Payload nedir?
Payload (yük), bir saldırıda **asıl amacı gerçekleştiren** kısımdır. Kendisini hedefe ulaştıran mekanizmadan ayrı düşünülür:

| Kavram | Açıklama | Örnek (kavramsal) |
|---|---|---|
| **Taşıyıcı (delivery)** | Payload'ı kullanıcıya ulaştıran yol | E-posta eki, indirme bağlantısı, USB |
| **Tetikleyici (trigger)** | Payload'ın çalışmasını başlatan olay | Çift tıklama, makroyu etkinleştirme |
| **Payload** | Çalışan asıl kod veya komut | Betik, makro, ikili program |

### 1.2 Payload türleri
- **İkili (binary) çalıştırılabilirler:** `.exe`, `.dll`, `.scr`. İşletim sistemi doğrudan yükler ve çalıştırır.
- **Betikler:** `.bat`, `.ps1`, `.vbs`, `.js`, `.hta`. Düz metindir, ama bir yorumlayıcı (cmd, PowerShell, wscript) onları çalıştırır.
- **Makrolu belgeler:** `.docm`, `.xlsm`. Belgenin içinde VBA kodu (`vbaProject.bin`) taşınır.
- **Kapsayıcılar:** `.zip`, `.iso`, `.rar`. Kendileri çalışmaz, ama içlerinde çalıştırılabilir dosya saklanabilir.
- **Kısayollar:** `.lnk`. Bir komutu hedef olarak gösterebilir.

### 1.3 Dosya imzası (magic bytes)
Bir dosyanın gerçek türü **uzantısından değil, ilk baytlarından** anlaşılır. Uzantı yalnızca dosya adının bir parçasıdır ve kolayca değiştirilebilir.

| Biçim | İmza (hex) | ASCII |
|---|---|---|
| PE (Windows .exe/.dll) | `4D 5A` | `MZ` |
| ELF (Linux) | `7F 45 4C 46` | `.ELF` |
| PDF | `25 50 44 46` | `%PDF` |
| PNG | `89 50 4E 47 0D 0A 1A 0A` | `.PNG....` |
| ZIP / DOCX / XLSX / JAR | `50 4B 03 04` | `PK..` |
| Eski Office (OLE2) | `D0 CF 11 E0 A1 B1 1A E1` | — |

### 1.4 Kimlik gizleme teknikleri (kavramsal)
- **Çift uzantı:** `fatura.pdf.exe`. Windows'ta "bilinen uzantıları gizle" açıksa dosya `fatura.pdf` gibi görünür.
- **Uzantı–içerik uyuşmazlığı:** İçerik bir türde, uzantı başka bir türde olur.
- **Arşiv içinde saklama:** Bazı filtreler arşivin içine bakmaz.

### 1.5 Hash (özet) değerleri
MD5, SHA-1 ve SHA-256, dosyanın içeriğinden üretilen sabit uzunlukta parmak izleridir. Antivirüs imza veritabanları ve VirusTotal gibi servisler dosyaları bu değerlerle tanır. MD5 ve SHA-1'de çakışma zafiyetleri bilinir; güvenlik amaçlı kullanımda **SHA-256** tercih edilir.

### 1.6 Entropi
Shannon entropisi, bayt dağılımının ne kadar rastgele olduğunu 0 ile 8 bit/bayt arasında ölçer. Düz metin genelde 4–5 arasındadır. Sıkıştırılmış veya şifrelenmiş veride değer 7–8'e yaklaşır. Paketlenmiş (packed) zararlıları ayırt etmede yardımcı bir ölçüttür, ama tek başına kanıt değildir.

---

## 2. Uygulama

### 2.1 Örnek dosya seti (`ornekler/`)
| Dosya | Ne olduğu | Neden seçildi |
|---|---|---|
| `not.txt` | Düz metin | Pasif veri, referans |
| `resim.png` | 16×16 PNG | Görüntü imzası |
| `belge.pdf` | Tek sayfalık metin PDF | Belge imzası |
| `arsiv.zip` | İçinde `not.txt` olan arşiv | Kapsayıcı biçim |
| `rapor.docx` | Makrosuz Word belgesi | ZIP tabanlı Office biçimi |
| `selam.bat` | Yalnızca `echo` yapan betik | Metin ama çalıştırılabilir |
| `merhaba.exe` | "Merhaba" yazan C# programı | Gerçek PE yapısı |
| `gizli_resim.txt` | İçi PNG, uzantısı .txt | Uzantı uyuşmazlığı |
| `fatura.pdf.txt` | Düz metin | Çift uzantı örneği |

### 2.2 Araçlar
- `ornek_uret.py`: Örnek dosyaları üretir.
- `analiz.py`: Her dosya için şunları çıkarır:
  - imzaya göre tür
  - ilk baytlar
  - boyut
  - entropi
  - MD5 / SHA-1 / SHA-256
  - risk sınıfı ve notlar

  Dosyaları yalnızca okur, hiçbirini çalıştırmaz.
- `hash_deneyi.py`: Tek bayt değişikliğinin hash üzerindeki etkisini ölçer.

### 2.3 Sonuçlar

| Dosya | Gerçek tür (imza) | Boyut (B) | Entropi | Risk |
|---|---|---:|---:|---|
| arsiv.zip | ZIP arşivi | 176 | 5.03 | ORTA: içeriği açılmadan bilinemez |
| belge.pdf | PDF belgesi | 593 | 4.77 | DÜŞÜK |
| fatura.pdf.txt | Düz metin | 87 | 4.36 | DİKKAT: çift uzantı |
| gizli_resim.txt | **PNG görüntüsü** | 453 | 7.34 | DİKKAT: uzantı uyuşmazlığı |
| merhaba.exe | PE32+ x64, konsol, 6 bölüm | 73 728 | 5.68 | YÜKSEK: ikili çalıştırılabilir |
| not.txt | Düz metin | 67 | 4.22 | DÜŞÜK |
| rapor.docx | Word belgesi (OOXML) | 918 | 7.06 | DÜŞÜK (makro yok) |
| resim.png | PNG görüntüsü | 453 | 7.34 | DÜŞÜK |
| selam.bat | Düz metin | 65 | 4.25 | YÜKSEK: betik |

Tam tablo (MD5/SHA-1/SHA-256 dahil): `sonuclar/analiz.csv`

### 2.4 Hash deneyi
`not.txt` dosyasında yalnızca **1 bit** değiştirildi (`B` harfi `C` oldu). Sonuçlar (ayrıntı: `sonuclar/hash_deneyi.md`):

| Algoritma | Değişen bit |
|---|---:|
| MD5 | 54 / 128 (%42) |
| SHA-1 | 68 / 160 (%43) |
| SHA-256 | 136 / 256 (%53) |

---

## 3. Bulgular ve Çıkarımlar

1. **Uzantıya güvenilemez.**
   - `gizli_resim.txt` bir metin dosyası gibi görünüyor, ama imzası `89 50 4E 47`, yani PNG.
   - SHA-256 değeri `resim.png` ile **birebir aynı**. Bu, hash'in dosya adına değil yalnızca içeriğe bağlı olduğunu gösteriyor.
2. **"Metin" olmak "zararsız" olmak demek değil.** `selam.bat` imza açısından düz metin. Yine de Windows onu `cmd.exe` ile çalıştırır. Risk, içeriğin biçiminden çok **işletim sisteminin o uzantıyla ne yaptığına** bağlı.
3. **Çalıştırılabilir dosyanın yapısı belirgin.** `merhaba.exe` ekrana tek bir satır yazan bir program olmasına rağmen 73 KB tutuyor ve `MZ` ile `PE` başlıkları, mimari bilgisi ve bölüm tablosu içeriyor. Bu yapı, imza tabanlı tespitte en kolay ayırt edilen özellik.
4. **ZIP tabanlı biçimlerin içine bakmak gerekir.** `rapor.docx` ve `arsiv.zip` aynı imzayla (`PK`) başlıyor. Aradaki farkı yalnızca iç yapı (`word/document.xml`) gösteriyor. Makrolu bir belgede bunun yanında `vbaProject.bin` bulunur.
5. **Entropi tek başına kanıt değildir.** PNG ve DOCX dosyalarında entropi yüksek (~7). Bunun nedeni zararlı içerik değil, sıkıştırma. Entropi ancak diğer göstergelerle birlikte anlamlı.
6. **Hash tabanlı tespit kırılgan.** Tek bitlik bir değişiklik hash bitlerinin yaklaşık yarısını değiştiriyor (çığ etkisi). Bu yüzden antivirüsler hash'in yanında davranış analizi ve bulanık hash (ssdeep, TLSH) gibi yöntemler de kullanır.

### Savunma önerileri
- Windows'ta "Bilinen dosya türleri için uzantıları gizle" seçeneğini kapatın.
- E-posta ve web filtrelerinde uzantı yerine **imza tabanlı** tür tespiti yapın.
- Office makrolarını internetten gelen belgelerde engelleyin (Mark-of-the-Web).
- Arşivlerin içini de tarayın.
- Bilinmeyen dosyaların SHA-256 değerini tehdit istihbaratı kaynaklarında sorgulayın.

---

## 4. Proje yapısı
```
payload-analizi/
├── ornek_uret.py        # Zararsız örnek dosyaları üretir
├── analiz.py            # Tür, boyut, entropi, hash ve risk analizi
├── hash_deneyi.py       # Tek bit değişikliğiyle çığ etkisi deneyi
├── merhaba_exe/         # "Merhaba" yazan C# programı (örnek .exe kaynağı)
├── ornekler/            # Üretilen örnek dosyalar
├── sonuclar/            # analiz.csv, analiz.md, hash_deneyi.md
├── README.md
└── RAPOR.md
```

## 5. Yeniden üretme
Gerekenler: Python 3.10+ ve isteğe bağlı olarak .NET SDK (yalnızca `merhaba.exe` için).
```powershell
python ornek_uret.py
dotnet build merhaba_exe\merhaba.csproj -c Release -o merhaba_exe\bin_out
copy merhaba_exe\bin_out\merhaba.exe ornekler\
python analiz.py
python hash_deneyi.py
```
`merhaba.exe` bir derleme çıktısı olduğu için depoya eklenmemiştir. Derlenmezse analiz kalan 8 dosyayla çalışır.

## 6. Sunum
Bulgular 14 slaytlık bir sunuma dönüştürülmüştür:
1. **Giriş:** konu, amaç, yöntem
2. **Kavramlar:** payload, dosya türleri, dosya imzaları, kimlik gizleme
3. **Uygulama:** örnek dosya seti ve analiz aracı
4. **Bulgular:** sonuç tablosu, uzantı uyuşmazlığı, hash deneyi, entropi
5. **Sonuç:** çıkarımlar ve savunma önerileri
