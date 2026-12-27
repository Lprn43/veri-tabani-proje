IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_Rezervasyon_tarih' AND object_id = OBJECT_ID('dbo.Rezervasyon'))
    CREATE NONCLUSTERED INDEX ix_Rezervasyon_tarih
        ON dbo.Rezervasyon (girisTarihi, cikisTarihi)
        INCLUDE (odaId, durum);

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_Rezervasyon_oda_durum' AND object_id = OBJECT_ID('dbo.Rezervasyon'))
    CREATE NONCLUSTERED INDEX ix_Rezervasyon_oda_durum
        ON dbo.Rezervasyon (odaId, durum)
        INCLUDE (girisTarihi, cikisTarihi);

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_Konaklama_giris' AND object_id = OBJECT_ID('dbo.Konaklama'))
    CREATE NONCLUSTERED INDEX ix_Konaklama_giris
        ON dbo.Konaklama (gercekGirisTarihi);

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_Konaklama_cikis' AND object_id = OBJECT_ID('dbo.Konaklama'))
    CREATE NONCLUSTERED INDEX ix_Konaklama_cikis
        ON dbo.Konaklama (gercekCikisTarihi);

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_KonaklamaHizmeti_konaklama' AND object_id = OBJECT_ID('dbo.KonaklamaHizmeti'))
    CREATE NONCLUSTERED INDEX ix_KonaklamaHizmeti_konaklama
        ON dbo.KonaklamaHizmeti (konaklamaId)
        INCLUDE (ekHizmetId, adet);

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_islemLog_tablo_kayit' AND object_id = OBJECT_ID('dbo.islemLog'))
    CREATE NONCLUSTERED INDEX ix_islemLog_tablo_kayit
        ON dbo.islemLog (tabloAdi, kayitId, islemTarihi);
GO
