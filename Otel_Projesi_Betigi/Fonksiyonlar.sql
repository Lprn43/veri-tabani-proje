CREATE OR ALTER FUNCTION dbo.fn_oda_tutari (
    @tipId INT,
    @giris DATE,
    @cikis DATE
)
RETURNS DECIMAL(10, 2)
AS
BEGIN
    DECLARE @toplam DECIMAL(10, 2) = 0;
    DECLARE @temelFiyat DECIMAL(10, 2);
    DECLARE @gun DATE = @giris;
    DECLARE @gunlukFiyat DECIMAL(10, 2);

    IF @giris IS NULL OR @cikis IS NULL OR @cikis <= @giris
        RETURN 0;

    SELECT @temelFiyat = temelFiyat
    FROM odaTipi
    WHERE tipId = @tipId;

    IF @temelFiyat IS NULL
        RETURN 0;

    WHILE @gun < @cikis
    BEGIN
        SET @gunlukFiyat = NULL;

        SELECT TOP 1 @gunlukFiyat = sf.gecelikFiyat
        FROM sezonFiyati sf
        WHERE sf.tipId = @tipId
          AND @gun BETWEEN sf.baslangicTarih AND sf.bitisTarih
        ORDER BY sf.fiyatId DESC;

        SET @toplam = @toplam + ISNULL(@gunlukFiyat, @temelFiyat);
        SET @gun = DATEADD(DAY, 1, @gun);
    END

    RETURN @toplam;
END;
GO

CREATE OR ALTER FUNCTION dbo.fn_kimlik_no_gecerli (
    @deger VARCHAR(20)
)
RETURNS BIT
AS
BEGIN
    IF @deger IS NULL OR LEN(LTRIM(RTRIM(@deger))) < 6
        RETURN 0;

    SET @deger = LTRIM(RTRIM(@deger));

    IF @deger NOT LIKE '%[^0-9]%'
    BEGIN
        IF LEN(@deger) <> 11 OR LEFT(@deger, 1) = '0'
            RETURN 0;

        DECLARE @d1 INT = CAST(SUBSTRING(@deger, 1, 1) AS INT);
        DECLARE @d2 INT = CAST(SUBSTRING(@deger, 2, 1) AS INT);
        DECLARE @d3 INT = CAST(SUBSTRING(@deger, 3, 1) AS INT);
        DECLARE @d4 INT = CAST(SUBSTRING(@deger, 4, 1) AS INT);
        DECLARE @d5 INT = CAST(SUBSTRING(@deger, 5, 1) AS INT);
        DECLARE @d6 INT = CAST(SUBSTRING(@deger, 6, 1) AS INT);
        DECLARE @d7 INT = CAST(SUBSTRING(@deger, 7, 1) AS INT);
        DECLARE @d8 INT = CAST(SUBSTRING(@deger, 8, 1) AS INT);
        DECLARE @d9 INT = CAST(SUBSTRING(@deger, 9, 1) AS INT);
        DECLARE @d10 INT = CAST(SUBSTRING(@deger, 10, 1) AS INT);
        DECLARE @d11 INT = CAST(SUBSTRING(@deger, 11, 1) AS INT);

        DECLARE @tek INT = @d1 + @d3 + @d5 + @d7 + @d9;
        DECLARE @cift INT = @d2 + @d4 + @d6 + @d8;
        DECLARE @kontrol10 INT = ((@tek * 7) - @cift) % 10;
        IF @kontrol10 < 0 SET @kontrol10 = @kontrol10 + 10;

        IF @kontrol10 <> @d10
            RETURN 0;

        DECLARE @kontrol11 INT = (@tek + @cift + @d10) % 10;
        IF @kontrol11 <> @d11
            RETURN 0;

        RETURN 1;
    END

    IF LEN(@deger) BETWEEN 6 AND 20 AND @deger NOT LIKE '%[^A-Za-z0-9]%'
        RETURN 1;

    RETURN 0;
END;
GO

CREATE OR ALTER FUNCTION dbo.fn_aktif_personel_otel_id ()
RETURNS INT
AS
BEGIN
    DECLARE @kulId INT = TRY_CAST(SESSION_CONTEXT(N'kullanici_id') AS INT);
    IF @kulId IS NULL
        RETURN NULL;

    DECLARE @otelId INT;
    SELECT @otelId = p.Otelid
    FROM dbo.kullanici k
    INNER JOIN dbo.Personel p ON p.personelId = k.personelId
    WHERE k.kulId = @kulId;

    RETURN @otelId;
END;
GO
