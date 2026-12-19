--cakisma engelleme triggeri
drop trigger if exists trgRezervasyonCakisma;
go
create trigger trgRezervasyonCakisma
on Rezervasyon
instead of insert,update
as begin
SET NOCOUNT ON;--kullaniciya satir etkilenme mesajlarinin gitmesini engeller
--cakisma varmi?
if exists(
select 1
from Rezervasyon
join inserted on Rezervasyon.odaId = inserted.odaId
where Rezervasyon.durum In('Onaylandı','Aktif')
and inserted.girisTarihi<Rezervasyon.cikisTarihi
and inserted.cikisTarihi>Rezervasyon.girisTarihi)
begin
     throw 50001,'Bu oda seçilen tarihlerde zaten dolu',1;
     return;
end

   INSERT INTO Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, durum, olusturmaTarihi)
    SELECT misafirId, odaId, girisTarihi, cikisTarihi, durum, olusturmaTarihi
    FROM inserted;
END;
go

--check in yapılınca oda durumunu dolu check out yapılınca oda durumunu temizlikte yapan trigger(1 tane var böylece çakışma olamz)
DROP TRIGGER IF EXISTS trgOdaDurumGuncelle;
GO

CREATE TRIGGER trgOdaDurumGuncelle
ON Konaklama
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    --check in durumu

    IF UPDATE(gercekGirisTarihi)
    BEGIN
        UPDATE o
        SET o.durum = 'Dolu'
        FROM Oda o
        JOIN Rezervasyon r ON o.odaId = r.odaId
        JOIN inserted i ON r.rezervasyonId = i.rezervasyonId
        WHERE i.gercekGirisTarihi IS NOT NULL
          AND o.durum <> 'Dolu';
    END
    --check out durumu

    IF UPDATE(gercekCikisTarihi)
    BEGIN
        UPDATE o
        SET o.durum = 'Temizlikte'
        FROM Oda o
        JOIN Rezervasyon r ON o.odaId = r.odaId
        JOIN inserted i ON r.rezervasyonId = i.rezervasyonId
        JOIN deleted d ON i.konaklamaId = d.konaklamaId   -- eski degerle karsilastir
        WHERE i.gercekCikisTarihi IS NOT NULL
          AND (d.gercekCikisTarihi IS NULL OR d.gercekCikisTarihi <> i.gercekCikisTarihi)
          AND o.durum <> 'Temizlikte';
    END
END;
GO





--log tutma triggerlari her tablo için ayrı yazilmasi lazım
DROP TRIGGER IF EXISTS otelLog;
GO
create trigger otelLog
on Otel
after
insert , update , delete 
as
begin
INSERT INTO islemLog (tabloAdi, kayitId)
SELECT 'Otel', COALESCE(inserted.Otelid, deleted.Otelid)
FROM inserted
FULL JOIN deleted ON inserted.Otelid = deleted.Otelid;
end;
GO

DROP TRIGGER IF EXISTS odaLog;
GO
create trigger odaLog
on oda
after
insert , update , delete 
as
begin
INSERT INTO islemLog (tabloAdi, kayitId)
SELECT 'oda', COALESCE(inserted.odaId, deleted.odaId)
FROM inserted
FULL JOIN deleted ON inserted.odaId = deleted.odaId;
end;
GO

DROP TRIGGER IF EXISTS trg_odaTipi_Log;
GO
CREATE TRIGGER trg_odaTipi_Log
ON odaTipi
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO islemLog (tabloAdi, kayitId)
    SELECT 'odaTipi', COALESCE(inserted.tipId, deleted.tipId)
    FROM inserted
    FULL JOIN deleted ON inserted.tipId = deleted.tipId;
END;
GO

DROP TRIGGER IF EXISTS trg_sezonFiyati_Log;
GO
CREATE TRIGGER trg_sezonFiyati_Log
ON sezonFiyati
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO islemLog (tabloAdi, kayitId)
    SELECT 'sezonFiyati', COALESCE(inserted.fiyatId, deleted.fiyatId)
    FROM inserted
    FULL JOIN deleted ON inserted.fiyatId = deleted.fiyatId;
END;
GO

DROP TRIGGER IF EXISTS trg_Misafir_Log;
GO
CREATE TRIGGER trg_Misafir_Log
ON Misafir
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO islemLog (tabloAdi, kayitId)
    SELECT 'Misafir', COALESCE(inserted.misafirId, deleted.misafirId)
    FROM inserted
    FULL JOIN deleted ON inserted.misafirId = deleted.misafirId;
END;
GO

DROP TRIGGER IF EXISTS trg_Personel_Log;
GO
CREATE TRIGGER trg_Personel_Log
ON Personel
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO islemLog (tabloAdi, kayitId)
    SELECT 'Personel', COALESCE(inserted.personelId, deleted.personelId)
    FROM inserted
    FULL JOIN deleted ON inserted.personelId = deleted.personelId;
END;
GO

DROP TRIGGER IF EXISTS trg_kullanici_Log;
GO
CREATE TRIGGER trg_kullanici_Log
ON kullanici
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO islemLog (tabloAdi, kayitId)
    SELECT 'kullanici', COALESCE(inserted.kulId, deleted.kulId)
    FROM inserted
    FULL JOIN deleted ON inserted.kulId = deleted.kulId;
END;
GO

DROP TRIGGER IF EXISTS trg_Rezervasyon_Log;
GO
CREATE TRIGGER trg_Rezervasyon_Log
ON Rezervasyon
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO islemLog (tabloAdi, kayitId)
    SELECT 'Rezervasyon', COALESCE(inserted.rezervasyonId, deleted.rezervasyonId)
    FROM inserted
    FULL JOIN deleted ON inserted.rezervasyonId = deleted.rezervasyonId;
END;
GO

DROP TRIGGER IF EXISTS trg_Konaklama_Log;
GO
CREATE TRIGGER trg_Konaklama_Log
ON Konaklama
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO islemLog (tabloAdi, kayitId)
    SELECT 'Konaklama', COALESCE(inserted.konaklamaId, deleted.konaklamaId)
    FROM inserted
    FULL JOIN deleted ON inserted.konaklamaId = deleted.konaklamaId;
END;
GO

DROP TRIGGER IF EXISTS trg_ekHizmet_Log;
GO
CREATE TRIGGER trg_ekHizmet_Log
ON ekHizmet
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO islemLog (tabloAdi, kayitId)
    SELECT 'ekHizmet', COALESCE(inserted.hizmetId, deleted.hizmetId)
    FROM inserted
    FULL JOIN deleted ON inserted.hizmetId = deleted.hizmetId;
END;
GO

DROP TRIGGER IF EXISTS trg_KonaklamaHizmeti_Log;
GO
CREATE TRIGGER trg_KonaklamaHizmeti_Log
ON KonaklamaHizmeti
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO islemLog (tabloAdi, kayitId)
    SELECT 'KonaklamaHizmeti', COALESCE(inserted.konaklamaHizmetId, deleted.konaklamaHizmetId)
    FROM inserted
    FULL JOIN deleted ON inserted.konaklamaHizmetId = deleted.konaklamaHizmetId;
END;
GO

DROP TRIGGER IF EXISTS trg_Odeme_Log;
GO
CREATE TRIGGER trg_Odeme_Log
ON Odeme
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO islemLog (tabloAdi, kayitId)
    SELECT 'Odeme', COALESCE(inserted.odemeId, deleted.odemeId)
    FROM inserted
    FULL JOIN deleted ON inserted.odemeId = deleted.odemeId;
END;
GO

DROP TRIGGER IF EXISTS trg_temizlikKaydi_Log;
GO
CREATE TRIGGER trg_temizlikKaydi_Log
ON temizlikKaydi
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO islemLog (tabloAdi, kayitId)
    SELECT 'temizlikKaydi', COALESCE(inserted.temizlikKaydiId, deleted.temizlikKaydiId)
    FROM inserted
    FULL JOIN deleted ON inserted.temizlikKaydiId = deleted.temizlikKaydiId;
END;
GO
