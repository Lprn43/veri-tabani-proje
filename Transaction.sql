USE veritabaniproje;
GO
CREATE PROCEDURE CheckOutYap @konaklamaID INT, @odemeTuru VARCHAR(20)
AS
BEGIN TRY
BEGIN TRANSACTION DECLARE @rezervasyonID INT; DECLARE @toplamTutar FLOAT;
SELECT @rezervasyonID = rezervasyonID FROM KONAKLAMA WHERE konaklamaId = @konaklamaID AND gercekCikisTarihi IS NULL;
IF @rezervasyonID IS NULL BEGIN ;THROW 50002, 'Girilen konaklamaID geçersin.', 1; END
--BURADA TOPLAM TUTAR HESAPLAMA PROSEDÜRÜ KULLANILARAK @toplamTutar doldurulcak--
UPDATE Konaklama
SET gercekCikisTarihi = CURRENT_DATE WHERE konaklamaId = @konaklamaID;
IF @@ROWCOUNT = 0 BEGIN ;THROW 50003, 'Cikis tarihi guncellenemedi.', 1; END
UPDATE Rezervasyon
SET durum = 'Tamamlandi' WHERE rezervasyonId = @rezervasyonID;
IF @@ROWCOUNT = 0 BEGIN ;THROW 50004, 'Rezervasyon durumu güncellenemedi.', 1; END
INSERT INTO Odeme (konaklamaId,tutar,odemeTuru,tarih) VALUES (@konaklamaID,@toplamTutar,@odemeTuru,CURRENT_DATE);
COMMIT TRANSACTION;
END TRY
BEGIN CATCH IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION; THROW; END CATCH
GO