# Otel Rezervasyon ve Konaklama Yönetim Sistemi (MSSQL)

Çoklu otel (`Otel`) desteğine sahip, 3NF uyumlu, Microsoft SQL Server (T-SQL) tabanlı otel rezervasyon, konaklama, faturalandırma ve temizlik yönetim veritabanı.

## ER Diyagramı

![Otel ER Diyagramı](OtelERDiyagramı.png)

## Özellikler
- **Çoklu Otel Mimarisi:** `Otel` tablosu ve composite FK / trigger'lar ile şube bazlı oda, oda tipi, personel ve ek hizmet tutarlılığı.
- **İş Kuralı Trigger'ları:**
  - Çakışan tarihli rezervasyon engeli (`trgRezervasyonCakisma`, `UPDLOCK/HOLDLOCK` destekli)
  - Kapasite aşımı engeli (`trgRezervasyonKapasite`)
  - Sezon fiyatı dönem çakışma engeli (`trgSezonFiyatiCakisma`)
  - Check-in → `dolu`, Check-out → `temizlikte`, Temizlik → `bos` otomatik oda yaşam döngüsü
  - JSON formatında `islemLog` denetim günlüğü (`eskiVeri`, `yeniVeri`, `islemTuru`, `kullaniciId`)
- **Fonksiyonlar & Saklı Yordamlar:**
  - `fn_oda_tutari` (gece gece sezon fiyatı / temel fiyat hesabı) ve `fn_kimlik_no_gecerli` (TC / pasaport doğrulama)
  - `bosOdaListeleme`, `KonaklamaTutarHesapla`, `dolulukOraniVeGelirRaporu`, `CheckOutYap` (`TRY/CATCH` + `ROLLBACK`)
- **Görünümler (Views) & Güvenlik:**
  - `BugunGirenlerVeCikanlar`, `OdaDurumVeSonTemizlik`
  - `misafir_rol`, `resepsiyon_rol`, `yonetici_rol` ile SQL Server RBAC yetkilendirmesi

## Kurulum Sırası (SSMS / Azure Data Studio)
1. `Otel Projesi Betiği/OtelTablolar.sql`
2. `Otel Projesi Betiği/Fonksiyonlar.sql`
3. `logTriggerları.sql`
4. `StoredProcedures.sql`
5. `Transaction.sql`
6. `VıewOlustur.sql`
7. `IndexOlustur.sql`
8. `Otel Projesi Betiği/RollerVeYetkiler.sql`
9. `OtelOrnekVeri.sql` *(veya büyük veri testi için `BuyukVerisetiUret.sql`)*
10. `tests_and_demo.sql` *(otomatik `ROLLBACK` içinde tüm kuralları doğrular)*
