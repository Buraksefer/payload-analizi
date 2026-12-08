# Payload ve Dosya Biçimlerinin Kavramsal Analizi

> **Tek cümleyle:** Bilgisayarımızdaki bir dosyanın gerçekte ne olduğunu ve neden tehlikeli olabileceğini, tamamen zararsız örnek dosyalar üzerinde inceleyen bir eğitim projesi.

| | |
|---|---|
| **Öğrenci** | Burak Sefer (234410164) |
| **Amaç** | Çalıştırılabilir dosyaların risklerini anlamak |
| **Yöntem** | Payload kavramlarını incelemek; zararsız örnek dosyaların türünü, boyutunu ve özet (hash) değerlerini karşılaştırmak |

⚠️ **Güvenlik notu:** Bu projede hiçbir gerçek virüs, zararlı yazılım veya saldırı aracı kullanılmamıştır. Bütün örnek dosyalar projedeki betiklerle sıfırdan üretilmiştir. Analiz programı dosyaları yalnızca **okur**, hiçbirini **çalıştırmaz**.

---

## İçindekiler
1. [Projenin çıkış noktası](#1-projenin-çıkış-noktası)
2. [Bilinmesi gereken kavramlar](#2-bilinmesi-gereken-kavramlar)
3. [Proje adım adım ne yapıyor?](#3-proje-adım-adım-ne-yapıyor)
4. [Örnek dosyalar](#4-örnek-dosyalar)
5. [Sonuçlar](#5-sonuçlar)
6. [Bulgular: Bu sonuçlar ne anlama geliyor?](#6-bulgular-bu-sonuçlar-ne-anlama-geliyor)
7. [Kendi bilgisayarında çalıştırma](#7-kendi-bilgisayarında-çalıştırma)
8. [Klasör yapısı](#8-klasör-yapısı)

---

## 1. Projenin çıkış noktası

Bir e-postada `fatura.pdf` adında bir ek geldiğini düşünün. Çoğumuz dosya adına bakıp "bu bir PDF" diye düşünür ve açarız. Ama:

- Dosyanın asıl adı `fatura.pdf.exe` olabilir. Windows son uzantıyı gizlediği için siz sadece `fatura.pdf` görürsünüz.
- Adı `.txt` ile biten bir dosyanın içinde bambaşka bir şey olabilir.
- Düz metin gibi görünen bir dosya, çift tıklandığında komut çalıştırabilir.

Bu projenin sorusu şu: **Bir dosyanın gerçekte ne olduğunu nasıl anlarız ve hangi dosyalar risklidir?**

---

## 2. Bilinmesi gereken kavramlar

### Payload (yük)
Bir saldırıda **asıl işi yapan kısımdır**. Bir saldırıyı üç parça gibi düşünebiliriz:

```
  Taşıyıcı                 Tetikleyici                  Payload
  (e-posta eki, USB)  ───▶  (çift tıklama,         ───▶  (çalışan asıl kod:
                            "makroyu etkinleştir")       betik, makro, program)
```

Bu projede payload **üretilmedi**. Sadece hangi dosya türlerinin payload taşıyabildiği incelendi.

### Hangi dosyalar kod çalıştırabilir?

| Tür | Örnek uzantılar | Nasıl çalışır |
|---|---|---|
| Program | `.exe` `.dll` `.scr` | Windows doğrudan çalıştırır |
| Betik (script) | `.bat` `.ps1` `.vbs` `.js` | Düz metindir, ama Windows bir yorumlayıcıyla çalıştırır |
| Makrolu belge | `.docm` `.xlsm` | Word/Excel belgesinin içinde kod taşır |
| Arşiv | `.zip` `.rar` `.iso` | Kendisi çalışmaz, ama içinde program saklayabilir |
| Kısayol | `.lnk` | Bir komutu çalıştıracak şekilde ayarlanabilir |

Buna karşılık `.txt`, `.png` ve `.pdf` gibi dosyalar normalde sadece **veri**dir, kendi başlarına kod çalıştırmaz.

### Dosya imzası (magic bytes)
Dosya uzantısı (`.pdf`, `.exe`) sadece dosya adının bir parçasıdır, istenildiği gibi değiştirilebilir. Bir dosyanın **gerçek türü ise ilk birkaç baytında yazar**. Buna dosya imzası denir.

| Dosya türü | İlk baytlar (onaltılık) | Metin olarak |
|---|---|---|
| Windows programı (.exe) | `4D 5A` | `MZ` |
| PDF | `25 50 44 46` | `%PDF` |
| PNG resim | `89 50 4E 47` | `‰PNG` |
| ZIP, DOCX, XLSX | `50 4B 03 04` | `PK` |

Yani adı `resim.txt` olan bir dosya `89 50 4E 47` ile başlıyorsa, o aslında bir PNG resimdir.

### Hash (özet değeri)
Bir dosyanın içeriğinden hesaplanan **parmak izi** gibidir. Örnek:

```
SHA-256: ec7648d8f0b38e074694dc27d85ab09fac46e83a0c21700d8d1e949d291c524d
```

- İçeriği aynı olan iki dosyanın hash'i her zaman aynıdır, adları farklı olsa bile.
- İçerikte tek bir harf değişse hash tamamen değişir.
- Antivirüs programları bilinen zararlıları bu parmak izleriyle tanır.

Projede üç hash algoritması kullanıldı: **MD5**, **SHA-1** ve **SHA-256**. Güvenlik için en güveniliri SHA-256'dır.

### Entropi
Bir dosyadaki verinin **ne kadar karışık (rastgele)** olduğunu 0 ile 8 arasında ölçer.

- Düz metin, düzenli olduğu için genelde **4–5** civarında çıkar.
- Sıkıştırılmış veya şifrelenmiş veri **7–8** civarında çıkar.

Zararlı yazılımlar kendilerini gizlemek için genelde sıkıştırılır ya da şifrelenir. Bu yüzden entropi bir ipucu olabilir, ama tek başına kanıt değildir.

---

## 3. Proje adım adım ne yapıyor?

```
 ┌───────────────────┐     ┌───────────────────┐     ┌───────────────────┐
 │ 1. ornek_uret.py  │ ──▶ │ 2. analiz.py      │ ──▶ │ 3. hash_deneyi.py │
 │ Zararsız örnek    │     │ Her dosyanın tür, │     │ Tek harf değişince│
 │ dosyaları üretir  │     │ boyut, hash, risk │     │ hash ne kadar     │
 │                   │     │ bilgisini çıkarır │     │ değişiyor?        │
 └───────────────────┘     └───────────────────┘     └───────────────────┘
          │                          │                         │
          ▼                          ▼                         ▼
     ornekler/             sonuclar/analiz.csv     sonuclar/hash_deneyi.md
```

**1. `ornek_uret.py`: Örnek dosyaları üretir**
Metin, resim, PDF, ZIP, Word belgesi ve betik gibi farklı türlerde zararsız dosyalar oluşturur. Ayrıca iki "hile" örneği hazırlar:
- uzantısı yanlış olan bir dosya
- çift uzantılı bir dosya

**2. `analiz.py`: Dosyaları inceler**
Her dosya için sırasıyla şunları yapar:
1. Dosyanın ilk baytlarını okur ve imza tablosuyla karşılaştırarak **gerçek türünü** bulur.
2. Bulduğu türü dosyanın **uzantısıyla karşılaştırır**. Uyuşmuyorsa uyarı verir.
3. Dosya adında **çift uzantı** varsa (ör. `fatura.pdf.txt`) uyarı verir.
4. **Boyutu**, **entropiyi** ve **MD5 / SHA-1 / SHA-256** hash değerlerini hesaplar.
5. ZIP tabanlı dosyaların içine bakar: Word belgesi mi, içinde makro var mı?
6. `.exe` dosyalarının başlığını okur: 32 mi 64 bit mi, kaç bölümden oluşuyor?
7. Her dosyaya bir **risk sınıfı** verir: Yüksek, Orta, Dikkat veya Düşük.

Sonuçları Excel'de açılabilen `sonuclar/analiz.csv` dosyasına yazar.

**3. `hash_deneyi.py`: Çığ etkisi deneyi**
`not.txt` dosyasında tek bir harfi değiştirir ("B" harfi "C" olur) ve hash değerinin ne kadar değiştiğini ölçer.

---

## 4. Örnek dosyalar

| Dosya | Nedir? | Neden seçildi? |
|---|---|---|
| `not.txt` | Sıradan metin dosyası | Karşılaştırma için "normal" örnek |
| `resim.png` | 16×16 piksel renkli resim | Resim dosyası imzasını görmek için |
| `belge.pdf` | Tek sayfalık PDF | Belge imzasını görmek için |
| `arsiv.zip` | İçinde `not.txt` olan arşiv | Arşivlerin nasıl göründüğünü incelemek için |
| `rapor.docx` | Makro içermeyen Word belgesi | Word dosyasının aslında bir ZIP olduğunu göstermek için |
| `selam.bat` | Ekrana sadece "Merhaba" yazan betik | Metin olup yine de çalışabilen dosya örneği |
| `merhaba.exe` | Ekrana "Merhaba" yazan küçük C# programı | Gerçek bir Windows programının yapısını incelemek için |
| `gizli_resim.txt` | **Hile örneği:** içi PNG resim, adı `.txt` | Uzantının yanıltıcı olabileceğini göstermek için |
| `fatura.pdf.txt` | **Hile örneği:** çift uzantı, içi metin | Çift uzantı tekniğini göstermek için |

> `merhaba.exe` bir derleme çıktısı olduğu için depoda yoktur. Nasıl oluşturulacağı [7. bölümde](#7-kendi-bilgisayarında-çalıştırma) anlatılıyor.

---

## 5. Sonuçlar

### Analiz tablosu

| Dosya | Uzantıya göre | İmzaya göre gerçek tür | Boyut | Entropi | Risk |
|---|---|---|---:|---:|---|
| `merhaba.exe` | program | Windows programı (64 bit, 6 bölüm) | 73 728 B | 5.68 | 🔴 Yüksek: program |
| `selam.bat` | betik | Düz metin | 65 B | 4.25 | 🔴 Yüksek: betik |
| `arsiv.zip` | arşiv | ZIP arşivi (1 dosya) | 176 B | 5.03 | 🟠 Orta: içi açılmadan bilinemez |
| `gizli_resim.txt` | metin | **PNG resim** ❗ | 453 B | 7.34 | 🟣 Dikkat: uzantı yanlış |
| `fatura.pdf.txt` | metin | Düz metin | 87 B | 4.36 | 🟣 Dikkat: çift uzantı |
| `rapor.docx` | Word | Word belgesi (makro yok) | 918 B | 7.06 | 🟢 Düşük |
| `belge.pdf` | PDF | PDF | 593 B | 4.77 | 🟢 Düşük |
| `resim.png` | resim | PNG resim | 453 B | 7.34 | 🟢 Düşük |
| `not.txt` | metin | Düz metin | 67 B | 4.22 | 🟢 Düşük |

Tüm hash değerleri: [`sonuclar/analiz.csv`](sonuclar/analiz.csv)

### Hash deneyi

`not.txt` dosyasında **sadece 1 bit** değiştirildi ("B" harfi "C" oldu):

| Algoritma | Toplam bit | Değişen bit | Oran |
|---|---:|---:|---:|
| MD5 | 128 | 54 | %42 |
| SHA-1 | 160 | 68 | %43 |
| SHA-256 | 256 | 136 | **%53** |

Ayrıntılar: [`sonuclar/hash_deneyi.md`](sonuclar/hash_deneyi.md)

---

## 6. Bulgular: Bu sonuçlar ne anlama geliyor?

**1. Dosya uzantısına güvenilemez.**
`gizli_resim.txt` adına bakınca bir metin dosyası sanılır. Ama ilk baytları `89 50 4E 47`, yani aslında bir PNG resim. Hash değeri de `resim.png` ile birebir aynı. Demek ki uzantıyı değiştirmek dosyanın ne olduğunu değiştirmiyor; sadece insanları ve uzantıya bakan güvenlik filtrelerini kandırıyor.

**2. "Metin dosyası" her zaman zararsız değildir.**
`selam.bat` içerik olarak düz metin. Ama Windows `.bat` dosyalarını komut olarak çalıştırır. Yani riski belirleyen sadece dosyanın içeriği değil, **Windows'un o uzantıyla ne yaptığı**dır.

**3. Programların yapısı kolayca tanınır.**
Ekrana tek satır yazan `merhaba.exe` bile 73 KB tutuyor. İçinde `MZ` imzası, mimari bilgisi ve bölüm tablosu var. Güvenlik yazılımları bu yapıya bakarak dosyanın program olduğunu kolayca anlayabilir.

**4. Bazı dosyaların içine bakmak gerekir.**
`rapor.docx` ve `arsiv.zip` aynı imzayla (`PK`) başlıyor, çünkü Word belgesi aslında bir ZIP arşividir. Hangisinin ne olduğu ve içinde makro olup olmadığı ancak içine bakınca anlaşılır.

**5. Hash tabanlı tespit kolayca atlatılabilir.**
Tek bir bit değişince parmak izinin yaklaşık yarısı değişti. Bir antivirüs sadece hash listesine bakıyorsa, saldırgan dosyada tek bir baytı değiştirerek onu tanınmaz hale getirebilir. Bu yüzden antivirüsler davranış analizi gibi başka yöntemler de kullanır.

**6. Yüksek entropi her zaman tehlike işareti değildir.**
En yüksek entropi PNG ve DOCX dosyalarında çıktı. Bunun sebebi zararlı içerik değil, bu biçimlerin veriyi sıkıştırması. Entropi ancak diğer ipuçlarıyla birlikte değerlendirilmelidir.

### Kendimizi nasıl koruruz?
- Windows'ta **dosya uzantılarını görünür yapın**: Dosya Gezgini → Görünüm → Göster → *Dosya adı uzantıları*.
- Bilmediğiniz kaynaklardan gelen `.exe`, `.bat`, `.js`, `.lnk` gibi dosyaları açmayın.
- İnternetten gelen Office belgelerinde **makroları etkinleştirmeyin**.
- Şüpheli bir dosyanın SHA-256 değerini [VirusTotal](https://www.virustotal.com) gibi servislerde aratın. Dosyanın kendisini yüklemek zorunda değilsiniz.

---

## 7. Kendi bilgisayarında çalıştırma

### Gerekenler
- **Python 3.10 veya üstü**: [python.org](https://www.python.org/downloads/). Ek kütüphane gerekmez, sadece Python'un kendi modülleri kullanılır.
- **.NET SDK** (isteğe bağlı): Sadece `merhaba.exe` örneğini oluşturmak için gerekir. [dotnet.microsoft.com](https://dotnet.microsoft.com/download)

### Adımlar
Proje klasöründe bir terminal (PowerShell) açıp sırayla çalıştırın:

```powershell
# 1) Örnek dosyaları üret (ornekler/ klasörüne)
python ornek_uret.py

# 2) (İsteğe bağlı) Örnek .exe dosyasını derle ve örneklere ekle
dotnet build merhaba_exe\merhaba.csproj -c Release -o merhaba_exe\bin_out
copy merhaba_exe\bin_out\merhaba.exe ornekler\

# 3) Analizi çalıştır (sonuçlar ekrana ve sonuclar/ klasörüne yazılır)
python analiz.py

# 4) Hash deneyini çalıştır
python hash_deneyi.py
```

2\. adım atlanırsa analiz kalan 8 dosyayla çalışır.

Kendi dosyalarınızı incelemek isterseniz klasör yolunu verebilirsiniz. Program dosyaları yalnızca okur:
```powershell
python analiz.py C:\incelenecek\klasor
```

### Örnek ekran çıktısı
```
gizli_resim.txt    PNG görüntüsü                        453 B  H=7.341  DİKKAT – kimlik gizleme belirtisi
                   └ UYUŞMAZLIK: uzantı .txt, içerik PNG görüntüsü
merhaba.exe        PE (Windows çalıştırılabilir)      73728 B  H=5.68   YÜKSEK – ikili çalıştırılabilir
                   └ PE32+ x64; Konsol uygulaması; 6 bölüm
selam.bat          Düz metin                             65 B  H=4.247  YÜKSEK – betik (yorumlayıcı çalıştırır)
```

---

## 8. Klasör yapısı

```
payload-analizi/
├── README.md            ← Bu dosya: projenin genel tanıtımı
├── RAPOR.md             ← Ayrıntılı proje raporu
├── ornek_uret.py        ← 1. adım: örnek dosyaları üretir
├── analiz.py            ← 2. adım: dosyaları analiz eder
├── hash_deneyi.py       ← 3. adım: hash çığ etkisi deneyi
├── merhaba_exe/         ← Örnek .exe'nin kaynak kodu (C#)
├── ornekler/            ← Üretilen zararsız örnek dosyalar
└── sonuclar/            ← Analiz sonuçları (CSV ve Markdown)
```

Daha ayrıntılı açıklamalar için: **[RAPOR.md](RAPOR.md)**
