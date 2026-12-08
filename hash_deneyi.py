"""
Çığ etkisi (avalanche) deneyi: dosyada tek bir bayt değişince hash ne kadar değişir?

not.txt dosyasının bir kopyasında yalnızca 1 baytı değiştirir ve
MD5 / SHA-1 / SHA-256 değerlerini karşılaştırır.
"""
import hashlib
from pathlib import Path

KOK = Path(__file__).resolve().parent


def farkli_bit(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def main() -> None:
    orijinal = (KOK / "ornekler" / "not.txt").read_bytes()
    degisik = bytearray(orijinal)
    degisik[0] ^= 0x01  # ilk baytın son biti: 'B' (0x42) -> 'C' (0x43)
    degisik = bytes(degisik)

    satirlar = ["# Hash çığ etkisi deneyi", "",
                f"- Orijinal ilk satır: `{orijinal.splitlines()[0].decode()}`",
                f"- Değiştirilmiş ilk satır: `{degisik.splitlines()[0].decode()}`",
                f"- Değişen: {len(orijinal)} bayttan 1 bayt, {len(orijinal) * 8} bitten 1 bit", "",
                "| Algoritma | Orijinal | Değiştirilmiş | Farklı bit |",
                "|---|---|---|---:|"]
    for ad in ("md5", "sha1", "sha256"):
        h1 = hashlib.new(ad, orijinal).hexdigest()
        h2 = hashlib.new(ad, degisik).hexdigest()
        toplam = len(h1) * 4
        fark = farkli_bit(h1, h2)
        satirlar.append(f"| {ad.upper()} | `{h1}` | `{h2}` | {fark}/{toplam} (%{100 * fark / toplam:.1f}) |")
        print(f"{ad.upper():<7} {h1}\n{'':<7} {h2}\n{'':<7} farklı bit: {fark}/{toplam}\n")

    satirlar += ["", "Beklenen: bitlerin yaklaşık yarısı (%50) değişir. Bu yüzden hash tabanlı "
                     "imzalar, tek baytı değiştirilmiş bir dosyayı artık tanıyamaz."]
    cikti = KOK / "sonuclar"
    cikti.mkdir(exist_ok=True)
    (cikti / "hash_deneyi.md").write_text("\n".join(satirlar) + "\n", encoding="utf-8")
    print(f"Kaydedildi: {cikti / 'hash_deneyi.md'}")


if __name__ == "__main__":
    main()
