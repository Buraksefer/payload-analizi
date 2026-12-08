| Dosya | Uzantı | Gerçek tür (imza) | İlk baytlar | Boyut | Entropi | SHA-256 (ilk 16) | Risk | Notlar |
|---|---|---|---|---:|---:|---|---|---|
| arsiv.zip | .zip | ZIP arşivi | `50 4B 03 04 14 00 00 00` | 176 | 5.03 | `6c85627d7fd34f94…` | ORTA – içeriği açılmadan bilinemez | 1 öğe |
| belge.pdf | .pdf | PDF belgesi | `25 50 44 46 2D 31 2E 34` | 593 | 4.765 | `900eeb50b2dba634…` | DÜŞÜK – pasif veri |  |
| fatura.pdf.txt | .txt | Düz metin | `43 69 66 74 20 75 7A 61` | 87 | 4.357 | `2a8df32eb2e3a621…` | DİKKAT – kimlik gizleme belirtisi | Çift uzantı: .pdf.txt |
| gizli_resim.txt | .txt | PNG görüntüsü | `89 50 4E 47 0D 0A 1A 0A` | 453 | 7.341 | `714d77df35d326eb…` | DİKKAT – kimlik gizleme belirtisi | UYUŞMAZLIK: uzantı .txt, içerik PNG görüntüsü |
| merhaba.exe | .exe | PE (Windows çalıştırılabilir) | `4D 5A 90 00 03 00 00 00` | 73728 | 5.68 | `3cd8ba221e91fee5…` | YÜKSEK – ikili çalıştırılabilir | PE32+ x64; Konsol uygulaması; 6 bölüm |
| not.txt | .txt | Düz metin | `42 75 20 7A 61 72 61 72` | 67 | 4.218 | `ec7648d8f0b38e07…` | DÜŞÜK – pasif veri |  |
| rapor.docx | .docx | Word belgesi (OOXML) | `50 4B 03 04 14 00 00 00` | 918 | 7.064 | `ae3bd7e2063fc409…` | DÜŞÜK – pasif veri | 3 öğe |
| resim.png | .png | PNG görüntüsü | `89 50 4E 47 0D 0A 1A 0A` | 453 | 7.341 | `714d77df35d326eb…` | DÜŞÜK – pasif veri |  |
| selam.bat | .bat | Düz metin | `40 65 63 68 6F 20 6F 66` | 65 | 4.247 | `5a20e870f9ffc62a…` | YÜKSEK – betik (yorumlayıcı çalıştırır) |  |
