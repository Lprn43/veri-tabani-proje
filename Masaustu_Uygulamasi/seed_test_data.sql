USE veritabaniproje;
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

BEGIN TRY
BEGIN TRANSACTION;

DELETE FROM temizlikKaydi;
DELETE FROM Odeme;
DELETE FROM KonaklamaHizmeti;
DELETE FROM Konaklama;
DELETE FROM Rezervasyon;
DELETE FROM kullanici;
DELETE FROM ekHizmet;
DELETE FROM sezonFiyati;
DELETE FROM oda;
DELETE FROM odaTipi;
DELETE FROM Personel;
DELETE FROM Misafir;
DELETE FROM Otel;
DELETE FROM islemLog;

IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.islemLog') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.islemLog', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.temizlikKaydi') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.temizlikKaydi', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.Odeme') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.Odeme', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.KonaklamaHizmeti') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.KonaklamaHizmeti', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.Konaklama') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.Konaklama', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.Rezervasyon') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.Rezervasyon', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.kullanici') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.kullanici', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.ekHizmet') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.ekHizmet', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.sezonFiyati') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.sezonFiyati', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.oda') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.oda', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.odaTipi') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.odaTipi', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.Personel') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.Personel', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.Misafir') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.Misafir', RESEED, 0);
IF EXISTS (SELECT 1 FROM sys.identity_columns WHERE object_id = OBJECT_ID('dbo.Otel') AND last_value IS NOT NULL) DBCC CHECKIDENT ('dbo.Otel', RESEED, 0);

INSERT INTO Otel (sehir, ad, yildizMiktari) VALUES
(N'Ankara',   N'Ankara Palace Hotel',    5),
(N'Istanbul', N'Istanbul Grand Hotel',   5),
(N'Izmir',    N'Izmir Aegean Resort',    4),
(N'Antalya',  N'Antalya Sun Resort',     5),
(N'Bodrum',   N'Bodrum Blue Boutique',   4),
(N'Trabzon',  N'Trabzon Green Highland', 4);

INSERT INTO odaTipi (Otelid, tipAdi, kapasite, aciklama, temelFiyat)
SELECT o.Otelid, v.tipAdi, v.kapasite, v.aciklama, v.fiyat
FROM Otel o
CROSS JOIN (VALUES
    (N'Standart', 2, N'Şehir manzaralı standart oda', 1800.00),
    (N'Deluxe',   3, N'Geniş balkonlu deluxe oda',   2900.00),
    (N'Aile',     4, N'Çift odalı aile süiti',       4100.00),
    (N'Suit',     4, N'Jakuzili panoramik suit',     5800.00)
) v(tipAdi, kapasite, aciklama, fiyat);

INSERT INTO sezonFiyati (tipId, sezonAdi, baslangicTarih, bitisTarih, gecelikFiyat)
SELECT tipId, N'Kış Sezonu',      '2026-12-01', '2027-02-28', CAST(temelFiyat * 1.15 AS DECIMAL(10,2)) FROM odaTipi
UNION ALL
SELECT tipId, N'İlkbahar Sezonu', '2027-03-01', '2027-05-31', CAST(temelFiyat * 1.00 AS DECIMAL(10,2)) FROM odaTipi
UNION ALL
SELECT tipId, N'Yaz Sezonu',      '2027-06-01', '2027-08-31', CAST(temelFiyat * 1.50 AS DECIMAL(10,2)) FROM odaTipi
UNION ALL
SELECT tipId, N'Sonbahar Sezonu', '2027-09-01', '2027-11-30', CAST(temelFiyat * 1.25 AS DECIMAL(10,2)) FROM odaTipi;

;WITH Nums AS (
    SELECT 1 AS n
    UNION ALL SELECT n + 1 FROM Nums WHERE n < 40
)
INSERT INTO oda (Otelid, odaTipiId, odaNo, kat, durum)
SELECT
    o.Otelid,
    (SELECT TOP 1 tipId FROM odaTipi ot WHERE ot.Otelid = o.Otelid ORDER BY (ot.tipId + N.n) % 4, ot.tipId),
    (o.Otelid * 100) + N.n,
    ((N.n - 1) / 8) + 1,
    CASE
        WHEN N.n BETWEEN 1 AND 12  THEN 'dolu'
        WHEN N.n BETWEEN 13 AND 18 THEN 'temizlikte'
        WHEN N.n BETWEEN 19 AND 21 THEN 'bakimda'
        ELSE 'bos'
    END
FROM Otel o
CROSS JOIN Nums N;

INSERT INTO Personel (Otelid, ad, soyAd, gorev, iseGiris)
SELECT o.Otelid, v.ad + N' ' + CAST(o.Otelid AS NVARCHAR(5)), v.soyAd, v.gorev, v.iseGiris
FROM Otel o
CROSS JOIN (VALUES
    (N'Yönetici', N'Kaya',    'yonetici',   '2021-01-10'),
    (N'Selin',    N'Demir',   'resepsiyon', '2022-03-15'),
    (N'Burak',    N'Yılmaz',  'resepsiyon', '2023-02-01'),
    (N'Ece',      N'Kara',    'resepsiyon', '2023-08-12'),
    (N'Mert',     N'Ak',      'resepsiyon', '2024-04-01'),
    (N'Fatma',    N'Şahin',   'temizlik',   '2022-06-01'),
    (N'Ayşe',     N'Çelik',   'temizlik',   '2023-01-15'),
    (N'Zeynep',   N'Koç',     'temizlik',   '2023-05-20'),
    (N'Elif',     N'Yurt',    'temizlik',   '2023-11-01'),
    (N'Hatice',   N'Güneş',   'temizlik',   '2024-01-10'),
    (N'Merve',    N'Bulut',   'temizlik',   '2024-03-18'),
    (N'Büşra',    N'Taş',     'temizlik',   '2024-06-05'),
    (N'Gamze',    N'Polat',   'temizlik',   '2024-09-01'),
    (N'Emre',     N'Arslan',  'teknik',     '2022-09-01'),
    (N'Can',      N'Özkan',   'teknik',     '2024-02-15')
) v(ad, soyAd, gorev, iseGiris);

INSERT INTO kullanici (kullaniciAd, sifre, rol, misafirId, personelId)
SELECT
    CASE p.gorev
        WHEN 'yonetici'   THEN 'yonetici' + CAST(p.Otelid AS VARCHAR(5))
        WHEN 'resepsiyon' THEN 'resepsiyon' + CAST(p.personelId AS VARCHAR(5))
        ELSE 'temizlik' + CAST(p.personelId AS VARCHAR(5))
    END,
    '1234',
    p.gorev,
    NULL,
    p.personelId
FROM Personel p
WHERE p.gorev IN ('yonetici', 'resepsiyon', 'temizlik');

;WITH GNums AS (
    SELECT 1 AS n
    UNION ALL SELECT n + 1 FROM GNums WHERE n < 200
)
INSERT INTO Misafir (ad, soyad, TCpasaport, telNo, ePosta, dogumTarihi)
SELECT
    N'Misafir' + CAST(n AS NVARCHAR(10)),
    CASE n % 8
        WHEN 0 THEN N'Yıldız' WHEN 1 THEN N'Aydın' WHEN 2 THEN N'Öztürk' WHEN 3 THEN N'Kılıç'
        WHEN 4 THEN N'Doğan'  WHEN 5 THEN N'Aksoy' WHEN 6 THEN N'Çetin'  ELSE N'Korkmaz'
    END,
    CAST(10000000100 + n AS VARCHAR(20)),
    '0532' + RIGHT('0000000' + CAST(1000000 + n * 137 AS VARCHAR(10)), 7),
    'misafir' + CAST(n AS VARCHAR(10)) + '@otelmail.com',
    DATEADD(YEAR, -(20 + (n % 40)), '2026-01-01')
FROM GNums
OPTION (MAXRECURSION 300);

INSERT INTO kullanici (kullaniciAd, sifre, rol, misafirId, personelId)
SELECT 'misafir' + CAST(m.misafirId AS VARCHAR(10)), '1234', 'misafir', m.misafirId, NULL
FROM Misafir m;

INSERT INTO ekHizmet (Otelid, hizmetAdi, hizmetFiyati)
SELECT o.Otelid, v.ad, v.fiyat
FROM Otel o
CROSS JOIN (VALUES
    (N'Açık Büfe Kahvaltı',  350.00),
    (N'SPA & Masaj',         1200.00),
    (N'Havalimanı Transfer',  950.00),
    (N'Oda Servisi Akşam',    650.00),
    (N'Çamaşırhane',          300.00),
    (N'Minibar Paketi',       450.00)
) v(ad, fiyat);

INSERT INTO Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, durum, olusturmaTarihi)
SELECT
    ((o.odaId - 1) % 200) + 1,
    o.odaId,
    '2026-12-25',
    CASE WHEN (o.odaNo % 100) BETWEEN 7 AND 12 THEN '2026-12-28' ELSE '2026-12-30' END,
    'onayli',
    '2026-12-20'
FROM oda o
WHERE o.durum = 'dolu';

INSERT INTO Konaklama (rezervasyonId, gercekGirisTarihi, gercekCikisTarihi, islemPersonelId)
SELECT
    r.rezervasyonId,
    '2026-12-25',
    NULL,
    (SELECT TOP 1 p.personelId FROM Personel p WHERE p.Otelid = o.Otelid AND p.gorev = 'resepsiyon' ORDER BY p.personelId)
FROM Rezervasyon r
JOIN oda o ON o.odaId = r.odaId
WHERE o.durum = 'dolu';

INSERT INTO Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, durum, olusturmaTarihi)
SELECT
    ((o.odaId + 50) % 200) + 1,
    o.odaId,
    '2026-12-28',
    '2027-01-01',
    'onayli',
    '2026-12-22'
FROM oda o
WHERE o.durum = 'bos' AND (o.odaNo % 100) BETWEEN 22 AND 31;

INSERT INTO Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, durum, olusturmaTarihi)
SELECT
    ((o.odaId + 100) % 200) + 1,
    o.odaId,
    '2026-12-28',
    '2026-12-31',
    'beklemede',
    '2026-12-24'
FROM oda o
WHERE o.durum = 'bos' AND (o.odaNo % 100) BETWEEN 32 AND 37;

INSERT INTO Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, durum, olusturmaTarihi)
SELECT
    ((o.odaId + 140) % 200) + 1,
    o.odaId,
    '2026-12-08',
    '2026-12-12',
    'tamamlandi',
    '2026-12-01'
FROM oda o
WHERE (o.odaNo % 100) BETWEEN 1 AND 30;

INSERT INTO Konaklama (rezervasyonId, gercekGirisTarihi, gercekCikisTarihi, islemPersonelId)
SELECT
    r.rezervasyonId,
    '2026-12-08',
    '2026-12-12',
    (SELECT TOP 1 p.personelId FROM Personel p WHERE p.Otelid = o.Otelid AND p.gorev = 'resepsiyon' ORDER BY p.personelId)
FROM Rezervasyon r
JOIN oda o ON o.odaId = r.odaId
WHERE r.durum = 'tamamlandi';

INSERT INTO KonaklamaHizmeti (konaklamaId, ekHizmetId, adet, tarih)
SELECT
    k.konaklamaId,
    (SELECT TOP 1 eh.hizmetId FROM ekHizmet eh WHERE eh.Otelid = o.Otelid ORDER BY (eh.hizmetId + k.konaklamaId) % 6),
    2,
    k.gercekGirisTarihi
FROM Konaklama k
JOIN Rezervasyon r ON r.rezervasyonId = k.rezervasyonId
JOIN oda o ON o.odaId = r.odaId;

INSERT INTO Odeme (konaklamaId, tutar, odemeTuru, tarih)
SELECT
    k.konaklamaId,
    CAST(ot.temelFiyat * 4 * 1.25 + 1500.00 AS DECIMAL(10,2)),
    CASE WHEN k.konaklamaId % 2 = 0 THEN 'kart' ELSE 'nakit' END,
    ISNULL(k.gercekCikisTarihi, '2026-12-26')
FROM Konaklama k
JOIN Rezervasyon r ON r.rezervasyonId = k.rezervasyonId
JOIN oda o ON o.odaId = r.odaId
JOIN odaTipi ot ON ot.tipId = o.odaTipiId
WHERE r.durum = 'tamamlandi';

INSERT INTO temizlikKaydi (PersonelId, odaId, tarih, durum)
SELECT
    (SELECT TOP 1 p.personelId FROM Personel p WHERE p.Otelid = o.Otelid AND p.gorev = 'temizlik' ORDER BY (p.personelId + o.odaId) % 8),
    o.odaId,
    '2026-12-24',
    'temizlendi'
FROM oda o
WHERE o.durum <> 'temizlikte';

INSERT INTO temizlikKaydi (PersonelId, odaId, tarih, durum)
SELECT
    (SELECT TOP 1 p.personelId FROM Personel p WHERE p.Otelid = o.Otelid AND p.gorev = 'temizlik' ORDER BY (p.personelId + o.odaId) % 8),
    o.odaId,
    '2026-12-26',
    'bakimda'
FROM oda o
WHERE o.durum = 'bakimda';

UPDATE dbo.oda
SET durum = CASE
    WHEN (odaNo % 100) BETWEEN 1 AND 12  THEN 'dolu'
    WHEN (odaNo % 100) BETWEEN 13 AND 18 THEN 'temizlikte'
    WHEN (odaNo % 100) BETWEEN 19 AND 21 THEN 'bakimda'
    ELSE 'bos'
END;

COMMIT TRANSACTION;
PRINT 'Buyuk test veriseti basariyla yuklendi (6 otel, 240 oda, 90 personel, 200 misafir).';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;
GO
