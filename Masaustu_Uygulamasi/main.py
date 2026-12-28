import datetime
import re
from tkinter import messagebox, ttk
import customtkinter as ctk
from database import HotelDB

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def fill_table(tree: ttk.Treeview, rows: list[dict], cols: list[str], headers: list[str]):
    tree.delete(*tree.get_children())
    tree["columns"] = cols
    tree["show"] = "headings"
    for c, h in zip(cols, headers):
        tree.heading(c, text=h)
        tree.column(c, width=120, anchor="center")
    for r in rows:
        tree.insert("", "end", values=[r.get(c, "") for c in cols])

class HotelDesktopApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Otel Rezervasyon ve Konaklama Yönetim Sistemi")
        self.geometry("1200x740")
        self.minsize(1000, 640)
        self.db = HotelDB()
        self.user = None
        self._style_tables()
        self.show_login()

    def _style_tables(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview", background="#1c2028", foreground="#e6e6e6", fieldbackground="#1c2028", rowheight=28)
        s.configure("Treeview.Heading", background="#2a2f3a", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        s.map("Treeview", background=[("selected", "#1f6aa5")])

    def _clear(self):
        for w in self.winfo_children():
            w.destroy()

    def show_login(self):
        self._clear()
        self.user = None
        box = ctk.CTkFrame(self, corner_radius=16)
        box.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.42, relheight=0.78)

        ctk.CTkLabel(box, text="Otel Yönetim Sistemi", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(24, 4))
        ctk.CTkLabel(box, text="Masaüstü Uygulaması", text_color="#9aa0a6").pack(pady=(0, 14))

        self.e_srv = ctk.CTkEntry(box, placeholder_text="Sunucu (localhost)")
        self.e_srv.insert(0, self.db.server)
        self.e_srv.pack(fill="x", padx=28, pady=4)

        self.e_db = ctk.CTkEntry(box, placeholder_text="Veritabanı (veritabaniproje)")
        self.e_db.insert(0, self.db.database)
        self.e_db.pack(fill="x", padx=28, pady=4)

        self.e_user = ctk.CTkEntry(box, placeholder_text="Kullanıcı Adı")
        self.e_user.pack(fill="x", padx=28, pady=(12, 4))

        self.e_pass = ctk.CTkEntry(box, placeholder_text="Şifre", show="*")
        self.e_pass.pack(fill="x", padx=28, pady=4)

        self.lbl_err = ctk.CTkLabel(box, text="", text_color="#ff6b6b")
        self.lbl_err.pack(pady=4)

        ctk.CTkButton(box, text="Giriş Yap", height=40, command=self._do_login).pack(fill="x", padx=28, pady=6)
        ctk.CTkButton(box, text="Misafir Kayıt Ol", height=36, fg_color="transparent", border_width=1, command=self._open_register).pack(fill="x", padx=28, pady=4)

    def _connect(self):
        ok, msg = self.db.connect(self.e_srv.get().strip() or "localhost", self.e_db.get().strip() or "veritabaniproje")
        if not ok:
            self.lbl_err.configure(text=f"Bağlantı hatası: {msg[:80]}")
        return ok

    def _do_login(self):
        u, p = self.e_user.get().strip(), self.e_pass.get().strip()
        if not u or not p:
            self.lbl_err.configure(text="Kullanıcı adı ve şifre giriniz.")
            return
        if not self._connect():
            return
        user = self.db.login(u, p)
        if not user:
            self.lbl_err.configure(text="Hatalı kullanıcı adı veya şifre.")
            return
        self.user = user
        self.show_shell()

    def _open_register(self):
        if not self._connect():
            return
        win = ctk.CTkToplevel(self)
        win.title("Misafir Kayıt")
        win.geometry("400x500")
        win.grab_set()
        fields = [("Ad", "ad"), ("Soyad", "soyad"), ("TC / Pasaport No", "tc"), ("Telefon", "tel"),
                  ("E-posta", "eposta"), ("Kullanıcı Adı", "kadi"), ("Şifre", "sifre")]
        ents = {}
        for lbl, k in fields:
            e = ctk.CTkEntry(win, placeholder_text=lbl, show="*" if k == "sifre" else "")
            e.pack(fill="x", padx=24, pady=6)
            ents[k] = e

        dt_frame = ctk.CTkFrame(win, fg_color="transparent")
        dt_frame.pack(fill="x", padx=24, pady=6)
        ctk.CTkLabel(dt_frame, text="Doğum Tarihi:", width=95, anchor="w").pack(side="left")
        e_gun = ctk.CTkEntry(dt_frame, placeholder_text="Gün", width=65)
        e_gun.pack(side="left", padx=(0, 6))
        e_ay = ctk.CTkEntry(dt_frame, placeholder_text="Ay", width=65)
        e_ay.pack(side="left", padx=(0, 6))
        e_yil = ctk.CTkEntry(dt_frame, placeholder_text="Yıl", width=95)
        e_yil.pack(side="left", fill="x", expand=True)

        def submit():
            v = {k: e.get().strip() for k, e in ents.items()}
            if any(not x for x in v.values()):
                messagebox.showwarning("Eksik", "Tüm alanları doldurun.", parent=win)
                return
            if not re.fullmatch(r"[\w\.-]+@[\w\.-]+\.\w+", v["eposta"]):
                messagebox.showwarning("Hata", "Geçerli e-posta giriniz.", parent=win)
                return
            if len(v["sifre"]) < 6:
                messagebox.showwarning("Hata", "Şifre en az 6 karakter olmalıdır.", parent=win)
                return
            try:
                dogum_dt = datetime.date(int(e_yil.get().strip()), int(e_ay.get().strip()), int(e_gun.get().strip()))
            except ValueError:
                messagebox.showwarning("Hata", "Geçerli bir doğum tarihi giriniz (Gün / Ay / Yıl).", parent=win)
                return
            try:
                self.db.register_guest(v["ad"], v["soyad"], v["tc"], v["tel"], v["eposta"], str(dogum_dt), v["kadi"], v["sifre"])
                messagebox.showinfo("Başarılı", "Kayıt tamamlandı.", parent=win)
                win.destroy()
            except Exception as exc:
                messagebox.showerror("Hata", str(exc), parent=win)

        ctk.CTkButton(win, text="Kaydı Tamamla", command=submit).pack(fill="x", padx=24, pady=14)

    def show_shell(self):
        self._clear()
        rol = (self.user["rol"] or "").lower()

        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        name = (
            f"{self.user.get('misafirAd') or ''} {self.user.get('misafirSoyad') or ''}".strip()
            or f"{self.user.get('personelAd') or ''} {self.user.get('personelSoyad') or ''}".strip()
            or self.user["kullaniciAd"]
        )
        ctk.CTkLabel(sidebar, text="OTEL YÖNETİM", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(20, 4))
        ctk.CTkLabel(sidebar, text=f"{name}\n({rol.upper()})", text_color="#9aa0a6").pack(pady=(0, 18))

        self.content = ctk.CTkFrame(self, corner_radius=12)
        self.content.pack(side="right", fill="both", expand=True, padx=14, pady=14)

        pages = []
        if rol == "misafir":
            pages = [
                ("Boş Oda Ara", self._page_guest_search),
                ("Rezervasyonlarım", self._page_guest_reservations),
                ("Konaklamalarım", self._page_guest_stays),
            ]
        elif rol in ("resepsiyon", "resepsiyonist"):
            pages = [
                ("Resepsiyon İşlemleri", self._page_reception),
                ("Bugün Giren/Çıkanlar", self._page_today_view),
            ]
        elif rol == "temizlik":
            pages = [
                ("Temizlik Durumu", self._page_admin_cleaning),
            ]
        elif rol == "teknik":
            pages = [
                ("Odalar", self._page_admin_rooms),
            ]
        else:
            pages = [
                ("Odalar", self._page_admin_rooms),
                ("Oda Tipleri", self._page_admin_room_types),
                ("Resepsiyon İşlemleri", self._page_reception),
                ("Bugün Giren/Çıkanlar", self._page_today_view),
                ("Sezon Fiyatları", self._page_admin_seasons),
                ("Ek Hizmetler", self._page_admin_services),
                ("Personel", self._page_admin_staff),
                ("Temizlik Durumu", self._page_admin_cleaning),
                ("Raporlar", self._page_admin_reports),
                ("İşlem Logları", self._page_admin_logs),
            ]

        for title, fn in pages:
            ctk.CTkButton(sidebar, text=title, anchor="w", height=36, command=lambda f=fn: self._open_page(f)).pack(
                fill="x", padx=14, pady=4
            )

        ctk.CTkButton(sidebar, text="Çıkış Yap", fg_color="#c0392b", command=self.show_login).pack(
            side="bottom", fill="x", padx=14, pady=16
        )
        self.after(50, lambda: self._open_page(pages[0][1]))

    def _scoped_hotel_id(self):
        return self.user.get("personelOtelId")

    def _open_page(self, fn):
        for w in self.content.winfo_children():
            w.destroy()
        fn()

    def _page_guest_search(self):
        flt = ctk.CTkFrame(self.content)
        flt.pack(fill="x", padx=12, pady=10)

        hotels = self.db.get_hotels()
        cmb_h = ctk.CTkComboBox(flt, values=[f"{h['Otelid']} - {h['ad']}" for h in hotels] or ["1 - Otel"], width=200)
        cmb_h.pack(side="left", padx=6, pady=8)
        cmb_t = ctk.CTkComboBox(flt, values=["Oda Tipi"], width=200)
        cmb_t.pack(side="left", padx=6, pady=8)

        def on_h(_=None):
            oid = int(cmb_h.get().split(" - ")[0])
            ts = self.db.get_room_types(oid)
            vals = ["Tümü"] + [f"{t['tipAdi']} ({t['temelFiyat']} TL)" for t in ts]
            cmb_t.configure(values=vals)
            cmb_t.set(vals[0])

        cmb_h.configure(command=on_h)
        on_h()

        today = datetime.date.today()
        e_in = ctk.CTkEntry(flt, width=105)
        e_in.insert(0, str(today))
        e_in.pack(side="left", padx=4)
        e_out = ctk.CTkEntry(flt, width=105)
        e_out.insert(0, str(today + datetime.timedelta(days=2)))
        e_out.pack(side="left", padx=4)
        ctk.CTkLabel(flt, text="Kişi:").pack(side="left", padx=(6, 2))
        e_kisi = ctk.CTkEntry(flt, width=45)
        e_kisi.insert(0, "1")
        e_kisi.pack(side="left", padx=(0, 4))

        def open_date_picker():
            win = ctk.CTkToplevel(self)
            win.title("Tarih Seç")
            win.geometry("360x210")
            win.transient(self)
            win.grab_set()

            try:
                d_in = datetime.date.fromisoformat(e_in.get().strip())
            except ValueError:
                d_in = today
            try:
                d_out = datetime.date.fromisoformat(e_out.get().strip())
            except ValueError:
                d_out = today + datetime.timedelta(days=2)

            f1 = ctk.CTkFrame(win, fg_color="transparent")
            f1.pack(fill="x", padx=20, pady=(18, 8))
            ctk.CTkLabel(f1, text="Giriş:", width=55, anchor="w").pack(side="left")
            g1 = ctk.CTkEntry(f1, placeholder_text="Gün", width=60)
            g1.insert(0, str(d_in.day))
            g1.pack(side="left", padx=4)
            a1 = ctk.CTkEntry(f1, placeholder_text="Ay", width=60)
            a1.insert(0, str(d_in.month))
            a1.pack(side="left", padx=4)
            y1 = ctk.CTkEntry(f1, placeholder_text="Yıl", width=85)
            y1.insert(0, str(d_in.year))
            y1.pack(side="left", padx=4)

            f2 = ctk.CTkFrame(win, fg_color="transparent")
            f2.pack(fill="x", padx=20, pady=8)
            ctk.CTkLabel(f2, text="Çıkış:", width=55, anchor="w").pack(side="left")
            g2 = ctk.CTkEntry(f2, placeholder_text="Gün", width=60)
            g2.insert(0, str(d_out.day))
            g2.pack(side="left", padx=4)
            a2 = ctk.CTkEntry(f2, placeholder_text="Ay", width=60)
            a2.insert(0, str(d_out.month))
            a2.pack(side="left", padx=4)
            y2 = ctk.CTkEntry(f2, placeholder_text="Yıl", width=85)
            y2.insert(0, str(d_out.year))
            y2.pack(side="left", padx=4)

            def apply_dates():
                try:
                    nd1 = datetime.date(int(y1.get().strip()), int(a1.get().strip()), int(g1.get().strip()))
                    nd2 = datetime.date(int(y2.get().strip()), int(a2.get().strip()), int(g2.get().strip()))
                except ValueError:
                    messagebox.showwarning("Hata", "Geçerli Gün / Ay / Yıl değerleri giriniz.", parent=win)
                    return
                if nd2 <= nd1:
                    messagebox.showwarning("Hata", "Çıkış tarihi girişten büyük olmalıdır.", parent=win)
                    return
                e_in.delete(0, "end")
                e_in.insert(0, str(nd1))
                e_out.delete(0, "end")
                e_out.insert(0, str(nd2))
                win.destroy()
                search()

            ctk.CTkButton(win, text="Uygula", command=apply_dates).pack(pady=16)

        ctk.CTkButton(flt, text="Tarih Seç", width=90, fg_color="#3b4252", command=open_date_picker).pack(side="left", padx=4)

        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=6)

        def search():
            try:
                d1, d2 = datetime.date.fromisoformat(e_in.get()), datetime.date.fromisoformat(e_out.get())
                kisi = int(e_kisi.get().strip() or "1")
                tip_val = cmb_t.get()
                tip_adi = None if tip_val in ("Tümü", "Oda Tipi", "Yok") else tip_val.split(" (")[0]
                rows = self.db.search_available_rooms(int(cmb_h.get().split(" - ")[0]), tip_adi, str(d1), str(d2), kisi)
                fill_table(
                    tree,
                    rows,
                    ["odaId", "odaNo", "kat", "tipAdi", "kapasite", "GeceSayisi", "TahminiOdaTutari", "MevcutDurum"],
                    ["Oda ID", "Oda No", "Kat", "Tip", "Kapasite", "Gece", "Toplam Tutar (TL)", "Durum"],
                )
            except Exception as exc:
                messagebox.showerror("Hata", str(exc))

        def reserve():
            sel = tree.selection()
            if not sel:
                return
            try:
                kisi = int(e_kisi.get().strip() or "1")
                self.db.create_reservation(self.user["misafirId"], tree.item(sel[0])["values"][0], e_in.get(), e_out.get(), kisi)
                messagebox.showinfo("Başarılı", "Rezervasyon oluşturuldu!")
                search()
            except Exception as exc:
                messagebox.showerror("Hata", str(exc))

        ctk.CTkButton(flt, text="Boş Oda Ara", command=search).pack(side="left", padx=6)
        ctk.CTkButton(self.content, text="Seçili Odaya Rezervasyon Yap", fg_color="#27ae60", height=38, command=reserve).pack(pady=10)

    def _page_guest_reservations(self):
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)

        def refresh():
            fill_table(tree, self.db.get_guest_reservations(self.user["misafirId"]),
                       ["rezervasyonId", "otel", "odaNo", "tipAdi", "girisTarihi", "cikisTarihi", "durum"],
                       ["Rez ID", "Otel", "Oda", "Tip", "Giriş", "Çıkış", "Durum"])

        def cancel():
            sel = tree.selection()
            if sel:
                self.db.cancel_reservation(tree.item(sel[0])["values"][0], self.user["misafirId"])
                refresh()

        ctk.CTkButton(self.content, text="Seçili Rezervasyonu İptal Et", fg_color="#c0392b", command=cancel).pack(pady=8)
        refresh()

    def _page_guest_stays(self):
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)
        fill_table(tree, self.db.get_guest_stays(self.user["misafirId"]),
                   ["konaklamaId", "otel", "odaNo", "gercekGirisTarihi", "gercekCikisTarihi", "odenen"],
                   ["Konaklama ID", "Otel", "Oda", "Giriş", "Çıkış", "Ödenen (TL)"])

    def _page_reception(self):
        tabs = ctk.CTkTabview(self.content)
        tabs.pack(fill="both", expand=True, padx=10, pady=8)
        t_wait = tabs.add("Check-in Bekleyenler")
        t_active = tabs.add("Aktif Konaklamalar (Check-out)")
        t_done = tabs.add("Check-out Yapılmış (Tamamlananlar)")

        tree_wait = ttk.Treeview(t_wait)
        tree_wait.pack(fill="both", expand=True, padx=8, pady=8)

        tree = ttk.Treeview(t_active)
        tree.pack(fill="both", expand=True, padx=8, pady=8)

        tree_done = ttk.Treeview(t_done)
        tree_done.pack(fill="both", expand=True, padx=8, pady=8)

        cols = ["rezervasyonId", "misafir", "otel", "odaNo", "girisTarihi", "cikisTarihi", "durum", "konaklamaId"]
        hdrs = ["Rez ID", "Misafir", "Otel", "Oda", "Giriş", "Çıkış", "Durum", "Konaklama ID"]

        def refresh():
            otel_id = self._scoped_hotel_id()
            fill_table(tree_wait, self.db.get_reception_list(otel_id, "wait"), cols, hdrs)
            fill_table(tree, self.db.get_reception_list(otel_id, "active"), cols, hdrs)
            fill_table(tree_done, self.db.get_reception_list(otel_id, "done"), cols, hdrs)

        def checkin():
            sel = tree_wait.selection()
            if not sel:
                messagebox.showwarning("Uyarı", "Check-in yapılacak bir rezervasyon seçin.")
                return
            v = tree_wait.item(sel[0])["values"]
            rez_id, misafir_ad, otel_ad, oda_no, giris_t, cikis_t = v[0], v[1], v[2], v[3], v[4], v[5]
            if str(cikis_t)[:10] < str(datetime.date.today()):
                messagebox.showwarning("Uyarı", "Çıkış tarihi geçmiş rezervasyonlara check-in yapılamaz.")
                return

            win = ctk.CTkToplevel(self)
            win.title(f"Check-in İşlemi - Rez #{rez_id}")
            win.geometry("420x340")
            win.grab_set()

            ctk.CTkLabel(win, text="Misafir & Oda Doğrulama", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(16, 8))
            info = (
                f"Misafir: {misafir_ad}\n"
                f"Otel: {otel_ad}  |  Oda No: {oda_no}\n"
                f"Tarih: {giris_t}  ->  {cikis_t}"
            )
            ctk.CTkLabel(win, text=info, justify="left").pack(pady=8)

            chk_id = ctk.CTkCheckBox(win, text="TC / Pasaport kimlik belgesi kontrol edildi")
            chk_id.pack(pady=10)
            chk_key = ctk.CTkCheckBox(win, text="Oda kartı / anahtarı teslim edildi")
            chk_key.pack(pady=6)

            def confirm_checkin():
                if not chk_id.get() or not chk_key.get():
                    messagebox.showwarning("Eksik Onay", "Lütfen kimlik kontrolü ve oda kartı teslimini onaylayın.", parent=win)
                    return
                try:
                    self.db.check_in(rez_id, self.user.get("personelId") or 1)
                    messagebox.showinfo("Başarılı", f"Oda {oda_no} için check-in tamamlandı.", parent=win)
                    win.destroy()
                    refresh()
                except Exception as exc:
                    messagebox.showerror("Hata", str(exc), parent=win)

            ctk.CTkButton(win, text="Check-in Onayla", fg_color="#27ae60", height=38, command=confirm_checkin).pack(pady=16)

        def add_srv():
            sel = tree.selection()
            if not sel or tree.item(sel[0])["values"][7] in ("", None, "None"):
                messagebox.showwarning("Uyarı", "Önce check-in yapılmış bir kayıt seçin.")
                return
            kid = int(tree.item(sel[0])["values"][7])
            srvs = self.db.get_extra_services(self._scoped_hotel_id())
            win = ctk.CTkToplevel(self)
            win.title("Ek Hizmet Ekle")
            win.geometry("340x220")
            win.grab_set()
            cmb = ctk.CTkComboBox(win, values=[f"{s['hizmetId']} - {s['hizmetAdi']} ({s['hizmetFiyati']} TL)" for s in srvs], width=260)
            cmb.pack(pady=16)
            eq = ctk.CTkEntry(win, width=260)
            eq.insert(0, "1")
            eq.pack(pady=8)
            def save_srv():
                try:
                    self.db.add_stay_service(kid, int(cmb.get().split(" - ")[0]), int(eq.get()))
                    messagebox.showinfo("Başarılı", "Ek hizmet eklendi.", parent=win)
                    win.destroy()
                except Exception as exc:
                    messagebox.showerror("Hata", str(exc), parent=win)

            ctk.CTkButton(win, text="Ekle", command=save_srv).pack(pady=12)

        def show_bill():
            sel = tree.selection()
            if not sel or tree.item(sel[0])["values"][7] in ("", None, "None"):
                messagebox.showwarning("Uyarı", "Check-in yapılmış kayıt seçin.")
                return
            try:
                b = self.db.calculate_stay_total(int(tree.item(sel[0])["values"][7]))
                messagebox.showinfo(
                    "Hesap Özeti",
                    f"Oda Tutarı (Sezon Fiyatlı): {b['oda_tutari']:.2f} TL\n"
                    f"Ek Hizmetler: {b['ek_hizmet_tutari']:.2f} TL\n"
                    f"Toplam Tutar: {b['toplam_tutar']:.2f} TL\n"
                    f"Ödenen: {b['odenen_tutar']:.2f} TL\n"
                    f"Kalan Tutar: {b['kalan_tutar']:.2f} TL",
                )
            except Exception as exc:
                messagebox.showerror("Hata", str(exc))

        def checkout():
            sel = tree.selection()
            if not sel or tree.item(sel[0])["values"][7] in ("", None, "None"):
                messagebox.showwarning("Uyarı", "Check-in yapılmış kayıt seçin.")
                return
            v = tree.item(sel[0])["values"]
            try:
                b = self.db.check_out(int(v[7]), cmb_pay.get())
                messagebox.showinfo(
                    "Check-out Tamamlandı",
                    f"Oda Tutarı: {b['oda_tutari']:.2f} TL\n"
                    f"Ek Hizmetler: {b['ek_hizmet_tutari']:.2f} TL\n"
                    f"Toplam: {b['toplam_tutar']:.2f} TL\n"
                    f"Alınan Ödeme: {b['kalan_tutar']:.2f} TL ({cmb_pay.get()})",
                )
                refresh()
            except Exception as exc:
                messagebox.showerror("Hata", str(exc))

        bar_wait = ctk.CTkFrame(t_wait, fg_color="transparent")
        bar_wait.pack(pady=8)
        ctk.CTkButton(bar_wait, text="Yenile", command=refresh).pack(side="left", padx=6)
        ctk.CTkButton(bar_wait, text="Check-in Yap", fg_color="#27ae60", command=checkin).pack(side="left", padx=6)

        bar = ctk.CTkFrame(t_active, fg_color="transparent")
        bar.pack(pady=8)
        ctk.CTkButton(bar, text="Yenile", command=refresh).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Ek Hizmet Ekle", fg_color="#2980b9", command=add_srv).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Hesap Özeti", fg_color="#8e44ad", command=show_bill).pack(side="left", padx=6)
        cmb_pay = ctk.CTkComboBox(bar, values=["kart", "nakit"], width=100)
        cmb_pay.set("kart")
        cmb_pay.pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Check-out", fg_color="#e67e22", command=checkout).pack(side="left", padx=6)
        refresh()

    def _page_today_view(self):
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)
        fill_table(
            tree,
            self.db.get_today_view(self._scoped_hotel_id()),
            ["OtelAdi", "odaNo", "MisafirAd", "MisafirSoyad", "telNo", "Hareket", "RezervasyonDurumu", "gercekGirisTarihi", "gercekCikisTarihi"],
            ["Otel", "Oda No", "Ad", "Soyad", "Telefon", "Hareket", "Durum", "Gerçek Giriş", "Gerçek Çıkış"],
        )

    def _page_admin_rooms(self):
        bar = ctk.CTkFrame(self.content, fg_color="transparent")
        bar.pack(side="bottom", pady=8)

        tree = ttk.Treeview(self.content)
        tree.pack(side="top", fill="both", expand=True, padx=12, pady=(10, 0))

        def refresh():
            fill_table(tree, self.db.get_rooms(self._scoped_hotel_id()), ["odaId", "otel", "odaNo", "kat", "tipAdi", "durum"],
                       ["Oda ID", "Otel", "Oda No", "Kat", "Tip", "Durum"])

        def set_st(st):
            sel = tree.selection()
            if sel:
                try:
                    self.db.update_room_status(tree.item(sel[0])["values"][0], st)
                    refresh()
                except Exception as exc:
                    messagebox.showerror("Hata", str(exc))

        def add_room_popup():
            otel_id = self._scoped_hotel_id()
            ts = self.db.get_room_types(otel_id)
            if not ts:
                messagebox.showwarning("Uyarı", "Önce bir oda tipi tanımlayın.")
                return
            win = ctk.CTkToplevel(self)
            win.title("Yeni Oda Ekle")
            win.geometry("340x270")
            win.grab_set()
            cmb_tp = ctk.CTkComboBox(win, values=[f"{t['tipId']} - {t['tipAdi']}" for t in ts], width=250)
            cmb_tp.set(f"{ts[0]['tipId']} - {ts[0]['tipAdi']}")
            cmb_tp.pack(pady=(18, 8))
            e_no = ctk.CTkEntry(win, placeholder_text="Oda No (ör. 141)", width=250)
            e_no.pack(pady=6)
            e_kat = ctk.CTkEntry(win, placeholder_text="Kat (ör. 5)", width=250)
            e_kat.pack(pady=6)

            def save():
                try:
                    self.db.add_room(otel_id, int(e_no.get().strip()), int(e_kat.get().strip()), int(cmb_tp.get().split(" - ")[0]))
                    messagebox.showinfo("Başarılı", "Oda eklendi.", parent=win)
                    win.destroy()
                    refresh()
                except Exception as exc:
                    messagebox.showerror("Hata", str(exc), parent=win)

            ctk.CTkButton(win, text="Kaydet", fg_color="#27ae60", command=save).pack(pady=14)

        def del_room():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Uyarı", "Silinecek odayı seçin.")
                return
            oda_id = int(tree.item(sel[0])["values"][0])
            if not messagebox.askyesno("Onay", f"Oda #{oda_id} silinsin mi?"):
                return
            try:
                self.db.delete_room(oda_id)
                refresh()
            except Exception as exc:
                messagebox.showerror("Silinemedi", f"Bu oda rezervasyon veya temizlik kayıtlarında kullanılıyor olabilir.\n\n{exc}")

        ctk.CTkButton(bar, text="Yenile", command=refresh).pack(side="left", padx=4)
        ctk.CTkButton(bar, text="+ Yeni Oda", fg_color="#2980b9", command=add_room_popup).pack(side="left", padx=4)
        ctk.CTkButton(bar, text="Sil", fg_color="#7f8c8d", width=60, command=del_room).pack(side="left", padx=4)
        ctk.CTkButton(bar, text="Durum: Boş", fg_color="#27ae60", command=lambda: set_st("bos")).pack(side="left", padx=4)
        ctk.CTkButton(bar, text="Durum: Temizlikte", fg_color="#f39c12", command=lambda: set_st("temizlikte")).pack(side="left", padx=4)
        ctk.CTkButton(bar, text="Durum: Bakımda", fg_color="#c0392b", command=lambda: set_st("bakimda")).pack(side="left", padx=4)
        refresh()

    def _page_admin_room_types(self):
        bar = ctk.CTkFrame(self.content)
        bar.pack(fill="x", padx=12, pady=(10, 4))
        e_fiyat = ctk.CTkEntry(bar, placeholder_text="Yeni Temel Fiyat (TL)", width=180)
        e_fiyat.pack(side="left", padx=6, pady=6)
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)

        def refresh():
            fill_table(
                tree,
                self.db.get_room_types(self._scoped_hotel_id()),
                ["tipId", "tipAdi", "kapasite", "temelFiyat", "aciklama"],
                ["Tip ID", "Oda Tipi", "Kapasite", "Temel Fiyat (TL)", "Açıklama"],
            )

        def update_price():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Uyarı", "Lütfen bir oda tipi seçin.")
                return
            try:
                yeni = float(e_fiyat.get().strip().replace(",", "."))
                self.db.update_room_type_price(int(tree.item(sel[0])["values"][0]), yeni)
                e_fiyat.delete(0, "end")
                refresh()
            except Exception as exc:
                messagebox.showerror("Hata", str(exc))

        def add_popup():
            win = ctk.CTkToplevel(self)
            win.title("Yeni Oda Tipi Ekle")
            win.geometry("360x300")
            win.grab_set()
            e_ad = ctk.CTkEntry(win, placeholder_text="Tip Adı (ör. Kral Dairesi)", width=270)
            e_ad.pack(pady=(16, 6))
            e_kap = ctk.CTkEntry(win, placeholder_text="Kapasite (ör. 4)", width=270)
            e_kap.pack(pady=6)
            e_f = ctk.CTkEntry(win, placeholder_text="Temel Fiyat (TL)", width=270)
            e_f.pack(pady=6)
            e_ac = ctk.CTkEntry(win, placeholder_text="Açıklama", width=270)
            e_ac.pack(pady=6)

            def save():
                try:
                    self.db.add_room_type(
                        self._scoped_hotel_id(),
                        e_ad.get().strip(),
                        int(e_kap.get().strip()),
                        e_ac.get().strip(),
                        float(e_f.get().strip().replace(",", ".")),
                    )
                    messagebox.showinfo("Başarılı", "Oda tipi eklendi.", parent=win)
                    win.destroy()
                    refresh()
                except Exception as exc:
                    messagebox.showerror("Hata", str(exc), parent=win)

            ctk.CTkButton(win, text="Kaydet", fg_color="#27ae60", command=save).pack(pady=14)

        def del_type():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Uyarı", "Silinecek oda tipini seçin.")
                return
            tid = int(tree.item(sel[0])["values"][0])
            if not messagebox.askyesno("Onay", f"Oda tipi #{tid} silinsin mi?"):
                return
            try:
                self.db.delete_room_type(tid)
                refresh()
            except Exception as exc:
                messagebox.showerror("Silinemedi", f"Bu oda tipine bağlı odalar bulunduğu için silinemez.\n\n{exc}")

        ctk.CTkButton(bar, text="Temel Fiyat Güncelle", command=update_price).pack(side="left", padx=6, pady=6)
        ctk.CTkButton(bar, text="+ Yeni Oda Tipi", fg_color="#27ae60", command=add_popup).pack(side="left", padx=6, pady=6)
        ctk.CTkButton(bar, text="Seçiliyi Sil", fg_color="#c0392b", command=del_type).pack(side="left", padx=6, pady=6)
        refresh()

    def _page_admin_seasons(self):
        bar = ctk.CTkFrame(self.content)
        bar.pack(fill="x", padx=12, pady=(10, 4))

        seasons = self.db.get_seasons(self._scoped_hotel_id())
        season_map = {
            f"{s['sezonAdi']} ({s['baslangicTarih']} - {s['bitisTarih']})": s["sezonAdi"]
            for s in seasons
        }
        season_labels = list(season_map.keys()) or ["Sezon Bulunamadı"]

        ctk.CTkLabel(bar, text="Sezon:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(10, 4), pady=8)
        cmb_sezon = ctk.CTkComboBox(bar, values=season_labels, width=290)
        cmb_sezon.set(season_labels[0])
        cmb_sezon.pack(side="left", padx=6, pady=8)

        e_fiyat = ctk.CTkEntry(bar, placeholder_text="Yeni Gecelik Fiyat (TL)", width=180)
        e_fiyat.pack(side="left", padx=6, pady=8)

        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)

        def refresh(_=None):
            sezon_adi = season_map.get(cmb_sezon.get())
            rows = self.db.get_season_prices(self._scoped_hotel_id(), sezon_adi) if sezon_adi else []
            fill_table(
                tree,
                rows,
                ["fiyatId", "sezonAdi", "tipAdi", "kapasite", "temelFiyat", "gecelikFiyat", "baslangicTarih", "bitisTarih"],
                ["Fiyat ID", "Sezon", "Oda Tipi", "Kapasite", "Temel Fiyat (TL)", "Sezon Fiyatı (TL)", "Başlangıç", "Bitiş"],
            )

        def on_select(_=None):
            sel = tree.selection()
            if sel:
                vals = tree.item(sel[0])["values"]
                e_fiyat.delete(0, "end")
                e_fiyat.insert(0, str(vals[5]))

        tree.bind("<<TreeviewSelect>>", on_select)
        cmb_sezon.configure(command=refresh)

        def update_price():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Uyarı", "Lütfen fiyatı güncellenecek oda tipini seçin.")
                return
            try:
                yeni_fiyat = float(e_fiyat.get().strip().replace(",", "."))
                if yeni_fiyat <= 0:
                    raise ValueError
                fiyat_id = int(tree.item(sel[0])["values"][0])
                self.db.update_season_price(fiyat_id, yeni_fiyat)
                messagebox.showinfo("Başarılı", "Sezon fiyatı güncellendi.")
                refresh()
            except ValueError:
                messagebox.showwarning("Hata", "Geçerli pozitif bir fiyat giriniz.")
            except Exception as exc:
                messagebox.showerror("Hata", str(exc))

        ctk.CTkButton(bar, text="Seçili Fiyatı Güncelle", command=update_price).pack(side="left", padx=6, pady=8)
        refresh()

    def _page_admin_services(self):
        bar = ctk.CTkFrame(self.content)
        bar.pack(fill="x", padx=12, pady=(10, 4))
        e_fiyat = ctk.CTkEntry(bar, placeholder_text="Yeni Hizmet Fiyatı (TL)", width=180)
        e_fiyat.pack(side="left", padx=6, pady=6)
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)

        def refresh():
            fill_table(tree, self.db.get_extra_services(self._scoped_hotel_id()), ["hizmetId", "hizmetAdi", "hizmetFiyati", "Otelid"],
                       ["Hizmet ID", "Hizmet Adı", "Fiyat (TL)", "Otel ID"])

        def update_price():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Uyarı", "Lütfen bir ek hizmet seçin.")
                return
            try:
                yeni_fiyat = float(e_fiyat.get().strip().replace(",", "."))
                if yeni_fiyat < 0:
                    raise ValueError
                hizmet_id = int(tree.item(sel[0])["values"][0])
                self.db.update_extra_service_price(hizmet_id, yeni_fiyat)
                e_fiyat.delete(0, "end")
                refresh()
            except Exception:
                messagebox.showwarning("Hata", "Geçerli bir fiyat giriniz.")

        def add_srv_popup():
            win = ctk.CTkToplevel(self)
            win.title("Yeni Ek Hizmet Ekle")
            win.geometry("340x220")
            win.grab_set()
            e_ad = ctk.CTkEntry(win, placeholder_text="Hizmet Adı (ör. Havaalanı VIP)", width=250)
            e_ad.pack(pady=(18, 8))
            e_f = ctk.CTkEntry(win, placeholder_text="Birim Fiyat (TL)", width=250)
            e_f.pack(pady=6)

            def save():
                try:
                    self.db.add_extra_service(self._scoped_hotel_id(), e_ad.get().strip(), float(e_f.get().strip().replace(",", ".")))
                    messagebox.showinfo("Başarılı", "Ek hizmet eklendi.", parent=win)
                    win.destroy()
                    refresh()
                except Exception as exc:
                    messagebox.showerror("Hata", str(exc), parent=win)

            ctk.CTkButton(win, text="Kaydet", fg_color="#27ae60", command=save).pack(pady=14)

        def del_srv():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Uyarı", "Silinecek hizmeti seçin.")
                return
            hid = int(tree.item(sel[0])["values"][0])
            if not messagebox.askyesno("Onay", f"Ek hizmet #{hid} silinsin mi?"):
                return
            try:
                self.db.delete_extra_service(hid)
                refresh()
            except Exception as exc:
                messagebox.showerror("Silinemedi", f"Bu hizmet geçmiş konaklamalarda kullanıldığı için silinemez.\n\n{exc}")

        ctk.CTkButton(bar, text="Seçili Hizmet Fiyatını Güncelle", command=update_price).pack(side="left", padx=6, pady=6)
        ctk.CTkButton(bar, text="+ Yeni Hizmet", fg_color="#27ae60", command=add_srv_popup).pack(side="left", padx=6, pady=6)
        ctk.CTkButton(bar, text="Seçiliyi Sil", fg_color="#c0392b", command=del_srv).pack(side="left", padx=6, pady=6)
        refresh()

    def _page_admin_staff(self):
        bar = ctk.CTkFrame(self.content)
        bar.pack(fill="x", padx=12, pady=(10, 4))
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)

        def refresh():
            fill_table(tree, self.db.get_staff(self._scoped_hotel_id()), ["personelId", "ad", "soyAd", "gorev", "iseGiris", "otel"],
                       ["ID", "Ad", "Soyad", "Görev", "İşe Giriş", "Otel"])

        def add_staff_popup():
            win = ctk.CTkToplevel(self)
            win.title("Yeni Personel Ekle")
            win.geometry("360x360")
            win.grab_set()
            e_ad = ctk.CTkEntry(win, placeholder_text="Ad", width=270)
            e_ad.pack(pady=(16, 6))
            e_soy = ctk.CTkEntry(win, placeholder_text="Soyad", width=270)
            e_soy.pack(pady=6)
            cmb_g = ctk.CTkComboBox(win, values=["resepsiyon", "temizlik", "yonetici", "teknik"], width=270)
            cmb_g.set("resepsiyon")
            cmb_g.pack(pady=6)
            e_kadi = ctk.CTkEntry(win, placeholder_text="Kullanıcı Adı (opsiyonel)", width=270)
            e_kadi.pack(pady=6)
            e_sif = ctk.CTkEntry(win, placeholder_text="Şifre (opsiyonel)", show="*", width=270)
            e_sif.pack(pady=6)

            def save():
                try:
                    self.db.add_staff(
                        self._scoped_hotel_id(),
                        e_ad.get().strip(),
                        e_soy.get().strip(),
                        cmb_g.get(),
                        e_kadi.get().strip(),
                        e_sif.get().strip(),
                    )
                    messagebox.showinfo("Başarılı", "Personel eklendi.", parent=win)
                    win.destroy()
                    refresh()
                except Exception as exc:
                    messagebox.showerror("Hata", str(exc), parent=win)

            ctk.CTkButton(win, text="Kaydet", fg_color="#27ae60", command=save).pack(pady=14)

        def del_staff():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Uyarı", "Silinecek personeli seçin.")
                return
            pid = int(tree.item(sel[0])["values"][0])
            if not messagebox.askyesno("Onay", f"Personel #{pid} silinsin mi?"):
                return
            try:
                self.db.delete_staff(pid)
                refresh()
            except Exception as exc:
                messagebox.showerror("Silinemedi", f"Bu personel konaklama veya temizlik kayıtlarında kullanıldığı için silinemez.\n\n{exc}")

        ctk.CTkButton(bar, text="+ Yeni Personel", fg_color="#27ae60", command=add_staff_popup).pack(side="left", padx=6, pady=6)
        ctk.CTkButton(bar, text="Seçili Personeli Sil", fg_color="#c0392b", command=del_staff).pack(side="left", padx=6, pady=6)
        ctk.CTkButton(bar, text="Yenile", fg_color="transparent", border_width=1, command=refresh).pack(side="right", padx=6, pady=6)
        refresh()

    def _page_admin_cleaning(self):
        bar = ctk.CTkFrame(self.content)
        bar.pack(fill="x", padx=12, pady=(10, 4))
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)

        def refresh():
            fill_table(
                tree,
                self.db.get_cleaning_view(self._scoped_hotel_id()),
                ["odaId", "odaNo", "OdaDurumu", "SonTemizlikTarihi", "SonTemizleyenPersonel"],
                ["Oda ID", "Oda No", "Güncel Durum", "Son Temizlik Tarihi", "Son Temizleyen"],
            )

        def mark_cleaning(durum):
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Uyarı", "Lütfen bir oda seçin.")
                return
            vals = tree.item(sel[0])["values"]
            oda_id = int(vals[0])
            mevcut_durum = str(vals[2]).strip().lower()
            if mevcut_durum != "temizlikte":
                messagebox.showwarning("Uyarı", "Yalnızca 'temizlikte' durumundaki odalar temizlendi olarak işaretlenebilir.")
                return
            pers_id = self.user.get("personelId")
            if not pers_id:
                staff = self.db.get_staff(self._scoped_hotel_id())
                if not staff:
                    messagebox.showerror("Hata", "Temizlik kaydı için personel bulunamadı.")
                    return
                pers_id = staff[0]["personelId"]
            try:
                self.db.add_cleaning_record(oda_id, pers_id, durum)
                refresh()
            except Exception as ex:
                messagebox.showerror("Hata", str(ex))

        ctk.CTkButton(bar, text="Temizlendi İşaretle", command=lambda: mark_cleaning("temizlendi")).pack(side="left", padx=6, pady=6)
        ctk.CTkButton(bar, text="Yenile", fg_color="transparent", border_width=1, command=refresh).pack(side="right", padx=6, pady=6)
        refresh()

    def _page_admin_reports(self):
        box = ctk.CTkFrame(self.content)
        box.pack(pady=30, padx=30, fill="x")
        scoped = self._scoped_hotel_id()
        hotels = self.db.get_hotels(scoped)
        opts = [f"{h['Otelid']} - {h['ad']}" for h in hotels]
        cmb = ctk.CTkComboBox(box, values=opts or ["1 - Otel"], width=240)
        cmb.set(opts[0] if opts else "1 - Otel")
        cmb.pack(pady=10)
        lbl = ctk.CTkLabel(box, text="Rapor hesaplamak için butona tıklayın.", font=ctk.CTkFont(size=16))
        lbl.pack(pady=12)
        pbar = ctk.CTkProgressBar(box, width=420, height=16)
        pbar.set(0)
        pbar.pack(pady=(0, 14))

        def calc():
            try:
                t = datetime.date.today()
                sel_id = int(cmb.get().split(" - ")[0])
                otel_param = None if sel_id == 0 else sel_id
                r = self.db.get_report(otel_param, str(t - datetime.timedelta(days=30)), str(t))
                lbl.configure(
                    text=(
                        f"Aktif Oda: {r['aktif_oda']}  |  Dolu Oda-Gece: {r['dolu_oda_gece']}  |  "
                        f"Doluluk: %{r['oran']:.2f}  |  Son 30 Gün Gelir: {r['gelir']:.2f} TL"
                    )
                )
                pbar.set(min(max(float(r["oran"]) / 100.0, 0.0), 1.0))
            except Exception as exc:
                messagebox.showerror("Hata", str(exc))

        ctk.CTkButton(box, text="Raporu Hesapla", command=calc).pack(pady=10)
        calc()

    def _page_admin_logs(self):
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)
        fill_table(tree, self.db.get_logs(self._scoped_hotel_id()),
                   ["islemId", "tabloAdi", "kayitId", "islemTuru", "kullaniciId", "islemTarihi", "yeniVeri"],
                   ["Log ID", "Tablo", "Kayıt ID", "İşlem", "Kullanıcı", "Tarih", "Yeni Veri (JSON)"])

if __name__ == "__main__":
    app = HotelDesktopApp()
    app.mainloop()
