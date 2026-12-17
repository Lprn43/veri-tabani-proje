USE veritabaniproje;
GO

CREATE INDEX index_rez_oda_durum ON Rezervasyon(odaId, durum) INCLUDE (girisTarihi, cikisTarihi);
GO

CREATE INDEX index_rez_misafir ON Rezervasyon(misafirId);
GO

CREATE INDEX index_odeme_konaklama ON Odeme(konaklamaId);
GO

CREATE INDEX index_misafir_tc ON Misafir(TCpasaport);
GO

CREATE INDEX index_misafir_mail ON Misafir(ePosta);
GO

CREATE INDEX index_kul_ad ON kullanici(kullaniciAd);
GO

CREATE INDEX index_temizlik_oda_tarih ON temizlikKaydi(odaId, tarih);
GO

CREATE INDEX index_oda_otel_durum ON oda(Otelid, durum);
GO

CREATE INDEX index_sezon_tip_tarih ON sezonFiyati(tipId, baslangicTarih, bitisTarih) INCLUDE (gecelikFiyat);
GO