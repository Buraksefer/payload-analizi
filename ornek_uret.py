"""
Zararsız örnek dosya setini üretir (ornekler/ klasörüne).

Hiçbir dosya zararlı içerik taşımaz. Amaç, farklı dosya biçimlerinin
imzalarını (magic bytes), boyutlarını ve hash değerlerini karşılaştırmaktır.
"""
import struct
import zipfile
import zlib
from pathlib import Path

KOK = Path(__file__).resolve().parent
ORNEK = KOK / "ornekler"


def png_uret(genislik: int = 16, yukseklik: int = 16) -> bytes:
    """Kırmızı-mavi geçişli küçük bir PNG görüntüsünü sıfırdan üretir."""

    def chunk(tur: bytes, veri: bytes) -> bytes:
        return (struct.pack(">I", len(veri)) + tur + veri
                + struct.pack(">I", zlib.crc32(tur + veri) & 0xFFFFFFFF))

    satirlar = b""
    for y in range(yukseklik):
        satirlar += b"\x00"  # filtre tipi: yok
        for x in range(genislik):
            satirlar += bytes([x * 16, 0, y * 16])
    ihdr = struct.pack(">IIBBBBB", genislik, yukseklik, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(satirlar)) + chunk(b"IEND", b""))


def pdf_uret(metin: str) -> bytes:
    """Tek sayfalık, yalnızca metin içeren minimal bir PDF üretir."""
    akis = f"BT /F1 18 Tf 72 720 Td ({metin}) Tj ET".encode("latin-1")
    nesneler = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(akis)).encode() + b" >>\nstream\n" + akis + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    cikti = b"%PDF-1.4\n"
    konumlar = []
    for i, nesne in enumerate(nesneler, 1):
        konumlar.append(len(cikti))
        cikti += f"{i} 0 obj\n".encode() + nesne + b"\nendobj\n"
    xref = len(cikti)
    cikti += f"xref\n0 {len(nesneler) + 1}\n0000000000 65535 f \n".encode()
    for k in konumlar:
        cikti += f"{k:010d} 00000 n \n".encode()
    cikti += (f"trailer\n<< /Size {len(nesneler) + 1} /Root 1 0 R >>\n"
              f"startxref\n{xref}\n%%EOF\n").encode()
    return cikti


def docx_uret(hedef: Path, metin: str) -> None:
    """Makro içermeyen minimal bir Word (.docx) belgesi üretir."""
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/'
        'vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '</Types>')
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/'
        '2006/relationships/officeDocument" Target="word/document.xml"/>'
        '</Relationships>')
    belge = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f'<w:body><w:p><w:r><w:t>{metin}</w:t></w:r></w:p></w:body></w:document>')
    with zipfile.ZipFile(hedef, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", belge)


def main() -> None:
    ORNEK.mkdir(exist_ok=True)

    # 1) Düz metin
    metin = "Bu zararsiz bir ornek metin dosyasidir.\nPayload analizi projesi.\n"
    (ORNEK / "not.txt").write_text(metin, encoding="utf-8")

    # 2) Görüntü
    png = png_uret()
    (ORNEK / "resim.png").write_bytes(png)

    # 3) PDF
    (ORNEK / "belge.pdf").write_bytes(pdf_uret("Zararsiz ornek PDF"))

    # 4) ZIP arşivi (içinde metin dosyası)
    with zipfile.ZipFile(ORNEK / "arsiv.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("not.txt", metin)

    # 5) Word belgesi (makrosuz)
    docx_uret(ORNEK / "rapor.docx", "Zararsiz ornek Word belgesi")

    # 6) Betik: yalnızca ekrana yazı yazar
    (ORNEK / "selam.bat").write_text(
        "@echo off\r\necho Merhaba! Bu betik yalnizca ekrana yazi yazar.\r\n",
        encoding="ascii")

    # 7) Uzantı uyuşmazlığı: içi PNG, uzantısı .txt
    (ORNEK / "gizli_resim.txt").write_bytes(png)

    # 8) Çift uzantı hilesi örneği (içi zararsız düz metin)
    (ORNEK / "fatura.pdf.txt").write_text(
        "Cift uzanti ornegi: Windows'ta uzantilar gizliyse bu dosya "
        "'fatura.pdf' gibi gorunur.\n", encoding="utf-8")

    print(f"Örnek dosyalar üretildi: {ORNEK}")


if __name__ == "__main__":
    main()
