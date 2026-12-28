CREATE OR ALTER PROCEDURE dbo.CheckOutYap
    @konaklamaId  INT,
    @odemeTuru    VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    BEGIN TRY
        BEGIN TRANSACTION;

        DECLARE @rezervasyonId INT;
        DECLARE @gercekCikis DATETIME2;
        DECLARE @odaOtelId INT;
        DECLARE @aktifOtelId INT = dbo.fn_aktif_personel_otel_id();
        DECLARE @toplamTutar DECIMAL(10, 2) = 0;
        DECLARE @odenenTutar DECIMAL(10, 2) = 0;
        DECLARE @kalanTutar DECIMAL(10, 2) = 0;

        SELECT
            @rezervasyonId = k.rezervasyonId,
            @gercekCikis = k.gercekCikisTarihi,
            @odaOtelId = o.Otelid
        FROM dbo.Konaklama k WITH (UPDLOCK, ROWLOCK)
        INNER JOIN dbo.Rezervasyon r ON r.rezervasyonId = k.rezervasyonId
        INNER JOIN dbo.oda o ON o.odaId = r.odaId
        WHERE k.konaklamaId = @konaklamaId;

        IF @rezervasyonId IS NULL
            THROW 50012, N'Check-out yapılacak konaklama kaydı bulunamadı.', 1;

        IF @aktifOtelId IS NOT NULL AND @odaOtelId <> @aktifOtelId
            THROW 50004, N'Sadece görevli olduğunuz otele ait konaklamalarda check-out yapabilirsiniz.', 1;

        IF @gercekCikis IS NOT NULL
            THROW 50013, N'Bu konaklama için check-out işlemi zaten tamamlanmış.', 1;

        EXEC dbo.KonaklamaTutarHesapla
            @konaklamaId = @konaklamaId,
            @toplamTutar = @toplamTutar OUTPUT;

        SELECT @odenenTutar = ISNULL(SUM(tutar), 0)
        FROM dbo.Odeme
        WHERE konaklamaId = @konaklamaId;

        SET @kalanTutar = CASE WHEN @toplamTutar - @odenenTutar > 0 THEN @toplamTutar - @odenenTutar ELSE 0 END;

        UPDATE dbo.Konaklama
        SET gercekCikisTarihi = SYSDATETIME()
        WHERE konaklamaId = @konaklamaId;

        UPDATE dbo.Rezervasyon
        SET durum = 'tamamlandi'
        WHERE rezervasyonId = @rezervasyonId;

        IF @kalanTutar > 0
        BEGIN
            INSERT INTO dbo.Odeme (konaklamaId, tutar, odemeTuru, tarih)
            VALUES (@konaklamaId, @kalanTutar, @odemeTuru, SYSDATETIME());
        END

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO
