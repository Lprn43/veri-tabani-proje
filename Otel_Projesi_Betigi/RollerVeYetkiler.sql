IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = 'misafir_rol' AND type = 'R')
    CREATE ROLE misafir_rol;

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = 'resepsiyon_rol' AND type = 'R')
    CREATE ROLE resepsiyon_rol;

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = 'yonetici_rol' AND type = 'R')
    CREATE ROLE yonetici_rol;
GO

GRANT EXECUTE ON dbo.bosOdaListeleme TO misafir_rol;
GRANT SELECT ON dbo.Otel TO misafir_rol;
GRANT SELECT ON dbo.odaTipi TO misafir_rol;
GRANT SELECT ON dbo.sezonFiyati TO misafir_rol;
DENY INSERT, UPDATE, DELETE ON dbo.islemLog TO misafir_rol;
DENY INSERT, UPDATE, DELETE ON dbo.Odeme TO misafir_rol;

GRANT EXECUTE ON dbo.bosOdaListeleme TO resepsiyon_rol;
GRANT EXECUTE ON dbo.KonaklamaTutarHesapla TO resepsiyon_rol;
GRANT EXECUTE ON dbo.CheckOutYap TO resepsiyon_rol;
GRANT SELECT ON dbo.BugunGirenlerVeCikanlar TO resepsiyon_rol;
GRANT SELECT ON dbo.OdaDurumVeSonTemizlik TO resepsiyon_rol;
GRANT SELECT, INSERT, UPDATE ON dbo.Rezervasyon TO resepsiyon_rol;
GRANT SELECT, INSERT, UPDATE ON dbo.Konaklama TO resepsiyon_rol;
GRANT SELECT, INSERT ON dbo.KonaklamaHizmeti TO resepsiyon_rol;
GRANT SELECT, INSERT ON dbo.temizlikKaydi TO resepsiyon_rol;
DENY DELETE ON dbo.islemLog TO resepsiyon_rol;
DENY UPDATE, DELETE ON dbo.Odeme TO resepsiyon_rol;

GRANT EXECUTE ON dbo.dolulukOraniVeGelirRaporu TO yonetici_rol;
GRANT EXECUTE ON dbo.bosOdaListeleme TO yonetici_rol;
GRANT EXECUTE ON dbo.KonaklamaTutarHesapla TO yonetici_rol;
GRANT EXECUTE ON dbo.CheckOutYap TO yonetici_rol;
GRANT SELECT ON dbo.BugunGirenlerVeCikanlar TO yonetici_rol;
GRANT SELECT ON dbo.OdaDurumVeSonTemizlik TO yonetici_rol;
GRANT SELECT ON dbo.islemLog TO yonetici_rol;
DENY UPDATE, DELETE ON dbo.islemLog TO yonetici_rol;
GO
