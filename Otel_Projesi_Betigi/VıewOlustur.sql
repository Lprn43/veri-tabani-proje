CREATE OR ALTER VIEW dbo.BugunGirenlerVeCikanlar
AS
SELECT
    ot.Otelid,
    ot.ad AS OtelAdi,
    r.rezervasyonId,
    o.odaId,
    o.odaNo,
    m.misafirId,
    m.ad AS MisafirAd,
    m.soyad AS MisafirSoyad,
    m.telNo,
    r.girisTarihi,
    r.cikisTarihi,
    r.durum AS RezervasyonDurumu,
    CASE
        WHEN r.girisTarihi = CAST(GETDATE() AS DATE) AND r.cikisTarihi = CAST(GETDATE() AS DATE) THEN 'giris_ve_cikis'
        WHEN r.girisTarihi = CAST(GETDATE() AS DATE) THEN 'giris'
        ELSE 'cikis'
    END AS Hareket,
    CAST(CASE WHEN k.konaklamaId IS NOT NULL THEN 1 ELSE 0 END AS BIT) AS CheckInYapildi,
    CAST(CASE WHEN k.gercekCikisTarihi IS NOT NULL THEN 1 ELSE 0 END AS BIT) AS CheckOutYapildi,
    k.gercekGirisTarihi,
    k.gercekCikisTarihi
FROM dbo.Rezervasyon r
INNER JOIN dbo.Misafir m ON m.misafirId = r.misafirId
INNER JOIN dbo.oda o ON o.odaId = r.odaId
INNER JOIN dbo.Otel ot ON ot.Otelid = o.Otelid
LEFT JOIN dbo.Konaklama k ON k.rezervasyonId = r.rezervasyonId
WHERE r.durum <> 'iptal'
  AND (dbo.fn_aktif_personel_otel_id() IS NULL OR ot.Otelid = dbo.fn_aktif_personel_otel_id())
  AND (
      r.girisTarihi = CAST(GETDATE() AS DATE)
      OR r.cikisTarihi = CAST(GETDATE() AS DATE)
  );
GO

CREATE OR ALTER VIEW dbo.OdaDurumVeSonTemizlik
AS
SELECT
    ot.Otelid,
    ot.ad AS OtelAdi,
    o.odaId,
    o.odaNo,
    o.kat,
    o.durum AS OdaDurumu,
    sonTemizlik.tarih AS SonTemizlikTarihi,
    sonTemizlik.PersonelAdi AS SonTemizleyenPersonel,
    aktifKonaklama.MisafirAdi AS MevcutMisafir,
    aktifKonaklama.gercekGirisTarihi AS GirisZamani
FROM dbo.oda o
INNER JOIN dbo.Otel ot ON ot.Otelid = o.Otelid
OUTER APPLY (
    SELECT TOP 1
        tk.tarih,
        p.ad + N' ' + p.soyAd AS PersonelAdi
    FROM dbo.temizlikKaydi tk
    INNER JOIN dbo.Personel p ON p.personelId = tk.PersonelId
    WHERE tk.odaId = o.odaId
      AND tk.durum = 'temizlendi'
    ORDER BY tk.tarih DESC, tk.temizlikKaydiId DESC
) sonTemizlik
OUTER APPLY (
    SELECT TOP 1
        m.ad + N' ' + m.soyad AS MisafirAdi,
        k.gercekGirisTarihi
    FROM dbo.Konaklama k
    INNER JOIN dbo.Rezervasyon r ON r.rezervasyonId = k.rezervasyonId
    INNER JOIN dbo.Misafir m ON m.misafirId = r.misafirId
    WHERE r.odaId = o.odaId
      AND k.gercekCikisTarihi IS NULL
    ORDER BY k.gercekGirisTarihi DESC
) aktifKonaklama
WHERE (dbo.fn_aktif_personel_otel_id() IS NULL OR ot.Otelid = dbo.fn_aktif_personel_otel_id());
GO
