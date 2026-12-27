import datetime
import pyodbc

class HotelDB:
    """MSSQL (veritabaniproje) veritabanı katmanı."""

    def __init__(self, server=r"localhost", database="veritabaniproje"):
        self.server = server
        self.database = database
        self.conn = None

    @staticmethod
    def _drivers():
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

    def connect(self, server=None, database=None):
        if server:
            self.server = server
        if database:
            self.database = database
        self.close()
        last_err = None
        for drv in self._drivers():
            try:
                extra = "TrustServerCertificate=yes;" if ("18" in drv or "17" in drv) else ""
                conn_str = (
                    f"DRIVER={{{drv}}};SERVER={self.server};DATABASE={self.database};"
                    f"Trusted_Connection=yes;{extra}"
                )
                self.conn = pyodbc.connect(conn_str, timeout=5)
                return True, drv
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

    def execute(self, sql, params=()):
        cur = self.conn.cursor()
        cur.execute(sql, params)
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
        if rows:
            try:
                self.execute("EXEC sp_set_session_context @key=N'kullanici_id', @value=?", (rows[0]["kulId"],))
            except Exception:
                pass
            return rows[0]
        return None

    def register_guest(self, ad, soyad, tc, tel, eposta, dogum, kadi, sifre):
        kimlik_ok = self.query("SELECT dbo.fn_kimlik_no_gecerli(?) AS gecerli", (tc,))
        if not kimlik_ok or not kimlik_ok[0].get("gecerli"):
            raise ValueError("Geçersiz TC kimlik veya pasaport numarası.")
        cur = self.conn.cursor()
        try:
            cur.execute(
                """
                SET NOCOUNT ON;
                INSERT INTO dbo.Misafir (ad, soyad, TCpasaport, telNo, ePosta, dogumTarihi)
                VALUES (?, ?, ?, ?, ?, ?);
                SELECT CAST(SCOPE_IDENTITY() AS INT);
                """,
                (ad, soyad, tc, tel, eposta, dogum),
            )
            misafir_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO dbo.kullanici (kullaniciAd, sifre, rol, misafirId, personelId) VALUES (?, ?, 'misafir', ?, NULL)",
                (kadi, sifre, misafir_id),
            )
            self.conn.commit()
            return misafir_id
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cur.close()

    def get_hotels(self, otel_id=None):
        if otel_id:
            return self.query("SELECT Otelid, ad, sehir, yildizMiktari FROM Otel WHERE Otelid = ?", (otel_id,))
        return self.query("SELECT Otelid, ad, sehir, yildizMiktari FROM Otel ORDER BY Otelid")

    def get_room_types(self, otel_id=None):
        return self.query(
            """
            DECLARE @hedefOtel INT = COALESCE(?, dbo.fn_aktif_personel_otel_id());
            SELECT tipId, tipAdi, kapasite, aciklama, temelFiyat, Otelid
            FROM dbo.odaTipi
            WHERE @hedefOtel IS NULL OR Otelid = @hedefOtel
            ORDER BY tipId;
            """,
            (otel_id,),
        )

    def add_room_type(self, otel_id, tip_adi, kapasite, aciklama, temel_fiyat):
        self.execute(
            """
            DECLARE @hedefOtel INT = COALESCE(dbo.fn_aktif_personel_otel_id(), ?);
            INSERT INTO dbo.odaTipi (Otelid, tipAdi, kapasite, aciklama, temelFiyat)
            VALUES (@hedefOtel, ?, ?, ?, ?);
            """,
            (otel_id, tip_adi, kapasite, aciklama, temel_fiyat),
        )

    def update_room_type_price(self, tip_id, temel_fiyat):
        self.execute(
            """
            DECLARE @hedefOtel INT = dbo.fn_aktif_personel_otel_id();
            UPDATE dbo.odaTipi
            SET temelFiyat = ?
            WHERE tipId = ? AND (@hedefOtel IS NULL OR Otelid = @hedefOtel);
            """,
            (temel_fiyat, tip_id),
        )

    def delete_room_type(self, tip_id):
        self.execute(
            """
            DECLARE @hedefOtel INT = dbo.fn_aktif_personel_otel_id();
            DELETE FROM dbo.odaTipi
            WHERE tipId = ? AND (@hedefOtel IS NULL OR Otelid = @hedefOtel);
            """,
            (tip_id,),
        )

    def search_available_rooms(self, otel_id, tip_adi, giris, cikis, kisi_sayisi=1):
        return self.query(
            "EXEC dbo.bosOdaListeleme @girisTarihi = ?, @cikisTarihi = ?, @odaTipi = ?, @otelId = ?, @kisiSayisi = ?",
            (giris, cikis, tip_adi, otel_id, kisi_sayisi),
        )

    def create_reservation(self, misafir_id, oda_id, giris, cikis, kisi_sayisi=1):
        self.execute(
            """
            INSERT INTO dbo.Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, kisiSayisi, durum)
            VALUES (?, ?, ?, ?, ?, 'onayli')
            """,
            (misafir_id, oda_id, giris, cikis, kisi_sayisi),
        )

    def get_guest_reservations(self, misafir_id):
        return self.query(
            """
            SELECT r.rezervasyonId, h.ad AS otel, o.odaNo, ot.tipAdi, r.girisTarihi, r.cikisTarihi, r.durum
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
            "UPDATE Rezervasyon SET durum = 'iptal' WHERE rezervasyonId = ? AND misafirId = ? AND LOWER(durum) IN ('beklemede', 'onayli', 'onaylandı')",
            (rez_id, misafir_id),
        )

    def get_guest_stays(self, misafir_id):
        return self.query(
            """
            SELECT k.konaklamaId, h.ad AS otel, o.odaNo, k.gercekGirisTarihi, k.gercekCikisTarihi,
                   ISNULL((SELECT SUM(od.tutar) FROM Odeme od WHERE od.konaklamaId = k.konaklamaId), 0) AS odenen
            FROM Konaklama k
            JOIN Rezervasyon r ON k.rezervasyonId = r.rezervasyonId
            JOIN oda o ON r.odaId = o.odaId
            JOIN Otel h ON o.Otelid = h.Otelid
            WHERE r.misafirId = ?
            ORDER BY k.konaklamaId DESC
            """,
            (misafir_id,),
        )

    def get_reception_list(self, otel_id=None, mode=None):
        extra_filter = ""
        if mode == "wait":
            extra_filter = "AND r.durum <> 'tamamlandi' AND k.konaklamaId IS NULL AND r.cikisTarihi >= CAST(GETDATE() AS DATE)"
        elif mode == "active":
            extra_filter = "AND r.durum <> 'tamamlandi' AND k.konaklamaId IS NOT NULL AND k.gercekCikisTarihi IS NULL"
        elif mode == "done":
            extra_filter = "AND r.durum = 'tamamlandi'"
        return self.query(
            f"""
            DECLARE @hedefOtel INT = COALESCE(?, dbo.fn_aktif_personel_otel_id());
            SELECT r.rezervasyonId, m.ad + N' ' + m.soyad AS misafir, h.ad AS otel, o.odaNo,
                   r.girisTarihi, r.cikisTarihi, r.durum, k.konaklamaId
            FROM dbo.Rezervasyon r
            INNER JOIN dbo.Misafir m ON r.misafirId = m.misafirId
            INNER JOIN dbo.oda o ON r.odaId = o.odaId
            INNER JOIN dbo.Otel h ON o.Otelid = h.Otelid
            LEFT JOIN dbo.Konaklama k ON r.rezervasyonId = k.rezervasyonId
            WHERE r.durum <> 'iptal'
              AND (@hedefOtel IS NULL OR o.Otelid = @hedefOtel)
              {extra_filter}
            ORDER BY r.rezervasyonId DESC;
            """,
            (otel_id,),
        )

    def get_today_view(self, otel_id=None):
        if otel_id:
            return self.query(
                "SELECT * FROM dbo.BugunGirenlerVeCikanlar WHERE Otelid = ? ORDER BY Hareket, odaNo",
                (otel_id,),
            )
        return self.query("SELECT * FROM dbo.BugunGirenlerVeCikanlar ORDER BY Otelid, Hareket, odaNo")

    def check_in(self, rez_id, personel_id):
        self.execute(
            "INSERT INTO dbo.Konaklama (rezervasyonId, islemPersonelId) VALUES (?, ?)",
            (rez_id, personel_id),
        )

    def add_stay_service(self, konaklama_id, hizmet_id, adet):
        self.execute(
            "INSERT INTO dbo.KonaklamaHizmeti (konaklamaId, ekHizmetId, adet) VALUES (?, ?, ?)",
            (konaklama_id, hizmet_id, adet),
        )

    def calculate_stay_total(self, konaklama_id):
        rows = self.query(
            """
            DECLARE @toplam DECIMAL(10, 2);
            EXEC dbo.KonaklamaTutarHesapla @konaklamaId = ?, @toplamTutar = @toplam OUTPUT;
            """,
            (konaklama_id,),
        )
        if not rows:
            return {"oda_tutari": 0.0, "ek_hizmet_tutari": 0.0, "toplam_tutar": 0.0, "odenen_tutar": 0.0, "kalan_tutar": 0.0}
        r = rows[0]
        return {
            "oda_tutari": float(r.get("OdaTutari") or 0),
            "ek_hizmet_tutari": float(r.get("EkHizmetTutari") or 0),
            "toplam_tutar": float(r.get("ToplamTutar") or 0),
            "odenen_tutar": float(r.get("OdenenTutar") or 0),
            "kalan_tutar": float(r.get("KalanTutar") or 0),
        }

    def check_out(self, konaklama_id, odeme_turu):
        cur = self.conn.cursor()
        try:
            cur.execute(
                "EXEC dbo.CheckOutYap @konaklamaId = ?, @odemeTuru = ?",
                (konaklama_id, odeme_turu.lower()),
            )
            summary = None
            while True:
                if cur.description:
                    cols = [c[0] for c in cur.description]
                    row = cur.fetchone()
                    if row:
                        summary = dict(zip(cols, row))
                if not cur.nextset():
                    break
            self.conn.commit()
            if summary:
                return {
                    "oda_tutari": float(summary.get("OdaTutari") or 0),
                    "ek_hizmet_tutari": float(summary.get("EkHizmetTutari") or 0),
                    "toplam_tutar": float(summary.get("ToplamTutar") or 0),
                    "odenen_tutar": float(summary.get("OdenenTutar") or 0),
                    "kalan_tutar": float(summary.get("KalanTutar") or 0),
                }
            return {"oda_tutari": 0.0, "ek_hizmet_tutari": 0.0, "toplam_tutar": 0.0, "odenen_tutar": 0.0, "kalan_tutar": 0.0}
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cur.close()

    def get_rooms(self, otel_id=None):
        return self.query(
            """
            DECLARE @hedefOtel INT = COALESCE(?, dbo.fn_aktif_personel_otel_id());
            SELECT o.odaId, h.ad AS otel, o.odaNo, o.kat, ot.tipAdi, o.durum
            FROM dbo.oda o
            INNER JOIN dbo.Otel h ON o.Otelid = h.Otelid
            INNER JOIN dbo.odaTipi ot ON o.odaTipiId = ot.tipId
            WHERE @hedefOtel IS NULL OR o.Otelid = @hedefOtel
            ORDER BY h.Otelid, o.odaNo;
            """,
            (otel_id,),
        )

    def add_room(self, otel_id, oda_no, kat, tip_id):
        self.execute("INSERT INTO dbo.oda (odaNo, kat, durum, Otelid, odaTipiId) VALUES (?, ?, 'bos', ?, ?)", (oda_no, kat, otel_id, tip_id))

    def update_room_status(self, oda_id, durum):
        self.execute(
            """
            DECLARE @hedefOtel INT = dbo.fn_aktif_personel_otel_id();
            UPDATE dbo.oda
            SET durum = ?
            WHERE odaId = ? AND (@hedefOtel IS NULL OR Otelid = @hedefOtel);
            """,
            (durum, oda_id),
        )

    def delete_room(self, oda_id):
        self.execute(
            """
            DECLARE @hedefOtel INT = dbo.fn_aktif_personel_otel_id();
            DELETE FROM dbo.oda
            WHERE odaId = ? AND (@hedefOtel IS NULL OR Otelid = @hedefOtel);
            """,
            (oda_id,),
        )

    def get_seasons(self, otel_id=None):
        return self.query(
            """
            DECLARE @hedefOtel INT = COALESCE(?, dbo.fn_aktif_personel_otel_id());
            SELECT DISTINCT s.sezonAdi, s.baslangicTarih, s.bitisTarih
            FROM dbo.sezonFiyati s
            INNER JOIN dbo.odaTipi ot ON s.tipId = ot.tipId
            WHERE @hedefOtel IS NULL OR ot.Otelid = @hedefOtel
            ORDER BY s.baslangicTarih;
            """,
            (otel_id,),
        )

    def get_season_prices(self, otel_id=None, sezon_adi=None):
        return self.query(
            """
            DECLARE @hedefOtel INT = COALESCE(?, dbo.fn_aktif_personel_otel_id());
            SELECT s.fiyatId, h.ad AS otel, s.sezonAdi, ot.tipAdi, ot.kapasite, ot.temelFiyat,
                   s.baslangicTarih, s.bitisTarih, s.gecelikFiyat
            FROM dbo.sezonFiyati s
            INNER JOIN dbo.odaTipi ot ON s.tipId = ot.tipId
            INNER JOIN dbo.Otel h ON ot.Otelid = h.Otelid
            WHERE (@hedefOtel IS NULL OR h.Otelid = @hedefOtel)
              AND (? IS NULL OR s.sezonAdi = ?)
            ORDER BY s.baslangicTarih, ot.tipId;
            """,
            (otel_id, sezon_adi, sezon_adi),
        )

    def add_season_price(self, tip_id, sezon_adi, baslangic, bitis, fiyat):
        self.execute(
            "INSERT INTO dbo.sezonFiyati (tipId, sezonAdi, baslangicTarih, bitisTarih, gecelikFiyat) VALUES (?, ?, ?, ?, ?)",
            (tip_id, sezon_adi, baslangic, bitis, fiyat),
        )

    def update_season_price(self, fiyat_id, yeni_fiyat):
        self.execute(
            """
            DECLARE @hedefOtel INT = dbo.fn_aktif_personel_otel_id();
            UPDATE s
            SET s.gecelikFiyat = ?
            FROM dbo.sezonFiyati s
            INNER JOIN dbo.odaTipi ot ON ot.tipId = s.tipId
            WHERE s.fiyatId = ?
              AND (@hedefOtel IS NULL OR ot.Otelid = @hedefOtel);
            """,
            (yeni_fiyat, fiyat_id),
        )

    def get_extra_services(self, otel_id=None):
        return self.query(
            """
            DECLARE @hedefOtel INT = COALESCE(?, dbo.fn_aktif_personel_otel_id());
            SELECT hizmetId, hizmetAdi, hizmetFiyati, Otelid
            FROM dbo.ekHizmet
            WHERE @hedefOtel IS NULL OR Otelid = @hedefOtel
            ORDER BY hizmetId;
            """,
            (otel_id,),
        )

    def add_extra_service(self, otel_id, ad, fiyat):
        self.execute(
            """
            DECLARE @hedefOtel INT = COALESCE(dbo.fn_aktif_personel_otel_id(), ?);
            INSERT INTO dbo.ekHizmet (hizmetAdi, Otelid, hizmetFiyati) VALUES (?, @hedefOtel, ?);
            """,
            (otel_id, ad, fiyat),
        )

    def update_extra_service_price(self, hizmet_id, yeni_fiyat):
        self.execute(
            """
            DECLARE @hedefOtel INT = dbo.fn_aktif_personel_otel_id();
            UPDATE dbo.ekHizmet
            SET hizmetFiyati = ?
            WHERE hizmetId = ? AND (@hedefOtel IS NULL OR Otelid = @hedefOtel);
            """,
            (yeni_fiyat, hizmet_id),
        )

    def delete_extra_service(self, hizmet_id):
        self.execute(
            """
            DECLARE @hedefOtel INT = dbo.fn_aktif_personel_otel_id();
            DELETE FROM dbo.ekHizmet
            WHERE hizmetId = ? AND (@hedefOtel IS NULL OR Otelid = @hedefOtel);
            """,
            (hizmet_id,),
        )

    def get_staff(self, otel_id=None):
        return self.query(
            """
            DECLARE @hedefOtel INT = COALESCE(?, dbo.fn_aktif_personel_otel_id());
            SELECT p.personelId, p.ad, p.soyAd, p.gorev, p.iseGiris, h.ad AS otel
            FROM dbo.Personel p
            INNER JOIN dbo.Otel h ON p.Otelid = h.Otelid
            WHERE @hedefOtel IS NULL OR p.Otelid = @hedefOtel
            ORDER BY p.personelId;
            """,
            (otel_id,),
        )

    def add_staff(self, otel_id, ad, soyad, gorev, kadi="", sifre=""):
        cur = self.conn.cursor()
        try:
            cur.execute(
                """
                SET NOCOUNT ON;
                DECLARE @hedefOtel INT = COALESCE(dbo.fn_aktif_personel_otel_id(), ?);
                INSERT INTO dbo.Personel (Otelid, ad, soyAd, gorev, iseGiris)
                VALUES (@hedefOtel, ?, ?, ?, CAST(GETDATE() AS DATE));
                SELECT CAST(SCOPE_IDENTITY() AS INT);
                """,
                (otel_id, ad, soyad, gorev),
            )
            pers_id = cur.fetchone()[0]
            if kadi and sifre and gorev in ("resepsiyon", "temizlik", "yonetici"):
                cur.execute(
                    "INSERT INTO dbo.kullanici (kullaniciAd, sifre, rol, misafirId, personelId) VALUES (?, ?, ?, NULL, ?)",
                    (kadi, sifre, gorev, pers_id),
                )
            self.conn.commit()
            return pers_id
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cur.close()

    def delete_staff(self, personel_id):
        self.execute(
            """
            DECLARE @hedefOtel INT = dbo.fn_aktif_personel_otel_id();
            DELETE FROM dbo.Personel
            WHERE personelId = ? AND (@hedefOtel IS NULL OR Otelid = @hedefOtel);
            """,
            (personel_id,),
        )

    def get_cleaning_view(self, otel_id=None):
        where = "WHERE Otelid = ?" if otel_id else ""
        params = (otel_id,) if otel_id else ()
        return self.query(
            f"SELECT odaId, odaNo, OdaDurumu, SonTemizlikTarihi, SonTemizleyenPersonel FROM dbo.OdaDurumVeSonTemizlik {where} ORDER BY odaNo",
            params,
        )

    def add_cleaning_record(self, oda_id, personel_id, durum):
        self.execute(
            "INSERT INTO dbo.temizlikKaydi (PersonelId, odaId, durum) VALUES (?, ?, ?)",
            (personel_id, oda_id, durum),
        )

    def get_logs(self, otel_id=None):
        return self.query(
            """
            DECLARE @hedefOtel INT = COALESCE(?, dbo.fn_aktif_personel_otel_id());
            SELECT TOP 100
                l.islemId, l.tabloAdi, l.kayitId, l.islemTuru, l.kullaniciId, l.islemTarihi, l.yeniVeri
            FROM dbo.islemLog l
            LEFT JOIN dbo.Rezervasyon r  ON l.tabloAdi = 'Rezervasyon' AND r.rezervasyonId = l.kayitId
            LEFT JOIN dbo.Konaklama k    ON l.tabloAdi = 'Konaklama'   AND k.konaklamaId   = l.kayitId
            LEFT JOIN dbo.Rezervasyon rk ON rk.rezervasyonId = k.rezervasyonId
            LEFT JOIN dbo.Odeme od       ON l.tabloAdi = 'Odeme'       AND od.odemeId      = l.kayitId
            LEFT JOIN dbo.Konaklama ko   ON ko.konaklamaId   = od.konaklamaId
            LEFT JOIN dbo.Rezervasyon ro ON ro.rezervasyonId = ko.rezervasyonId
            LEFT JOIN dbo.oda o          ON o.odaId = COALESCE(r.odaId, rk.odaId, ro.odaId)
            WHERE @hedefOtel IS NULL OR o.Otelid = @hedefOtel
            ORDER BY l.islemId DESC;
            """,
            (otel_id,),
        )

    def get_report(self, otel_id, baslangic, bitis):
        rows = self.query(
            """
            DECLARE @oran DECIMAL(5, 2), @gelir DECIMAL(10, 2);
            EXEC dbo.dolulukOraniVeGelirRaporu
                @baslangicTarih = ?,
                @bitisTarih = ?,
                @otelId = ?,
                @dolulukOrani = @oran OUTPUT,
                @toplamGelir = @gelir OUTPUT;
            """,
            (baslangic, bitis, otel_id),
        )
        if not rows:
            return {"aktif_oda": 0, "dolu_oda_gece": 0, "oran": 0.0, "gelir": 0.0}
        r = rows[0]
        return {
            "aktif_oda": int(r.get("AktifOdaSayisi") or 0),
            "dolu_oda_gece": int(r.get("DoluOdaGece") or 0),
            "oran": float(r.get("DolulukOraniYuzde") or 0.0),
            "gelir": float(r.get("ToplamGelir") or 0.0),
        }
