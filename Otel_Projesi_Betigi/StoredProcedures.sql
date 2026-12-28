CREATE OR ALTER PROCEDURE dbo.bosOdaListeleme
    @girisTarihi  DATE,
    @cikisTarihi  DATE,
    @odaTipi      NVARCHAR(50) = NULL,
    @otelId       INT = NULL,
    @kisiSayisi   INT = 1
AS
BEGIN
    SET NOCOUNT ON;

    IF @girisTarihi IS NULL OR @cikisTarihi IS NULL OR @cikisTarihi <= @girisTarihi
        THROW 50010, N'Çıkış tarihi giriş tarihinden büyük olmalıdır.', 1;

    IF @kisiSayisi IS NULL OR @kisiSayisi <= 0
        THROW 50011, N'Kişi sayısı en az 1 olmalıdır.', 1;

    DECLARE @aktifOtelId INT = dbo.fn_aktif_personel_otel_id();
    IF @aktifOtelId IS NOT NULL
        SET @otelId = @aktifOtelId;

    SELECT
        ot_otel.Otelid,
        ot_otel.ad AS OtelAdi,
        ot_otel.sehir AS Sehir,
        o.odaId,
        o.odaNo,
        o.kat,
        o.durum AS MevcutDurum,
        ot.tipId,
        ot.tipAdi,
        ot.kapasite,
        ot.temelFiyat,
        DATEDIFF(DAY, @girisTarihi, @cikisTarihi) AS GeceSayisi,
        dbo.fn_oda_tutari(ot.tipId, @girisTarihi, @cikisTarihi) AS TahminiOdaTutari
    FROM dbo.oda o
    INNER JOIN dbo.Otel ot_otel ON ot_otel.Otelid = o.Otelid
    INNER JOIN dbo.odaTipi ot ON ot.tipId = o.odaTipiId
    WHERE o.durum <> 'bakimda'
      AND ot.kapasite >= @kisiSayisi
      AND (@otelId IS NULL OR o.Otelid = @otelId)
      AND (@odaTipi IS NULL OR ot.tipAdi = @odaTipi)
      AND NOT EXISTS (
          SELECT 1
          FROM dbo.Rezervasyon r
          WHERE r.odaId = o.odaId
            AND r.durum <> 'iptal'
            AND r.girisTarihi < @cikisTarihi
            AND r.cikisTarihi > @girisTarihi
      )
    ORDER BY ot_otel.Otelid, o.odaNo;
END;
GO

CREATE OR ALTER PROCEDURE dbo.KonaklamaTutarHesapla
    @konaklamaId  INT,
    @toplamTutar  DECIMAL(10, 2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @tipId INT;
    DECLARE @giris DATE;
    DECLARE @cikis DATE;
    DECLARE @odaTutari DECIMAL(10, 2) = 0;
    DECLARE @ekHizmetTutari DECIMAL(10, 2) = 0;
    DECLARE @odenenTutar DECIMAL(10, 2) = 0;

    SELECT
        @tipId = o.odaTipiId,
        @giris = r.girisTarihi,
        @cikis = r.cikisTarihi
    FROM dbo.Konaklama k
    INNER JOIN dbo.Rezervasyon r ON r.rezervasyonId = k.rezervasyonId
    INNER JOIN dbo.oda o ON o.odaId = r.odaId
    WHERE k.konaklamaId = @konaklamaId;

    IF @tipId IS NULL
        THROW 50012, N'Belirtilen konaklama kaydı bulunamadı.', 1;

    SET @odaTutari = dbo.fn_oda_tutari(@tipId, @giris, @cikis);

    SELECT @ekHizmetTutari = ISNULL(SUM(kh.adet * eh.hizmetFiyati), 0)
    FROM dbo.KonaklamaHizmeti kh
    INNER JOIN dbo.ekHizmet eh ON eh.hizmetId = kh.ekHizmetId
    WHERE kh.konaklamaId = @konaklamaId;

    SELECT @odenenTutar = ISNULL(SUM(od.tutar), 0)
    FROM dbo.Odeme od
    WHERE od.konaklamaId = @konaklamaId;

    SET @toplamTutar = @odaTutari + @ekHizmetTutari;

    SELECT
        @konaklamaId AS KonaklamaId,
        @odaTutari AS OdaTutari,
        @ekHizmetTutari AS EkHizmetTutari,
        @toplamTutar AS ToplamTutar,
        @odenenTutar AS OdenenTutar,
        CASE WHEN @toplamTutar - @odenenTutar > 0 THEN @toplamTutar - @odenenTutar ELSE 0 END AS KalanTutar;
END;
GO

CREATE OR ALTER PROCEDURE dbo.dolulukOraniVeGelirRaporu
    @baslangicTarih  DATE,
    @bitisTarih      DATE,
    @otelId          INT = NULL,
    @dolulukOrani    DECIMAL(5, 2) OUTPUT,
    @toplamGelir     DECIMAL(10, 2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    IF @baslangicTarih IS NULL OR @bitisTarih IS NULL OR @bitisTarih < @baslangicTarih
        THROW 50010, N'Geçersiz rapor tarih aralığı.', 1;

    DECLARE @aktifOtelId INT = dbo.fn_aktif_personel_otel_id();
    IF @aktifOtelId IS NOT NULL
        SET @otelId = @aktifOtelId;

    DECLARE @gunSayisi INT = DATEDIFF(DAY, @baslangicTarih, @bitisTarih) + 1;
    DECLARE @toplamOdaSayisi INT = 0;
    DECLARE @doluOdaGece INT = 0;
    DECLARE @bitisHaric DATE = DATEADD(DAY, 1, @bitisTarih);

    SELECT @toplamOdaSayisi = COUNT(*)
    FROM dbo.oda o
    WHERE (@otelId IS NULL OR o.Otelid = @otelId)
      AND o.durum <> 'bakimda';

    SELECT @doluOdaGece = ISNULL(SUM(
        DATEDIFF(
            DAY,
            CASE WHEN r.girisTarihi > @baslangicTarih THEN r.girisTarihi ELSE @baslangicTarih END,
            CASE WHEN r.cikisTarihi < @bitisHaric THEN r.cikisTarihi ELSE @bitisHaric END
        )
    ), 0)
    FROM dbo.Rezervasyon r
    INNER JOIN dbo.oda o ON o.odaId = r.odaId
    WHERE r.durum IN ('onayli', 'tamamlandi')
      AND (@otelId IS NULL OR o.Otelid = @otelId)
      AND r.girisTarihi < @bitisHaric
      AND r.cikisTarihi > @baslangicTarih;

    IF @toplamOdaSayisi > 0 AND @gunSayisi > 0
        SET @dolulukOrani = CAST((@doluOdaGece * 100.0) / (@toplamOdaSayisi * @gunSayisi) AS DECIMAL(5, 2));
    ELSE
        SET @dolulukOrani = 0;

    SELECT @toplamGelir = ISNULL(SUM(od.tutar), 0)
    FROM dbo.Odeme od
    INNER JOIN dbo.Konaklama k ON k.konaklamaId = od.konaklamaId
    INNER JOIN dbo.Rezervasyon r ON r.rezervasyonId = k.rezervasyonId
    INNER JOIN dbo.oda o ON o.odaId = r.odaId
    WHERE (@otelId IS NULL OR o.Otelid = @otelId)
      AND CAST(od.tarih AS DATE) BETWEEN @baslangicTarih AND @bitisTarih;

    SELECT
        @baslangicTarih AS BaslangicTarihi,
        @bitisTarih AS BitisTarihi,
        @otelId AS OtelId,
        @toplamOdaSayisi AS AktifOdaSayisi,
        @doluOdaGece AS DoluOdaGece,
        @dolulukOrani AS DolulukOraniYuzde,
        @toplamGelir AS ToplamGelir;
END;
GO
