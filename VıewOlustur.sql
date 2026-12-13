USE veritabaniproje;
GO
CREATE VIEW BugunGirenlerVeCikanlar
AS
SELECT DISTINCT Misafir.misafirID,ad,soyad,TCpasaport,telNo,ePosta,dogumTarihi,gercekGirisTarihi,gercekCikisTarihi 
FROM Misafir
INNER JOIN Rezervasyon ON Misafir.misafirId = Rezervasyon.misafirId
INNER JOIN Konaklama ON Rezervasyon.rezervasyonId = Konaklama.rezervasyonId
WHERE Konaklama.gercekCikisTarihi = CURRENT_DATE OR Konaklama.gercekGirisTarihi = CURRENT_DATE;
GO
CREATE VIEW OdaDurumVeSonTemizlik
AS
SELECT o.odaNo,o.durum,MAX(t.tarih) AS enSonTemizlikTarihi FROM oda o INNER JOIN temizlikKaydi t ON o.odaId = t.odaId GROUP BY o.odaNo,o.durum;
GO