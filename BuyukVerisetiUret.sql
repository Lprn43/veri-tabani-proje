USE veritabaniproje;
GO

/* ============================================================
   BÜYÜK VERİ SETİ v4 - Düzeltilmiş (Tüm SQL Server Sürümleri)
   ============================================================ */

SET NOCOUNT ON;
SET XACT_ABORT ON;

BEGIN TRANSACTION;

PRINT '=== BASLANGIC ===';

DECLARE @cnt INT;
DECLARE @o0 INT = ISNULL((SELECT MAX(Otelid) FROM Otel), 0);
DECLARE @t0 INT = ISNULL((SELECT MAX(tipId) FROM odaTipi), 0);
DECLARE @d0 INT = ISNULL((SELECT MAX(odaId) FROM oda), 0);
DECLARE @s0 INT = ISNULL((SELECT MAX(fiyatId) FROM sezonFiyati), 0);
DECLARE @m0 INT = ISNULL((SELECT MAX(misafirId) FROM Misafir), 0);
DECLARE @p0 INT = ISNULL((SELECT MAX(personelId) FROM Personel), 0);
DECLARE @k0 INT = ISNULL((SELECT MAX(kulId) FROM kullanici), 0);
DECLARE @r0 INT = ISNULL((SELECT MAX(rezervasyonId) FROM Rezervasyon), 0);
DECLARE @c0 INT = ISNULL((SELECT MAX(konaklamaId) FROM Konaklama), 0);
DECLARE @e0 INT = ISNULL((SELECT MAX(hizmetId) FROM ekHizmet), 0);
DECLARE @ch0 INT = ISNULL((SELECT MAX(konaklamaHizmetId) FROM KonaklamaHizmeti), 0);
DECLARE @od0 INT = ISNULL((SELECT MAX(odemeId) FROM Odeme), 0);
DECLARE @tk0 INT = ISNULL((SELECT MAX(temizlikKaydiId) FROM temizlikKaydi), 0);

--------------------------------------------------------------------
-- 1. YENI OTELLER (7 adet)
--------------------------------------------------------------------
PRINT '=== 1/10: Oteller ===';
INSERT INTO Otel (sehir, ad, yildizMiktari) VALUES
('Izmir', 'Aegean Palace', 5),
('Bodrum', 'Blue Lagoon Resort', 5),
('Antalya', 'Golden Sands Hotel', 4),
('Fethiye', 'Olive Garden Boutique', 4),
('Cesme', 'Wind Surf Hotel', 3),
('Alanya', 'Sunrise Club', 3),
('Trabzon', 'Black Sea View', 4);

--------------------------------------------------------------------
-- 2. ODA TIPLERI - JOIN ile
--------------------------------------------------------------------
PRINT '=== 2/10: Oda tipleri ===';

INSERT INTO odaTipi (tipAdi, kapasite, aciklama, temelFiyat, Otelid)
SELECT v.tipAdi, v.kapasite, v.aciklama, v.temelFiyat, o.Otelid
FROM Otel o
JOIN (VALUES
    ('Izmir', 'Standart', 2, 'Sehir manzarali', 1800),
    ('Izmir', 'Sea View', 2, 'Deniz manzarali balkonlu', 2800),
    ('Izmir', 'Family Suite', 4, '2 yatak odali aile odasi', 4200),
    ('Izmir', 'Presidential', 6, 'Ozel terrace + jakuzi', 8500),
    ('Bodrum', 'Standart', 2, 'Bahce manzarali', 1600),
    ('Bodrum', 'Pool View', 2, 'Havuz manzarali', 2500),
    ('Bodrum', 'Deluxe Sea', 3, 'Deniz + jakuzi', 3800),
    ('Bodrum', 'Villa', 5, 'Ozel havuzlu villa', 7200),
    ('Antalya', 'Economy', 2, 'Temel konfor', 1200),
    ('Antalya', 'Standart', 2, 'Standart oda', 1700),
    ('Antalya', 'Family', 4, 'Aile odasi', 2600),
    ('Antalya', 'Suite', 3, 'Suit oda', 3500),
    ('Fethiye', 'Garden', 2, 'Bahce odasi', 1400),
    ('Fethiye', 'Sea Breeze', 2, 'Deniz manzarali', 2200),
    ('Fethiye', 'Family Cave', 4, 'Magara tarzi aile', 3000),
    ('Fethiye', 'Honeymoon', 2, 'Ciftler icin ozel', 4000),
    ('Cesme', 'Surfer', 2, 'Surfler icin', 1100),
    ('Cesme', 'Relax', 2, 'Rahat odalar', 1600),
    ('Cesme', 'Group', 6, 'Grup odasi', 2800),
    ('Alanya', 'Club Standart', 2, 'Kulup odasi', 1000),
    ('Alanya', 'Club Family', 4, 'Aile kulup', 1800),
    ('Alanya', 'Club Deluxe', 3, 'Genis kulup', 2500),
    ('Trabzon', 'Mountain View', 2, 'Dag manzarali', 1300),
    ('Trabzon', 'Sea View', 2, 'Karadeniz manzarali', 2000),
    ('Trabzon', 'Family', 4, 'Aile odasi', 2800),
    ('Trabzon', 'Royal', 3, 'Kral odasi', 4200)
) v(sehir, tipAdi, kapasite, aciklama, temelFiyat)
ON o.sehir = v.sehir
WHERE o.Otelid > @o0;

SELECT @cnt = ISNULL(MAX(tipId), 0) - @t0 FROM odaTipi;
PRINT 'Oda tipleri: ' + CAST(@cnt AS NVARCHAR(20));

--------------------------------------------------------------------
-- 3. ODALAR (Her tip 10 oda) - While dongusu
--------------------------------------------------------------------
PRINT '=== 3/10: Odalar ===';

DECLARE @tipId INT = @t0 + 1;
DECLARE @maxTipId INT = ISNULL((SELECT MAX(tipId) FROM odaTipi), 0);

WHILE @tipId <= @maxTipId
BEGIN
    DECLARE @otelId INT = (SELECT Otelid FROM odaTipi WHERE tipId = @tipId);
    IF @otelId IS NOT NULL
    DECLARE @i INT = 1;
    DECLARE @baseNo INT = ((@tipId - @t0 - 1) * 10) + 100;

    WHILE @i <= 10
    BEGIN
        INSERT INTO oda (odaNo, kat, durum, Otelid)
        VALUES (@baseNo + @i, (@i - 1) / 5 + 1, 'Bos', @otelId);
        SET @i += 1;
    END
    SET @tipId += 1;
END

SELECT @cnt = ISNULL(MAX(odaId), 0) - @d0 FROM oda;
PRINT 'Odalar: ' + CAST(@cnt AS NVARCHAR(20));

--------------------------------------------------------------------
-- 4. SEZON FIYATLARI
--------------------------------------------------------------------
PRINT '=== 4/10: Sezon fiyatlari ===';

INSERT INTO sezonFiyati (tipId, baslangicTarih, bitisTarih, gecelikFiyat)
SELECT tipId, '2025-01-01', '2025-05-31', CAST(temelFiyat * 0.90 AS FLOAT) FROM odaTipi WHERE tipId > @t0
UNION ALL
SELECT tipId, '2025-06-01', '2025-09-30', CAST(temelFiyat * 1.25 AS FLOAT) FROM odaTipi WHERE tipId > @t0
UNION ALL
SELECT tipId, '2025-10-01', '2025-12-31', CAST(temelFiyat * 1.00 AS FLOAT) FROM odaTipi WHERE tipId > @t0;

SELECT @cnt = ISNULL(MAX(fiyatId), 0) - @s0 FROM sezonFiyati;
PRINT 'Sezon fiyatlari: ' + CAST(@cnt AS NVARCHAR(20));

--------------------------------------------------------------------
-- 5. MISAFIRLER (10.000)
--------------------------------------------------------------------
PRINT '=== 5/10: Misafirler (10.000) ===';

CREATE TABLE #Adlar (ad NVARCHAR(20));
CREATE TABLE #Soyadlar (soyad NVARCHAR(20));
CREATE TABLE #Domains (domain NVARCHAR(30));

INSERT INTO #Adlar VALUES
('Ahmet'),('Mehmet'),('Ali'),('Hasan'),('Huseyin'),('Ibrahim'),('Mustafa'),('Osman'),('Yusuf'),('Omer'),
('Ayse'),('Fatma'),('Zeynep'),('Elif'),('Merve'),('Sibel'),('Ceren'),('Deniz'),('Esra'),('Pelin'),
('Emre'),('Burak'),('Onur'),('Kaan'),('Tolga'),('Volkan'),('Serkan'),('Furkan'),('Ege'),('Alper');

INSERT INTO #Soyadlar VALUES
('Yilmaz'),('Kaya'),('Demir'),('Celik'),('Sahin'),('Ozturk'),('Aydin'),('Ozkan'),('Arslan'),('Dogan'),
('Kilic'),('Aslan'),('Koc'),('Kurt'),('Oz'),('Yildiz'),('Polat'),('Gunes'),('Aksoy'),('Tas'),
('Kocaman'),('Ozdemir'),('Acar'),('Yilmazer'),('Korkmaz'),('Cakir'),('Ozkaya'),('Buyuk'),('Kose'),('Simsek');

INSERT INTO #Domains VALUES
('gmail.com'),('hotmail.com'),('yahoo.com'),('outlook.com'),('mail.com'),
('yandex.com'),('protonmail.com'),('icloud.com'),('company.com'),('university.edu');

DECLARE @batch INT = 1;
WHILE @batch <= 10
BEGIN
    ;WITH Kombinasyon AS (
        SELECT a.ad, s.soyad, d.domain,
               ROW_NUMBER() OVER (ORDER BY a.ad, s.soyad, d.domain) AS rn
        FROM #Adlar a
        CROSS JOIN #Soyadlar s
        CROSS JOIN #Domains d
    )
    INSERT INTO Misafir (ad, soyad, TCpasaport, telNo, ePosta, dogumTarihi)
    SELECT
        ad, soyad,
        CAST(10000000000 + (@batch - 1) * 1000 + (rn % 1000) AS NVARCHAR(11)),
        '5' + RIGHT('000000000' + CAST(ABS(CHECKSUM(NEWID(), ad, soyad)) % 1000000000 AS NVARCHAR), 9),
        LOWER(ad + '.' + soyad + CAST(rn AS NVARCHAR) + '@' + domain),
        DATEADD(DAY, ABS(CHECKSUM(NEWID(), ad, soyad)) % 20000, '1950-01-01')
    FROM Kombinasyon
    WHERE rn BETWEEN ((@batch - 1) * 1000) + 1 AND @batch * 1000;

    SET @batch += 1;
    IF @batch % 3 = 1 PRINT CAST((@batch - 1) * 1000 AS NVARCHAR(20)) + ' misafir...';
END

DROP TABLE #Adlar, #Soyadlar, #Domains;
SELECT @cnt = ISNULL(MAX(misafirId), 0) - @m0 FROM Misafir;
PRINT 'Misafirler: ' + CAST(@cnt AS NVARCHAR(20));

--------------------------------------------------------------------
-- 6. PERSONEL (Her yeni otel 6 personel) - Temp tablo ile sayilar
--------------------------------------------------------------------
PRINT '=== 6/10: Personel ===';

CREATE TABLE #Sayilar6 (n INT);
INSERT INTO #Sayilar6 VALUES (1),(2),(3),(4),(5),(6);

INSERT INTO Personel (ad, soyAd, gorev, iseGiris, Otelid)
SELECT
    CASE n WHEN 1 THEN 'Resepsiyon' WHEN 2 THEN 'Kat' WHEN 3 THEN 'Teknik'
           WHEN 4 THEN 'Genel' WHEN 5 THEN 'Garson' ELSE 'Guvenlik' END,
    CASE n WHEN 1 THEN 'Sef' WHEN 2 THEN 'Gorevlisi' WHEN 3 THEN 'Servis'
           WHEN 4 THEN 'MudurYrd' WHEN 5 THEN 'Bas' ELSE 'Sef' END,
    CASE n WHEN 1 THEN 'Resepsiyon Sefi' WHEN 2 THEN 'Kat Gorevlisi' WHEN 3 THEN 'Teknik Servis'
           WHEN 4 THEN 'Genel Mudur Yard.' WHEN 5 THEN 'Garson' ELSE 'Guvenlik Sefi' END,
    DATEADD(DAY,
        CASE n WHEN 1 THEN -500 WHEN 2 THEN -400 WHEN 3 THEN -300
               WHEN 4 THEN -600 WHEN 5 THEN -200 ELSE -350 END,
        GETDATE()),
    o.Otelid
FROM Otel o
CROSS JOIN #Sayilar6
WHERE o.Otelid > @o0;

DROP TABLE #Sayilar6;
SELECT @cnt = ISNULL(MAX(personelId), 0) - @p0 FROM Personel;
PRINT 'Personel: ' + CAST(@cnt AS NVARCHAR(20));

--------------------------------------------------------------------
-- 7. KULLANICILAR
--------------------------------------------------------------------
PRINT '=== 7/10: Kullanicilar ===';

INSERT INTO kullanici (kullaniciAd, sifre, rol, misafirId)
SELECT TOP (5000) 'm' + CAST(misafirId AS NVARCHAR), '1234', 'Misafir', misafirId
FROM Misafir WHERE misafirId > @m0 ORDER BY misafirId;

INSERT INTO kullanici (kullaniciAd, sifre, rol, personelId)
SELECT 'p' + CAST(personelId AS NVARCHAR), '1234', 'Personel', personelId
FROM Personel WHERE personelId > @p0;

SELECT @cnt = ISNULL(MAX(kulId), 0) - @k0 FROM kullanici;
PRINT 'Kullanicilar: ' + CAST(@cnt AS NVARCHAR(20));

--------------------------------------------------------------------
-- 8. EK HIZMETLER
--------------------------------------------------------------------
PRINT '=== 8/10: Ek hizmetler ===';

CREATE TABLE #Hizmetler (ad NVARCHAR(30), fiyat FLOAT);
INSERT INTO #Hizmetler VALUES
('Kahvalti', 200), ('Aksam Yemegi', 350), ('SPA', 450),
('Minibar', 120), ('Havalimani Transferi', 300),
('Otopark', 50), ('Plaj Hizmati', 150), ('Bisiklet Kiralama', 80);

INSERT INTO ekHizmet (hizmetAdi, Otelid, hizmetFiyati)
SELECT h.ad, o.Otelid, h.fiyat
FROM Otel o
CROSS JOIN #Hizmetler h
WHERE o.Otelid > @o0;

DROP TABLE #Hizmetler;
SELECT @cnt = ISNULL(MAX(hizmetId), 0) - @e0 FROM ekHizmet;
PRINT 'Ek hizmetler: ' + CAST(@cnt AS NVARCHAR(20));

--------------------------------------------------------------------
-- 9. REZERVASYONLAR (~50.000)
--------------------------------------------------------------------
PRINT '=== 9/10: Rezervasyonlar (50.000) ===';
DISABLE TRIGGER trgRezervasyonCakisma ON Rezervasyon;
CREATE TABLE #OdaIds (odaId INT PRIMARY KEY);
INSERT INTO #OdaIds SELECT odaId FROM oda WHERE odaId > @d0;

CREATE TABLE #MisafirIds (misafirId INT PRIMARY KEY);
INSERT INTO #MisafirIds SELECT TOP (5000) misafirId FROM Misafir WHERE misafirId > @m0 ORDER BY misafirId;

DECLARE @rb INT = 1;
WHILE @rb <= 10
BEGIN
    INSERT INTO Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, durum, olusturmaTarihi)
    SELECT
        m.misafirId,
        o.odaId,
        DATEADD(DAY, (ABS(CHECKSUM(NEWID(), m.misafirId, @rb)) % 365), '2025-01-01'),
        DATEADD(DAY, 1 + (ABS(CHECKSUM(NEWID(), m.misafirId, @rb, 2)) % 7),
                DATEADD(DAY, (ABS(CHECKSUM(NEWID(), m.misafirId, @rb)) % 365), '2025-01-01')),
        CASE ABS(CHECKSUM(NEWID(), m.misafirId, @rb, 3)) % 5
            WHEN 0 THEN 'Iptal' WHEN 1 THEN 'Tamamlandi' WHEN 2 THEN 'Onaylandi' ELSE 'Aktif' END,
        DATEADD(DAY, -ABS(CHECKSUM(NEWID(), m.misafirId, @rb, 4)) % 30,
                DATEADD(DAY, (ABS(CHECKSUM(NEWID(), m.misafirId, @rb)) % 365), '2025-01-01'))
    FROM #MisafirIds m
    CROSS JOIN #OdaIds o
    WHERE (ABS(CHECKSUM(NEWID(), m.misafirId, o.odaId, @rb)) % 10) + 1 = @rb;

    SET @rb += 1;
    IF @rb % 3 = 1 PRINT CAST((@rb - 1) * 5000 AS NVARCHAR(20)) + ' rezervasyon...';
END

DROP TABLE #OdaIds, #MisafirIds;
ENABLE TRIGGER trgRezervasyonCakisma ON Rezervasyon;
SELECT @cnt = ISNULL(MAX(rezervasyonId), 0) - @r0 FROM Rezervasyon;
PRINT 'Rezervasyonlar: ' + CAST(@cnt AS NVARCHAR(20));

--------------------------------------------------------------------
-- 10. KONAKLAMA, HIZMET, ODEME, TEMIZLIK
--------------------------------------------------------------------
PRINT '=== 10/10: Konaklama/Hizmet/Odeme/Temizlik ===';

DECLARE @yeniPersonelSayisi INT = (SELECT COUNT(*) FROM Personel WHERE personelId > @p0);

-- Konaklamalar
-- Konaklamalar
CREATE TABLE #YeniPersonel (rn INT PRIMARY KEY, personelId INT);
INSERT INTO #YeniPersonel (rn, personelId)
SELECT ROW_NUMBER() OVER (ORDER BY personelId) - 1, personelId
FROM Personel
WHERE personelId > @p0;

SET @yeniPersonelSayisi = (SELECT COUNT(*) FROM #YeniPersonel);

INSERT INTO Konaklama (rezervasyonId, gercekGirisTarihi, gercekCikisTarihi, islemPersonelId)
SELECT
    r.rezervasyonId, r.girisTarihi,
    CASE WHEN r.durum = 'Tamamlandi' THEN r.cikisTarihi
         WHEN r.durum = 'Aktif' AND r.cikisTarihi < GETDATE() THEN r.cikisTarihi
         ELSE NULL END,
    yp.personelId
FROM Rezervasyon r
JOIN #YeniPersonel yp ON yp.rn = (r.odaId % @yeniPersonelSayisi)
WHERE r.rezervasyonId > @r0 AND r.durum IN ('Onaylandi','Aktif','Tamamlandi');

DROP TABLE #YeniPersonel;


SELECT @cnt = ISNULL(MAX(konaklamaId), 0) - @c0 FROM Konaklama;
PRINT 'Konaklama: ' + CAST(@cnt AS NVARCHAR(20));

-- Konaklama Hizmetleri
INSERT INTO KonaklamaHizmeti (konaklamaId, ekHizmetId, adet, tarih)
SELECT
    k.konaklamaId,
    eh.hizmetId,
    1 + (ABS(CHECKSUM(NEWID(), k.konaklamaId, eh.hizmetId)) % 3),
    DATEADD(DAY, ABS(CHECKSUM(NEWID(), k.konaklamaId)) % 5, k.gercekGirisTarihi)
FROM Konaklama k
JOIN Rezervasyon r ON k.rezervasyonId = r.rezervasyonId
JOIN oda o ON r.odaId = o.odaId
JOIN ekHizmet eh ON eh.Otelid = o.Otelid
WHERE k.konaklamaId > @c0
  AND (ABS(CHECKSUM(NEWID(), k.konaklamaId)) % 3) > 0
  AND (ABS(CHECKSUM(NEWID(), k.konaklamaId, eh.hizmetId)) % 5) < 3;

SELECT @cnt = ISNULL(MAX(konaklamaHizmetId), 0) - @ch0 FROM KonaklamaHizmeti;
PRINT 'KonaklamaHizmeti: ' + CAST(@cnt AS NVARCHAR(20));

-- Odemeler
INSERT INTO Odeme (konaklamaId, tutar, odemeTuru, tarih)
SELECT k.konaklamaId, CAST(ROUND(300 + RAND(CHECKSUM(NEWID(), k.konaklamaId)) * 3000, 2) AS FLOAT),
       CASE ABS(CHECKSUM(NEWID(), k.konaklamaId)) % 3 WHEN 0 THEN 'Nakit' WHEN 1 THEN 'Kart' ELSE 'Havale' END,
       DATEADD(DAY, ABS(CHECKSUM(NEWID(), k.konaklamaId)) % 2, k.gercekGirisTarihi)
FROM Konaklama k WHERE k.konaklamaId > @c0 AND (ABS(CHECKSUM(NEWID(), k.konaklamaId)) % 2) = 0;

INSERT INTO Odeme (konaklamaId, tutar, odemeTuru, tarih)
SELECT k.konaklamaId, CAST(ROUND(100 + RAND(CHECKSUM(NEWID(), k.konaklamaId, 2)) * 1000, 2) AS FLOAT),
       CASE ABS(CHECKSUM(NEWID(), k.konaklamaId, 2)) % 3 WHEN 0 THEN 'Nakit' WHEN 1 THEN 'Kart' ELSE 'Havale' END,
       DATEADD(DAY, 1 + ABS(CHECKSUM(NEWID(), k.konaklamaId, 2)) % 3, k.gercekGirisTarihi)
FROM Konaklama k WHERE k.konaklamaId > @c0 AND (ABS(CHECKSUM(NEWID(), k.konaklamaId)) % 2) = 1;

SELECT @cnt = ISNULL(MAX(odemeId), 0) - @od0 FROM Odeme;
PRINT 'Odemeler: ' + CAST(@cnt AS NVARCHAR(20));

-- Temizlik - Temp tablo ile 12 iterasyon
CREATE TABLE #Sayilar12 (n INT);
INSERT INTO #Sayilar12 VALUES (1),(2),(3),(4),(5),(6),(7),(8),(9),(10),(11),(12);

INSERT INTO temizlikKaydi (PersonelId, odaId, tarih, durum)
SELECT p.personelId, o.odaId,
       DATEADD(DAY, -ABS(CHECKSUM(NEWID(), o.odaId, n.n)) % 60, GETDATE()),
       CASE ABS(CHECKSUM(NEWID(), o.odaId, n.n)) % 3 WHEN 0 THEN 'Bekliyor' WHEN 1 THEN 'Yapiliyor' ELSE 'Tamamlandi' END
FROM oda o
JOIN Personel p ON p.Otelid = o.Otelid AND p.personelId > @p0
CROSS JOIN #Sayilar12 n
WHERE o.odaId > @d0 AND (ABS(CHECKSUM(NEWID(), o.odaId, n.n)) % 4) > 0;

DROP TABLE #Sayilar12;
SELECT @cnt = ISNULL(MAX(temizlikKaydiId), 0) - @tk0 FROM temizlikKaydi;
PRINT 'Temizlik: ' + CAST(@cnt AS NVARCHAR(20));

--------------------------------------------------------------------
-- COMMIT
--------------------------------------------------------------------
COMMIT TRANSACTION;

PRINT '';
PRINT '============================================================';
PRINT 'TAMAMLANDI';
PRINT '============================================================';

SELECT 'Otel' t, COUNT(*) c FROM Otel
UNION ALL SELECT 'odaTipi', COUNT(*) FROM odaTipi
UNION ALL SELECT 'oda', COUNT(*) FROM oda
UNION ALL SELECT 'sezonFiyati', COUNT(*) FROM sezonFiyati
UNION ALL SELECT 'Misafir', COUNT(*) FROM Misafir
UNION ALL SELECT 'Personel', COUNT(*) FROM Personel
UNION ALL SELECT 'kullanici', COUNT(*) FROM kullanici
UNION ALL SELECT 'ekHizmet', COUNT(*) FROM ekHizmet
UNION ALL SELECT 'Rezervasyon', COUNT(*) FROM Rezervasyon
UNION ALL SELECT 'Konaklama', COUNT(*) FROM Konaklama
UNION ALL SELECT 'KonaklamaHizmeti', COUNT(*) FROM KonaklamaHizmeti
UNION ALL SELECT 'Odeme', COUNT(*) FROM Odeme
UNION ALL SELECT 'temizlikKaydi', COUNT(*) FROM temizlikKaydi;

PRINT 'Rollback: Rollback_Large_Dataset.sql (orijinal: Otel=3, Misafir=60, Rez=210, Oda=24)';
GO
