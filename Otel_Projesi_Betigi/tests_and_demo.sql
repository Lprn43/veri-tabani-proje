USE veritabaniproje;
GO

SET NOCOUNT ON;

DECLARE @otel1 INT, @otel2 INT, @tip1 INT, @oda1 INT, @misafir1 INT, @pers1 INT, @pers2 INT, @rez1 INT, @kon1 INT;

PRINT '=== 1. YARDIMCI FONKSIYON TESTLERI ===';
IF dbo.fn_kimlik_no_gecerli('10000000146') <> 1 THROW 59001, 'Gecerli TC reddedildi', 1;
IF dbo.fn_kimlik_no_gecerli('12345678901') <> 0 THROW 59002, 'Gecersiz TC kabul edildi', 1;
IF dbo.fn_kimlik_no_gecerli('AB1234567') <> 1   THROW 59003, 'Gecerli pasaport reddedildi', 1;
PRINT 'OK: fn_kimlik_no_gecerli testleri gecti.';

INSERT INTO dbo.Otel (sehir, ad, yildizMiktari) VALUES (N'Ankara', N'Test Ankara Otel', 5);
SET @otel1 = SCOPE_IDENTITY();
INSERT INTO dbo.Otel (sehir, ad, yildizMiktari) VALUES (N'Izmir', N'Test Izmir Otel', 4);
SET @otel2 = SCOPE_IDENTITY();

INSERT INTO dbo.odaTipi (Otelid, tipAdi, kapasite, aciklama, temelFiyat)
VALUES (@otel1, N'Deluxe', 2, N'Test oda tipi', 2000.00);
SET @tip1 = SCOPE_IDENTITY();

INSERT INTO dbo.oda (Otelid, odaTipiId, odaNo, kat, durum)
VALUES (@otel1, @tip1, 999, 9, 'bos');
SET @oda1 = SCOPE_IDENTITY();

INSERT INTO dbo.Misafir (ad, soyad, TCpasaport, telNo, ePosta, dogumTarihi)
VALUES (N'Ali', N'Test', '90000000100', '05551112233', 'ali.test.demo@example.com', '1995-01-01');
SET @misafir1 = SCOPE_IDENTITY();

INSERT INTO dbo.Personel (Otelid, ad, soyAd, gorev, iseGiris)
VALUES (@otel1, N'Ayse', N'Resepsiyon', 'resepsiyon', '2024-01-01');
SET @pers1 = SCOPE_IDENTITY();

INSERT INTO dbo.Personel (Otelid, ad, soyAd, gorev, iseGiris)
VALUES (@otel2, N'Mehmet', N'DigerOtel', 'resepsiyon', '2024-01-01');
SET @pers2 = SCOPE_IDENTITY();

PRINT '=== 2. SEZON FIYATI CAKISMA TESTI ===';
INSERT INTO dbo.sezonFiyati (tipId, sezonAdi, baslangicTarih, bitisTarih, gecelikFiyat)
VALUES (@tip1, N'Test Yaz', '2026-07-01', '2026-07-10', 3000.00);

BEGIN TRY
    INSERT INTO dbo.sezonFiyati (tipId, sezonAdi, baslangicTarih, bitisTarih, gecelikFiyat)
    VALUES (@tip1, N'Test Cakisan', '2026-07-05', '2026-07-15', 3200.00);
    THROW 59004, 'Sezon cakismasi engellenmedi!', 1;
END TRY
BEGIN CATCH
    IF ERROR_NUMBER() <> 50003 THROW;
    PRINT 'OK: Sezon fiyati cakismasi engellendi.';
END CATCH;

PRINT '=== 3. REZERVASYON KAPASITE VE CAKISMA TESTI ===';
BEGIN TRY
    INSERT INTO dbo.Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, kisiSayisi, durum)
    VALUES (@misafir1, @oda1, '2026-07-01', '2026-07-03', 4, 'onayli');
    THROW 59005, 'Kapasite asimi engellenmedi!', 1;
END TRY
BEGIN CATCH
    IF ERROR_NUMBER() <> 50002 THROW;
    PRINT 'OK: Kapasite asimi engellendi.';
END CATCH;

INSERT INTO dbo.Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, kisiSayisi, durum)
VALUES (@misafir1, @oda1, '2026-07-01', '2026-07-04', 2, 'onayli');
SET @rez1 = SCOPE_IDENTITY();

BEGIN TRY
    INSERT INTO dbo.Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, kisiSayisi, durum)
    VALUES (@misafir1, @oda1, '2026-07-02', '2026-07-05', 1, 'onayli');
    THROW 59006, 'Cakisan rezervasyon engellenmedi!', 1;
END TRY
BEGIN CATCH
    IF ERROR_NUMBER() <> 50001 THROW;
    PRINT 'OK: Cakisan rezervasyon engellendi.';
END CATCH;

PRINT '=== 4. COKLU OTEL TUTARLILIK TESTI ===';
BEGIN TRY
    INSERT INTO dbo.Konaklama (rezervasyonId, islemPersonelId)
    VALUES (@rez1, @pers2);
    THROW 59007, 'Coklu otel personel tutarsizligi engellenmedi!', 1;
END TRY
BEGIN CATCH
    IF ERROR_NUMBER() <> 50004 THROW;
    PRINT 'OK: Coklu otel tutarsizligi engellendi.';
END CATCH;

PRINT '=== 5. CHECK-IN -> CHECK-OUT (ROLLBACK & BASARILI) -> TEMIZLIK DONGUSU ===';
INSERT INTO dbo.Konaklama (rezervasyonId, islemPersonelId) VALUES (@rez1, @pers1);
SET @kon1 = SCOPE_IDENTITY();

IF (SELECT durum FROM dbo.oda WHERE odaId = @oda1) <> 'dolu'
    THROW 59008, 'Check-in sonrasi oda dolu olmadi!', 1;
PRINT 'OK: Check-in sonrasi oda durumu dolu yapildi.';

BEGIN TRY
    EXEC dbo.CheckOutYap @konaklamaId = @kon1, @odemeTuru = 'kripto';
    THROW 59009, 'Gecersiz odeme turu ROLLBACK yapmadi!', 1;
END TRY
BEGIN CATCH
    PRINT 'OK: Basarisiz Check-Out ROLLBACK ile geri alindi.';
END CATCH;

IF (SELECT gercekCikisTarihi FROM dbo.Konaklama WHERE konaklamaId = @kon1) IS NOT NULL
    THROW 59010, 'ROLLBACK sonrasi gercekCikisTarihi NULL kalmaliydi!', 1;

EXEC dbo.CheckOutYap @konaklamaId = @kon1, @odemeTuru = 'kart';
IF (SELECT durum FROM dbo.oda WHERE odaId = @oda1) <> 'temizlikte'
    THROW 59011, 'Check-out sonrasi oda temizlikte olmadi!', 1;
PRINT 'OK: Basarili Check-Out sonrasi oda durumu temizlikte yapildi.';

INSERT INTO dbo.temizlikKaydi (PersonelId, odaId, durum) VALUES (@pers1, @oda1, 'temizlendi');
IF (SELECT durum FROM dbo.oda WHERE odaId = @oda1) <> 'bos'
    THROW 59012, 'Temizlik sonrasi oda bos olmadi!', 1;
PRINT 'OK: Temizlik sonrasi oda durumu bos yapildi.';

-- Gecici test kayitlarini temizle
DELETE FROM dbo.temizlikKaydi WHERE odaId = @oda1;
DELETE FROM dbo.Odeme WHERE konaklamaId = @kon1;
DELETE FROM dbo.Konaklama WHERE konaklamaId = @kon1;
DELETE FROM dbo.Rezervasyon WHERE rezervasyonId = @rez1;
DELETE FROM dbo.islemLog WHERE (tabloAdi = 'Rezervasyon' AND kayitId = @rez1)
                            OR (tabloAdi = 'Konaklama' AND kayitId = @kon1);
DELETE FROM dbo.sezonFiyati WHERE tipId = @tip1;
DELETE FROM dbo.oda WHERE odaId = @oda1;
DELETE FROM dbo.odaTipi WHERE tipId = @tip1;
DELETE FROM dbo.Personel WHERE personelId IN (@pers1, @pers2);
DELETE FROM dbo.Misafir WHERE misafirId = @misafir1;
DELETE FROM dbo.Otel WHERE Otelid IN (@otel1, @otel2);

PRINT '=== TUM TESTLER BASARIYLA GECTI ===';
GO
