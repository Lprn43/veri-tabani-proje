CREATE OR ALTER TRIGGER dbo.trgRezervasyonCakisma
ON dbo.Rezervasyon
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (SELECT 1 FROM inserted WHERE durum <> 'iptal')
        RETURN;

    IF EXISTS (
        SELECT 1
        FROM inserted i
        INNER JOIN dbo.Rezervasyon r WITH (UPDLOCK, HOLDLOCK)
            ON r.odaId = i.odaId
           AND r.rezervasyonId <> i.rezervasyonId
           AND r.durum <> 'iptal'
        WHERE i.durum <> 'iptal'
          AND i.girisTarihi < r.cikisTarihi
          AND i.cikisTarihi > r.girisTarihi
    )
    BEGIN
        THROW 50001, N'Seçilen oda belirtilen tarih aralığında başka bir rezervasyonla çakışmaktadır.', 1;
    END

    IF EXISTS (
        SELECT 1
        FROM inserted i1
        INNER JOIN inserted i2
            ON i1.odaId = i2.odaId
           AND i1.rezervasyonId < i2.rezervasyonId
        WHERE i1.durum <> 'iptal'
          AND i2.durum <> 'iptal'
          AND i1.girisTarihi < i2.cikisTarihi
          AND i1.cikisTarihi > i2.girisTarihi
    )
    BEGIN
        THROW 50001, N'Aynı işlemde aynı oda için çakışan tarihli rezervasyonlar gönderildi.', 1;
    END
END;
GO

CREATE OR ALTER TRIGGER dbo.trgRezervasyonKapasite
ON dbo.Rezervasyon
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM inserted i
        INNER JOIN dbo.oda o ON o.odaId = i.odaId
        INNER JOIN dbo.odaTipi ot ON ot.tipId = o.odaTipiId
        WHERE i.durum <> 'iptal'
          AND i.kisiSayisi > ot.kapasite
    )
    BEGIN
        THROW 50002, N'Rezervasyon kişi sayısı seçilen oda tipinin kapasitesini aşamaz.', 1;
    END
END;
GO

CREATE OR ALTER TRIGGER dbo.trgSezonFiyatiCakisma
ON dbo.sezonFiyati
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM inserted i
        INNER JOIN dbo.sezonFiyati sf WITH (UPDLOCK, HOLDLOCK)
            ON sf.tipId = i.tipId
           AND sf.fiyatId <> i.fiyatId
        WHERE i.baslangicTarih <= sf.bitisTarih
          AND i.bitisTarih >= sf.baslangicTarih
    )
    BEGIN
        THROW 50003, N'Aynı oda tipi için tarih aralığı kesişen başka bir sezon fiyatı zaten tanımlı.', 1;
    END
END;
GO

CREATE OR ALTER TRIGGER dbo.trgOdaDurumGuncelle
ON dbo.Konaklama
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE o
    SET o.durum = 'dolu'
    FROM dbo.oda o
    INNER JOIN dbo.Rezervasyon r ON r.odaId = o.odaId
    INNER JOIN inserted i ON i.rezervasyonId = r.rezervasyonId
    WHERE i.gercekCikisTarihi IS NULL;

    UPDATE o
    SET o.durum = 'temizlikte'
    FROM dbo.oda o
    INNER JOIN dbo.Rezervasyon r ON r.odaId = o.odaId
    INNER JOIN inserted i ON i.rezervasyonId = r.rezervasyonId
    WHERE i.gercekCikisTarihi IS NOT NULL;
END;
GO

CREATE OR ALTER TRIGGER dbo.trgTemizlikOdaDurum
ON dbo.temizlikKaydi
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE o
    SET o.durum = 'bos'
    FROM dbo.oda o
    INNER JOIN inserted i ON i.odaId = o.odaId
    WHERE i.durum = 'temizlendi'
      AND o.durum IN ('temizlikte', 'bakimda');

    UPDATE o
    SET o.durum = 'bakimda'
    FROM dbo.oda o
    INNER JOIN inserted i ON i.odaId = o.odaId
    WHERE i.durum = 'bakimda'
      AND o.durum <> 'dolu';
END;
GO

CREATE OR ALTER TRIGGER dbo.trgKonaklamaOtelTutarlilik
ON dbo.Konaklama
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM inserted i
        INNER JOIN dbo.Rezervasyon r ON r.rezervasyonId = i.rezervasyonId
        INNER JOIN dbo.oda o ON o.odaId = r.odaId
        INNER JOIN dbo.Personel p ON p.personelId = i.islemPersonelId
        WHERE o.Otelid <> p.Otelid
    )
    BEGIN
        THROW 50004, N'Konaklama işlemini yapan personel odanın bulunduğu otele ait değil.', 1;
    END
END;
GO

CREATE OR ALTER TRIGGER dbo.trgTemizlikOtelTutarlilik
ON dbo.temizlikKaydi
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM inserted i
        INNER JOIN dbo.oda o ON o.odaId = i.odaId
        INNER JOIN dbo.Personel p ON p.personelId = i.PersonelId
        WHERE o.Otelid <> p.Otelid
    )
    BEGIN
        THROW 50004, N'Temizlik kaydındaki personel odanın bulunduğu otele ait değil.', 1;
    END
END;
GO

CREATE OR ALTER TRIGGER dbo.trgKonaklamaHizmetiOtelTutarlilik
ON dbo.KonaklamaHizmeti
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM inserted i
        INNER JOIN dbo.Konaklama k ON k.konaklamaId = i.konaklamaId
        INNER JOIN dbo.Rezervasyon r ON r.rezervasyonId = k.rezervasyonId
        INNER JOIN dbo.oda o ON o.odaId = r.odaId
        INNER JOIN dbo.ekHizmet eh ON eh.hizmetId = i.ekHizmetId
        WHERE o.Otelid <> eh.Otelid
    )
    BEGIN
        THROW 50004, N'Eklenen hizmet odanın bulunduğu otele ait değil.', 1;
    END
END;
GO

CREATE OR ALTER TRIGGER dbo.trgLogRezervasyon
ON dbo.Rezervasyon
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @kulId INT = TRY_CAST(SESSION_CONTEXT(N'kullanici_id') AS INT);

    IF EXISTS (SELECT 1 FROM inserted) AND NOT EXISTS (SELECT 1 FROM deleted)
    BEGIN
        INSERT INTO dbo.islemLog (tabloAdi, kayitId, islemTuru, kullaniciId, eskiVeri, yeniVeri)
        SELECT 'Rezervasyon', i.rezervasyonId, 'INSERT', @kulId, NULL,
               (SELECT i.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)
        FROM inserted i;
    END
    ELSE IF EXISTS (SELECT 1 FROM deleted) AND NOT EXISTS (SELECT 1 FROM inserted)
    BEGIN
        INSERT INTO dbo.islemLog (tabloAdi, kayitId, islemTuru, kullaniciId, eskiVeri, yeniVeri)
        SELECT 'Rezervasyon', d.rezervasyonId, 'DELETE', @kulId,
               (SELECT d.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER), NULL
        FROM deleted d;
    END
    ELSE IF EXISTS (SELECT 1 FROM inserted) AND EXISTS (SELECT 1 FROM deleted)
    BEGIN
        INSERT INTO dbo.islemLog (tabloAdi, kayitId, islemTuru, kullaniciId, eskiVeri, yeniVeri)
        SELECT 'Rezervasyon', i.rezervasyonId, 'UPDATE', @kulId,
               (SELECT d.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER),
               (SELECT i.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)
        FROM inserted i
        INNER JOIN deleted d ON d.rezervasyonId = i.rezervasyonId
        WHERE (SELECT d.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER) <> (SELECT i.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER);
    END
END;
GO

CREATE OR ALTER TRIGGER dbo.trgLogOdeme
ON dbo.Odeme
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @kulId INT = TRY_CAST(SESSION_CONTEXT(N'kullanici_id') AS INT);

    IF EXISTS (SELECT 1 FROM inserted) AND NOT EXISTS (SELECT 1 FROM deleted)
    BEGIN
        INSERT INTO dbo.islemLog (tabloAdi, kayitId, islemTuru, kullaniciId, eskiVeri, yeniVeri)
        SELECT 'Odeme', i.odemeId, 'INSERT', @kulId, NULL,
               (SELECT i.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)
        FROM inserted i;
    END
    ELSE IF EXISTS (SELECT 1 FROM deleted) AND NOT EXISTS (SELECT 1 FROM inserted)
    BEGIN
        INSERT INTO dbo.islemLog (tabloAdi, kayitId, islemTuru, kullaniciId, eskiVeri, yeniVeri)
        SELECT 'Odeme', d.odemeId, 'DELETE', @kulId,
               (SELECT d.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER), NULL
        FROM deleted d;
    END
    ELSE IF EXISTS (SELECT 1 FROM inserted) AND EXISTS (SELECT 1 FROM deleted)
    BEGIN
        INSERT INTO dbo.islemLog (tabloAdi, kayitId, islemTuru, kullaniciId, eskiVeri, yeniVeri)
        SELECT 'Odeme', i.odemeId, 'UPDATE', @kulId,
               (SELECT d.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER),
               (SELECT i.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)
        FROM inserted i
        INNER JOIN deleted d ON d.odemeId = i.odemeId
        WHERE (SELECT d.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER) <> (SELECT i.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER);
    END
END;
GO

CREATE OR ALTER TRIGGER dbo.trgLogKonaklama
ON dbo.Konaklama
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @kulId INT = TRY_CAST(SESSION_CONTEXT(N'kullanici_id') AS INT);

    IF EXISTS (SELECT 1 FROM inserted) AND NOT EXISTS (SELECT 1 FROM deleted)
    BEGIN
        INSERT INTO dbo.islemLog (tabloAdi, kayitId, islemTuru, kullaniciId, eskiVeri, yeniVeri)
        SELECT 'Konaklama', i.konaklamaId, 'INSERT', @kulId, NULL,
               (SELECT i.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)
        FROM inserted i;
    END
    ELSE IF EXISTS (SELECT 1 FROM deleted) AND NOT EXISTS (SELECT 1 FROM inserted)
    BEGIN
        INSERT INTO dbo.islemLog (tabloAdi, kayitId, islemTuru, kullaniciId, eskiVeri, yeniVeri)
        SELECT 'Konaklama', d.konaklamaId, 'DELETE', @kulId,
               (SELECT d.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER), NULL
        FROM deleted d;
    END
    ELSE IF EXISTS (SELECT 1 FROM inserted) AND EXISTS (SELECT 1 FROM deleted)
    BEGIN
        INSERT INTO dbo.islemLog (tabloAdi, kayitId, islemTuru, kullaniciId, eskiVeri, yeniVeri)
        SELECT 'Konaklama', i.konaklamaId, 'UPDATE', @kulId,
               (SELECT d.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER),
               (SELECT i.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)
        FROM inserted i
        INNER JOIN deleted d ON d.konaklamaId = i.konaklamaId
        WHERE (SELECT d.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER) <> (SELECT i.* FOR JSON PATH, WITHOUT_ARRAY_WRAPPER);
    END
END;
GO
