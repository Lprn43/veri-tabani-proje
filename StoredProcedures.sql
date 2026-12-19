--verilen tarih aralığı ve oda tipi için boş odaları listeleyen prosedür

go

CREATE PROCEDURE bosOdaListeleme
    @odaTipi int,
    @otelId int,
    @baslangicTarihi date,
    @bitisTarihi date
AS
BEGIN

    SELECT *
    FROM oda
    JOIN odaTipi ON oda.odaTipiId = odaTipi.tipId

    WHERE odaTipi.tipId = @odaTipi
      AND oda.Otelid = @otelId
    AND oda.durum = 'Boş'

      AND NOT EXISTS (
          SELECT 1
          FROM Rezervasyon
          WHERE Rezervasyon.odaId = oda.odaId
            AND @baslangicTarihi < Rezervasyon.cikisTarihi
            AND @bitisTarihi > Rezervasyon.girisTarihi
      );

END;


-- Bir konaklamanın toplam tutarını (sezon fiyatları + ek hizmetler) hesaplayan prosedür
GO
CREATE PROCEDURE KonaklamaTutarHesapla
    @konaklamaId INT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @rezervasyonId INT;
    DECLARE @odaId INT;
    DECLARE @tipId INT;
    DECLARE @girisTarihi DATE;
    DECLARE @cikisTarihi DATE;
    DECLARE @geceSayisi INT;
    DECLARE @toplamTutar DECIMAL(18,2);
    DECLARE @sezonFiyat DECIMAL(18,2);
    DECLARE @hizmetToplam DECIMAL(18,2);
    DECLARE @sayac DATE;

    -- konaklama bilgilerini gecici tabloya al
    SELECT
        Konaklama.rezervasyonId,
        Rezervasyon.odaId,
        OdaTipi.tipId,
        ISNULL(Konaklama.GercekGirisTarihi, Rezervasyon.GirisTarihi) AS GirisTarihi,
        ISNULL(Konaklama.GercekCikisTarihi, Rezervasyon.CikisTarihi) AS CikisTarihi
    INTO #Bilgi
    FROM Konaklama
    INNER JOIN Rezervasyon ON Konaklama.RezervasyonId = Rezervasyon.RezervasyonId
    INNER JOIN Oda ON Rezervasyon.OdaId = Oda.OdaId
    INNER JOIN OdaTipi ON Oda.Otelid = OdaTipi.Otelid
    WHERE Konaklama.KonaklamaId = @konaklamaId;

    -- Konaklama yoksa cık
    IF NOT EXISTS (SELECT 1 FROM #Bilgi)
    BEGIN
        PRINT 'Konaklama bulunamadi';
        RETURN;
    END

    -- geçici tablodan degiskenlere ata
    SELECT
        @rezervasyonId = RezervasyonId,
        @odaId = OdaId,
        @tipId = TipId,
        @girisTarihi = GirisTarihi,
        @cikisTarihi = CikisTarihi
    FROM #Bilgi;

    SET @geceSayisi = DATEDIFF(DAY, @girisTarihi, @cikisTarihi);
    SET @toplamTutar = 0;
    SET @sayac = @girisTarihi;

    -- her gece icin sezon fiyatini bul ve topla
    WHILE @sayac < @cikisTarihi
    BEGIN
        SELECT @sezonFiyat = ISNULL(sf.GecelikFiyat, ot.TemelFiyat)
        FROM SezonFiyati sf
        RIGHT JOIN OdaTipi ot ON ot.TipId = @tipId
        WHERE sf.TipId = @tipId
          AND @sayac >= sf.BaslangicTarih
          AND @sayac < sf.BitisTarih;

        SET @toplamTutar = @toplamTutar + @sezonFiyat;
        SET @sayac = DATEADD(DAY, 1, @sayac);
    END

    -- ek hizmetleri topla
    SELECT @hizmetToplam = ISNULL(SUM(kh.Adet * eh.HizmetFiyati), 0)
    FROM KonaklamaHizmeti kh
    INNER JOIN EkHizmet eh ON kh.EkHizmetId = eh.HizmetId
    WHERE kh.KonaklamaId = @konaklamaId;

    SET @toplamTutar = @toplamTutar + @hizmetToplam;

    -- sonucu göster
    SELECT
        @konaklamaId AS KonaklamaId,
        @geceSayisi AS GeceSayisi,
        @toplamTutar - @hizmetToplam AS KonaklamaTutari,
        @hizmetToplam AS EkHizmetTutari,
        @toplamTutar AS GenelToplam;

    DROP TABLE #Bilgi;
END;



GO
CREATE PROCEDURE dolulukOraniVeGelirRaporu
    @dolulukOran decimal(5,2) OUTPUT,
    @doluOda int OUTPUT,
    @toplamOda int OUTPUT,
    @otelId int,
    @baslangicTarih date,
    @bitisTarih date,
    @toplamGelir decimal(18,2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    -- Doluluk oranı (anlık durum)
    SELECT @doluOda = COUNT(*)
    FROM oda 
    WHERE oda.Otelid = @otelId AND oda.durum = 'Dolu';

    SELECT @toplamOda = COUNT(*)
    FROM oda 
    WHERE oda.Otelid = @otelId;

    SET @dolulukOran = CASE 
                           WHEN @toplamOda = 0 THEN 0 
                           ELSE CAST(@doluOda AS DECIMAL(5,2)) / @toplamOda * 100 
                       END;

    -- Gelir: Ödemeler + Ek Hizmetler (girilen tarih aralığında)
    SELECT @toplamGelir = ISNULL(odemeToplam, 0) + ISNULL(hizmetToplam, 0)
    FROM (
        SELECT ISNULL(SUM(Odeme.tutar), 0) AS odemeToplam
        FROM Odeme
        INNER JOIN Konaklama ON Odeme.konaklamaId = Konaklama.konaklamaId
        INNER JOIN Rezervasyon ON Konaklama.rezervasyonId = Rezervasyon.rezervasyonId
        INNER JOIN oda ON Rezervasyon.odaId = oda.odaId
        WHERE oda.Otelid = @otelId
          AND Odeme.tarih >= @baslangicTarih 
          AND Odeme.tarih <= @bitisTarih
    ) OdemeAltSorgu
    CROSS JOIN (
        SELECT ISNULL(SUM(KonaklamaHizmeti.adet * ekHizmet.hizmetFiyati), 0) AS hizmetToplam
        FROM KonaklamaHizmeti
        INNER JOIN Konaklama ON KonaklamaHizmeti.konaklamaId = Konaklama.konaklamaId
        INNER JOIN Rezervasyon ON Konaklama.rezervasyonId = Rezervasyon.rezervasyonId
        INNER JOIN oda ON Rezervasyon.odaId = oda.odaId
        INNER JOIN ekHizmet ON KonaklamaHizmeti.ekHizmetId = ekHizmet.hizmetId
        WHERE oda.Otelid = @otelId
          AND KonaklamaHizmeti.tarih >= @baslangicTarih 
          AND KonaklamaHizmeti.tarih <= @bitisTarih
    ) HizmetAltSorgu;
END;
GO


