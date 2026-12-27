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
        ctk.CTkButton(box, text="Kayıtlı Kullanıcıları Göster", height=32, fg_color="transparent", text_color="#9aa0a6", command=self._show_users).pack(fill="x", padx=28, pady=4)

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

    def _show_users(self):
        if not self._connect():
            return
        win = ctk.CTkToplevel(self)
        win.title("Kayıtlı Kullanıcılar")
        win.geometry("460x360")
        win.transient(self)
        win.lift()
        win.focus_force()
        win.grab_set()
        t = ttk.Treeview(win)
        t.pack(fill="both", expand=True, padx=10, pady=10)
        fill_table(t, self.db.list_users(), ["kullaniciAd", "sifre", "rol"], ["Kullanıcı Adı", "Şifre", "Rol"])

        def pick(_=None):
            sel = t.selection()
            if not sel:
                return
            v = t.item(sel[0])["values"]
            self.e_user.delete(0, "end")
            self.e_user.insert(0, str(v[0]))
            self.e_pass.delete(0, "end")
            self.e_pass.insert(0, str(v[1]))
            win.destroy()

        t.bind("<Double-1>", pick)
        ctk.CTkButton(win, text="Seçili Kullanıcıyı Doldur", command=pick).pack(pady=(0, 10))

    def _open_register(self):
        if not self._connect():
            return
        win = ctk.CTkToplevel(self)
        win.title("Misafir Kayıt")
        win.geometry("400x500")
        win.grab_set()
        fields = [("Ad", "ad"), ("Soyad", "soyad"), ("TC (11 hane)", "tc"), ("Telefon", "tel"),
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
            if not re.fullmatch(r"\d{11}", v["tc"]):
                messagebox.showwarning("Hata", "TC 11 haneli rakam olmalıdır.", parent=win)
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
        rol = (self.user.get("rol") or "").lower()
        if rol == "admin":
            return None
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
            vals = [f"{t['tipId']} - {t['tipAdi']} ({t['temelFiyat']} TL)" for t in ts]
            cmb_t.configure(values=vals or ["Yok"])
            cmb_t.set(vals[0] if vals else "Yok")

        cmb_h.configure(command=on_h)
        on_h()

        today = datetime.date.today()
        e_in = ctk.CTkEntry(flt, width=105)
        e_in.insert(0, str(today))
        e_in.pack(side="left", padx=4)
        e_out = ctk.CTkEntry(flt, width=105)
        e_out.insert(0, str(today + datetime.timedelta(days=2)))
        e_out.pack(side="left", padx=4)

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
                if d2 <= d1:
                    messagebox.showwarning("Hata", "Çıkış tarihi girişten büyük olmalıdır.")
                    return
                rows = self.db.search_available_rooms(int(cmb_h.get().split(" - ")[0]), int(cmb_t.get().split(" - ")[0]), str(d1), str(d2))
                fill_table(tree, rows, ["odaId", "odaNo", "kat", "tipAdi", "kapasite", "temelFiyat", "durum"],
                           ["Oda ID", "Oda No", "Kat", "Tip", "Kapasite", "Fiyat", "Durum"])
            except Exception as exc:
                messagebox.showerror("Hata", str(exc))

        def reserve():
            sel = tree.selection()
            if not sel:
                return
            try:
                self.db.create_reservation(self.user["misafirId"], tree.item(sel[0])["values"][0], e_in.get(), e_out.get())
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
            rows = self.db.get_reception_list(self._scoped_hotel_id())
            today_str = str(datetime.date.today())
            wait_rows = [
                r for r in rows
                if str(r.get("durum", "")).lower() != "tamamlandi"
                and r.get("konaklamaId") is None
                and str(r.get("cikisTarihi", ""))[:10] >= today_str
            ]
            active_rows = [
                r for r in rows
                if str(r.get("durum", "")).lower() != "tamamlandi"
                and r.get("konaklamaId") is not None
                and str(r.get("cikisTarihi", ""))[:10] >= today_str
            ]
            done_rows = [r for r in rows if str(r.get("durum", "")).lower() == "tamamlandi"]
            fill_table(tree_wait, wait_rows, cols, hdrs)
            fill_table(tree, active_rows, cols, hdrs)
            fill_table(tree_done, done_rows, cols, hdrs)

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
            ctk.CTkButton(win, text="Ekle", command=lambda: (self.db.add_stay_service(kid, int(cmb.get().split(" - ")[0]), int(eq.get())), win.destroy())).pack(pady=12)

        def checkout():
            sel = tree.selection()
            if not sel or tree.item(sel[0])["values"][7] in ("", None, "None"):
                messagebox.showwarning("Uyarı", "Check-in yapılmış kayıt seçin.")
                return
            v = tree.item(sel[0])["values"]
            cikis_t = str(v[5])[:10]
            if cikis_t != str(datetime.date.today()):
                messagebox.showwarning("Uyarı", f"Sadece bugün ({datetime.date.today()}) çıkış yapacak konaklamalar için check-out yapılabilir.\nSeçili çıkış tarihi: {cikis_t}")
                return
            tutar = self.db.check_out(int(v[7]), cmb_pay.get())
            messagebox.showinfo("Tamamlandı", f"Ödeme alındı: {tutar:.2f} TL ({cmb_pay.get()})")
            refresh()

        bar_wait = ctk.CTkFrame(t_wait, fg_color="transparent")
        bar_wait.pack(pady=8)
        ctk.CTkButton(bar_wait, text="Yenile", command=refresh).pack(side="left", padx=6)
        ctk.CTkButton(bar_wait, text="Check-in Yap", fg_color="#27ae60", command=checkin).pack(side="left", padx=6)

        bar = ctk.CTkFrame(t_active, fg_color="transparent")
        bar.pack(pady=8)
        ctk.CTkButton(bar, text="Yenile", command=refresh).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Ek Hizmet Ekle", fg_color="#2980b9", command=add_srv).pack(side="left", padx=6)
        cmb_pay = ctk.CTkComboBox(bar, values=["Kart", "Nakit"], width=100)
        cmb_pay.set("Kart")
        cmb_pay.pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Check-out", fg_color="#e67e22", command=checkout).pack(side="left", padx=6)
        refresh()

    def _page_today_view(self):
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)
        fill_table(tree, self.db.get_today_view(self._scoped_hotel_id()),
                   ["misafirID", "ad", "soyad", "TCpasaport", "telNo", "gercekGirisTarihi", "gercekCikisTarihi"],
                   ["Misafir ID", "Ad", "Soyad", "TC/Pasaport", "Telefon", "Gerçek Giriş", "Gerçek Çıkış"])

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
                self.db.update_room_status(tree.item(sel[0])["values"][0], st)
                refresh()

        ctk.CTkButton(bar, text="Yenile", command=refresh).pack(side="left", padx=5)
        ctk.CTkButton(bar, text="Durum: Boş", fg_color="#27ae60", command=lambda: set_st("Bos")).pack(side="left", padx=5)
        ctk.CTkButton(bar, text="Durum: Temizlikte", fg_color="#f39c12", command=lambda: set_st("Temizlikte")).pack(side="left", padx=5)
        ctk.CTkButton(bar, text="Durum: Bakımda", fg_color="#c0392b", command=lambda: set_st("Bakimda")).pack(side="left", padx=5)
        refresh()

    def _page_admin_seasons(self):
        bar = ctk.CTkFrame(self.content)
        bar.pack(fill="x", padx=12, pady=(10, 4))
        e_fiyat = ctk.CTkEntry(bar, placeholder_text="Yeni Gecelik Fiyat (TL)", width=180)
        e_fiyat.pack(side="left", padx=6, pady=6)
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)

        def refresh():
            fill_table(tree, self.db.get_season_prices(self._scoped_hotel_id()),
                       ["fiyatId", "otel", "tipAdi", "baslangicTarih", "bitisTarih", "gecelikFiyat"],
                       ["Fiyat ID", "Otel", "Oda Tipi", "Başlangıç", "Bitiş", "Gecelik Fiyat"])

        def update_price():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Uyarı", "Lütfen bir sezon fiyatı seçin.")
                return
            try:
                yeni_fiyat = float(e_fiyat.get().strip().replace(",", "."))
                if yeni_fiyat <= 0:
                    raise ValueError
                fiyat_id = int(tree.item(sel[0])["values"][0])
                self.db.update_season_price(fiyat_id, yeni_fiyat)
                e_fiyat.delete(0, "end")
                refresh()
            except Exception:
                messagebox.showwarning("Hata", "Geçerli pozitif bir fiyat giriniz.")

        ctk.CTkButton(bar, text="Seçili Fiyatı Güncelle", command=update_price).pack(side="left", padx=6, pady=6)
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

        ctk.CTkButton(bar, text="Seçili Hizmet Fiyatını Güncelle", command=update_price).pack(side="left", padx=6, pady=6)
        refresh()

    def _page_admin_staff(self):
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)
        fill_table(tree, self.db.get_staff(self._scoped_hotel_id()), ["personelId", "ad", "soyAd", "gorev", "iseGiris", "otel"],
                   ["ID", "Ad", "Soyad", "Görev", "İşe Giriş", "Otel"])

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
        hotels = self.db.get_hotels(self._scoped_hotel_id())
        cmb = ctk.CTkComboBox(box, values=[f"{h['Otelid']} - {h['ad']}" for h in hotels] or ["1 - Otel"])
        cmb.pack(pady=10)
        lbl = ctk.CTkLabel(box, text="Rapor hesaplamak için butona tıklayın.", font=ctk.CTkFont(size=16))
        lbl.pack(pady=12)
        pbar = ctk.CTkProgressBar(box, width=420, height=16)
        pbar.set(0)
        pbar.pack(pady=(0, 14))

        def calc():
            t = datetime.date.today()
            r = self.db.get_report(int(cmb.get().split(" - ")[0]), str(t - datetime.timedelta(days=30)), str(t))
            lbl.configure(text=f"Dolu Oda: {r['dolu']} / {r['toplam']}  |  Doluluk: %{r['oran']}  |  Son 30 Gün Gelir: {r['gelir']:.2f} TL")
            pbar.set(min(max(float(r['oran']) / 100.0, 0.0), 1.0))

        ctk.CTkButton(box, text="Raporu Hesapla", command=calc).pack(pady=10)
        calc()

    def _page_admin_logs(self):
        tree = ttk.Treeview(self.content)
        tree.pack(fill="both", expand=True, padx=12, pady=10)
        fill_table(tree, self.db.get_logs(),
                   ["islemId", "tabloAdi", "kayitId", "islemTuru", "kullaniciId", "islemTarihi", "yeniVeri"],
                   ["Log ID", "Tablo", "Kayıt ID", "İşlem", "Kullanıcı", "Tarih", "Yeni Veri (JSON)"])

if __name__ == "__main__":
    app = HotelDesktopApp()
    app.mainloop()
