# Otel Rezervasyon ve Konaklama Yönetim Sistemi

**Ders:** Veritabanı Yönetim Sistemleri, 2026–2027  
**Ekip:** Alperen Berat Baram (455121), Mirali Teymur (455132)  
**Depo:** https://github.com/Lprn43/veri-tabani-proje  
**Teslim:** 28 Aralık 2026

> Bu rapor, projedeki veritabanı betikleri (`Otel Projesi Betiği/`) ve Python masaüstü uygulaması (`Masaustu_Uygulamasi/`) esas alınarak hazırlanmıştır. Her bölümün sonunda ilgili kaynak dosya belirtilmiştir.

## İçindekiler

1. Amaç ve kapsam
2. Mimari
3. Veritabanı tasarımı ve normalizasyon
4. Trigger, procedure, fonksiyon ve view'lar
5. Transaction ve ROLLBACK
6. Eşzamanlılık ve çakışma önleme
7. İndeksleme ve performans karşılaştırması
8. Örnek veri
9. Masaüstü uygulaması
10. Test
11. Güvenlik ve yetkilendirme
12. Kurulum ve çalıştırma
13. Ek puan maddeleri
14. Ekip çalışması ve GitHub düzeni
15. Sınırlar ve geliştirme önerileri

---

## 1. Amaç ve kapsam

Sistem, altı farklı şehirde (Ankara, İstanbul, İzmir, Antalya, Bodrum, Trabzon) şubesi bulunan çoklu otel yapısının rezervasyon, konaklama, sezonluk fiyatlandırma, ek hizmet, ödeme, temizlik ve personel süreçlerini yönetir.

- **Misafir:** sisteme kayıt olur (TC kimlik / pasaport doğrulamasıyla), otel, tarih aralığı ve oda tipine göre boş oda arar (sezon fiyatlı toplam tutarı görür), rezervasyon yapar, iptal eder ve geçmiş konaklamalarını inceler.
- **Resepsiyon:** yalnızca kendi görevli olduğu oteldeki bugünkü giriş/çıkışları görür, check-in yapar, aktif konaklamaya ek hizmet ekler, hesap özetini görüntüler ve check-out işlemiyle hesabı kapatıp ödeme alır.
- **Temizlik:** kendi otelindeki odaların güncel durumunu ve son temizlik tarihini görür, temizlik kaydı girerek `temizlikte` durumundaki odaları tekrar `bos` durumuna geçirir.
- **Yönetici:** yalnızca kendi görevli olduğu otele ait odaları, 4 sezonlu oda tipi fiyatlarını, ek hizmet fiyatlarını, personeli, temizlik durumunu, aylık doluluk/gelir raporlarını ve JSON formatındaki işlem loglarını yönetir ve izler.

Ödevin en kritik iş kuralı olan **"aynı oda çakışan tarihlerde iki kez rezerve edilemez"** kuralı ile birlikte kapasite kontrolü, sezon çakışması, çoklu otel tutarlılığı, oda durum geçişleri, tutar hesaplama ve check-out işlemi uygulama kodunda değil, doğrudan **SQL Server veritabanı katmanında** uygulanır. Masaüstü uygulaması yalnızca arayüzü sunar ve veritabanındaki prosedür, fonksiyon ve görünümleri çağırır.

---

## 2. Mimari

```text
Masaüstü Arayüzü (Python / CustomTkinter)
        │
        ▼
Veri Erişim Katmanı (HotelDB — pyodbc)
        │  EXEC Prosedür / SELECT View / Parametreli SQL
        ▼
Microsoft SQL Server (veritabaniproje)
  ├── 14 Tablo + CHECK / UNIQUE / Composite FK Kısıtları
  ├── 11 Trigger (İş Kuralları + JSON Audit Log)
  ├── 4 Stored Procedure (CheckOutYap Transaction dahil)
  ├── 3 Scalar Function + 2 View + 6 Performans İndeksi
  └── 3 SQL Server RBAC Rolü + SESSION_CONTEXT Şube İzolasyonu
```

| Katman | Dosya | Görev | Örnek |
| --- | --- | --- | --- |
| Arayüz (UI) | `Masaustu_Uygulamasi/main.py` | Rol bazlı ekranlar, form girişleri, tablo gösterimi | `_page_guest_search`, `_page_reception`, `_page_admin_seasons` |
| Veri Erişim | `Masaustu_Uygulamasi/database.py` | ODBC bağlantı yönetimi, `SESSION_CONTEXT` atama, SP/View çağrıları | `HotelDB.check_out`, `HotelDB.search_available_rooms` |
| Veritabanı | `Otel Projesi Betiği/*.sql` | Tüm iş kuralları, fiyat hesaplama, çakışma engeli, transaction, loglama | `dbo.CheckOutYap`, `dbo.trgRezervasyonCakisma` |

Kullanıcı giriş yaptığında `HotelDB.login`, oturum açan kullanıcının kimliğini SQL Server'daki `SESSION_CONTEXT(N'kullanici_id')` alanına yazar. Böylece:
- Denetim tetikleyicileri (`trgLogRezervasyon`, `trgLogKonaklama`, `trgLogOdeme`) işlemi kimin yaptığını otomatik kaydeder.
- `dbo.fn_aktif_personel_otel_id()` fonksiyonu tüm görünüm, prosedür ve sorgularda personelin yalnızca kendi görevli olduğu otele erişmesini veritabanı düzeyinde garanti eder.

Veritabanı iş kuralı ihlalleri özel hata kodlarıyla (`50001`–`50013`) Türkçe mesaj olarak fırlatılır ve masaüstü uygulamasında kullanıcıya doğrudan gösterilir.

---

## 3. Veritabanı tasarımı ve normalizasyon

### 3.1 ER diyagramı

![Otel ER Diyagramı](OtelERDiyagramı.png)

### 3.2 Tablolar

Yönergede zorunlu tutulan 13 tablonun tamamına ek olarak çoklu otel desteği için `Otel` tablosu eklenmiştir. Toplam **14 tablo** bulunur.

| Ödevdeki ad | Tablo | Açıklama ve temel kısıtlar |
| --- | --- | --- |
| *(Ek tablo)* | `Otel` | Şehir, otel adı, yıldız sayısı (`CHECK (yildizMiktari BETWEEN 1 AND 5)`) |
| OdaTipi | `odaTipi` | Otele bağlı oda tipleri (`Standart`, `Deluxe`, `Aile`, `Suit`), kapasite, temel fiyat; `UNIQUE (Otelid, tipAdi)` |
| Oda | `oda` | Oda no, kat, oda tipi, durum (`bos`, `dolu`, `temizlikte`, `bakimda`); `UNIQUE (Otelid, odaNo)` |
| SezonFiyati | `sezonFiyati` | Oda tipine göre `sezonAdi` (Kış, İlkbahar, Yaz, Sonbahar), başlangıç–bitiş tarihi ve gecelik fiyat |
| Misafir | `Misafir` | Ad, soyad, `UNIQUE(TCpasaport)`, telefon, `UNIQUE(ePosta)`, doğum tarihi |
| Personel | `Personel` | Otele bağlı personel, görev (`resepsiyon`, `temizlik`, `yonetici`, `teknik`), işe giriş, `aktif` |
| Kullanici | `kullanici` | Giriş bilgileri, rol (`misafir`, `resepsiyon`, `temizlik`, `yonetici`); `CHECK` ile yalnızca misafire veya personele bağlı, filtrelenmiş `UNIQUE` indeksler |
| Rezervasyon | `Rezervasyon` | Misafir, oda, giriş–çıkış tarihi (`cikisTarihi > girisTarihi`), `kisiSayisi > 0`, durum (`beklemede`, `onayli`, `tamamlandi`, `iptal`), oluşturma zamanı |
| Konaklama | `Konaklama` | `UNIQUE(rezervasyonId)` (1:0..1 ilişki), gerçek giriş–çıkış zamanı, işlemi yapan personel |
| EkHizmet | `ekHizmet` | Otel bazında ek hizmetler (`UNIQUE (Otelid, hizmetAdi)`) ve birim fiyat |
| KonaklamaHizmeti | `KonaklamaHizmeti` | Konaklama sırasında alınan ek hizmetler, adet (`> 0`) ve tarih |
| Odeme | `Odeme` | Konaklama ödemeleri, tutar (`>= 0`), ödeme türü (`nakit`, `kart`), tarih |
| TemizlikKaydi | `temizlikKaydi` | Oda, personel, tarih, durum (`temizlendi`, `bakimda`) |
| IslemLog | `islemLog` | Yalnızca tetikleyiciler tarafından doldurulan JSON formatlı (`eskiVeri`, `yeniVeri`, `islemTuru`, `kullaniciId`) denetim tablosu |

### 3.3 Normalizasyon

- **1NF (Birinci Normal Form):** Her sütun atomik (tek) değer tutar; tekrar eden grup veya virgüllü liste yoktur. Bir konaklamada alınan birden fazla ek hizmet ayrı `KonaklamaHizmeti` satırlarında, dönemsel fiyatlar ayrı `sezonFiyati` satırlarında saklanır.
- **2NF (İkinci Normal Form):** Tüm tablolar tekil `IDENTITY` birincil anahtarlara sahiptir; hiçbir anahtar dışı sütun anahtarın bir parçasına kısmi bağımlı değildir.
- **3NF (Üçüncü Normal Form):** Geçişli bağımlılıklar ayrıştırılmıştır. Oda tipi özellikleri (`kapasite`, `temelFiyat`) `oda` tablosunda değil `odaTipi` tablosunda, sezon fiyatları ayrı `sezonFiyati` tablosunda, hizmet adları ve fiyatları `ekHizmet` tablosunda tutulur. Hesaplanan toplam konaklama tutarı tabloda saklanmaz; her seferinde `dbo.fn_oda_tutari` ve `dbo.KonaklamaTutarHesapla` tarafından dinamik hesaplanır.
- **Bilinçli Bileşik FK Tasarımı (`oda.Otelid`):** `oda` tablosunda `Otelid` sütunu hem `UNIQUE (Otelid, odaNo)` kısıtıyla aynı otelde aynı oda numarasının tekrarlanmasını engellemek hem de `FOREIGN KEY (Otelid, odaTipiId) REFERENCES odaTipi(Otelid, tipId)` bileşik yabancı anahtarıyla bir odanın yalnızca kendi oteline ait bir oda tipine bağlanabilmesini garanti etmek amacıyla bilinçli olarak tutulmuştur.

Kaynak: `Otel Projesi Betiği/OtelTablolar.sql`.

---

## 4. Trigger, procedure, fonksiyon ve view'lar

### 4.1 Trigger'lar (11)

| Trigger | Ödev maddesi | Ne yapar |
| --- | --- | --- |
| `trgRezervasyonCakisma` | **(1) Çakışma engeli** | `UPDLOCK, HOLDLOCK` ile aynı odada tarih aralığı kesişen (`giris < r.cikis AND cikis > r.giris`) aktif rezervasyonları ve aynı `INSERT` içindeki çakışmaları engeller (`THROW 50001`) |
| `trgRezervasyonKapasite` | İş kuralı | Rezervasyon kişi sayısının seçilen oda tipinin kapasitesini aşmasını engeller (`THROW 50002`) |
| `trgSezonFiyatiCakisma` | İş kuralı | Aynı oda tipi için tarih aralığı kesişen iki sezon fiyatı tanımlanmasını engeller (`THROW 50003`) |
| `trgOdaDurumGuncelle` | **(2) Oda durumu** | `Konaklama` eklendiğinde (`gercekCikisTarihi IS NULL`) odayı `dolu`, çıkış işlendiğinde (`gercekCikisTarihi IS NOT NULL`) `temizlikte` yapar |
| `trgTemizlikOdaDurum` | **(2) Devamı** | `temizlikKaydi` tablosuna `temizlendi` eklendiğinde odayı `bos`, `bakimda` eklendiğinde `bakimda` yapar |
| `trgKonaklamaOtelTutarlilik` | Çoklu otel | Check-in yapan personelin odanın bulunduğu otele ait olmasını zorunlu kılar (`THROW 50004`) |
| `trgTemizlikOtelTutarlilik` | Çoklu otel | Temizlik kaydındaki personelin odanın bulunduğu otele ait olmasını zorunlu kılar (`THROW 50004`) |
| `trgKonaklamaHizmetiOtelTutarlilik` | Çoklu otel | Konaklamaya eklenen ek hizmetin aynı otele ait olmasını zorunlu kılar (`THROW 50004`) |
| `trgLogRezervasyon` | **(3) İşlem logu** | `Rezervasyon` üzerindeki `INSERT`/`UPDATE`/`DELETE` işlemlerini `eskiVeri`/`yeniVeri` JSON ve `SESSION_CONTEXT('kullanici_id')` ile `islemLog`'a yazar |
| `trgLogOdeme` | **(3) İşlem logu** | `Odeme` tablosundaki tüm değişiklikleri JSON formatında `islemLog`'a yazar |
| `trgLogKonaklama` | **(3) İşlem logu** | `Konaklama` tablosundaki tüm değişiklikleri JSON formatında `islemLog`'a yazar |

Kaynak: `Otel Projesi Betiği/logTriggerları.sql`.

### 4.2 Stored procedure'ler (4)

| Procedure | Ödev maddesi | Ne yapar |
| --- | --- | --- |
| `dbo.bosOdaListeleme` | **(1) Boş oda listeleme** | Verilen tarih aralığı, oda tipi, otel ve kişi sayısına göre bakımda olmayan ve çakışmayan odaları gece sayısı ve `dbo.fn_oda_tutari` ile hesaplanan sezon fiyatlı toplam tutarıyla listeler |
| `dbo.KonaklamaTutarHesapla` | **(2) Toplam tutar** | Bir konaklamanın gece gece sezon fiyatlı oda tutarını + ek hizmet tutarlarını + ödenen ve kalan bakiyeyi hesaplar (`@toplamTutar OUTPUT` + özet sonuç kümesi) |
| `dbo.dolulukOraniVeGelirRaporu` | **(3) Aylık doluluk & gelir** | Verilen tarih aralığı ve otel için aktif oda sayısı, dolu oda-gece, doluluk oranı (`%`) ve tahsil edilen toplam geliri hesaplar (`@dolulukOrani`, `@toplamGelir OUTPUT`) |
| `dbo.CheckOutYap` | **Transaction** | Check-out, ödeme ve oda durumu güncellemesini tek atomik transaction içinde gerçekleştirir (Bölüm 5) |

Kaynak: `Otel Projesi Betiği/StoredProcedures.sql`, `Otel Projesi Betiği/Transaction.sql`.

### 4.3 Fonksiyonlar (3) ve view'lar (2)

**Fonksiyonlar (`Otel Projesi Betiği/Fonksiyonlar.sql`):**
- `dbo.fn_oda_tutari(@tipId, @giris, @cikis)`: Konaklanan her gece için o tarihe karşılık gelen sezon fiyatını (sezon tanımı yoksa temel fiyatı) gün gün toplar.
- `dbo.fn_kimlik_no_gecerli(@deger)`: 11 haneli TC kimlik numarasının 10. ve 11. hane modül algoritmasını veya 6–20 karakterli alfanümerik pasaport formatını doğrular.
- `dbo.fn_aktif_personel_otel_id()`: `SESSION_CONTEXT(N'kullanici_id')` üzerinden giriş yapan personelin görevli olduğu `Otelid`'yi döndürür; misafir oturumlarında `NULL` döner.

**Görünümler (`Otel Projesi Betiği/VıewOlustur.sql`):**

| View | Ödev maddesi | Kullanan ekran |
| --- | --- | --- |
| `dbo.BugunGirenlerVeCikanlar` | **(1) Bugün giriş/çıkış** | Resepsiyon / Yönetici → "Bugün Giren/Çıkanlar" |
| `dbo.OdaDurumVeSonTemizlik` | **(2) Oda durumu ve son temizlik** | Temizlik / Yönetici → "Temizlik Durumu" |

Her iki görünüm de `dbo.fn_aktif_personel_otel_id()` filtresiyle personelin yalnızca kendi görevli olduğu otelin verilerini görmesini sağlar.

---

## 5. Transaction ve ROLLBACK

Ödevde zorunlu tutulan transaction akışı `dbo.CheckOutYap` saklı yordamında uygulanmıştır. İşlem `SET XACT_ABORT ON`, `BEGIN TRANSACTION` ve `TRY/CATCH` bloğu içinde şu adımları tek bir atomik birim olarak çalıştırır:

1. Konaklama satırını `WITH (UPDLOCK, ROWLOCK)` ile kilitler; kayıt yoksa (`50012`) veya zaten çıkış yapılmışsa (`50013`) hata fırlatır.
2. `dbo.fn_aktif_personel_otel_id()` ile personelin başka bir otele ait konaklamaya check-out yapmasını engeller (`50004`).
3. `EXEC dbo.KonaklamaTutarHesapla` ile sezon fiyatlı oda tutarı + ek hizmetler toplamını ve kalan borcu hesaplar.
4. `Konaklama.gercekCikisTarihi = SYSDATETIME()` güncellemesini yapar (bu adım `trgOdaDurumGuncelle` tetikleyicisiyle odayı otomatik `temizlikte` yapar).
5. `Rezervasyon.durum = 'tamamlandi'` olarak günceller.
6. Kalan tutar `> 0` ise `Odeme` tablosuna ödeme kaydını ekler (`trgLogOdeme` loglar).
7. Tüm adımlar başarılıysa `COMMIT TRANSACTION`; herhangi bir adımda hata oluşursa (ör. geçersiz ödeme türü veya kısıt ihlali) `ROLLBACK TRANSACTION` çalışır ve tüm değişiklikler geri alınır.

**Kanıt:** `Otel Projesi Betiği/tests_and_demo.sql` (5. test) içinde `EXEC dbo.CheckOutYap @konaklamaId = @kon1, @odemeTuru = 'kripto'` çağrısıyla `chk_Odeme_tur` ihlali tetiklenir. Hata sonrası `Konaklama.gercekCikisTarihi` değerinin `NULL`, odanın `dolu` kaldığı doğrulanır; ardından `'kart'` ile çağrıldığında işlemin başarıyla tamamlanıp odanın `temizlikte` olduğu doğrulanır.

Kaynak: `Otel Projesi Betiği/Transaction.sql`, `Otel Projesi Betiği/tests_and_demo.sql`.

---

## 6. Eşzamanlılık ve çakışma önleme

Aynı odaya eşzamanlı iki rezervasyon veya aynı konaklamaya eşzamanlı iki check-out isteği geldiğinde veri tutarlılığı veritabanı kilitleriyle korunur:

1. **Çakışan Rezervasyon Koruması:** `trgRezervasyonCakisma` içinde mevcut rezervasyonlar `WITH (UPDLOCK, HOLDLOCK)` ile okunur; böylece eşzamanlı iki işlemin aynı boş aralığı okuyup ikisinin birden ekleme yapması (race condition) önlenir. Ayrıca aynı `INSERT` cümlesiyle birden fazla çakışan satır gönderilmesi de `inserted` tablosunun kendisiyle eşleştirilmesiyle yakalanır.
2. **Sezon Çakışması Koruması:** `trgSezonFiyatiCakisma` benzer şekilde `WITH (UPDLOCK, HOLDLOCK)` kullanarak aynı oda tipi için çakışan sezon aralığı eklenmesini engeller.
3. **Çift Check-out Koruması:** `CheckOutYap` konaklama kaydını `WITH (UPDLOCK, ROWLOCK)` ile kilitleyerek aynı konaklamada iki kez ödeme alınmasını önler.
4. **Tekillik Kısıtları:** `Konaklama(rezervasyonId)`, `oda(Otelid, odaNo)`, `Misafir(TCpasaport)` ve `Misafir(ePosta)` üzerindeki `UNIQUE` kısıtları son savunma katmanıdır.

---

## 7. İndeksleme ve performans karşılaştırması

Sık sorgulanan sütunlar üzerinde `Otel Projesi Betiği/IndexOlustur.sql` dosyasında **6 nonclustered indeks** tanımlanmıştır. Ayrıca yönergede belirtilen oda numarası (`uq_oda_Otel_odaNo`) ve misafir e-postası (`uq_Misafir_ePosta`) sütunları `OtelTablolar.sql` içindeki `UNIQUE` kısıtları üzerinden benzersiz nonclustered indekslerle desteklenmektedir.

| İndeks adı | Tablo | Sütunlar (`INCLUDE`) | Kullanım amacı |
| --- | --- | --- | --- |
| `ix_Rezervasyon_tarih` | `Rezervasyon` | `(girisTarihi, cikisTarihi) INCLUDE (odaId, durum)` | Tarih aralığına göre boş oda ve doluluk sorguları |
| `ix_Rezervasyon_oda_durum` | `Rezervasyon` | `(odaId, durum) INCLUDE (girisTarihi, cikisTarihi)` | Rezervasyon çakışma kontrolü (trigger ve SP) |
| `ix_Konaklama_giris` | `Konaklama` | `(gercekGirisTarihi)` | Günlük giriş sorguları |
| `ix_Konaklama_cikis` | `Konaklama` | `(gercekCikisTarihi)` | Günlük çıkış ve aktif konaklama sorguları |
| `ix_KonaklamaHizmeti_konaklama` | `KonaklamaHizmeti` | `(konaklamaId) INCLUDE (ekHizmetId, adet)` | Konaklama ek hizmet toplamı hesabı |
| `ix_islemLog_tablo_kayit` | `islemLog` | `(tabloAdi, kayitId, islemTarihi)` | Denetim günlüğü filtreleme |

### Performans karşılaştırması (Büyük veri seti)

Ölçüm `BuyukVerisetiUret.sql` ile üretilen büyük veri seti üzerinde `DBCC DROPCLEANBUFFERS; DBCC FREEPROCCACHE;` ile önbellek temizlenerek `SET STATISTICS IO ON; SET STATISTICS TIME ON;` kullanılarak alınmıştır:

| Test sorgusu | Tablo | İndekssiz (Logical Reads / Süre) | İndeksli (Logical Reads / Süre) | İyileşme (Okuma) |
| --- | --- | --- | --- | --- |
| Rezervasyon çakışma kontrolü | `Rezervasyon` | 254 sayfa / 13 ms | 4 sayfa / 0 ms | **%98,4 azalma** |
| Misafir e-posta arama | `Misafir` | 100 sayfa / 3 ms | 5 sayfa / 2 ms | **%95,0 azalma** |
| Misafir TC kimlik arama | `Misafir` | 100 sayfa / 2 ms | 5 sayfa / 1 ms | **%95,0 azalma** |
| Kullanıcı giriş doğrulama | `kullanici` | 32 sayfa / 2 ms | 4 sayfa / 1 ms | **%87,5 azalma** |
| Son temizlik tarihi (`GROUP BY`) | `temizlikKaydi` | 66 sayfa / 10 ms | 32 sayfa / 11 ms | **%51,5 azalma** |
| Misafir rezervasyon geçmişi | `Rezervasyon` | 254 sayfa / 8 ms | 11 sayfa / 2 ms | **%95,7 azalma** |
| Konaklama detay + ödeme | `Odeme` | 187 sayfa / 5 ms | 2 sayfa / 0 ms | **%98,9 azalma** |

İndekssiz durumda SQL Server tüm tabloyu taramak (`Table / Clustered Index Scan`) zorunda kalırken, indeksler tanımlandıktan sonra B-ağacı üzerinden doğrudan hedef kayıtlara (`Index Seek`) ulaşarak mantıksal sayfa okumalarını %87–%99 oranında düşürmüştür.

Kaynak: `Otel Projesi Betiği/IndexOlustur.sql`, `Otel Projesi Betiği/Index_Karsilastirma/İndexsiz.txt`, `Otel Projesi Betiği/Index_Karsilastirma/İndexli.txt`.

---

## 8. Örnek veri

| Ödev gereksinimi | Projede (`seed_test_data.sql`) |
| --- | --- |
| ≥ 20 oda | **240 oda** (6 otel × 40 oda: Standart, Deluxe, Aile, Suit) |
| ≥ 50 misafir | **200 misafir** (her birine otomatik `kullanici` hesabı) |
| ≥ 200 rezervasyon | **378 rezervasyon** (aktif konaklama, gelecek onaylı, beklemede ve tamamlanmış) |
| Ek veriler | **6 otel**, **24 oda tipi**, **96 sezon fiyatı** (4 sezon × 24 oda tipi), **90 personel**, **36 ek hizmet**, konaklamalar, ek hizmet kullanımları, ödemeler, temizlik kayıtları ve trigger'ların ürettiği JSON `islemLog` kayıtları |

Sezon fiyatları 4 ayrı dönem olarak tanımlanmıştır: **Kış Sezonu** (×1.15), **İlkbahar Sezonu** (×1.00), **Yaz Sezonu** (×1.50), **Sonbahar Sezonu** (×1.25). Ayrıca büyük ölçekli indeks performansı testleri için `Otel Projesi Betiği/BuyukVerisetiUret.sql` betiği mevcuttur.

Kaynak: `Masaustu_Uygulamasi/seed_test_data.sql`, `Masaustu_Uygulamasi/reset_all_data.sql`.

---

## 9. Masaüstü uygulaması

Uygulama **Python 3.12**, **CustomTkinter** (modern koyu tema arayüz) ve **pyodbc** (SQL Server ODBC Driver 17/18) kullanılarak geliştirilmiştir.

### Tasarım ilkesi: İnce istemci, güçlü veritabanı
Uygulama katmanında (`Masaustu_Uygulamasi/database.py` ve `main.py`) iş kuralı veya fiyat hesaplaması yapılmaz:
- Boş oda araması `EXEC dbo.bosOdaListeleme` çağırır ve sezon fiyatlı tutarı SQL'den alır.
- Rezervasyon oluşturma doğrudan `INSERT INTO dbo.Rezervasyon` atar; çakışma ve kapasite kontrollerini trigger'lar yapar.
- Check-in yalnızca `INSERT INTO dbo.Konaklama` atar; odayı `dolu` yapma işini `trgOdaDurumGuncelle` üstlenir.
- Hesap özeti `EXEC dbo.KonaklamaTutarHesapla`, check-out işlemi `EXEC dbo.CheckOutYap` (SQL Transaction) ile yürütülür.
- Temizlik kaydı yalnızca `INSERT INTO dbo.temizlikKaydi` atar; odayı `bos` yapma işini `trgTemizlikOdaDurum` üstlenir.
- Doluluk ve gelir raporları `EXEC dbo.dolulukOraniVeGelirRaporu` üzerinden alınır.

### Roller ve ekranlar

| Rol | Ekranlar | Kullanılan SQL nesneleri |
| --- | --- | --- |
| **Giriş / Kayıt** | Sunucu/veritabanı bağlantısı, kullanıcı girişi, misafir kayıt formu | `sp_set_session_context`, `dbo.fn_kimlik_no_gecerli` |
| **Misafir** | Boş Oda Ara (tarih seçici + kişi sayısı + sezon fiyatlı tutar), Rezervasyonlarım (iptal), Konaklamalarım | `dbo.bosOdaListeleme`, `dbo.fn_oda_tutari`, `trgRezervasyonCakisma`, `trgRezervasyonKapasite` |
| **Resepsiyon** | Resepsiyon İşlemleri (Check-in bekleyen / Aktif / Tamamlanan sekmeleri, Ek Hizmet Ekle, Hesap Özeti, Check-out), Bugün Giren/Çıkanlar | `dbo.KonaklamaTutarHesapla`, `dbo.CheckOutYap`, `dbo.BugunGirenlerVeCikanlar`, `trgOdaDurumGuncelle` |
| **Temizlik** | Temizlik Durumu (oda durumu, son temizlik tarihi/personeli, "Temizlendi İşaretle") | `dbo.OdaDurumVeSonTemizlik`, `trgTemizlikOdaDurum` |
| **Yönetici** | Odalar (ekle/sil/durum), Oda Tipleri (ekle/fiyat güncelle/sil), Resepsiyon İşlemleri, Bugün Giren/Çıkanlar, **Sezon Fiyatları** (4 sezon seçimi + oda tipi bazlı fiyat güncelleme), Ek Hizmetler (ekle/fiyat güncelle/sil), Personel (ekle + hesap açma/sil), Temizlik Durumu, Raporlar (progress bar + 30 günlük doluluk/gelir), İşlem Logları (JSON) | `dbo.dolulukOraniVeGelirRaporu`, `dbo.fn_aktif_personel_otel_id()`, `islemLog` |

### Uygulama ekran görüntüleri

**Giriş ve Misafir Kayıt:**

![Giriş Ekranı](rapor_gorselleri/01_giris.png)

![Misafir Kayıt](rapor_gorselleri/02_misafir_kayit.png)

**Misafir Ekranları (Boş Oda Arama — Sezon Fiyatlı Tutar ve Rezervasyonlarım):**

![Boş Oda Arama](rapor_gorselleri/03_misafir_bos_oda.png)

![Rezervasyonlarım](rapor_gorselleri/04_misafir_rezervasyonlar.png)

**Resepsiyon Ekranları (Aktif Konaklamalar, Ek Hizmet Ekleme ve `KonaklamaTutarHesapla` Hesap Özeti):**

![Resepsiyon Aktif Konaklamalar](rapor_gorselleri/05_resepsiyon_aktif.png)

![Ek Hizmet Ekle](rapor_gorselleri/06_ek_hizmet.png)

![Hesap Özeti](rapor_gorselleri/07_hesap_ozeti.png)

**Yönetici Ekranları (4 Sezonlu Fiyat Yönetimi, `dolulukOraniVeGelirRaporu` ve JSON `islemLog`):**

![Yönetici Sezon Fiyatları](rapor_gorselleri/08_yonetici_sezon_fiyatlari.png)

![Yönetici Raporlar](rapor_gorselleri/09_yonetici_raporlar.png)

![Yönetici İşlem Logları (JSON)](rapor_gorselleri/11_yonetici_islem_loglari.jpg)

Kaynak: `Masaustu_Uygulamasi/main.py`, `Masaustu_Uygulamasi/database.py`.

---

## 10. Test

Tüm kritik veritabanı kuralları `Otel Projesi Betiği/tests_and_demo.sql` betiği ile (canlı veriyi kirletmeden, geçici test kayıtlarını sonunda otomatik temizleyerek) otomatik doğrulanır:

| Test no | Senaryo | Beklenen sonuç | Durum |
| --- | --- | --- | --- |
| 1 | `fn_kimlik_no_gecerli` ile geçerli TC, geçersiz TC ve geçerli pasaport testi | `1`, `0`, `1` dönmesi | Başarılı |
| 2 | Aynı oda tipi için çakışan tarihli sezon fiyatı ekleme | `trgSezonFiyatiCakisma` → Hata `50003` | Başarılı |
| 3 | Oda kapasitesini aşan kişi sayısıyla rezervasyon | `trgRezervasyonKapasite` → Hata `50002` | Başarılı |
| 4 | Aynı oda için çakışan tarihli ikinci rezervasyon | `trgRezervasyonCakisma` → Hata `50001` | Başarılı |
| 5 | Başka otelin personeliyle check-in denemesi | `trgKonaklamaOtelTutarlilik` → Hata `50004` | Başarılı |
| 6 | Check-in sonrası oda durumu kontrolü | `trgOdaDurumGuncelle` → `oda.durum = 'dolu'` | Başarılı |
| 7 | Geçersiz ödeme türü (`'kripto'`) ile `CheckOutYap` çağrısı | `ROLLBACK` çalışır; `gercekCikisTarihi` `NULL` kalır | Başarılı |
| 8 | Geçerli ödeme türü (`'kart'`) ile `CheckOutYap` çağrısı | Ödeme kaydedilir, `oda.durum = 'temizlikte'` olur | Başarılı |
| 9 | Temizlik kaydı (`'temizlendi'`) eklenmesi | `trgTemizlikOdaDurum` → `oda.durum = 'bos'` olur | Başarılı |

![SQL Otomatik Test Çıktısı](rapor_gorselleri/10_sql_test_sonuclari.jpg)

---

## 11. Güvenlik ve yetkilendirme

- **SQL Server RBAC Rolleri (`Otel Projesi Betiği/RollerVeYetkiler.sql`):**
  - `misafir_rol`: Yalnızca `bosOdaListeleme` çalıştırma ve katalog (`Otel`, `odaTipi`, `sezonFiyati`) okuma yetkisine sahiptir; `islemLog` ve `Odeme` üzerinde yazma/silme yasaktır (`DENY`).
  - `resepsiyon_rol`: Check-in/check-out prosedürleri, görünümler ve operasyonel tablolar üzerinde yetkilidir; `islemLog` silme ve `Odeme` güncelleme/silme yasaktır.
  - `yonetici_rol`: Raporlama prosedürleri ve `islemLog` okuma yetkisine sahiptir; ancak denetim bütünlüğü için yönetici dahil hiç kimse `islemLog` kayıtlarını güncelleyemez veya silemez (`DENY UPDATE, DELETE`).
- **Otel Bazlı Veri İzolasyonu:** Giriş sonrası `sp_set_session_context` ile atanan `kullanici_id`, `dbo.fn_aktif_personel_otel_id()` üzerinden tüm görünüm, prosedür ve sorgularda personel/yöneticinin yalnızca kendi görevli olduğu otelin verilerine erişmesini zorunlu kılar.
- **SQL Injection Koruması:** `database.py` içindeki tüm sorgular `pyodbc` parametreli sorgu (`?`) yapısıyla çalıştırılır; kullanıcı girdisi hiçbir zaman SQL metnine doğrudan birleştirilmez.

---

## 12. Kurulum ve çalıştırma

### Veritabanı kurulumu (SSMS / Azure Data Studio)
`veritabaniproje` veritabanı oluşturulduktan sonra betikler şu sırayla çalıştırılır:
1. `Otel Projesi Betiği/OtelTablolar.sql`
2. `Otel Projesi Betiği/Fonksiyonlar.sql`
3. `Otel Projesi Betiği/logTriggerları.sql`
4. `Otel Projesi Betiği/StoredProcedures.sql`
5. `Otel Projesi Betiği/Transaction.sql`
6. `Otel Projesi Betiği/VıewOlustur.sql`
7. `Otel Projesi Betiği/IndexOlustur.sql`
8. `Otel Projesi Betiği/RollerVeYetkiler.sql`
9. `Masaustu_Uygulamasi/seed_test_data.sql`
10. `Otel Projesi Betiği/tests_and_demo.sql` *(doğrulama için)*

### Masaüstü uygulaması
```bash
pip install customtkinter pyodbc
python Masaustu_Uygulamasi/main.py
```

**Örnek test hesapları (şifre: `1234`):** `yonetici1` (Yönetici — Otel 1), `resepsiyon2` (Resepsiyon — Otel 1), `misafir1` (Misafir).

---

## 13. Ek puan maddeleri

| Madde | Uygulama |
| --- | --- |
| **Çoklu otel desteği** | 6 otel (`Otel` tablosu); oda tipleri, odalar, sezon fiyatları, ek hizmetler ve personel otel bazlıdır. Bileşik FK (`fk_oda_Otel_Tipi`), 3 otel tutarlılık trigger'ı ve `fn_aktif_personel_otel_id()` ile her şube tamamen izoledir. |
| **4 Sezonlu dinamik fiyatlandırma** | Kış, İlkbahar, Yaz ve Sonbahar sezonları için her oda tipine ayrı gecelik fiyat tanımlanmıştır; yöneticiler uygulama üzerinden sezon seçerek oda tipi fiyatlarını güncelleyebilir. |
| **JSON denetim günlüğü & SQL RBAC** | `islemLog` tablosu `FOR JSON PATH` ile `eskiVeri` / `yeniVeri` saklar ve SQL Server rolleriyle silmeye karşı korunur. |

---

## 14. Ekip çalışması ve GitHub düzeni

- **Depo:** https://github.com/Lprn43/veri-tabani-proje
- **Görev Dağılımı:**
  - **Alperen Berat Baram (455121):** ER diyagramı, görünümler (`VIEW`), indeksleme ve performans karşılaştırması, `TRANSACTION` / `ROLLBACK`, örnek veri setleri ve proje raporu.
  - **Mirali Teymur (455132):** Tetikleyiciler (`TRIGGER`), saklı yordamlar (`STORED PROCEDURE`), fonksiyonlar (`FUNCTION`), test doğrulamaları ve tanıtım videosu çekimi.
  - **Ortak:** Veritabanı tasarımı (3NF şema) ve Python (CustomTkinter) masaüstü uygulaması.
- **Klasör Yapısı:** Tüm SQL betikleri ve indeks karşılaştırma çıktıları `Otel Projesi Betiği/` altında, masaüstü uygulaması ve test veri betikleri `Masaustu_Uygulamasi/` altında düzenlenmiştir.

---

## 15. Sınırlar ve geliştirme önerileri

- **Parola saklama:** Mevcut sürümde `kullanici.sifre` düz metin olarak saklanmaktadır; üretim ortamı için `bcrypt` / `PBKDF2` ile tuzlu özetleme (hashing) eklenmelidir.
- **Tarihsel hizmet fiyatı:** `KonaklamaHizmeti` tablosu birim fiyatı anlık kopyalamak yerine `ekHizmet.hizmetFiyati` üzerinden hesaplar; gelecekte geçmiş fiyatların değişmemesi için `birimFiyat` sütunu eklenebilir.
- **Silme bütünlüğü:** Geçmiş rezervasyon, konaklama veya temizlik kayıtlarında kullanılmış oda, oda tipi, ek hizmet ve personel kayıtları `ON DELETE NO ACTION` yabancı anahtar kısıtları nedeniyle silinemez; yalnızca hiç işlem görmemiş kayıtlar silinebilir.
- **Geliştirme önerileri:** Rezervasyon onayında e-posta bildirimi, aylık doluluk ve gelir raporlarının `matplotlib` ile grafikleştirilmesi ve çok odalı grup rezervasyonu desteği.
