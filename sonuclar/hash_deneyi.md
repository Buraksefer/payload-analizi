# Hash çığ etkisi deneyi

- Orijinal ilk satır: `Bu zararsiz bir ornek metin dosyasidir.`
- Değiştirilmiş ilk satır: `Cu zararsiz bir ornek metin dosyasidir.`
- Değişen: 67 bayttan 1 bayt, 536 bitten 1 bit

| Algoritma | Orijinal | Değiştirilmiş | Farklı bit |
|---|---|---|---:|
| MD5 | `75355ea9f740e2a0af63fbdd64d48774` | `a41dd7196aa2f6753deb90ef5fd5951a` | 54/128 (%42.2) |
| SHA1 | `f0a4b45b204bca553f0c25ed28ca72c7de7b8918` | `3960b2fe590eeb06ee5c14891cf49780ec380853` | 68/160 (%42.5) |
| SHA256 | `ec7648d8f0b38e074694dc27d85ab09fac46e83a0c21700d8d1e949d291c524d` | `45f50cf32ca35deece7a0a96f5751c59256907eddaec6e1b61852f618cb42659` | 136/256 (%53.1) |

Beklenen: bitlerin yaklaşık yarısı (%50) değişir. Bu yüzden hash tabanlı imzalar, tek baytı değiştirilmiş bir dosyayı artık tanıyamaz.
