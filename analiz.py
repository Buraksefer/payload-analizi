"""
Dosya biçimi analizi: tür (imza), boyut, hash ve risk sınıfı karşılaştırması.

Kullanım:
    python analiz.py [klasör]      (varsayılan: ornekler/)

Betik dosyaları yalnızca OKUR; hiçbir dosyayı çalıştırmaz.
Çıktılar: sonuclar/analiz.csv ve sonuclar/analiz.md
"""
import csv
import hashlib
import math
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parent

# (imza baytları, ofset, tür adı)  —  dosyanın ilk baytlarına bakılır
IMZALAR = [
    (b"MZ", 0, "PE (Windows çalıştırılabilir)"),
    (b"\x7fELF", 0, "ELF (Linux çalıştırılabilir)"),
    (b"%PDF", 0, "PDF belgesi"),
    (b"\x89PNG\r\n\x1a\n", 0, "PNG görüntüsü"),
    (b"\xff\xd8\xff", 0, "JPEG görüntüsü"),
    (b"GIF8", 0, "GIF görüntüsü"),
    (b"PK\x03\x04", 0, "ZIP arşivi"),
    (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", 0, "OLE2 (eski Office .doc/.xls)"),
    (b"Rar!\x1a\x07", 0, "RAR arşivi"),
    (b"7z\xbc\xaf\x27\x1c", 0, "7-Zip arşivi"),
    (b"\x1f\x8b", 0, "GZIP arşivi"),
    (b"L\x00\x00\x00\x01\x14\x02\x00", 0, "Windows kısayolu (.lnk)"),
]

# Windows'ta çift tıklandığında kod çalıştırabilen uzantılar
CALISTIRILABILIR_UZANTILAR = {
    ".exe", ".dll", ".scr", ".com", ".pif", ".msi", ".sys", ".cpl",
    ".bat", ".cmd", ".ps1", ".vbs", ".vbe", ".js", ".jse", ".wsf", ".hta",
    ".lnk", ".jar", ".docm", ".xlsm", ".pptm",
}
BETIK_UZANTILARI = {".bat", ".cmd", ".ps1", ".vbs", ".vbe", ".js", ".jse", ".wsf", ".hta"}
BELGE_UZANTILARI = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".jpg", ".png", ".gif"}

# İmzadan bulunan türün beklenen uzantıları (uyuşmazlık kontrolü için)
BEKLENEN = {
    "PE (Windows çalıştırılabilir)": {".exe", ".dll", ".scr", ".sys", ".cpl", ".com"},
    "PDF belgesi": {".pdf"},
    "PNG görüntüsü": {".png"},
    "JPEG görüntüsü": {".jpg", ".jpeg"},
    "GIF görüntüsü": {".gif"},
    "ZIP arşivi": {".zip"},
    "Word belgesi (OOXML)": {".docx", ".docm"},
    "Excel çalışma kitabı (OOXML)": {".xlsx", ".xlsm"},
    "PowerPoint sunusu (OOXML)": {".pptx", ".pptm"},
    "Java arşivi (JAR)": {".jar"},
    "Düz metin": {".txt", ".csv", ".log", ".md", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".py"},
}


def entropi(veri: bytes) -> float:
    """Shannon entropisi (bit/bayt, 0–8). Yüksek değer: sıkıştırılmış/şifreli içerik."""
    if not veri:
        return 0.0
    n = len(veri)
    return -sum(c / n * math.log2(c / n) for c in Counter(veri).values())


def zip_alt_turu(yol: Path) -> tuple[str, list[str]]:
    """ZIP tabanlı biçimleri (docx, xlsx, jar...) içeriğine bakarak ayırt eder."""
    notlar = []
    try:
        with zipfile.ZipFile(yol) as z:
            adlar = z.namelist()
    except zipfile.BadZipFile:
        return "ZIP arşivi (bozuk)", notlar
    if any(a.endswith("vbaProject.bin") for a in adlar):
        notlar.append("VBA makro içeriyor!")
    if "word/document.xml" in adlar:
        tur = "Word belgesi (OOXML)"
    elif "xl/workbook.xml" in adlar:
        tur = "Excel çalışma kitabı (OOXML)"
    elif "ppt/presentation.xml" in adlar:
        tur = "PowerPoint sunusu (OOXML)"
    elif "META-INF/MANIFEST.MF" in adlar:
        tur = "Java arşivi (JAR)"
    else:
        tur = "ZIP arşivi"
    ic_calistirilabilir = [a for a in adlar
                           if Path(a).suffix.lower() in CALISTIRILABILIR_UZANTILAR]
    if ic_calistirilabilir:
        notlar.append("Arşiv içinde çalıştırılabilir: " + ", ".join(ic_calistirilabilir))
    notlar.append(f"{len(adlar)} öğe")
    return tur, notlar


def pe_bilgisi(veri: bytes) -> list[str]:
    """PE başlığından mimari, alt sistem ve bölüm sayısını okur."""
    try:
        pe_ofset = struct.unpack_from("<I", veri, 0x3C)[0]
        if veri[pe_ofset:pe_ofset + 4] != b"PE\x00\x00":
            return ["MZ var ama PE başlığı yok"]
        makine, bolum_sayisi = struct.unpack_from("<HH", veri, pe_ofset + 4)
        opt = pe_ofset + 24
        sihir = struct.unpack_from("<H", veri, opt)[0]
        alt_sistem = struct.unpack_from("<H", veri, opt + 68)[0]
        mimari = {0x14C: "x86", 0x8664: "x64", 0xAA64: "ARM64"}.get(makine, hex(makine))
        bit = {0x10B: "PE32", 0x20B: "PE32+"}.get(sihir, "?")
        alt = {2: "GUI", 3: "Konsol"}.get(alt_sistem, str(alt_sistem))
        return [f"{bit} {mimari}", f"{alt} uygulaması", f"{bolum_sayisi} bölüm"]
    except struct.error:
        return ["PE başlığı okunamadı"]


def metin_mi(veri: bytes) -> bool:
    if not veri or b"\x00" in veri[:4096]:
        return False
    try:
        veri[:4096].decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def analiz_et(yol: Path) -> dict:
    veri = yol.read_bytes()
    uzanti = yol.suffix.lower()
    notlar: list[str] = []

    tur = next((ad for imza, ofs, ad in IMZALAR if veri[ofs:ofs + len(imza)] == imza), None)
    if tur == "ZIP arşivi":
        tur, ek = zip_alt_turu(yol)
        notlar += ek
    elif tur == "PE (Windows çalıştırılabilir)":
        notlar += pe_bilgisi(veri)
    elif tur is None:
        tur = "Düz metin" if metin_mi(veri) else "Bilinmiyor"

    # Uzantı – içerik uyuşmazlığı
    uyusmazlik = uzanti not in BEKLENEN.get(tur, {uzanti})
    if uyusmazlik:
        notlar.append(f"UYUŞMAZLIK: uzantı {uzanti}, içerik {tur}")

    # Çift uzantı (ör. fatura.pdf.exe)
    parcalar = [s.lower() for s in yol.suffixes]
    cift_uzanti = len(parcalar) >= 2 and parcalar[-2] in BELGE_UZANTILARI
    if cift_uzanti:
        notlar.append(f"Çift uzantı: {''.join(parcalar)}")

    # Risk sınıfı
    if tur.startswith(("PE", "ELF")) or uzanti in CALISTIRILABILIR_UZANTILAR - BETIK_UZANTILARI:
        risk = "YÜKSEK – ikili çalıştırılabilir"
    elif uzanti in BETIK_UZANTILARI:
        risk = "YÜKSEK – betik (yorumlayıcı çalıştırır)"
    elif any("makro" in n for n in notlar):
        risk = "YÜKSEK – makrolu belge"
    elif tur.startswith(("ZIP", "Java", "RAR", "7-Zip", "GZIP")):
        risk = "ORTA – içeriği açılmadan bilinemez"
    elif tur == "PDF belgesi" and any(k in veri for k in (b"/JavaScript", b"/JS", b"/OpenAction", b"/Launch")):
        risk = "ORTA – PDF etkin içerik barındırıyor"
    elif uyusmazlik or cift_uzanti:
        risk = "DİKKAT – kimlik gizleme belirtisi"
    else:
        risk = "DÜŞÜK – pasif veri"

    return {
        "dosya": yol.name,
        "uzanti": uzanti or "(yok)",
        "gercek_tur": tur,
        "ilk_baytlar_hex": veri[:8].hex(" ").upper(),
        "boyut_bayt": len(veri),
        "entropi": round(entropi(veri), 3),
        "md5": hashlib.md5(veri).hexdigest(),
        "sha1": hashlib.sha1(veri).hexdigest(),
        "sha256": hashlib.sha256(veri).hexdigest(),
        "risk": risk,
        "notlar": "; ".join(notlar),
    }


def main() -> None:
    klasor = Path(sys.argv[1]) if len(sys.argv) > 1 else KOK / "ornekler"
    sonuclar = [analiz_et(p) for p in sorted(klasor.iterdir()) if p.is_file()]

    cikti = KOK / "sonuclar"
    cikti.mkdir(exist_ok=True)
    with open(cikti / "analiz.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=sonuclar[0].keys(), delimiter=";")
        w.writeheader()
        w.writerows(sonuclar)

    satirlar = ["| Dosya | Uzantı | Gerçek tür (imza) | İlk baytlar | Boyut | Entropi | SHA-256 (ilk 16) | Risk | Notlar |",
                "|---|---|---|---|---:|---:|---|---|---|"]
    for s in sonuclar:
        satirlar.append(f"| {s['dosya']} | {s['uzanti']} | {s['gercek_tur']} | `{s['ilk_baytlar_hex']}` | "
                        f"{s['boyut_bayt']} | {s['entropi']} | `{s['sha256'][:16]}…` | {s['risk']} | {s['notlar']} |")
    (cikti / "analiz.md").write_text("\n".join(satirlar) + "\n", encoding="utf-8")

    for s in sonuclar:
        print(f"{s['dosya']:<18} {s['gercek_tur']:<32} {s['boyut_bayt']:>7} B  "
              f"H={s['entropi']:<5}  {s['risk']}")
        if s["notlar"]:
            print(f"{'':<18} └ {s['notlar']}")
    print(f"\nKaydedildi: {cikti / 'analiz.csv'} ve analiz.md")


if __name__ == "__main__":
    main()
