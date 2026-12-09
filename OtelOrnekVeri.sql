
USE veritabaniProje;
GO
SET NOCOUNT ON;

INSERT INTO Otel (sehir, ad, yildizMiktari) VALUES
('İstanbul', 'Grand Bera Hotel', 5),
('Antalya', 'Sunset Resort', 4),
('Kapadokya', 'Cave Suites', 3);

INSERT INTO odaTipi (tipAdi, kapasite, aciklama, temelFiyat, Otelid) VALUES
/* Otel 1 – Grand Bera */
('Standart', 2, 'Şehir manzaralı standart oda', 1500, 1),
('Deluxe', 2, 'Deniz manzaralı geniş oda', 2500, 1),
('Junior Suite', 3, 'Oturma grubu + jakuzi', 4000, 1),
('King Suite', 4, '2 yatak odası + salon', 6500, 1),
/* Otel 2 – Sunset Resort */
('Standart', 2, 'Bahçe manzaralı', 1200, 2),
('Family', 4, '2 yatak odası, balkon', 2200, 2),
('Deluxe Sea', 2, 'Deniz manzaralı, özel balkon', 3000, 2),
('Royal Villa', 6, 'Özel havuzlu villa', 8000, 2),
/* Otel 3 – Cave Suites */
('Standard Cave', 2, 'Tarihi mağara odası', 1000, 3),
('Deluxe Cave', 2, 'Jakuzi + şöminelik', 1800, 3),
('Family Cave', 4, '2 odalı aile mağarası', 2800, 3),
('Honeymoon Cave', 2, 'Niğdelik çiftler için özel', 3500, 3);


-- Otel 1 (odaId 1-8)
INSERT INTO oda (odaNo, kat, durum, Otelid) VALUES
(101, 1, 'Boş', 1), (102, 1, 'Boş', 1),        -- Standart
(201, 2, 'Boş', 1), (202, 2, 'Boş', 1),        -- Deluxe
(301, 3, 'Boş', 1), (302, 3, 'Boş', 1),        -- Junior Suite
(401, 4, 'Boş', 1), (402, 4, 'Boş', 1);        -- King Suite
-- Otel 2 (odaId 9-16)
INSERT INTO oda (odaNo, kat, durum, Otelid) VALUES
(101, 1, 'Boş', 2), (102, 1, 'Boş', 2),        -- Standart
(201, 2, 'Boş', 2), (202, 2, 'Boş', 2),        -- Family
(301, 3, 'Boş', 2), (302, 3, 'Boş', 2),        -- Deluxe Sea
(401, 4, 'Boş', 2), (402, 4, 'Boş', 2);        -- Royal Villa
-- Otel 3 (odaId 17-24)
INSERT INTO oda (odaNo, kat, durum, Otelid) VALUES
(1, 1, 'Boş', 3), (2, 1, 'Boş', 3),            -- Standard Cave
(11, 1, 'Boş', 3), (12, 1, 'Boş', 3),          -- Deluxe Cave
(21, 2, 'Boş', 3), (22, 2, 'Boş', 3),          -- Family Cave
(31, 3, 'Boş', 3), (32, 3, 'Boş', 3);          -- Honeymoon Cave


INSERT INTO sezonFiyati (tipId, baslangicTarih, bitisTarih, gecelikFiyat) VALUES
/* Otel 1 tipleri (tipId 1-4) */
(1, '2025-01-01', '2025-05-31', 1400), (1, '2025-06-01', '2025-09-30', 1800), (1, '2025-10-01', '2025-12-31', 1500),
(2, '2025-01-01', '2025-05-31', 2300), (2, '2025-06-01', '2025-09-30', 2900), (2, '2025-10-01', '2025-12-31', 2500),
(3, '2025-01-01', '2025-05-31', 3700), (3, '2025-06-01', '2025-09-30', 4500), (3, '2025-10-01', '2025-12-31', 4000),
(4, '2025-01-01', '2025-05-31', 6000), (4, '2025-06-01', '2025-09-30', 7200), (4, '2025-10-01', '2025-12-31', 6500),
/* Otel 2 tipleri (tipId 5-8) */
(5, '2025-01-01', '2025-05-31', 1100), (5, '2025-06-01', '2025-09-30', 1400), (5, '2025-10-01', '2025-12-31', 1200),
(6, '2025-01-01', '2025-05-31', 2000), (6, '2025-06-01', '2025-09-30', 2600), (6, '2025-10-01', '2025-12-31', 2200),
(7, '2025-01-01', '2025-05-31', 2700), (7, '2025-06-01', '2025-09-30', 3400), (7, '2025-10-01', '2025-12-31', 3000),
(8, '2025-01-01', '2025-05-31', 7200), (8, '2025-06-01', '2025-09-30', 9000), (8, '2025-10-01', '2025-12-31', 8000),
/* Otel 3 tipleri (tipId 9-12) */
(9, '2025-01-01', '2025-05-31',  900), (9, '2025-06-01', '2025-09-30', 1200), (9, '2025-10-01', '2025-12-31', 1000),
(10,'2025-01-01', '2025-05-31', 1600), (10,'2025-06-01', '2025-09-30', 2000), (10,'2025-10-01', '2025-12-31', 1800),
(11,'2025-01-01', '2025-05-31', 2500), (11,'2025-06-01', '2025-09-30', 3200), (11,'2025-10-01', '2025-12-31', 2800),
(12,'2025-01-01', '2025-05-31', 3100), (12,'2025-06-01', '2025-09-30', 3800), (12,'2025-10-01', '2025-12-31', 3500);

 --  5. MİSAFİRLER (60 kişi)

INSERT INTO Misafir (ad, soyad, TCpasaport, telNo, ePosta, dogumTarihi) VALUES
('Ahmet','Yılmaz','12345678901','5551112233','ahmet.yilmaz@mail.com','1985-03-12'),
('Ayşe','Kaya','12345678902','5552223344','ayse.kaya@mail.com','1990-07-21'),
('Mehmet','Demir','12345678903','5553334455','mehmet.demir@mail.com','1978-11-05'),
('Fatma','Çelik','12345678904','5554445566','fatma.celik@mail.com','1995-01-30'),
('Ali','Şahin','12345678905','5555556677','ali.sahin@mail.com','1982-09-17'),
('Elif','Yıldız','12345678906','5556667788','elif.yildiz@mail.com','1998-04-25'),
('Hasan','Öztürk','12345678907','5557778899','hasan.ozturk@mail.com','1988-12-03'),
('Zeynep','Aydın','12345678908','5558889900','zeynep.aydin@mail.com','1993-06-14'),
('Mustafa','Arslan','12345678909','5559990011','mustafa.arslan@mail.com','1975-08-22'),
('Sibel','Doğan','12345678910','5550001122','sibel.dogan@mail.com','1991-02-28'),
('Ömer','Kılıç','12345678911','5551112234','omer.kilic@mail.com','1987-10-10'),
('Merve','Aslan','12345678912','5552223345','merve.aslan@mail.com','1996-05-05'),
('İbrahim','Koç','12345678913','5553334456','ibrahim.koc@mail.com','1980-12-19'),
('Ceren','Kurt','12345678914','5554445567','ceren.kurt@mail.com','1999-03-08'),
('Burak','Özkan','12345678915','5555556678','burak.ozkan@mail.com','1983-07-27'),
('Deniz','Şen','12345678916','5556667789','deniz.sen@mail.com','1994-11-11'),
('Emre','Kara','12345678917','5557778890','emre.kara@mail.com','1989-01-23'),
('Seda','Yalçın','12345678918','5558889901','seda.yalcin@mail.com','1992-06-16'),
('Volkan','Erdoğan','12345678919','5559990012','volkan.erdogan@mail.com','1977-09-09'),
('Gamze','Çetin','12345678920','5550001123','gamze.cetin@mail.com','1997-04-02'),
-- 21-40 
('Cem','Aksoy','12345678921','5551112235','cem.aksoy@mail.com','1986-08-15'),
('Derya','Taş','12345678922','5552223346','derya.tas@mail.com','1990-12-20'),
('Furkan','Polat','12345678923','5553334457','furkan.polat@mail.com','1995-02-28'),
('Buse','Kocaman','12345678924','5554445568','buse.kocaman@mail.com','1993-07-07'),
('Onur','Güneş','12345678925','5555556679','onur.gunes@mail.com','1984-10-10'),
('Esra','Özdemir','12345678926','5556667780','esra.ozdemir@mail.com','1998-01-18'),
('Kaan','Acar','12345678927','5557778891','kaan.acar@mail.com','1981-05-25'),
('Pelin','Yılmazer','12345678928','5558889902','pelin.yilmazer@mail.com','1996-09-30'),
('Tolga','Korkmaz','12345678929','5559990013','tolga.korkmaz@mail.com','1987-03-14'),
('İlayda','Çakır','12345678930','5550001124','ilayda.cakir@mail.com','1994-11-22'),
-- 41-60 
('Serkan','Özkaya','12345678931','5551112236','serkan.ozkaya@mail.com','1982-06-08'),
('Nazlı','Büyük','12345678932','5552223347','nazli.buyuk@mail.com','1991-10-17'),
('Ege','Köse','12345678933','5553334458','ege.kose@mail.com','1999-02-21'),
('Meltem','Şimşek','12345678934','5554445569','meltem.simsek@mail.com','1985-07-12'),
('Alper','Güler','12345678935','5555556670','alper.guler@mail.com','1997-12-03'),
('Cansu','Uzun','12345678936','5556667781','cansu.uzun@mail.com','1992-04-29'),
('Barış','Aydoğan','12345678937','5557778892','baris.aydogan@mail.com','1988-08-19'),
('Selin','Turan','12345678938','5558889903','selin.turan@mail.com','1995-01-24'),
('Umut','Kaya','12345678939','5559990014','umut.kaya@mail.com','1983-11-06'),
('Yağmur','Demirci','12345678940','5550001125','yagmur.demirci@mail.com','1990-05-13');


  -- 6. PERSONEL (her otel 4 kişi = 12)

INSERT INTO Personel (ad, soyAd, gorev, iseGiris, Otelid) VALUES
('Can','Yıldırım','Resepsiyon Şefi','2020-01-15',1),
('Elif','Koç','Kat Görevlisi','2021-03-10',1),
('Mert','Aydın','Teknik Servis','2019-06-20',1),
('Sude','Çetin','Genel Müdür Yard.','2018-09-01',1),
('Onur','Kaya','Resepsiyon Şefi','2020-02-20',2),
('Zeynep','Öz','Kat Görevlisi','2021-05-12',2),
('Kaan','Demir','Teknik Servis','2019-11-05',2),
('Buse','Yılmaz','Genel Müdür Yard.','2018-12-10',2),
('Emre','Şahin','Resepsiyon Şefi','2020-04-01',3),
('Pelin','Arslan','Kat Görevlisi','2021-07-18',3),
('Volkan','Kurt','Teknik Servis','2019-08-22',3),
('Ceren','Öztürk','Genel Müdür Yard.','2018-10-30',3);


--   7. KULLANICI (misafir + personel hesapları)

-- Misafir kullanıcıları (ilk 20 misafir)
INSERT INTO kullanici (kullaniciAd, sifre, rol, misafirId) VALUES
('ahmet_y','1234','Misafir',1), ('ayse_k','1234','Misafir',2), ('mehmet_d','1234','Misafir',3),
('fatma_c','1234','Misafir',4), ('ali_s','1234','Misafir',5), ('elif_y','1234','Misafir',6),
('hasan_o','1234','Misafir',7), ('zeynep_a','1234','Misafir',8), ('mustafa_a','1234','Misafir',9),
('sibel_d','1234','Misafir',10), ('omer_k','1234','Misafir',11), ('merve_a','1234','Misafir',12),
('ibrahim_k','1234','Misafir',13), ('ceren_k','1234','Misafir',14), ('burak_o','1234','Misafir',15),
('deniz_s','1234','Misafir',16), ('emre_k','1234','Misafir',17), ('seda_y','1234','Misafir',18),
('volkan_e','1234','Misafir',19), ('gamze_c','1234','Misafir',20);
-- Personel kullanıcıları
INSERT INTO kullanici (kullaniciAd, sifre, rol, personelId) VALUES
('can_y','1234','Personel',1), ('elif_k','1234','Personel',2), ('mert_a','1234','Personel',3),
('sude_c','1234','Personel',4), ('onur_k','1234','Personel',5), ('zeynep_o','1234','Personel',6),
('kaan_d','1234','Personel',7), ('buse_y','1234','Personel',8), ('emre_s','1234','Personel',9),
('pelin_a','1234','Personel',10), ('volkan_k','1234','Personel',11), ('ceren_o','1234','Personel',12);


--   8. EK HİZMETLER (her otel 4 hizmet)

INSERT INTO ekHizmet (hizmetAdi, Otelid, hizmetFiyati) VALUES
('Kahvaltı',1,250),('SPA',1,500),('Minibar',1,150),('Havalimanı Transferi',1,400),
('Kahvaltı',2,200),('SPA',2,450),('Minibar',2,120),('Havalimanı Transferi',2,350),
('Kahvaltı',3,180),('SPA',3,400),('Minibar',3,100),('Havalimanı Transferi',3,300);


--   9. REZERVASYONLAR (210 adet – rastgele dağıtım)
--     Basit mantık: misafir 1-60, oda 1-24, tarihler 2025 yılı içinde

-- Yardımcı: 210 satır tek tek yazmak yerine döngü ile INSERT
DECLARE @i INT = 1, @misafir INT, @oda INT, @giris DATE, @cikis DATE, @durum VARCHAR(20), @olusturma DATE;
WHILE @i <= 210
BEGIN
    SET @misafir = 1 + (@i % 60);                     -- 1-60
    SET @oda = 1 + (@i % 24);                         -- 1-24
    SET @giris = DATEADD(DAY, (@i * 3) % 365, '2025-01-01');
    SET @cikis = DATEADD(DAY, 2 + (@i % 5), @giris);  -- 2-6 gece
    SET @durum = CASE @i % 4 WHEN 0 THEN 'İptal' WHEN 1 THEN 'Tamamlandı' WHEN 2 THEN 'Onaylandı' ELSE 'Aktif' END;
    SET @olusturma = DATEADD(DAY, -ABS(CHECKSUM(NEWID())) % 30, @giris);

    INSERT INTO Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, durum, olusturmaTarihi)
    VALUES (@misafir, @oda, @giris, @cikis, @durum, @olusturma);

    SET @i += 1;
END;


--   10. KONAKLAMALAR (sadece Onaylandı/Aktif rezervasyonlar için)

INSERT INTO Konaklama (rezervasyonId, gercekGirisTarihi, gercekCikisTarihi, islemPersonelId)
SELECT r.rezervasyonId,
       r.girisTarihi,
       CASE WHEN r.durum = 'Tamamlandı' THEN r.cikisTarihi ELSE NULL END,
       CASE r.odaId % 12 + 1 WHEN 1 THEN 1 WHEN 2 THEN 2 WHEN 3 THEN 3 WHEN 4 THEN 4
                             WHEN 5 THEN 5 WHEN 6 THEN 6 WHEN 7 THEN 7 WHEN 8 THEN 8
                             WHEN 9 THEN 9 WHEN 10 THEN 10 WHEN 11 THEN 11 ELSE 12 END
FROM Rezervasyon r
WHERE r.durum IN ('Onaylandı','Aktif','Tamamlandı');


--   11. KONAKLAMA HİZMETLERİ (rastgele 0-3 hizmet/konaklama)
INSERT INTO KonaklamaHizmeti (konaklamaId, ekHizmetId, adet, tarih)
SELECT k.konaklamaId,
       1 + (ABS(CHECKSUM(NEWID())) % 12),  -- 1-12 hizmet
       1 + (ABS(CHECKSUM(NEWID())) % 3),
       DATEADD(DAY, ABS(CHECKSUM(NEWID())) % 5, k.gercekGirisTarihi)
FROM Konaklama k
CROSS APPLY (VALUES (1),(2),(3)) n(x)  -- her konaklama max 3 hizmet
WHERE ABS(CHECKSUM(NEWID())) % 3 > 0;  -- ~%66 ihtimalle ekle


 --  12. ÖDEMELER (her konaklama için 1-2 ödeme)

INSERT INTO Odeme (konaklamaId, tutar, odemeTuru, tarih)
SELECT k.konaklamaId,
       CAST(ROUND(500 + RAND(CHECKSUM(NEWID())) * 5000, 2) AS FLOAT),
       CASE ABS(CHECKSUM(NEWID())) % 3 WHEN 0 THEN 'Nakit' WHEN 1 THEN 'Kart' ELSE 'Havale' END,
       DATEADD(DAY, ABS(CHECKSUM(NEWID())) % 2, k.gercekGirisTarihi)
FROM Konaklama k
CROSS APPLY (VALUES (1),(2)) p(x)
WHERE ABS(CHECKSUM(NEWID())) % 2 = 0;

INSERT INTO temizlikKaydi (PersonelId, odaId, tarih, durum)
SELECT 1 + (ABS(CHECKSUM(NEWID())) % 12),  -- personel 1-12
       o.odaId,
       DATEADD(DAY, -ABS(CHECKSUM(NEWID())) % 30, GETDATE()),
       CASE ABS(CHECKSUM(NEWID())) % 3 WHEN 0 THEN 'Bekliyor' WHEN 1 THEN 'Yapılıyor' ELSE 'Tamamlandı' END
FROM oda o
CROSS APPLY (VALUES (1),(2),(3),(4),(5),(6),(7),(8)) t(x)
WHERE ABS(CHECKSUM(NEWID())) % 4 > 0;


