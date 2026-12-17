USE veritabaniproje;
GO

/* ============================================================
   BENCHMARK SORGULARI - Gerçek veriye göre dinamik parametreler
   Her testten önce: DBCC DROPCLEANBUFFERS; DBCC FREEPROCCACHE;
   ============================================================ */

SET NOCOUNT ON;

-- Buffer temizle (her testten önce ÇALIŞTIR)
DBCC DROPCLEANBUFFERS;
DBCC FREEPROCCACHE;
GO

SET STATISTICS IO ON;
SET STATISTICS TIME ON;
GO

/* ----------------------------------------------------------
   TEST 1: Rezervasyon Çakışma Kontrolü (Trigger sorgusu)
   Gerçek odaId ve tarih aralığı kullan
   ---------------------------------------------------------- */
PRINT '=== TEST 1: Rezervasyon Çakışma Kontrolü ===';
DECLARE @testOdaId INT = (SELECT TOP 1 odaId FROM oda WHERE Otelid = (SELECT MIN(Otelid) FROM Otel));
DECLARE @testGiris DATE = (SELECT DATEADD(DAY, 100, MIN(girisTarihi)) FROM Rezervasyon);
DECLARE @testCikis DATE = DATEADD(DAY, 3, @testGiris);

PRINT 'Parametreler: odaId=' + CAST(@testOdaId AS NVARCHAR) + ', giris=' + CAST(@testGiris AS NVARCHAR) + ', cikis=' + CAST(@testCikis AS NVARCHAR);

SELECT * FROM Rezervasyon
WHERE odaId = @testOdaId
  AND durum IN ('Onaylandı','Aktif')
  AND girisTarihi < @testCikis
  AND cikisTarihi > @testGiris;
GO

/* ----------------------------------------------------------
   TEST 2: Bugün Ginen Misafirler - Gerçek tarih kullan
   ---------------------------------------------------------- */
PRINT '=== TEST 2: Bugün Ginen Misafirler ===';
DECLARE @bugunGiris DATE = (SELECT TOP 1 gercekGirisTarihi FROM Konaklama WHERE gercekGirisTarihi IS NOT NULL ORDER BY gercekGirisTarihi DESC);
PRINT 'Test tarihi: ' + CAST(@bugunGiris AS NVARCHAR);

SELECT * FROM Konaklama
WHERE gercekGirisTarihi = @bugunGiris;
GO

/* ----------------------------------------------------------
   TEST 3: Bugün Çıkan Misafirler
   ---------------------------------------------------------- */
PRINT '=== TEST 3: Bugün Çıkan Misafirler ===';
DECLARE @bugunCikis DATE = (SELECT TOP 1 gercekCikisTarihi FROM Konaklama WHERE gercekCikisTarihi IS NOT NULL ORDER BY gercekCikisTarihi DESC);
PRINT 'Test tarihi: ' + CAST(@bugunCikis AS NVARCHAR);

SELECT * FROM Konaklama
WHERE gercekCikisTarihi = @bugunCikis;
GO

/* ----------------------------------------------------------
   TEST 4: Misafir E-posta ile Arama (Var olan email)
   ---------------------------------------------------------- */
PRINT '=== TEST 4: Misafir E-posta Arama ===';
DECLARE @testEmail NVARCHAR(50) = (SELECT TOP 1 ePosta FROM Misafir);
PRINT 'Test email: ' + @testEmail;

SELECT * FROM Misafir WHERE ePosta = @testEmail;
GO

/* ----------------------------------------------------------
   TEST 5: Misafir TC ile Arama (Var olan TC)
   ---------------------------------------------------------- */
PRINT '=== TEST 5: Misafir TC Arama ===';
DECLARE @testTC NVARCHAR(11) = (SELECT TOP 1 TCpasaport FROM Misafir);
PRINT 'Test TC: ' + @testTC;

SELECT * FROM Misafir WHERE TCpasaport = @testTC;
GO

/* ----------------------------------------------------------
   TEST 6: Kullanıcı Adı ile Giriş (Var olan user)
   ---------------------------------------------------------- */
PRINT '=== TEST 6: Kullanıcı Giriş ===';
DECLARE @testUser NVARCHAR(20) = (SELECT TOP 1 kullaniciAd FROM kullanici);
PRINT 'Test user: ' + @testUser;

SELECT * FROM kullanici WHERE kullaniciAd = @testUser;
GO

/* ----------------------------------------------------------
   TEST 7: Otel Bazlı Boş Odalar (İlk otel)
   ---------------------------------------------------------- */
PRINT '=== TEST 7: Otel Bazlı Boş Odalar ===';
DECLARE @testOtelId INT = (SELECT MIN(Otelid) FROM Otel);
PRINT 'Test OtelId: ' + CAST(@testOtelId AS NVARCHAR);

SELECT o.* FROM oda o
WHERE o.Otelid = @testOtelId AND o.durum = 'Boş';
GO

/* ----------------------------------------------------------
   TEST 8: Oda Tipi Fiyat Sorgulama (İlk tip, geçerli tarih)
   ---------------------------------------------------------- */
PRINT '=== TEST 8: Oda Tipi Fiyat Sorgulama ===';
DECLARE @testTipId INT = (SELECT MIN(tipId) FROM odaTipi);
DECLARE @testTarih DATE = (SELECT DATEADD(DAY, 100, MIN(baslangicTarih)) FROM sezonFiyati);
PRINT 'Test tipId: ' + CAST(@testTipId AS NVARCHAR) + ', tarih: ' + CAST(@testTarih AS NVARCHAR);

SELECT * FROM sezonFiyati
WHERE tipId = @testTipId
  AND baslangicTarih <= @testTarih
  AND bitisTarih >= @testTarih;
GO

/* ----------------------------------------------------------
   TEST 9: Son Temizlik Tarihi (View: OdaDurumVeSonTemizlik)
   ---------------------------------------------------------- */
PRINT '=== TEST 9: Son Temizlik Tarihi (GROUP BY) ===';
SELECT o.odaNo, o.durum, MAX(t.tarih) AS enSonTemizlikTarihi
FROM oda o
LEFT JOIN temizlikKaydi t ON o.odaId = t.odaId
GROUP BY o.odaNo, o.durum;
GO

/* ----------------------------------------------------------
   TEST 10: Misafir Rezervasyon Geçmişi (İlk misafir)
   ---------------------------------------------------------- */
PRINT '=== TEST 10: Misafir Rezervasyon Geçmişi ===';
DECLARE @testMisafirId INT = (SELECT MIN(misafirId) FROM Misafir);
PRINT 'Test misafirId: ' + CAST(@testMisafirId AS NVARCHAR);

SELECT r.* FROM Rezervasyon r
WHERE r.misafirId = @testMisafirId
ORDER BY r.girisTarihi DESC;
GO

/* ----------------------------------------------------------
   TEST 11: Konaklama Detay + Ödeme (İlk konaklama)
   ---------------------------------------------------------- */
PRINT '=== TEST 11: Konaklama Detay + Ödeme ===';
DECLARE @testKonaklamaId INT = (SELECT MIN(konaklamaId) FROM Konaklama);
PRINT 'Test konaklamaId: ' + CAST(@testKonaklamaId AS NVARCHAR);

SELECT k.*, o.tutar, o.odemeTuru, o.tarih
FROM Konaklama k
LEFT JOIN Odeme o ON k.konaklamaId = o.konaklamaId
WHERE k.konaklamaId = @testKonaklamaId;
GO

/* ----------------------------------------------------------
   TEST 12: Personel Görevli Olduğu Otel Personeli (İlk otel)
   ---------------------------------------------------------- */
PRINT '=== TEST 12: Otel Personeli ===';
DECLARE @testOtelId2 INT = (SELECT MIN(Otelid) FROM Otel);
PRINT 'Test OtelId: ' + CAST(@testOtelId2 AS NVARCHAR);

SELECT p.* FROM Personel p WHERE p.Otelid = @testOtelId2;
GO

SET STATISTICS IO OFF;
SET STATISTICS TIME OFF;
GO

/* ============================================================
   SONUÇLARI OKUMA (Messages sekmesi):

   Table 'Rezervasyon'. Scan count 1, logical reads XXX, ...
   CPU time = YY ms, elapsed time = ZZ ms.

   EXCEL'E YAPIŞTIR:
   | Test | logical_reads | cpu_ms | elapsed_ms |
   |------|---------------|--------|------------|
   | Test 1 (İndeksiz) | 12500 | 45 | 52 |
   | Test 1 (İndeksli) | 8     | 0  | 1  |

   ÖNEMLİ: logical_reads = Bellekten okunan 8KB sayfa sayısı
   Azalması = Index çalışıyor demektir.
   ============================================================ */