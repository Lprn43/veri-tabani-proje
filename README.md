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

## Proje Yapısı
```text
├── Otel Projesi Betiği/
│   ├── OtelTablolar.sql
│   ├── Fonksiyonlar.sql
│   ├── logTriggerları.sql
│   ├── StoredProcedures.sql
│   ├── Transaction.sql
│   ├── VıewOlustur.sql
│   ├── IndexOlustur.sql
│   ├── RollerVeYetkiler.sql
│   ├── tests_and_demo.sql
│   ├── BuyukVerisetiUret.sql
│   ├── BuyukVerisetiniIptalEt.sql
│   └── Index_Karsilastirma/
│       ├── İndexli.txt
│       └── İndexsiz.txt
├── Masaustu_Uygulamasi/
│   ├── main.py
│   ├── database.py
│   ├── seed_test_data.sql
│   └── reset_all_data.sql
├── OtelERDiyagramı.png
└── README.md
```

## Kurulum Sırası (SSMS / Azure Data Studio)
1. `Otel Projesi Betiği/OtelTablolar.sql`
2. `Otel Projesi Betiği/Fonksiyonlar.sql`
3. `Otel Projesi Betiği/logTriggerları.sql`
4. `Otel Projesi Betiği/StoredProcedures.sql`
5. `Otel Projesi Betiği/Transaction.sql`
6. `Otel Projesi Betiği/VıewOlustur.sql`
7. `Otel Projesi Betiği/IndexOlustur.sql`
8. `Otel Projesi Betiği/RollerVeYetkiler.sql`
9. `Masaustu_Uygulamasi/seed_test_data.sql` *(örnek test verileri; büyük veri / indeks testi için `Otel Projesi Betiği/BuyukVerisetiUret.sql`)*
10. `Otel Projesi Betiği/tests_and_demo.sql` *(otomatik `ROLLBACK` içinde tüm kuralları doğrular)*

> Tüm tabloları temizleyip sıfırlamak için `Masaustu_Uygulamasi/reset_all_data.sql` betiği kullanılabilir. İndeksli ve indekssiz sorgu performans çıktıları `Otel Projesi Betiği/Index_Karsilastirma/` klasöründe yer almaktadır.

## Masaüstü Uygulamasını Çalıştırma
Gerekli Python paketlerini kurun:
```bash
pip install customtkinter pyodbc
```

Uygulamayı başlatın:
```bash
python Masaustu_Uygulamasi/main.py
```
