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

    def list_users(self):
        return self.query(
            """
            SELECT kullaniciAd, sifre, rol
            FROM kullanici
            ORDER BY CASE rol WHEN 'admin' THEN 1 WHEN 'yonetici' THEN 2 WHEN 'resepsiyon' THEN 3 ELSE 4 END, kulId
            """
        )

    def register_guest(self, ad, soyad, tc, tel, eposta, dogum, kadi, sifre):
        if self.query("SELECT 1 FROM kullanici WHERE kullaniciAd = ?", (kadi,)):
            raise ValueError("Bu kullanıcı adı zaten kayıtlı.")
        cur = self.conn.cursor()
        try:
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
                "INSERT INTO kullanici (kullaniciAd, sifre, rol, misafirId, personelId) VALUES (?, ?, 'misafir', ?, NULL)",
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
        if otel_id:
            return self.query(
                "SELECT tipId, tipAdi, kapasite, temelFiyat, Otelid FROM odaTipi WHERE Otelid = ? ORDER BY tipId",
                (otel_id,),
            )
        return self.query("SELECT tipId, tipAdi, kapasite, temelFiyat, Otelid FROM odaTipi ORDER BY tipId")

    def get_type_daily_availability(self, otel_id, tip_id, start_date, days=14):
        rows = []
        base = datetime.date.fromisoformat(str(start_date))
        for i in range(days):
            d1 = base + datetime.timedelta(days=i)
            d2 = d1 + datetime.timedelta(days=1)
            cnt_row = self.query(
                """
                SELECT COUNT(*) AS bos_sayi
                FROM oda o
                WHERE o.Otelid = ? AND o.odaTipiId = ? AND LOWER(o.durum) <> 'bakimda'
                  AND (? > CAST(GETDATE() AS DATE) OR LOWER(o.durum) IN ('bos', 'boş'))
                  AND NOT EXISTS (
                      SELECT 1 FROM Rezervasyon r
                      WHERE r.odaId = o.odaId AND LOWER(r.durum) NOT IN ('iptal', 'İptal')
                        AND ? < r.cikisTarihi AND ? > r.girisTarihi
                  )
                """,
                (otel_id, tip_id, str(d1), str(d1), str(d2)),
            )
            fiyat_row = self.query(
                """
                SELECT TOP 1 COALESCE(sf.gecelikFiyat, ot.temelFiyat) AS fiyat, ot.tipAdi
                FROM odaTipi ot
                LEFT JOIN sezonFiyati sf ON sf.tipId = ot.tipId AND ? BETWEEN sf.baslangicTarih AND sf.bitisTarih
                WHERE ot.tipId = ?
                """,
                (str(d1), tip_id),
            )
            rows.append({
                "tarih": str(d1),
                "tipAdi": fiyat_row[0]["tipAdi"] if fiyat_row else "",
                "bos_sayi": cnt_row[0]["bos_sayi"] if cnt_row else 0,
                "fiyat": float(fiyat_row[0]["fiyat"]) if fiyat_row else 0.0,
            })
        return rows

    def create_reservation_by_type(self, misafir_id, otel_id, tip_id, giris, cikis):
        avail = self.search_available_rooms(otel_id, tip_id, giris, cikis)
        if not avail:
            raise ValueError("Seçilen tarih aralığında bu oda tipinde boş oda kalmamıştır.")
        oda_id = avail[0]["odaId"]
        self.create_reservation(misafir_id, oda_id, giris, cikis)
        return avail[0]["odaNo"]

    def search_available_rooms(self, otel_id, tip_id, giris, cikis):
        return self.query(
            """
            SELECT o.odaId, o.odaNo, o.kat, N'Müsait' AS durum, ot.tipAdi, ot.kapasite, ot.temelFiyat
            FROM oda o
            JOIN odaTipi ot ON o.odaTipiId = ot.tipId
            WHERE o.Otelid = ? AND o.odaTipiId = ? AND o.durum NOT IN ('Bakimda', 'Bakımda')
              AND (? > CAST(GETDATE() AS DATE) OR o.durum IN ('Bos', 'Boş'))
              AND NOT EXISTS (
                  SELECT 1 FROM Rezervasyon r
                  WHERE r.odaId = o.odaId AND r.durum NOT IN ('Iptal', 'İptal')
                    AND ? < r.cikisTarihi AND ? > r.girisTarihi
              )
            ORDER BY o.odaNo
            """,
            (otel_id, tip_id, giris, cikis, giris),
        )

    def create_reservation(self, misafir_id, oda_id, giris, cikis):
        cakisan = self.query(
            """
            SELECT 1 FROM Rezervasyon
            WHERE odaId = ? AND durum NOT IN ('Iptal', 'İptal')
              AND ? < cikisTarihi AND ? > girisTarihi
            """,
            (oda_id, giris, cikis),
        )
        if cakisan:
            raise ValueError("Bu oda seçilen tarihlerde zaten rezerve edilmiş!")
        self.execute(
            "INSERT INTO Rezervasyon (misafirId, odaId, girisTarihi, cikisTarihi, durum, olusturmaTarihi) VALUES (?, ?, ?, ?, 'Onayli', CAST(GETDATE() AS DATE))",
            (misafir_id, oda_id, giris, cikis),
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

    def get_reception_list(self, otel_id=None):
        where = "AND o.Otelid = ?" if otel_id else ""
        params = (otel_id,) if otel_id else ()
        return self.query(
            f"""
            SELECT r.rezervasyonId, m.ad + ' ' + m.soyad AS misafir, h.ad AS otel, o.odaNo,
                   r.girisTarihi, r.cikisTarihi, r.durum, k.konaklamaId
            FROM Rezervasyon r
            JOIN Misafir m ON r.misafirId = m.misafirId
            JOIN oda o ON r.odaId = o.odaId
            JOIN Otel h ON o.Otelid = h.Otelid
            LEFT JOIN Konaklama k ON r.rezervasyonId = k.rezervasyonId
            WHERE r.durum NOT IN ('Iptal', 'İptal') {where}
            ORDER BY r.rezervasyonId DESC
            """,
            params,
        )

    def get_today_view(self, otel_id=None):
        try:
            if otel_id:
                return self.query(
                    """
                    SELECT DISTINCT m.misafirId AS misafirID, m.ad, m.soyad, m.TCpasaport, m.telNo,
                           k.gercekGirisTarihi, k.gercekCikisTarihi
                    FROM Misafir m
                    JOIN Rezervasyon r ON m.misafirId = r.misafirId
                    JOIN Konaklama k ON r.rezervasyonId = k.rezervasyonId
                    JOIN oda o ON r.odaId = o.odaId
                    WHERE o.Otelid = ?
                      AND (k.gercekGirisTarihi = CAST(GETDATE() AS DATE) OR k.gercekCikisTarihi = CAST(GETDATE() AS DATE))
                    """,
                    (otel_id,),
                )
            return self.query("SELECT * FROM BugunGirenlerVeCikanlar")
        except Exception:
            return []

    def check_in(self, rez_id, personel_id):
        cur = self.conn.cursor()
        try:
            cur.execute(
                "INSERT INTO Konaklama (rezervasyonId, gercekGirisTarihi, gercekCikisTarihi, islemPersonelId) VALUES (?, CAST(GETDATE() AS DATE), NULL, ?)",
                (rez_id, personel_id),
            )
            cur.execute(
                "UPDATE oda SET durum = 'Dolu' WHERE odaId = (SELECT odaId FROM Rezervasyon WHERE rezervasyonId = ?)",
                (rez_id,),
            )
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cur.close()

    def add_stay_service(self, konaklama_id, hizmet_id, adet):
        self.execute(
            "INSERT INTO KonaklamaHizmeti (konaklamaId, ekHizmetId, adet, tarih) VALUES (?, ?, ?, CAST(GETDATE() AS DATE))",
            (konaklama_id, hizmet_id, adet),
        )

    def check_out(self, konaklama_id, odeme_turu):
        rows = self.query(
            """
            SELECT DATEDIFF(DAY, r.girisTarihi, r.cikisTarihi) AS gece, ot.temelFiyat,
                   ISNULL((SELECT SUM(kh.adet * eh.hizmetFiyati) FROM KonaklamaHizmeti kh
                           JOIN ekHizmet eh ON kh.ekHizmetId = eh.hizmetId
                           WHERE kh.konaklamaId = k.konaklamaId), 0) AS hizmet
            FROM Konaklama k
            JOIN Rezervasyon r ON k.rezervasyonId = r.rezervasyonId
            JOIN oda o ON r.odaId = o.odaId
            JOIN odaTipi ot ON o.odaTipiId = ot.tipId
            WHERE k.konaklamaId = ?
            """,
            (konaklama_id,),
        )
        tutar = float(max(1, int(rows[0]["gece"] or 1)) * rows[0]["temelFiyat"] + rows[0]["hizmet"]) if rows else 0.0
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

    def get_rooms(self, otel_id=None):
        where = "WHERE o.Otelid = ?" if otel_id else ""
        params = (otel_id,) if otel_id else ()
        return self.query(
            f"""
            SELECT o.odaId, h.ad AS otel, o.odaNo, o.kat, ot.tipAdi, o.durum
            FROM oda o JOIN Otel h ON o.Otelid = h.Otelid JOIN odaTipi ot ON o.odaTipiId = ot.tipId
            {where}
            ORDER BY h.Otelid, o.odaNo
            """,
            params,
        )

    def add_room(self, otel_id, oda_no, kat, tip_id):
        self.execute("INSERT INTO oda (odaNo, kat, durum, Otelid, odaTipiId) VALUES (?, ?, 'Bos', ?, ?)", (oda_no, kat, otel_id, tip_id))

    def update_room_status(self, oda_id, durum):
        self.execute("UPDATE oda SET durum = ? WHERE odaId = ?", (durum, oda_id))

    def delete_room(self, oda_id):
        self.execute("DELETE FROM oda WHERE odaId = ?", (oda_id,))

    def get_season_prices(self, otel_id=None):
        where = "WHERE h.Otelid = ?" if otel_id else ""
        params = (otel_id,) if otel_id else ()
        return self.query(
            f"""
            SELECT s.fiyatId, h.ad AS otel, ot.tipAdi, s.baslangicTarih, s.bitisTarih, s.gecelikFiyat
            FROM sezonFiyati s JOIN odaTipi ot ON s.tipId = ot.tipId JOIN Otel h ON ot.Otelid = h.Otelid
            {where}
            ORDER BY s.fiyatId DESC
            """,
            params,
        )

    def add_season_price(self, tip_id, baslangic, bitis, fiyat):
        self.execute("INSERT INTO sezonFiyati (tipId, baslangicTarih, bitisTarih, gecelikFiyat) VALUES (?, ?, ?, ?)", (tip_id, baslangic, bitis, fiyat))

    def update_season_price(self, fiyat_id, yeni_fiyat):
        self.execute("UPDATE sezonFiyati SET gecelikFiyat = ? WHERE fiyatId = ?", (yeni_fiyat, fiyat_id))

    def get_extra_services(self, otel_id=None):
        if otel_id:
            return self.query("SELECT hizmetId, hizmetAdi, hizmetFiyati, Otelid FROM ekHizmet WHERE Otelid = ? ORDER BY hizmetId", (otel_id,))
        return self.query("SELECT hizmetId, hizmetAdi, hizmetFiyati, Otelid FROM ekHizmet ORDER BY hizmetId")

    def add_extra_service(self, otel_id, ad, fiyat):
        self.execute("INSERT INTO ekHizmet (hizmetAdi, Otelid, hizmetFiyati) VALUES (?, ?, ?)", (ad, otel_id, fiyat))

    def update_extra_service_price(self, hizmet_id, yeni_fiyat):
        self.execute("UPDATE ekHizmet SET hizmetFiyati = ? WHERE hizmetId = ?", (yeni_fiyat, hizmet_id))

    def get_staff(self, otel_id=None):
        where = "WHERE p.Otelid = ?" if otel_id else ""
        params = (otel_id,) if otel_id else ()
        return self.query(
            f"SELECT p.personelId, p.ad, p.soyAd, p.gorev, p.iseGiris, h.ad AS otel FROM Personel p JOIN Otel h ON p.Otelid = h.Otelid {where} ORDER BY p.personelId",
            params,
        )

    def get_cleaning_view(self, otel_id=None):
        where = "WHERE Otelid = ?" if otel_id else ""
        params = (otel_id,) if otel_id else ()
        try:
            return self.query(
                f"SELECT odaId, odaNo, OdaDurumu, SonTemizlikTarihi, SonTemizleyenPersonel FROM OdaDurumVeSonTemizlik {where} ORDER BY odaNo",
                params,
            )
        except Exception:
            try:
                where_o = "WHERE o.Otelid = ?" if otel_id else ""
                return self.query(
                    f"""
                    SELECT o.odaId, o.odaNo, o.durum AS OdaDurumu,
                           st.tarih AS SonTemizlikTarihi,
                           st.PersonelAdi AS SonTemizleyenPersonel
                    FROM oda o
                    OUTER APPLY (
                        SELECT TOP 1 tk.tarih, p.ad + ' ' + p.soyAd AS PersonelAdi
                        FROM temizlikKaydi tk
                        JOIN Personel p ON p.personelId = tk.PersonelId
                        WHERE tk.odaId = o.odaId AND LOWER(tk.durum) = 'temizlendi'
                        ORDER BY tk.tarih DESC, tk.temizlikKaydiId DESC
                    ) st
                    {where_o}
                    ORDER BY o.odaNo
                    """,
                    params,
                )
            except Exception:
                return []

    def add_cleaning_record(self, oda_id, personel_id, durum):
        if durum == "temizlendi":
            aktif = self.query(
                "SELECT TOP 1 temizlikKaydiId FROM temizlikKaydi WHERE odaId = ? AND durum = 'Devam Ediyor' ORDER BY temizlikKaydiId DESC",
                (oda_id,),
            )
            if aktif:
                self.execute(
                    "UPDATE temizlikKaydi SET durum = 'temizlendi', tarih = GETDATE() WHERE temizlikKaydiId = ?",
                    (aktif[0]["temizlikKaydiId"],),
                )
            else:
                kat_pers = self.query(
                    """
                    SELECT TOP 1 pr.personelId
                    FROM Personel pr
                    JOIN oda o ON o.Otelid = pr.Otelid
                    WHERE o.odaId = ?
                      AND (pr.gorev LIKE 'Kat%' OR LOWER(pr.gorev) = 'temizlik')
                    ORDER BY NEWID()
                    """,
                    (oda_id,),
                )
                atanan_id = kat_pers[0]["personelId"] if kat_pers else personel_id
                self.execute(
                    "INSERT INTO temizlikKaydi (PersonelId, odaId, tarih, durum) VALUES (?, ?, GETDATE(), ?)",
                    (atanan_id, oda_id, durum),
                )
            self.execute(
                "UPDATE oda SET durum = 'bos' WHERE odaId = ? AND LOWER(durum) IN ('temizlikte', 'bakimda', 'temizlik')",
                (oda_id,),
            )
        else:
            self.execute(
                "INSERT INTO temizlikKaydi (PersonelId, odaId, tarih, durum) VALUES (?, ?, GETDATE(), ?)",
                (personel_id, oda_id, durum),
            )

    def get_logs(self):
        try:
            return self.query("SELECT TOP 100 islemId, tabloAdi, kayitId, islemTuru, kullaniciId, islemTarihi, yeniVeri FROM islemLog ORDER BY islemId DESC")
        except Exception:
            try:
                return self.query("SELECT TOP 100 islemId, tabloAdi, kayitId, '-' AS islemTuru, NULL AS kullaniciId, islemTarihi, '' AS yeniVeri FROM islemLog ORDER BY islemId DESC")
            except Exception:
                return []

    def get_report(self, otel_id, baslangic, bitis):
        dolu = self.query("SELECT COUNT(*) AS c FROM oda WHERE Otelid = ? AND durum = 'Dolu'", (otel_id,))[0]["c"]
        toplam = self.query("SELECT COUNT(*) AS c FROM oda WHERE Otelid = ?", (otel_id,))[0]["c"]
        gelir = self.query(
            """
            SELECT ISNULL(SUM(od.tutar), 0) AS toplam FROM Odeme od
            JOIN Konaklama k ON od.konaklamaId = k.konaklamaId
            JOIN Rezervasyon r ON k.rezervasyonId = r.rezervasyonId
            JOIN oda o ON r.odaId = o.odaId
            WHERE o.Otelid = ? AND od.tarih BETWEEN ? AND ?
            """,
            (otel_id, baslangic, bitis),
        )[0]["toplam"]
        return {"dolu": dolu, "toplam": toplam, "oran": round((dolu / toplam * 100), 2) if toplam else 0.0, "gelir": float(gelir or 0)}
