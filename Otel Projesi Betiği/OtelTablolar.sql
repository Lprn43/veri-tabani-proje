Create table Otel(
Otelid int Identity(1,1) primary key not null,
sehir varchar(20) NOT NULL,
ad varchar(50) NOT NULL,
yildizMiktari int Not Null,
constraint chk_yildiz
check(yildizMiktari between 1 and 5)
--çoklu otel desteği için ayrı bir otel tablosu oluşturup diğer gerekli tablolara bağlıyoruz
);

create table odaTipi(
tipId int Identity(1,1) primary key not null,
tipAdi varchar(20)not null,
kapasite int not Null,
aciklama varchar(300),
temelFiyat float NOT NULL
constraint chk_temelFiyat
check(temelFiyat>0),
Otelid int not null,
constraint fk_odaTipi_Otel
foreign key(Otelid) references Otel(Otelid)
);

create table oda(
odaId int identity(1,1) primary key not null,
odaNo int not null,
kat int not null,
durum varchar(20) not null,
Otelid int not null,
constraint fk_oda_Otel
foreign key(Otelid) references Otel(Otelid),
  odaTipiId int not null
  constraint fk_odaTipi
  foreign key(odaTipiId) references odaTipi(tipId)
);

create table sezonFiyati(
fiyatId int identity(1,1) primary key not null,
tipId int not null,
Constraint fk_sezonFiyati_odaTipi
Foreign key(tipId)
References odaTipi(tipId),
baslangicTarih date not null,
bitisTarih date not null,
gecelikFiyat float not null
);

create table Misafir(
misafirId int not null primary key identity(1,1),
ad varchar(20) not Null,
soyad varchar(20) not null,
TCpasaport varchar(11) not null,
telNo varchar(11) not null,
ePosta varchar(50) not null,
dogumTarihi date not null
);

create table Personel(
personelId int primary key identity(1,1),
ad varchar(20) not null,
soyAd varchar(20) not null,
gorev varchar(50) not null,
iseGiris date not null,
Otelid int not null,
constraint fk_Personel_Otel
foreign key(Otelid) references Otel(Otelid)
);

create table kullanici(
kulId int not null primary key identity(1,1),
kullaniciAd varchar(20),
sifre varchar(20),
rol varchar(20)not null,
misafirId int,
Constraint fk_kullanici_Misafir
Foreign key(misafirId)
References Misafir(misafirId),
personelId int,
Constraint fk_kullanici_Personel
Foreign key(personelId)
references Personel(personelId),
constraint chkKullaniciSahip check(
(misafirId is not null and personelId is null)
or (misafirId is null and personelId is not null))
);

create table Rezervasyon(
rezervasyonId int not null primary key identity(1,1),
misafirId int not null,
Constraint fk_Rezervasyon_Misafir
Foreign key(misafirId)
References Misafir(misafirId),
odaId int not null,
Constraint fk_Rezervasyon_Oda
Foreign key(odaId)
References oda(odaId),
girisTarihi date not null,
cikisTarihi date not null,
durum varchar(20) not null,
olusturmaTarihi date not null
);

create table Konaklama(
konaklamaId int not null primary key identity(1,1),
rezervasyonId int not null,
constraint fk_Konaklama_Rezervasyon
Foreign key(rezervasyonId)
References Rezervasyon(rezervasyonId),
gercekGirisTarihi date,
gercekCikisTarihi date,
islemPersonelId int not null,
constraint fk_Konaklama_Personel
foreign key(islemPersonelId)
references personel(personelId));

create table ekHizmet(
hizmetId int not null primary key identity(1,1),
hizmetAdi varchar(20) not null,
Otelid int not null,
constraint fk_ekHizmet_Otel
foreign key(Otelid) references Otel(Otelid),
hizmetFiyati float not null);

create table KonaklamaHizmeti(
konaklamaHizmetId int not null primary key identity(1,1),
konaklamaId int not null,
constraint fk_KonaklamaHizmeti_Konaklama
foreign key(konaklamaId) references Konaklama(konaklamaId),
ekHizmetId int,
constraint fk_KonaklamaHizmeti_ekHizmet
foreign key(ekHizmetId) references ekHizmet(hizmetId),
adet int,
tarih date
);

create table Odeme(
odemeId int not null identity(1,1) primary key,
konaklamaId int not null,
constraint fk_Odeme_Konaklama
foreign key(konaklamaId) references Konaklama(konaklamaId),
tutar float not null,
odemeTuru varchar(20) not null,
tarih date not null
);

create table temizlikKaydi(
temizlikKaydiId int not null identity(1,1) primary key,
PersonelId int not null,
constraint fk_temizlikKaydi_Personel
foreign key(PersonelId)
references personel(personelId),
odaId int not null,
constraint fk_temizlikKaydi_Oda
foreign key(odaId) references oda(odaId),
tarih date not null,
durum varchar(20) not null
);

create table islemLog(
islemTarihi DATETIME2 not null default sysdatetime(),
islemId int not null identity(1,1) primary key,
tabloAdi varchar(30) not null,
kayitId int not null
);
