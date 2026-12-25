import pyodbc

class Database:
    """MSSQL veritabanı bağlantı ve sorgu yöneticisi."""

    def __init__(self, server=r"localhost", database="veritabaniproje", username="", password="", trusted=True):
        self.server = server
        self.database = database
        self.username = username
        self.password = password
        self.trusted = trusted
        self.conn = None

    @staticmethod
    def available_drivers():
        preferred = [
            "ODBC Driver 18 for SQL Server",
            "ODBC Driver 17 for SQL Server",
            "SQL Server Native Client 11.0",
            "SQL Server",
        ]
        installed = pyodbc.drivers()
        ordered = [d for d in preferred if d in installed]
        for d in installed:
            if "SQL Server" in d and d not in ordered:
                ordered.append(d)
        return ordered or ["SQL Server"]

    def connect(self):
        drivers = self.available_drivers()
        last_err = None
        for drv in drivers:
            try:
                auth = (
                    "Trusted_Connection=yes;"
                    if self.trusted
                    else f"UID={self.username};PWD={self.password};"
                )
                extra = "TrustServerCertificate=yes;" if "18" in drv or "17" in drv else ""
                conn_str = (
                    f"DRIVER={{{drv}}};"
                    f"SERVER={self.server};"
                    f"DATABASE={self.database};"
                    f"{auth}{extra}"
                )
                self.conn = pyodbc.connect(conn_str, timeout=5)
                return True, f"Bağlandı ({drv})"
            except Exception as exc:
                last_err = exc
        return False, str(last_err)

    def close(self):
        if self.conn:
            try:
                self.conn.close()
            except Exception:
                pass
            self.conn = None

    def query(self, sql, params=()):
        cur = self.conn.cursor()
        cur.execute(sql, params)
        cols = [c[0] for c in cur.description] if cur.description else []
        rows = [dict(zip(cols, r)) for r in cur.fetchall()] if cur.description else []
        cur.close()
        return rows

    def execute(self, sql, params=(), commit=True):
        cur = self.conn.cursor()
        cur.execute(sql, params)
        if commit:
            self.conn.commit()
        cur.close()

    def login(self, username, password):
        rows = self.query(
            """
            SELECT k.kulId, k.kullaniciAd, k.rol, k.misafirId, k.personelId,
                   m.ad AS misafirAd, m.soyad AS misafirSoyad,
                   p.ad AS personelAd, p.soyAd AS personelSoyad, p.Otelid AS personelOtelId
            FROM kullanici k
            LEFT JOIN Misafir m ON k.misafirId = m.misafirId
            LEFT JOIN Personel p ON k.personelId = p.personelId
            WHERE k.kullaniciAd = ? AND k.sifre = ?
            """,
            (username, password),
        )
        return rows[0] if rows else None

    def register_guest(self, ad, soyad, tc, tel, eposta, dogum, kullanici_ad, sifre):
        cur = self.conn.cursor()
        try:
            exists = self.query("SELECT 1 FROM kullanici WHERE kullaniciAd = ?", (kullanici_ad,))
            if exists:
                raise ValueError("Bu kullanıcı adı zaten kullanılıyor.")
            cur.execute(
                """
                SET NOCOUNT ON;
                INSERT INTO Misafir (ad, soyad, TCpasaport, telNo, ePosta, dogumTarihi)
                VALUES (?, ?, ?, ?, ?, ?);
                SELECT CAST(SCOPE_IDENTITY() AS INT);
                """,
                (ad, soyad, tc, tel, eposta, dogum),
            )
            misafir_id = cur.fetchone()[0]
            cur.execute(
                """
                INSERT INTO kullanici (kullaniciAd, sifre, rol, misafirId, personelId)
                VALUES (?, ?, 'misafir', ?, NULL)
                """,
                (kullanici_ad, sifre, misafir_id),
            )
            self.conn.commit()
            return misafir_id
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cur.close()

    def get_hotels(self):
        return self.query("SELECT Otelid, ad, sehir, yildizMiktari FROM Otel ORDER BY Otelid")

    def get_room_types(self, otel_id=None):
        if otel_id:
            return self.query(
                "SELECT tipId, tipAdi, kapasite, aciklama, temelFiyat, Otelid FROM odaTipi WHERE Otelid = ? ORDER BY tipId",
                (otel_id,),
            )
        return self.query("SELECT tipId, tipAdi, kapasite, aciklama, temelFiyat, Otelid FROM odaTipi ORDER BY tipId")

    def search_available_rooms(self, otel_id, tip_id, giris, cikis):
        try:
            return self.query(
                "EXEC bosOdaListeleme @odaTipi=?, @otelId=?, @baslangicTarihi=?, @bitisTarihi=?",
                (tip_id, otel_id, giris, cikis),
            )
        except Exception:
            return self.query(
                """
                SELECT o.odaId, o.odaNo, o.kat, o.durum, ot.tipAdi, ot.kapasite, ot.temelFiyat
                FROM oda o
                JOIN odaTipi ot ON o.odaTipiId = ot.tipId
                WHERE o.Otelid = ?
                  AND o.odaTipiId = ?
                  AND o.durum IN ('Bos', 'Boş')
                  AND NOT EXISTS (
                      SELECT 1 FROM Rezervasyon r
                      WHERE r.odaId = o.odaId
                        AND r.durum NOT IN ('Iptal', 'İptal')
                        AND ? < r.cikisTarihi
                        AND ? > r.girisTarihi
                  )
                ORDER BY o.odaNo
                """,
                (otel_id, tip_id, giris, cikis),
            )

    def create_reservation(self, misafir_id, oda_id, giris, cikis):
        self.execute(
            """
            INSERT INTO Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, durum, olusturmaTarihi)
            VALUES (?, ?, ?, ?, 'Onayli', CAST(GETDATE() AS DATE))
            """,
            (misafir_id, oda_id, giris, cikis),
        )

    def get_guest_reservations(self, misafir_id):
        return self.query(
            """
            SELECT r.rezervasyonId, h.ad AS otel, o.odaNo, ot.tipAdi, r.girisTarihi, r.cikisTarihi, r.durum, r.olusturmaTarihi
            FROM Rezervasyon r
            JOIN oda o ON r.odaId = o.odaId
            JOIN odaTipi ot ON o.odaTipiId = ot.tipId
            JOIN Otel h ON o.Otelid = h.Otelid
            WHERE r.misafirId = ?
            ORDER BY r.rezervasyonId DESC
            """,
            (misafir_id,),
        )

    def cancel_reservation(self, rez_id, misafir_id):
        self.execute(
            "UPDATE Rezervasyon SET durum = 'Iptal' WHERE rezervasyonId = ? AND misafirId = ? AND durum IN ('Beklemede', 'Onayli')",
            (rez_id, misafir_id),
        )

    def get_guest_stays(self, misafir_id):
        return self.query(
            """
            SELECT k.konaklamaId, h.ad AS otel, o.odaNo, k.gercekGirisTarihi, k.gercekCikisTarihi,
                   ISNULL((SELECT SUM(od.tutar) FROM Odeme od WHERE od.konaklamaId = k.konaklamaId), 0) AS odenenTutar
            FROM Konaklama k
            JOIN Rezervasyon r ON k.rezervasyonId = r.rezervasyonId
            JOIN oda o ON r.odaId = o.odaId
            JOIN Otel h ON o.Otelid = h.Otelid
            WHERE r.misafirId = ?
            ORDER BY k.konaklamaId DESC
            """,
            (misafir_id,),
        )

    def get_today_checkins_outs(self):
        return self.query(
            """
            SELECT r.rezervasyonId, m.ad + ' ' + m.soyad AS misafir, m.TCpasaport,
                   h.ad AS otel, o.odaNo, r.girisTarihi, r.cikisTarihi, r.durum,
                   k.konaklamaId, k.gercekGirisTarihi, k.gercekCikisTarihi
            FROM Rezervasyon r
            JOIN Misafir m ON r.misafirId = m.misafirId
            JOIN oda o ON r.odaId = o.odaId
            JOIN Otel h ON o.Otelid = h.Otelid
            LEFT JOIN Konaklama k ON r.rezervasyonId = k.rezervasyonId
            WHERE r.durum NOT IN ('Iptal', 'İptal')
            ORDER BY r.rezervasyonId DESC
            """
        )

    def check_in(self, rez_id, personel_id):
        cur = self.conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO Konaklama (rezervasyonId, gercekGirisTarihi, gercekCikisTarihi, islemPersonelId)
                VALUES (?, CAST(GETDATE() AS DATE), NULL, ?)
                """,
                (rez_id, personel_id),
            )
            cur.execute(
                """
                UPDATE oda SET durum = 'Dolu'
                WHERE odaId = (SELECT odaId FROM Rezervasyon WHERE rezervasyonId = ?)
                """,
                (rez_id,),
            )
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cur.close()

    def get_extra_services(self, otel_id=None):
        if otel_id:
            return self.query(
                "SELECT hizmetId, hizmetAdi, hizmetFiyati, Otelid FROM ekHizmet WHERE Otelid = ? ORDER BY hizmetId",
                (otel_id,),
            )
        return self.query("SELECT hizmetId, hizmetAdi, hizmetFiyati, Otelid FROM ekHizmet ORDER BY hizmetId")

    def add_stay_service(self, konaklama_id, hizmet_id, adet):
        self.execute(
            """
            INSERT INTO KonaklamaHizmeti (konaklamaId, ekHizmetId, adet, tarih)
            VALUES (?, ?, ?, CAST(GETDATE() AS DATE))
            """,
            (konaklama_id, hizmet_id, adet),
        )

    def calculate_stay_total(self, konaklama_id):
        rows = self.query(
            """
            SELECT DATEDIFF(DAY, r.girisTarihi, r.cikisTarihi) AS gece,
                   ot.temelFiyat,
                   ISNULL((SELECT SUM(kh.adet * eh.hizmetFiyati)
                           FROM KonaklamaHizmeti kh
                           JOIN ekHizmet eh ON kh.ekHizmetId = eh.hizmetId
                           WHERE kh.konaklamaId = k.konaklamaId), 0) AS hizmetToplam
            FROM Konaklama k
            JOIN Rezervasyon r ON k.rezervasyonId = r.rezervasyonId
            JOIN oda o ON r.odaId = o.odaId
            JOIN odaTipi ot ON o.odaTipiId = ot.tipId
            WHERE k.konaklamaId = ?
            """,
            (konaklama_id,),
        )
        if not rows:
            return 0.0
        row = rows[0]
        gece = max(1, int(row["gece"] or 1))
        return float(gece * row["temelFiyat"] + row["hizmetToplam"])

    def check_out(self, konaklama_id, odeme_turu):
        tutar = self.calculate_stay_total(konaklama_id)
        cur = self.conn.cursor()
        try:
            cur.execute(
                "UPDATE Konaklama SET gercekCikisTarihi = CAST(GETDATE() AS DATE) WHERE konaklamaId = ? AND gercekCikisTarihi IS NULL",
                (konaklama_id,),
            )
            if cur.rowcount == 0:
                raise ValueError("Konaklama bulunamadı veya zaten çıkış yapılmış.")
            cur.execute(
                "UPDATE Rezervasyon SET durum = 'Tamamlandi' WHERE rezervasyonId = (SELECT rezervasyonId FROM Konaklama WHERE konaklamaId = ?)",
                (konaklama_id,),
            )
            cur.execute(
                "UPDATE oda SET durum = 'Temizlikte' WHERE odaId = (SELECT r.odaId FROM Konaklama k JOIN Rezervasyon r ON k.rezervasyonId = r.rezervasyonId WHERE k.konaklamaId = ?)",
                (konaklama_id,),
            )
            cur.execute(
                "INSERT INTO Odeme (konaklamaId, tutar, odemeTuru, tarih) VALUES (?, ?, ?, CAST(GETDATE() AS DATE))",
                (konaklama_id, tutar, odeme_turu),
            )
            self.conn.commit()
            return tutar
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cur.close()

    def get_rooms(self):
        return self.query(
            """
            SELECT o.odaId, h.ad AS otel, o.odaNo, o.kat, ot.tipAdi, o.durum
            FROM oda o
            JOIN Otel h ON o.Otelid = h.Otelid
            JOIN odaTipi ot ON o.odaTipiId = ot.tipId
            ORDER BY h.Otelid, o.odaNo
            """
        )

    def add_room(self, otel_id, oda_no, kat, tip_id, durum="Bos"):
        self.execute(
            "INSERT INTO oda (odaNo, kat, durum, Otelid, odaTipiId) VALUES (?, ?, ?, ?, ?)",
            (oda_no, kat, durum, otel_id, tip_id),
        )

    def update_room_status(self, oda_id, durum):
        self.execute("UPDATE oda SET durum = ? WHERE odaId = ?", (durum, oda_id))

    def get_staff(self):
        return self.query(
            """
            SELECT p.personelId, p.ad, p.soyAd, p.gorev, p.iseGiris, h.ad AS otel
            FROM Personel p
            JOIN Otel h ON p.Otelid = h.Otelid
            ORDER BY p.personelId
            """
        )

    def get_logs(self):
        return self.query("SELECT TOP 100 islemId, tabloAdi, kayitId, islemTarihi FROM islemLog ORDER BY islemId DESC")

    def get_today_view(self):
        try:
            return self.query("SELECT * FROM BugunGirenlerVeCikanlar")
        except Exception:
            return []

    def get_room_cleaning_view(self):
        try:
            return self.query("SELECT * FROM OdaDurumVeSonTemizlik ORDER BY odaNo")
        except Exception:
            return self.query(
                """
                SELECT o.odaNo, o.durum, MAX(t.tarih) AS enSonTemizlikTarihi
                FROM oda o
                LEFT JOIN temizlikKaydi t ON o.odaId = t.odaId
                GROUP BY o.odaNo, o.durum
                ORDER BY o.odaNo
                """
            )

    def add_cleaning_record(self, personel_id, oda_id, durum="Temizlendi"):
        self.execute(
            "INSERT INTO temizlikKaydi (PersonelId, odaId, tarih, durum) VALUES (?, ?, CAST(GETDATE() AS DATE), ?)",
            (personel_id, oda_id, durum),
        )

    def delete_room(self, oda_id):
        self.execute("DELETE FROM oda WHERE odaId = ?", (oda_id,))

    def add_room_type(self, otel_id, tip_adi, kapasite, temel_fiyat, aciklama=""):
        self.execute(
            "INSERT INTO odaTipi (tipAdi, kapasite, aciklama, temelFiyat, Otelid) VALUES (?, ?, ?, ?, ?)",
            (tip_adi, kapasite, aciklama, temel_fiyat, otel_id),
        )

    def delete_room_type(self, tip_id):
        self.execute("DELETE FROM odaTipi WHERE tipId = ?", (tip_id,))

    def get_season_prices(self):
        return self.query(
            """
            SELECT s.fiyatId, h.ad AS otel, ot.tipAdi, s.baslangicTarih, s.bitisTarih, s.gecelikFiyat
            FROM sezonFiyati s
            JOIN odaTipi ot ON s.tipId = ot.tipId
            JOIN Otel h ON ot.Otelid = h.Otelid
            ORDER BY s.fiyatId DESC
            """
        )

    def add_season_price(self, tip_id, baslangic, bitis, fiyat):
        self.execute(
            "INSERT INTO sezonFiyati (tipId, baslangicTarih, bitisTarih, gecelikFiyat) VALUES (?, ?, ?, ?)",
            (tip_id, baslangic, bitis, fiyat),
        )

    def delete_season_price(self, fiyat_id):
        self.execute("DELETE FROM sezonFiyati WHERE fiyatId = ?", (fiyat_id,))

    def add_extra_service(self, otel_id, ad, fiyat):
        self.execute(
            "INSERT INTO ekHizmet (hizmetAdi, Otelid, hizmetFiyati) VALUES (?, ?, ?)",
            (ad, otel_id, fiyat),
        )

    def delete_extra_service(self, hizmet_id):
        self.execute("DELETE FROM ekHizmet WHERE hizmetId = ?", (hizmet_id,))

    def add_staff(self, otel_id, ad, soyad, gorev):
        self.execute(
            "INSERT INTO Personel (ad, soyAd, gorev, iseGiris, Otelid) VALUES (?, ?, ?, CAST(GETDATE() AS DATE), ?)",
            (ad, soyad, gorev, otel_id),
        )

    def delete_staff(self, personel_id):
        self.execute("DELETE FROM Personel WHERE personelId = ?", (personel_id,))

    def get_occupancy_revenue_report(self, otel_id, baslangic, bitis):
        dolu = self.query("SELECT COUNT(*) AS c FROM oda WHERE Otelid = ? AND durum = 'Dolu'", (otel_id,))[0]["c"]
        toplam = self.query("SELECT COUNT(*) AS c FROM oda WHERE Otelid = ?", (otel_id,))[0]["c"]
        oran = round((dolu / toplam * 100), 2) if toplam else 0.0
        gelir_row = self.query(
            """
            SELECT ISNULL(SUM(od.tutar), 0) AS toplam
            FROM Odeme od
            JOIN Konaklama k ON od.konaklamaId = k.konaklamaId
            JOIN Rezervasyon r ON k.rezervasyonId = r.rezervasyonId
            JOIN oda o ON r.odaId = o.odaId
            WHERE o.Otelid = ? AND od.tarih BETWEEN ? AND ?
            """,
            (otel_id, baslangic, bitis),
        )
        return {
            "doluOda": dolu,
            "toplamOda": toplam,
            "dolulukOran": oran,
            "toplamGelir": float(gelir_row[0]["toplam"] or 0),
        }
