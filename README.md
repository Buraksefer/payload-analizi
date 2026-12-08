# Payload ve Dosya Biçimlerinin Kavramsal Analizi

Çalıştırılabilir dosya risklerini anlamak için yapılmış bir eğitim projesi. Payload kavramları incelenir; **yalnızca zararsız örnek dosyaların** türü, boyutu, entropisi ve hash değerleri karşılaştırılır.

> Bu projede gerçek zararlı yazılım, payload üretici araç veya exploit kullanılmamıştır. Analiz betiği dosyaları yalnızca okur, hiçbirini çalıştırmaz.

## Öne çıkan bulgular
- **Uzantı güvenilir değildir.** `gizli_resim.txt` aslında bir PNG'dir. İmzası `89 50 4E 47`, SHA-256 değeri `resim.png` ile aynıdır.
- **Metin dosyası da çalıştırılabilir.** `selam.bat` düz metindir, ama Windows onu `cmd.exe` ile çalıştırır.
- **Hash çığ etkisi.** Tek bitlik bir değişiklik SHA-256 bitlerinin %53'ünü değiştirdi.
- **Entropi tek başına kanıt değildir.** PNG ve DOCX dosyalarında entropi sıkıştırma nedeniyle 7'nin üzerindedir.

## Çalıştırma
```powershell
python ornek_uret.py   # ornekler/ klasörünü üretir
python analiz.py       # sonuclar/analiz.csv ve analiz.md
python hash_deneyi.py  # sonuclar/hash_deneyi.md
```
İsteğe bağlı olarak örnek `.exe` dosyası da derlenebilir (.NET SDK gerekir):
```powershell
dotnet build merhaba_exe\merhaba.csproj -c Release -o merhaba_exe\bin_out
copy merhaba_exe\bin_out\merhaba.exe ornekler\
```

Ayrıntılı kavramlar, yöntem ve sonuçlar için: [RAPOR.md](RAPOR.md)

---
Burak Sefer · 234410164
