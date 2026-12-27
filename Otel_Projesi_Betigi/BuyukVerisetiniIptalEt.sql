USE veritabaniproje;
GO

/* ============================================================
   ROLLBACK: Generate_Large_Dataset.sql ile eklenen TÜM veriyi siler
   Orijinal veri (ilk 3 otel, 60 misafir, 210 rezervasyon, 24 oda) KORUNUR

   KULLANIM:
   1. Generate script'i çalıştırın
   2. Sonundaki "=== ROLLBACK İÇİN SAKLA ===" çıktısını kopyalayın
   3. Bu scriptin 40-55. satırındaki DECLARE bloğunu güncelleyin
   4. Bu scripti çalıştırın
   ============================================================ */

SET NOCOUNT ON;

PRINT '=== ROLLBACK BAŞLIYOR - Sadece yeni eklenen veriler silinecek ===';

/* ============================================================
   BURAYA Generate script'in sonundaki "=== ROLLBACK İÇİN SAKLA ==="
   çıktısındaki MaxId değerlerini YAPIŞTIRIN:

   Örnek format:
   Tablo              MaxId
   -----------------  -----
   Otel               10
   odaTipi            57
   oda                424
   sezonFiyati        171
   Misafir            10060
   Personel           62
   kullanici          5032
   ekHizmet           47
   Rezervasyon        50210
   Konaklama          35150
   KonaklamaHizmeti   105000
   Odeme              52500
   temizlikKaydi      4800

   Bu değerleri alıp aşağıdaki @max... değişkenlerine yazın:
   @maxOtelId = (Otel'in MaxId) - (Eklenen Otel sayısı) = 10 - 7 = 3
   VEYA direkt Generate öncesindeki değerleri yazın (3, 12, 24, 36, 60, 12, 32, 12, 210, 150, 0, 0, 0)
   ============================================================ */

-- ORİJİNAL VERİNİN MAX ID'LERİ (Generate öncesi) - BUNLARI DEĞİŞTİRMEYİN:
DECLARE @maxOtelId INT = 3;
DECLARE @maxOdaTipiId INT = 12;
DECLARE @maxOdaId INT = 24;
DECLARE @maxSezonFiyatId INT = 36;
DECLARE @maxMisafirId INT = 60;
DECLARE @maxPersonelId INT = 12;
DECLARE @maxKullaniciId INT = 32;
DECLARE @maxEkHizmetId INT = 12;
DECLARE @maxRezervasyonId INT = 210;
DECLARE @maxKonaklamaId INT = 150;       -- Generate öncesi konaklama sayısı (yaklaşık)
DECLARE @maxKonaklamaHizmetId INT = 0;
DECLARE @maxOdemeId INT = 0;
DECLARE @maxTemizlikKaydiId INT = 0;

PRINT 'Silinecek ID aralıkları (Yeni ID > Bu Değerler):';
PRINT 'Otel: > ' + CAST(@maxOtelId AS NVARCHAR);
PRINT 'Misafir: > ' + CAST(@maxMisafirId AS NVARCHAR);
PRINT 'Rezervasyon: > ' + CAST(@maxRezervasyonId AS NVARCHAR);
PRINT 'Konaklama: > ' + CAST(@maxKonaklamaId AS NVARCHAR);
PRINT '';

PRINT '=== SİLME İŞLEMLERİ (FK sırasına göre: Child → Parent) ===';

/* 1. Temizlik kayıtları */
DELETE FROM temizlikKaydi WHERE temizlikKaydiId > @maxTemizlikKaydiId;
PRINT 'temizlikKaydi silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 2. Ödemeler */
DELETE FROM Odeme WHERE odemeId > @maxOdemeId;
PRINT 'Odeme silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 3. Konaklama Hizmetleri */
DELETE FROM KonaklamaHizmeti WHERE konaklamaHizmetId > @maxKonaklamaHizmetId;
PRINT 'KonaklamaHizmeti silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 4. Konaklamalar */
DELETE FROM Konaklama WHERE konaklamaId > @maxKonaklamaId;
PRINT 'Konaklama silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 5. Rezervasyonlar */
DELETE FROM Rezervasyon WHERE rezervasyonId > @maxRezervasyonId;
PRINT 'Rezervasyon silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 6. Kullanıcılar */
DELETE FROM kullanici WHERE kulId > @maxKullaniciId;
PRINT 'kullanici silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 7. Personel */
DELETE FROM Personel WHERE personelId > @maxPersonelId;
PRINT 'Personel silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 8. Misafirler */
DELETE FROM Misafir WHERE misafirId > @maxMisafirId;
PRINT 'Misafir silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 9. Ek Hizmetler */
DELETE FROM ekHizmet WHERE hizmetId > @maxEkHizmetId;
PRINT 'ekHizmet silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 10. Sezon Fiyatları */
DELETE FROM sezonFiyati WHERE fiyatId > @maxSezonFiyatId;
PRINT 'sezonFiyati silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 11. Odalar */
DELETE FROM oda WHERE odaId > @maxOdaId;
PRINT 'oda silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 12. Oda Tipleri */
DELETE FROM odaTipi WHERE tipId > @maxOdaTipiId;
PRINT 'odaTipi silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

/* 13. Oteller */
DELETE FROM Otel WHERE Otelid > @maxOtelId;
PRINT 'Otel silindi: ' + CAST(@@ROWCOUNT AS NVARCHAR) + ' satır';

PRINT '';
PRINT '=== DOĞRULAMA: Orijinal veriler korundu mu? ===';

SELECT 'Otel' AS Tablo, COUNT(*) AS Sayi FROM Otel WHERE Otelid <= @maxOtelId
UNION ALL SELECT 'odaTipi', COUNT(*) FROM odaTipi WHERE tipId <= @maxOdaTipiId
UNION ALL SELECT 'oda', COUNT(*) FROM oda WHERE odaId <= @maxOdaId
UNION ALL SELECT 'sezonFiyati', COUNT(*) FROM sezonFiyati WHERE fiyatId <= @maxSezonFiyatId
UNION ALL SELECT 'Misafir', COUNT(*) FROM Misafir WHERE misafirId <= @maxMisafirId
UNION ALL SELECT 'Personel', COUNT(*) FROM Personel WHERE personelId <= @maxPersonelId
UNION ALL SELECT 'kullanici', COUNT(*) FROM kullanici WHERE kulId <= @maxKullaniciId
UNION ALL SELECT 'ekHizmet', COUNT(*) FROM ekHizmet WHERE hizmetId <= @maxEkHizmetId
UNION ALL SELECT 'Rezervasyon', COUNT(*) FROM Rezervasyon WHERE rezervasyonId <= @maxRezervasyonId
UNION ALL SELECT 'Konaklama', COUNT(*) FROM Konaklama WHERE konaklamaId <= @maxKonaklamaId
UNION ALL SELECT 'KonaklamaHizmeti', COUNT(*) FROM KonaklamaHizmeti WHERE konaklamaHizmetId <= @maxKonaklamaHizmetId
UNION ALL SELECT 'Odeme', COUNT(*) FROM Odeme WHERE odemeId <= @maxOdemeId
UNION ALL SELECT 'temizlikKaydi', COUNT(*) FROM temizlikKaydi WHERE temizlikKaydiId <= @maxTemizlikKaydiId;

PRINT '';
PRINT '=== ROLLBACK TAMAMLANDI ===';
/*
BEKLENEN SONUÇ (Orijinal veri):
Otel: 3, odaTipi: 12, oda: 24, sezonFiyati: 36, Misafir: 60,
Personel: 12, kullanici: 32, ekHizmet: 12, Rezervasyon: 210,
Konaklama: ~150, KonaklamaHizmeti: ~450, Odeme: ~300, temizlikKaydi: ~200
*/
GO