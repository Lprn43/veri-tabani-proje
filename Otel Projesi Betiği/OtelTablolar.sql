CREATE TABLE Otel (
    Otelid         INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    sehir          NVARCHAR(50) NOT NULL,
    ad             NVARCHAR(100) NOT NULL,
    yildizMiktari  INT NOT NULL,
    CONSTRAINT chk_Otel_yildiz CHECK (yildizMiktari BETWEEN 1 AND 5)
);

CREATE TABLE odaTipi (
    tipId       INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    Otelid      INT NOT NULL,
    tipAdi      NVARCHAR(50) NOT NULL,
    kapasite    INT NOT NULL,
    aciklama    NVARCHAR(300) NULL,
    temelFiyat  DECIMAL(10, 2) NOT NULL,
    CONSTRAINT fk_odaTipi_Otel FOREIGN KEY (Otelid) REFERENCES Otel(Otelid) ON DELETE NO ACTION,
    CONSTRAINT uq_odaTipi_Otel_tipAdi UNIQUE (Otelid, tipAdi),
    CONSTRAINT uq_odaTipi_Otel_tipId  UNIQUE (Otelid, tipId),
    CONSTRAINT chk_odaTipi_kapasite   CHECK (kapasite > 0),
    CONSTRAINT chk_odaTipi_temelFiyat CHECK (temelFiyat > 0)
);

CREATE TABLE oda (
    odaId      INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    Otelid     INT NOT NULL,
    odaTipiId  INT NOT NULL,
    odaNo      INT NOT NULL,
    kat        INT NOT NULL,
    durum      VARCHAR(20) NOT NULL CONSTRAINT df_oda_durum DEFAULT 'bos',
    CONSTRAINT fk_oda_Otel        FOREIGN KEY (Otelid) REFERENCES Otel(Otelid) ON DELETE NO ACTION,
    CONSTRAINT fk_oda_Otel_Tipi   FOREIGN KEY (Otelid, odaTipiId) REFERENCES odaTipi(Otelid, tipId) ON DELETE NO ACTION,
    CONSTRAINT uq_oda_Otel_odaNo  UNIQUE (Otelid, odaNo),
    CONSTRAINT chk_oda_durum      CHECK (durum IN ('bos', 'dolu', 'temizlikte', 'bakimda'))
);

CREATE TABLE sezonFiyati (
    fiyatId         INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    tipId           INT NOT NULL,
    baslangicTarih  DATE NOT NULL,
    bitisTarih      DATE NOT NULL,
    gecelikFiyat    DECIMAL(10, 2) NOT NULL,
    CONSTRAINT fk_sezonFiyati_odaTipi FOREIGN KEY (tipId) REFERENCES odaTipi(tipId) ON DELETE CASCADE,
    CONSTRAINT chk_sezonFiyati_tarih  CHECK (bitisTarih >= baslangicTarih),
    CONSTRAINT chk_sezonFiyati_fiyat  CHECK (gecelikFiyat >= 0)
);

CREATE TABLE Misafir (
    misafirId    INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    ad           NVARCHAR(50) NOT NULL,
    soyad        NVARCHAR(50) NOT NULL,
    TCpasaport   VARCHAR(20) NOT NULL,
    telNo        VARCHAR(20) NOT NULL,
    ePosta       NVARCHAR(100) NOT NULL,
    dogumTarihi  DATE NOT NULL,
    CONSTRAINT uq_Misafir_TCpasaport UNIQUE (TCpasaport),
    CONSTRAINT uq_Misafir_ePosta     UNIQUE (ePosta)
);

CREATE TABLE Personel (
    personelId  INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    Otelid      INT NOT NULL,
    ad          NVARCHAR(50) NOT NULL,
    soyAd       NVARCHAR(50) NOT NULL,
    gorev       VARCHAR(30) NOT NULL,
    iseGiris    DATE NOT NULL,
    aktif       BIT NOT NULL CONSTRAINT df_Personel_aktif DEFAULT 1,
    CONSTRAINT fk_Personel_Otel  FOREIGN KEY (Otelid) REFERENCES Otel(Otelid) ON DELETE NO ACTION,
    CONSTRAINT chk_Personel_gorev CHECK (gorev IN ('resepsiyon', 'temizlik', 'yonetici', 'teknik'))
);

CREATE TABLE kullanici (
    kulId        INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    kullaniciAd  NVARCHAR(50) NOT NULL,
    sifre        NVARCHAR(255) NOT NULL,
    rol          VARCHAR(20) NOT NULL,
    misafirId    INT NULL,
    personelId   INT NULL,
    CONSTRAINT uq_kullanici_kullaniciAd UNIQUE (kullaniciAd),
    CONSTRAINT fk_kullanici_Misafir     FOREIGN KEY (misafirId)  REFERENCES Misafir(misafirId)   ON DELETE CASCADE,
    CONSTRAINT fk_kullanici_Personel    FOREIGN KEY (personelId) REFERENCES Personel(personelId) ON DELETE CASCADE,
    CONSTRAINT chk_kullanici_rol        CHECK (rol IN ('misafir', 'resepsiyon', 'temizlik', 'yonetici')),
    CONSTRAINT chkKullaniciSahip        CHECK (
        (misafirId IS NOT NULL AND personelId IS NULL)
        OR (misafirId IS NULL AND personelId IS NOT NULL)
    )
);

CREATE UNIQUE NONCLUSTERED INDEX uq_kullanici_misafirId
    ON kullanici(misafirId) WHERE misafirId IS NOT NULL;
CREATE UNIQUE NONCLUSTERED INDEX uq_kullanici_personelId
    ON kullanici(personelId) WHERE personelId IS NOT NULL;

CREATE TABLE Rezervasyon (
    rezervasyonId    INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    misafirId        INT NOT NULL,
    odaId            INT NOT NULL,
    girisTarihi      DATE NOT NULL,
    cikisTarihi      DATE NOT NULL,
    kisiSayisi       INT NOT NULL CONSTRAINT df_Rezervasyon_kisiSayisi DEFAULT 1,
    durum            VARCHAR(20) NOT NULL CONSTRAINT df_Rezervasyon_durum DEFAULT 'beklemede',
    olusturmaTarihi  DATETIME2 NOT NULL CONSTRAINT df_Rezervasyon_olusturma DEFAULT SYSDATETIME(),
    CONSTRAINT fk_Rezervasyon_Misafir FOREIGN KEY (misafirId) REFERENCES Misafir(misafirId) ON DELETE NO ACTION,
    CONSTRAINT fk_Rezervasyon_Oda     FOREIGN KEY (odaId)     REFERENCES oda(odaId)         ON DELETE NO ACTION,
    CONSTRAINT chk_Rezervasyon_tarih  CHECK (cikisTarihi > girisTarihi),
    CONSTRAINT chk_Rezervasyon_kisi   CHECK (kisiSayisi > 0),
    CONSTRAINT chk_Rezervasyon_durum  CHECK (durum IN ('beklemede', 'onayli', 'tamamlandi', 'iptal'))
);

CREATE TABLE Konaklama (
    konaklamaId        INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    rezervasyonId      INT NOT NULL,
    gercekGirisTarihi  DATETIME2 NOT NULL CONSTRAINT df_Konaklama_giris DEFAULT SYSDATETIME(),
    gercekCikisTarihi  DATETIME2 NULL,
    islemPersonelId    INT NOT NULL,
    CONSTRAINT uq_Konaklama_rezervasyon UNIQUE (rezervasyonId),
    CONSTRAINT fk_Konaklama_Rezervasyon FOREIGN KEY (rezervasyonId)   REFERENCES Rezervasyon(rezervasyonId) ON DELETE NO ACTION,
    CONSTRAINT fk_Konaklama_Personel    FOREIGN KEY (islemPersonelId) REFERENCES Personel(personelId)       ON DELETE NO ACTION,
    CONSTRAINT chk_Konaklama_tarih      CHECK (gercekCikisTarihi IS NULL OR gercekCikisTarihi >= gercekGirisTarihi)
);

CREATE TABLE ekHizmet (
    hizmetId      INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    Otelid        INT NOT NULL,
    hizmetAdi     NVARCHAR(100) NOT NULL,
    hizmetFiyati  DECIMAL(10, 2) NOT NULL,
    CONSTRAINT fk_ekHizmet_Otel       FOREIGN KEY (Otelid) REFERENCES Otel(Otelid) ON DELETE NO ACTION,
    CONSTRAINT uq_ekHizmet_Otel_adi   UNIQUE (Otelid, hizmetAdi),
    CONSTRAINT chk_ekHizmet_fiyat     CHECK (hizmetFiyati >= 0)
);

CREATE TABLE KonaklamaHizmeti (
    konaklamaHizmetId  INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    konaklamaId        INT NOT NULL,
    ekHizmetId         INT NOT NULL,
    adet               INT NOT NULL CONSTRAINT df_KonaklamaHizmeti_adet DEFAULT 1,
    tarih              DATETIME2 NOT NULL CONSTRAINT df_KonaklamaHizmeti_tarih DEFAULT SYSDATETIME(),
    CONSTRAINT fk_KonaklamaHizmeti_Konaklama FOREIGN KEY (konaklamaId) REFERENCES Konaklama(konaklamaId) ON DELETE CASCADE,
    CONSTRAINT fk_KonaklamaHizmeti_ekHizmet  FOREIGN KEY (ekHizmetId)  REFERENCES ekHizmet(hizmetId)      ON DELETE NO ACTION,
    CONSTRAINT chk_KonaklamaHizmeti_adet     CHECK (adet > 0)
);

CREATE TABLE Odeme (
    odemeId      INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    konaklamaId  INT NOT NULL,
    tutar        DECIMAL(10, 2) NOT NULL,
    odemeTuru    VARCHAR(20) NOT NULL,
    tarih        DATETIME2 NOT NULL CONSTRAINT df_Odeme_tarih DEFAULT SYSDATETIME(),
    CONSTRAINT fk_Odeme_Konaklama FOREIGN KEY (konaklamaId) REFERENCES Konaklama(konaklamaId) ON DELETE NO ACTION,
    CONSTRAINT chk_Odeme_tutar    CHECK (tutar >= 0),
    CONSTRAINT chk_Odeme_tur      CHECK (odemeTuru IN ('nakit', 'kart'))
);

CREATE TABLE temizlikKaydi (
    temizlikKaydiId  INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    PersonelId       INT NOT NULL,
    odaId            INT NOT NULL,
    tarih            DATETIME2 NOT NULL CONSTRAINT df_temizlikKaydi_tarih DEFAULT SYSDATETIME(),
    durum            VARCHAR(20) NOT NULL,
    CONSTRAINT fk_temizlikKaydi_Personel FOREIGN KEY (PersonelId) REFERENCES Personel(personelId) ON DELETE NO ACTION,
    CONSTRAINT fk_temizlikKaydi_Oda      FOREIGN KEY (odaId)      REFERENCES oda(odaId)               ON DELETE NO ACTION,
    CONSTRAINT chk_temizlikKaydi_durum   CHECK (durum IN ('temizlendi', 'bakimda'))
);

CREATE TABLE islemLog (
    islemId      INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    islemTarihi  DATETIME2 NOT NULL CONSTRAINT df_islemLog_tarih DEFAULT SYSDATETIME(),
    tabloAdi     VARCHAR(50) NOT NULL,
    kayitId      INT NOT NULL,
    islemTuru    VARCHAR(10) NOT NULL,
    kullaniciId  INT NULL,
    eskiVeri     NVARCHAR(MAX) NULL,
    yeniVeri     NVARCHAR(MAX) NULL,
    CONSTRAINT chk_islemLog_tur CHECK (islemTuru IN ('INSERT', 'UPDATE', 'DELETE'))
);
GO
