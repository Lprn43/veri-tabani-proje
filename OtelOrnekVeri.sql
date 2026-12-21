
SET NOCOUNT ON;
SET XACT_ABORT ON;

BEGIN TRY
BEGIN TRANSACTION;

-- =============================================
-- 1. OTELLER
-- =============================================

INSERT INTO Otel (sehir, ad, yildizMiktari)
VALUES
('Ankara', 'Ankara Palace', 5),
('Istanbul', 'Istanbul Grand', 4),
('Izmir', 'Izmir Resort', 5);


-- =============================================
-- 2. ODA TIPLERI
-- =============================================

INSERT INTO odaTipi
(tipAdi, kapasite, aciklama, temelFiyat, Otelid)
SELECT
    tipAdi,
    kapasite,
    aciklama,
    fiyat,
    Otel.Otelid
FROM Otel
CROSS JOIN
(
    VALUES
    ('Standart', 2, 'Standart oda', 1500.00),
    ('Deluxe', 3, 'Deluxe oda', 2500.00),
    ('Suit', 4, 'Suit oda', 4000.00)
) AS Tipler(tipAdi, kapasite, aciklama, fiyat);


-- =============================================
-- 3. ODALAR
-- HER OTEL ICIN 20 ODA
-- =============================================

;WITH Sayilar AS
(
    SELECT 1 AS sayi
    UNION ALL
    SELECT sayi + 1
    FROM Sayilar
    WHERE sayi < 20
)
INSERT INTO oda
(odaNo, kat, durum, Otelid, odaTipiId)
SELECT
    Sayilar.sayi,
    CASE
        WHEN Sayilar.sayi <= 10 THEN 1
        ELSE 2
    END,
    'Bos',
    Otel.Otelid,
    odaTipi.tipId
FROM Otel
CROSS JOIN Sayilar
JOIN odaTipi
    ON odaTipi.Otelid = Otel.Otelid
    AND odaTipi.tipAdi =
        CASE
            WHEN Sayilar.sayi <= 7 THEN 'Standart'
            WHEN Sayilar.sayi <= 14 THEN 'Deluxe'
            ELSE 'Suit'
        END
OPTION (MAXRECURSION 20);


-- =============================================
-- 4. MISAFIRLER
-- HER OTEL ICIN 50 MISAFIR
-- =============================================

;WITH Sayilar AS
(
    SELECT 1 AS sayi
    UNION ALL
    SELECT sayi + 1
    FROM Sayilar
    WHERE sayi < 50
)
INSERT INTO Misafir
(ad, soyad, TCpasaport, telNo, ePosta, dogumTarihi)
SELECT
    CONCAT('Misafir', Otel.Otelid),
    CONCAT('Soyad', Sayilar.sayi),
    CONCAT(
        '1',
        RIGHT(
            '0000000000' +
            CAST(Otel.Otelid AS varchar(2)) +
            CAST(Sayilar.sayi AS varchar(5)),
            10
        )
    ),
    CONCAT('05', RIGHT('000000000' + CAST(Sayilar.sayi AS varchar(10)), 9)),
    CONCAT('misafir', Otel.Otelid, '_', Sayilar.sayi, '@test.com'),
    DATEADD(
        YEAR,
        -(20 + Sayilar.sayi % 30),
        CAST('20000101' AS date)
    )
FROM Otel
CROSS JOIN Sayilar
OPTION (MAXRECURSION 50);


-- =============================================
-- 5. PERSONEL
-- HER OTEL ICIN 5 PERSONEL
-- =============================================

INSERT INTO Personel
(ad, soyAd, gorev, iseGiris, Otelid)
SELECT
    CONCAT('Personel', Otel.Otelid, '_', PersonelNo.sayi),
    CONCAT('Soyad', PersonelNo.sayi),
    CASE
        WHEN PersonelNo.sayi <= 2 THEN 'Resepsiyon'
        WHEN PersonelNo.sayi <= 4 THEN 'Kat Gorevlisi'
        ELSE 'Yonetici'
    END,
    '20200101',
    Otel.Otelid
FROM Otel
CROSS JOIN
(
    VALUES (1), (2), (3), (4), (5)
) AS PersonelNo(sayi);


-- =============================================
-- 6. KULLANICILAR
-- =============================================

INSERT INTO kullanici
(kullaniciAd, sifre, rol, misafirId, personelId)
SELECT
    Misafir.ePosta,
    'Test123',
    'Misafir',
    Misafir.misafirId,
    NULL
FROM Misafir;

INSERT INTO kullanici
(kullaniciAd, sifre, rol, misafirId, personelId)
SELECT
    CONCAT('personel_', Personel.personelId),
    'Test123',
    'Personel',
    NULL,
    Personel.personelId
FROM Personel;


-- =============================================
-- 7. REZERVASYONLAR
-- HER OTEL ICIN 200 REZERVASYON
-- =============================================

;WITH Sayilar AS
(
    SELECT 1 AS sayi
    UNION ALL
    SELECT sayi + 1
    FROM Sayilar
    WHERE sayi < 200
)
INSERT INTO Rezervasyon
(misafirId, odaId, girisTarihi, cikisTarihi, durum, olusturmaTarihi)
SELECT
    Misafir.misafirId,
    oda.odaId,
    DATEADD(
        DAY,
        (Sayilar.sayi - 1) / 20,
        CAST('20261221' AS date)
    ),
    DATEADD(
        DAY,
        (Sayilar.sayi - 1) / 20 + 1,
        CAST('20261221' AS date)
    ),
    CASE
        WHEN Sayilar.sayi % 4 = 0 THEN 'Beklemede'
        WHEN Sayilar.sayi % 4 = 1 THEN 'Onayli'
        WHEN Sayilar.sayi % 4 = 2 THEN 'Tamamlandi'
        ELSE 'Iptal'
    END,
    DATEADD(
        DAY,
        -10 - (Sayilar.sayi % 10),
        CAST('20261221' AS date)
    )
FROM Otel
CROSS JOIN Sayilar
JOIN oda
    ON oda.Otelid = Otel.Otelid
    AND oda.odaNo = ((Sayilar.sayi - 1) % 20) + 1
JOIN Misafir
    ON Misafir.ePosta = CONCAT(
        'misafir',
        Otel.Otelid,
        '_',
        ((Sayilar.sayi - 1) % 50) + 1,
        '@test.com'
    )
OPTION (MAXRECURSION 200);


-- =============================================
-- 8. KONAKLAMALAR
-- =============================================

INSERT INTO Konaklama
(rezervasyonId, gercekGirisTarihi, gercekCikisTarihi, islemPersonelId)
SELECT
    Rezervasyon.rezervasyonId,
    CASE
        WHEN Rezervasyon.durum = 'Tamamlandi'
        THEN Rezervasyon.girisTarihi
        ELSE NULL
    END,
    CASE
        WHEN Rezervasyon.durum = 'Tamamlandi'
        THEN Rezervasyon.cikisTarihi
        ELSE NULL
    END,
    Personel.personelId
FROM Rezervasyon
JOIN oda
    ON oda.odaId = Rezervasyon.odaId
CROSS APPLY
(
    SELECT TOP 1 personelId
    FROM Personel
    WHERE Personel.Otelid = oda.Otelid
    AND Personel.gorev = 'Resepsiyon'
    ORDER BY personelId
) AS Personel;


-- =============================================
-- 9. SEZON FIYATLARI
-- =============================================

INSERT INTO sezonFiyati
(tipId, baslangicTarih, bitisTarih, gecelikFiyat)
SELECT
    odaTipi.tipId,
    '20261221',
    '20261231',
    odaTipi.temelFiyat * 1.20
FROM odaTipi;


-- =============================================
-- 10. EK HIZMETLER
-- =============================================

INSERT INTO ekHizmet
(hizmetAdi, Otelid, hizmetFiyati)
SELECT
    Hizmetler.hizmetAdi,
    Otel.Otelid,
    Hizmetler.fiyat
FROM Otel
CROSS JOIN
(
    VALUES
    ('Kahvalti', 300.00),
    ('Spa', 750.00),
    ('Oda Servisi', 200.00)
) AS Hizmetler(hizmetAdi, fiyat);


-- =============================================
-- 11. KONAKLAMA HIZMETLERI
-- =============================================

INSERT INTO KonaklamaHizmeti
(konaklamaId, ekHizmetId, adet, tarih)
SELECT
    Konaklama.konaklamaId,
    ekHizmet.hizmetId,
    1,
    Rezervasyon.girisTarihi
FROM Konaklama
JOIN Rezervasyon
    ON Rezervasyon.rezervasyonId = Konaklama.rezervasyonId
JOIN oda
    ON oda.odaId = Rezervasyon.odaId
JOIN ekHizmet
    ON ekHizmet.Otelid = oda.Otelid
    AND ekHizmet.hizmetAdi = 'Kahvalti'
WHERE Rezervasyon.rezervasyonId % 5 = 0;


-- =============================================
-- 12. ODEMELER
-- =============================================

INSERT INTO Odeme
(konaklamaId, tutar, odemeTuru, tarih)
SELECT
    Konaklama.konaklamaId,
    odaTipi.temelFiyat,
    'Kredi Karti',
    Rezervasyon.girisTarihi
FROM Konaklama
JOIN Rezervasyon
    ON Rezervasyon.rezervasyonId = Konaklama.rezervasyonId
JOIN oda
    ON oda.odaId = Rezervasyon.odaId
JOIN odaTipi
    ON odaTipi.tipId = oda.odaTipiId
WHERE Rezervasyon.rezervasyonId % 2 = 0;


-- =============================================
-- 13. TEMIZLIK KAYITLARI
-- =============================================

INSERT INTO temizlikKaydi
(PersonelId, odaId, tarih, durum)
SELECT
    Personel.personelId,
    oda.odaId,
    '20261221',
    'Temiz'
FROM oda
CROSS APPLY
(
    SELECT TOP 1 personelId
    FROM Personel
    WHERE Personel.Otelid = oda.Otelid
    AND Personel.gorev = 'Kat Gorevlisi'
    ORDER BY personelId
) AS Personel;


COMMIT TRANSACTION;

PRINT 'TEST VERILERI BASARIYLA EKLENDI.';

END TRY
BEGIN CATCH

    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;

END CATCH;


-- =============================================
-- 14. SONUC KONTROLU
-- =============================================

SELECT
    Otel.ad AS OtelAdi,

    (SELECT COUNT(*)
     FROM oda
     WHERE oda.Otelid = Otel.Otelid) AS OdaSayisi,

    (SELECT COUNT(*)
     FROM Misafir
     WHERE Misafir.ePosta LIKE
     CONCAT('misafir', Otel.Otelid, '_%@test.com')) AS MisafirSayisi,

    (SELECT COUNT(*)
     FROM Rezervasyon
     INNER JOIN oda
        ON oda.odaId = Rezervasyon.odaId
     WHERE oda.Otelid = Otel.Otelid) AS RezervasyonSayisi

FROM Otel;
