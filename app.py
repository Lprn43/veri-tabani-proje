import datetime
import re
from tkinter import messagebox, ttk
import customtkinter as ctk
from db import Database

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def fill_tree(tree: ttk.Treeview, rows: list[dict], columns: list[str], headers: list[str]):
    tree.delete(*tree.get_children())
    tree["columns"] = columns
    tree["show"] = "headings"
    for col, hdr in zip(columns, headers):
        tree.heading(col, text=hdr)
        tree.column(col, width=120, anchor="center")
    for row in rows:
        vals = [row.get(c, "") for c in columns]
        tree.insert("", "end", values=vals)

class OtelDesktopApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Otel Rezervasyon ve Konaklama Yönetim Sistemi")
        self.geometry("1120x720")
        self.minsize(960, 620)

        self.db = Database()
        self.current_user = None

        self._style_treeview()
        self.show_login_screen()

    def _style_treeview(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background="#1e222a",
            foreground="#e6e6e6",
            fieldbackground="#1e222a",
            rowheight=28,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background="#2b303b",
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
        )
        style.map("Treeview", background=[("selected", "#1f6aa5")])

    def clear_window(self):
        for w in self.winfo_children():
            w.destroy()

    def show_login_screen(self):
        self.clear_window()
        self.current_user = None

        container = ctk.CTkFrame(self, corner_radius=16)
        container.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.44, relheight=0.78)

        ctk.CTkLabel(
            container,
            text="Otel Yönetim Sistemi",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).pack(pady=(24, 6))
        ctk.CTkLabel(
            container,
            text="Masaüstü Veritabanı Uygulaması (MSSQL)",
            font=ctk.CTkFont(size=12),
            text_color="#9aa0a6",
        ).pack(pady=(0, 16))

        db_frame = ctk.CTkFrame(container, fg_color="#232730", corner_radius=10)
        db_frame.pack(fill="x", padx=28, pady=(0, 14))

        ctk.CTkLabel(db_frame, text="Veritabanı Bağlantısı", font=ctk.CTkFont(size=12, weight="bold")).pack(
            anchor="w", padx=12, pady=(8, 4)
        )
        self.ent_server = ctk.CTkEntry(db_frame, placeholder_text="Sunucu (örn: localhost veya .\\SQLEXPRESS)")
        self.ent_server.insert(0, self.db.server)
        self.ent_server.pack(fill="x", padx=12, pady=4)

        self.ent_dbname = ctk.CTkEntry(db_frame, placeholder_text="Veritabanı Adı")
        self.ent_dbname.insert(0, self.db.database)
        self.ent_dbname.pack(fill="x", padx=12, pady=(4, 10))

        self.ent_user = ctk.CTkEntry(container, placeholder_text="Kullanıcı Adı")
        self.ent_user.pack(fill="x", padx=28, pady=6)

        self.ent_pass = ctk.CTkEntry(container, placeholder_text="Şifre", show="*")
        self.ent_pass.pack(fill="x", padx=28, pady=6)

        self.lbl_status = ctk.CTkLabel(container, text="", text_color="#ff6b6b", font=ctk.CTkFont(size=12))
        self.lbl_status.pack(pady=4)

        ctk.CTkButton(container, text="Giriş Yap", height=40, command=self._handle_login).pack(
            fill="x", padx=28, pady=(6, 8)
        )
        ctk.CTkButton(
            container,
            text="Misafir Olarak Kayıt Ol",
            height=36,
            fg_color="transparent",
            border_width=1,
            command=self._open_register_modal,
        ).pack(fill="x", padx=28, pady=4)
        ctk.CTkButton(
            container,
            text="Mevcut Kullanıcıları Listele (Yönetici/Resepsiyon/Misafir)",
            height=32,
            fg_color="transparent",
            text_color="#9aa0a6",
            command=self._show_sample_users,
        ).pack(fill="x", padx=28, pady=(2, 8))

    def _ensure_connected(self):
        self.db.server = self.ent_server.get().strip() or "localhost"
        self.db.database = self.ent_dbname.get().strip() or "veritabaniproje"
        if self.db.conn:
            self.db.close()
        ok, msg = self.db.connect()
        if not ok:
            self.lbl_status.configure(text=f"Bağlantı hatası: {msg[:90]}")
            return False
        return True

    def _handle_login(self):
        username = self.ent_user.get().strip()
        password = self.ent_pass.get().strip()
        if not username or not password:
            self.lbl_status.configure(text="Kullanıcı adı ve şifre giriniz.")
            return
        if not self._ensure_connected():
            return
        try:
            user = self.db.login(username, password)
            if not user:
                self.lbl_status.configure(text="Hatalı kullanıcı adı veya şifre.")
                return
            self.current_user = user
            self.show_dashboard()
        except Exception as exc:
            self.lbl_status.configure(text=f"Giriş hatası: {exc}")

    def _show_sample_users(self):
        if not self._ensure_connected():
            return
        try:
            rows = self.db.query(
                "SELECT TOP 15 kullaniciAd, sifre, rol FROM kullanici ORDER BY rol, kulId"
            )
            win = ctk.CTkToplevel(self)
            win.title("Kayıtlı Kullanıcılar")
            win.geometry("460x360")
            tree = ttk.Treeview(win)
            tree.pack(fill="both", expand=True, padx=12, pady=12)
            fill_tree(tree, rows, ["kullaniciAd", "sifre", "rol"], ["Kullanıcı Adı", "Şifre", "Rol"])

            def pick(_event=None):
                sel = tree.selection()
                if not sel:
                    return
                vals = tree.item(sel[0])["values"]
                self.ent_user.delete(0, "end")
                self.ent_user.insert(0, str(vals[0]))
                self.ent_pass.delete(0, "end")
                self.ent_pass.insert(0, str(vals[1]))
                win.destroy()

            tree.bind("<Double-1>", pick)
            ctk.CTkButton(win, text="Seçili Kullanıcıyı Doldur", command=pick).pack(pady=(0, 12))
        except Exception as exc:
            messagebox.showerror("Hata", str(exc))

    def _open_register_modal(self):
        if not self._ensure_connected():
            return
        win = ctk.CTkToplevel(self)
        win.title("Misafir Kayıt")
        win.geometry("420x520")
        win.grab_set()

        fields = [
            ("Ad", "ad"),
            ("Soyad", "soyad"),
            ("TC / Pasaport No", "tc"),
            ("Telefon", "tel"),
            ("E-posta", "eposta"),
            ("Doğum Tarihi (YYYY-AA-GG)", "dogum"),
            ("Kullanıcı Adı", "kadi"),
            ("Şifre", "sifre"),
        ]
        entries = {}
        for label, key in fields:
            e = ctk.CTkEntry(win, placeholder_text=label, show="*" if key == "sifre" else "")
            e.pack(fill="x", padx=24, pady=6)
            entries[key] = e

        def submit():
            vals = {k: v.get().strip() for k, v in entries.items()}
            if any(not v for v in vals.values()):
                messagebox.showwarning("Eksik Bilgi", "Lütfen tüm alanları doldurun.", parent=win)
                return
            if not re.fullmatch(r"\d{11}", vals["tc"]):
                messagebox.showwarning("Geçersiz TC/Pasaport", "TC/Pasaport numarası 11 haneli rakam olmalıdır.", parent=win)
                return
            if not re.fullmatch(r"[\w\.-]+@[\w\.-]+\.\w+", vals["eposta"]):
                messagebox.showwarning("Geçersiz E-posta", "Geçerli bir e-posta adresi giriniz.", parent=win)
                return
            try:
                datetime.date.fromisoformat(vals["dogum"])
            except ValueError:
                messagebox.showwarning("Geçersiz Tarih", "Doğum tarihi YYYY-AA-GG formatında olmalıdır.", parent=win)
                return
            try:
                self.db.register_guest(
                    vals["ad"], vals["soyad"], vals["tc"], vals["tel"],
                    vals["eposta"], vals["dogum"], vals["kadi"], vals["sifre"]
                )
                messagebox.showinfo("Başarılı", "Kayıt tamamlandı! Giriş yapabilirsiniz.", parent=win)
                win.destroy()
            except Exception as exc:
                messagebox.showerror("Hata", str(exc), parent=win)

        ctk.CTkButton(win, text="Kaydı Tamamla", height=38, command=submit).pack(fill="x", padx=24, pady=16)

    def show_dashboard(self):
        self.clear_window()
        rol = (self.current_user["rol"] or "").lower()

        topbar = ctk.CTkFrame(self, height=56, corner_radius=0)
        topbar.pack(fill="x")
        name = (
            f"{self.current_user.get('misafirAd') or ''} {self.current_user.get('misafirSoyad') or ''}".strip()
            or f"{self.current_user.get('personelAd') or ''} {self.current_user.get('personelSoyad') or ''}".strip()
            or self.current_user["kullaniciAd"]
        )
        ctk.CTkLabel(
            topbar,
            text=f"Hoş geldiniz, {name}  |  Rol: {rol.upper()}",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(side="left", padx=20, pady=14)
        ctk.CTkButton(topbar, text="Çıkış Yap", width=100, fg_color="#c0392b", command=self.show_login_screen).pack(
            side="right", padx=20, pady=12
        )

        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=12)

        if rol == "misafir":
            self._build_guest_tabs()
        elif rol in ("resepsiyon", "resepsiyonist"):
            self._build_reception_tabs()
        else:
            self._build_admin_tabs()
            self._build_reception_tabs()

    def _build_guest_tabs(self):
        t_search = self.tabs.add("Boş Oda Ara & Rezervasyon")
        t_rez = self.tabs.add("Rezervasyonlarım")
        t_stays = self.tabs.add("Geçmiş Konaklamalarım")

        flt = ctk.CTkFrame(t_search)
        flt.pack(fill="x", padx=10, pady=8)

        hotels = self.db.get_hotels()
        hotel_values = [f"{h['Otelid']} - {h['ad']} ({h['sehir']})" for h in hotels] or ["1 - Otel"]
        self.cmb_g_hotel = ctk.CTkComboBox(flt, values=hotel_values, width=220)
        self.cmb_g_hotel.pack(side="left", padx=6, pady=8)

        self.cmb_g_type = ctk.CTkComboBox(flt, values=["Oda tipi seçin"], width=220)
        self.cmb_g_type.pack(side="left", padx=6, pady=8)

        def on_hotel_change(choice=None):
            try:
                otel_id = int(self.cmb_g_hotel.get().split(" - ")[0])
                types = self.db.get_room_types(otel_id)
                t_vals = [f"{t['tipId']} - {t['tipAdi']} ({t['temelFiyat']} TL)" for t in types]
                self.cmb_g_type.configure(values=t_vals or ["Oda tipi yok"])
                self.cmb_g_type.set(t_vals[0] if t_vals else "Oda tipi yok")
            except Exception:
                pass

        self.cmb_g_hotel.configure(command=on_hotel_change)
        on_hotel_change()

        today = datetime.date.today()
        self.ent_g_in = ctk.CTkEntry(flt, placeholder_text="Giriş (YYYY-AA-GG)", width=130)
        self.ent_g_in.insert(0, str(today))
        self.ent_g_in.pack(side="left", padx=6)

        self.ent_g_out = ctk.CTkEntry(flt, placeholder_text="Çıkış (YYYY-AA-GG)", width=130)
        self.ent_g_out.insert(0, str(today + datetime.timedelta(days=2)))
        self.ent_g_out.pack(side="left", padx=6)

        tree_avail = ttk.Treeview(t_search)
        tree_avail.pack(fill="both", expand=True, padx=10, pady=6)

        def do_search():
            try:
                d_in = datetime.date.fromisoformat(self.ent_g_in.get().strip())
                d_out = datetime.date.fromisoformat(self.ent_g_out.get().strip())
                if d_out <= d_in:
                    messagebox.showwarning("Tarih Hatası", "Çıkış tarihi giriş tarihinden büyük olmalıdır.")
                    return
                otel_id = int(self.cmb_g_hotel.get().split(" - ")[0])
                tip_id = int(self.cmb_g_type.get().split(" - ")[0])
                rows = self.db.search_available_rooms(otel_id, tip_id, str(d_in), str(d_out))
                fill_tree(tree_avail, rows, ["odaId", "odaNo", "kat", "tipAdi", "kapasite", "temelFiyat", "durum"],
                          ["Oda ID", "Oda No", "Kat", "Tip", "Kapasite", "Temel Fiyat", "Durum"])
            except ValueError:
                messagebox.showwarning("Tarih Hatası", "Tarihleri YYYY-AA-GG formatında giriniz.")
            except Exception as exc:
                messagebox.showerror("Hata", str(exc))

        def do_reserve():
            sel = tree_avail.selection()
            if not sel:
                messagebox.showwarning("Seçim Yok", "Lütfen listeden bir oda seçin.")
                return
            oda_id = tree_avail.item(sel[0])["values"][0]
            try:
                self.db.create_reservation(self.current_user["misafirId"], oda_id, self.ent_g_in.get(), self.ent_g_out.get())
                messagebox.showinfo("Başarılı", "Rezervasyonunuz oluşturuldu!")
                do_search()
                refresh_rez()
            except Exception as exc:
                messagebox.showerror("Rezervasyon Hatası", str(exc))

        ctk.CTkButton(flt, text="Boş Odaları Ara", command=do_search).pack(side="left", padx=6)
        ctk.CTkButton(t_search, text="Seçili Odaya Rezervasyon Yap", height=38, fg_color="#27ae60", command=do_reserve).pack(
            pady=8
        )

        tree_rez = ttk.Treeview(t_rez)
        tree_rez.pack(fill="both", expand=True, padx=10, pady=8)

        def refresh_rez():
            rows = self.db.get_guest_reservations(self.current_user["misafirId"])
            fill_tree(tree_rez, rows, ["rezervasyonId", "otel", "odaNo", "tipAdi", "girisTarihi", "cikisTarihi", "durum"],
                      ["Rez ID", "Otel", "Oda No", "Tip", "Giriş", "Çıkış", "Durum"])

        def cancel_rez():
            sel = tree_rez.selection()
            if not sel:
                return
            rez_id = tree_rez.item(sel[0])["values"][0]
            try:
                self.db.cancel_reservation(rez_id, self.current_user["misafirId"])
                refresh_rez()
            except Exception as exc:
                messagebox.showerror("Hata", str(exc))

        btn_f = ctk.CTkFrame(t_rez, fg_color="transparent")
        btn_f.pack(pady=6)
        ctk.CTkButton(btn_f, text="Yenile", command=refresh_rez).pack(side="left", padx=8)
        ctk.CTkButton(btn_f, text="Seçili Rezervasyonu İptal Et", fg_color="#c0392b", command=cancel_rez).pack(side="left", padx=8)

        tree_stays = ttk.Treeview(t_stays)
        tree_stays.pack(fill="both", expand=True, padx=10, pady=8)
        stays = self.db.get_guest_stays(self.current_user["misafirId"])
        fill_tree(tree_stays, stays, ["konaklamaId", "otel", "odaNo", "gercekGirisTarihi", "gercekCikisTarihi", "odenenTutar"],
                  ["Konaklama ID", "Otel", "Oda No", "Giriş", "Çıkış", "Ödenen (TL)"])
        refresh_rez()

    def _build_reception_tabs(self):
        t_rec = self.tabs.add("Resepsiyon (Check-in / Check-out)")
        tree_rec = ttk.Treeview(t_rec)
        tree_rec.pack(fill="both", expand=True, padx=10, pady=8)

        def refresh_rec():
            rows = self.db.get_today_checkins_outs()
            fill_tree(
                tree_rec,
                rows,
                ["rezervasyonId", "misafir", "TCpasaport", "otel", "odaNo", "girisTarihi", "cikisTarihi", "durum", "konaklamaId"],
                ["Rez ID", "Misafir", "TC/Pasaport", "Otel", "Oda", "Giriş", "Çıkış", "Durum", "Konaklama ID"],
            )

        def do_checkin():
            sel = tree_rec.selection()
            if not sel:
                return
            vals = tree_rec.item(sel[0])["values"]
            rez_id = vals[0]
            konaklama_id = vals[8]
            if konaklama_id not in ("", None, "None"):
                messagebox.showinfo("Bilgi", "Bu rezervasyon için zaten check-in yapılmış.")
                return
            try:
                pid = self.current_user.get("personelId") or 1
                self.db.check_in(rez_id, pid)
                messagebox.showinfo("Başarılı", "Check-in işlemi tamamlandı.")
                refresh_rec()
            except Exception as exc:
                messagebox.showerror("Hata", str(exc))

        def do_checkout():
            sel = tree_rec.selection()
            if not sel:
                return
            konaklama_id = tree_rec.item(sel[0])["values"][8]
            if konaklama_id in ("", None, "None"):
                messagebox.showwarning("Uyarı", "Önce check-in yapılmalıdır.")
                return
            odeme_turu = cmb_pay.get()
            try:
                tutar = self.db.check_out(int(konaklama_id), odeme_turu)
                messagebox.showinfo("Check-out Tamamlandı", f"Toplam Ödeme: {tutar:.2f} TL ({odeme_turu})")
                refresh_rec()
            except Exception as exc:
                messagebox.showerror("Check-out Hatası", str(exc))

        def open_add_service():
            sel = tree_rec.selection()
            if not sel:
                messagebox.showwarning("Uyarı", "Lütfen bir konaklama seçin.")
                return
            konaklama_id = tree_rec.item(sel[0])["values"][8]
            if konaklama_id in ("", None, "None"):
                messagebox.showwarning("Uyarı", "Ek hizmet eklemek için önce check-in yapılmalıdır.")
                return
            services = self.db.get_extra_services()
            if not services:
                messagebox.showinfo("Bilgi", "Tanımlı ek hizmet bulunamadı.")
                return
            win = ctk.CTkToplevel(self)
            win.title("Konaklamaya Ek Hizmet Ekle")
            win.geometry("360x240")
            win.grab_set()
            cmb_srv = ctk.CTkComboBox(
                win,
                values=[f"{s['hizmetId']} - {s['hizmetAdi']} ({s['hizmetFiyati']} TL)" for s in services],
                width=280,
            )
            cmb_srv.pack(pady=(24, 10))
            ent_qty = ctk.CTkEntry(win, placeholder_text="Adet (örn: 1)", width=280)
            ent_qty.insert(0, "1")
            ent_qty.pack(pady=10)

            def save_srv():
                try:
                    hid = int(cmb_srv.get().split(" - ")[0])
                    adet = max(1, int(ent_qty.get().strip()))
                    self.db.add_stay_service(int(konaklama_id), hid, adet)
                    messagebox.showinfo("Başarılı", "Ek hizmet konaklamaya eklendi.", parent=win)
                    win.destroy()
                except Exception as exc:
                    messagebox.showerror("Hata", str(exc), parent=win)

            ctk.CTkButton(win, text="Ekle", command=save_srv).pack(pady=12)

        def show_today_view():
            rows = self.db.get_today_view()
            win = ctk.CTkToplevel(self)
            win.title("Bugün Giriş / Çıkış Yapan Misafirler (VIEW)")
            win.geometry("760x360")
            t = ttk.Treeview(win)
            t.pack(fill="both", expand=True, padx=10, pady=10)
            fill_tree(
                t,
                rows,
                ["misafirID", "ad", "soyad", "TCpasaport", "telNo", "gercekGirisTarihi", "gercekCikisTarihi"],
                ["Misafir ID", "Ad", "Soyad", "TC/Pasaport", "Telefon", "Gerçek Giriş", "Gerçek Çıkış"],
            )

        bar = ctk.CTkFrame(t_rec, fg_color="transparent")
        bar.pack(pady=8)
        ctk.CTkButton(bar, text="Yenile", command=refresh_rec).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Bugün Giren/Çıkanlar", command=show_today_view).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Check-in Yap", fg_color="#27ae60", command=do_checkin).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Ek Hizmet Ekle", fg_color="#2980b9", command=open_add_service).pack(side="left", padx=6)
        cmb_pay = ctk.CTkComboBox(bar, values=["Kart", "Nakit"], width=100)
        cmb_pay.set("Kart")
        cmb_pay.pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Check-out & Ödeme Al", fg_color="#e67e22", command=do_checkout).pack(side="left", padx=6)
        refresh_rec()

    def _build_admin_tabs(self):
        t_rooms = self.tabs.add("Odalar")
        t_staff = self.tabs.add("Personel")
        t_rep = self.tabs.add("Doluluk & Gelir Raporu")
        t_log = self.tabs.add("İşlem Logları")

        tree_rooms = ttk.Treeview(t_rooms)
        tree_rooms.pack(fill="both", expand=True, padx=10, pady=8)

        def refresh_rooms():
            fill_tree(tree_rooms, self.db.get_rooms(), ["odaId", "otel", "odaNo", "kat", "tipAdi", "durum"],
                      ["Oda ID", "Otel", "Oda No", "Kat", "Oda Tipi", "Durum"])

        def set_status(new_status):
            sel = tree_rooms.selection()
            if not sel:
                return
            oda_id = tree_rooms.item(sel[0])["values"][0]
            self.db.update_room_status(oda_id, new_status)
            refresh_rooms()

        def add_room_modal():
            win = ctk.CTkToplevel(self)
            win.title("Yeni Oda Ekle")
            win.geometry("360x300")
            win.grab_set()
            hotels = self.db.get_hotels()
            cmb_h = ctk.CTkComboBox(win, values=[f"{h['Otelid']} - {h['ad']}" for h in hotels], width=280)
            cmb_h.pack(pady=8)
            types = self.db.get_room_types()
            cmb_t = ctk.CTkComboBox(win, values=[f"{t['tipId']} - {t['tipAdi']}" for t in types], width=280)
            cmb_t.pack(pady=8)
            e_no = ctk.CTkEntry(win, placeholder_text="Oda No", width=280)
            e_no.pack(pady=8)
            e_kat = ctk.CTkEntry(win, placeholder_text="Kat", width=280)
            e_kat.pack(pady=8)

            def save_r():
                try:
                    self.db.add_room(int(cmb_h.get().split(" - ")[0]), int(e_no.get()), int(e_kat.get()), int(cmb_t.get().split(" - ")[0]))
                    refresh_rooms()
                    win.destroy()
                except Exception as exc:
                    messagebox.showerror("Hata", str(exc), parent=win)

            ctk.CTkButton(win, text="Kaydet", command=save_r).pack(pady=12)

        def delete_selected_room():
            sel = tree_rooms.selection()
            if not sel:
                return
            try:
                self.db.delete_room(tree_rooms.item(sel[0])["values"][0])
                refresh_rooms()
            except Exception as exc:
                messagebox.showerror("Silme Hatası", str(exc))

        r_bar = ctk.CTkFrame(t_rooms, fg_color="transparent")
        r_bar.pack(pady=6)
        ctk.CTkButton(r_bar, text="Yenile", command=refresh_rooms).pack(side="left", padx=4)
        ctk.CTkButton(r_bar, text="Oda Ekle", fg_color="#2980b9", command=add_room_modal).pack(side="left", padx=4)
        ctk.CTkButton(r_bar, text="Oda Sil", fg_color="#7f8c8d", command=delete_selected_room).pack(side="left", padx=4)
        ctk.CTkButton(r_bar, text="Durum: Boş", fg_color="#27ae60", command=lambda: set_status("Bos")).pack(side="left", padx=4)
        ctk.CTkButton(r_bar, text="Durum: Temizlikte", fg_color="#f39c12", command=lambda: set_status("Temizlikte")).pack(side="left", padx=4)
        ctk.CTkButton(r_bar, text="Durum: Bakımda", fg_color="#c0392b", command=lambda: set_status("Bakimda")).pack(side="left", padx=4)
        refresh_rooms()

        t_types = self.tabs.add("Oda Tipleri & Sezon")
        tree_season = ttk.Treeview(t_types)
        tree_season.pack(fill="both", expand=True, padx=10, pady=8)

        def refresh_season():
            fill_tree(
                tree_season,
                self.db.get_season_prices(),
                ["fiyatId", "otel", "tipAdi", "baslangicTarih", "bitisTarih", "gecelikFiyat"],
                ["Fiyat ID", "Otel", "Oda Tipi", "Başlangıç", "Bitiş", "Gecelik Fiyat (TL)"],
            )

        def add_season_modal():
            win = ctk.CTkToplevel(self)
            win.title("Sezon Fiyatı Ekle")
            win.geometry("360x300")
            win.grab_set()
            types = self.db.get_room_types()
            cmb_t = ctk.CTkComboBox(win, values=[f"{t['tipId']} - {t['tipAdi']} (Otel {t['Otelid']})" for t in types], width=280)
            cmb_t.pack(pady=8)
            e_b = ctk.CTkEntry(win, placeholder_text="Başlangıç (YYYY-AA-GG)", width=280)
            e_b.pack(pady=8)
            e_e = ctk.CTkEntry(win, placeholder_text="Bitiş (YYYY-AA-GG)", width=280)
            e_e.pack(pady=8)
            e_f = ctk.CTkEntry(win, placeholder_text="Gecelik Fiyat", width=280)
            e_f.pack(pady=8)

            def save_s():
                try:
                    self.db.add_season_price(int(cmb_t.get().split(" - ")[0]), e_b.get().strip(), e_e.get().strip(), float(e_f.get()))
                    refresh_season()
                    win.destroy()
                except Exception as exc:
                    messagebox.showerror("Hata", str(exc), parent=win)

            ctk.CTkButton(win, text="Kaydet", command=save_s).pack(pady=10)

        s_bar = ctk.CTkFrame(t_types, fg_color="transparent")
        s_bar.pack(pady=6)
        ctk.CTkButton(s_bar, text="Yenile", command=refresh_season).pack(side="left", padx=6)
        ctk.CTkButton(s_bar, text="Sezon Fiyatı Ekle", fg_color="#2980b9", command=add_season_modal).pack(side="left", padx=6)
        refresh_season()

        t_srv = self.tabs.add("Ek Hizmetler")
        tree_srv = ttk.Treeview(t_srv)
        tree_srv.pack(fill="both", expand=True, padx=10, pady=8)

        def refresh_srv():
            fill_tree(
                tree_srv,
                self.db.get_extra_services(),
                ["hizmetId", "hizmetAdi", "hizmetFiyati", "Otelid"],
                ["Hizmet ID", "Hizmet Adı", "Fiyat (TL)", "Otel ID"],
            )

        def add_srv_modal():
            win = ctk.CTkToplevel(self)
            win.title("Ek Hizmet Ekle")
            win.geometry("340x240")
            win.grab_set()
            hotels = self.db.get_hotels()
            cmb_h = ctk.CTkComboBox(win, values=[f"{h['Otelid']} - {h['ad']}" for h in hotels], width=260)
            cmb_h.pack(pady=8)
            e_ad = ctk.CTkEntry(win, placeholder_text="Hizmet Adı", width=260)
            e_ad.pack(pady=8)
            e_f = ctk.CTkEntry(win, placeholder_text="Fiyat (TL)", width=260)
            e_f.pack(pady=8)

            def save_es():
                try:
                    self.db.add_extra_service(int(cmb_h.get().split(" - ")[0]), e_ad.get().strip(), float(e_f.get()))
                    refresh_srv()
                    win.destroy()
                except Exception as exc:
                    messagebox.showerror("Hata", str(exc), parent=win)

            ctk.CTkButton(win, text="Kaydet", command=save_es).pack(pady=10)

        srv_bar = ctk.CTkFrame(t_srv, fg_color="transparent")
        srv_bar.pack(pady=6)
        ctk.CTkButton(srv_bar, text="Yenile", command=refresh_srv).pack(side="left", padx=6)
        ctk.CTkButton(srv_bar, text="Ek Hizmet Ekle", fg_color="#2980b9", command=add_srv_modal).pack(side="left", padx=6)
        refresh_srv()

        t_clean = self.tabs.add("Temizlik Durumu")
        tree_clean = ttk.Treeview(t_clean)
        tree_clean.pack(fill="both", expand=True, padx=10, pady=8)
        fill_tree(
            tree_clean,
            self.db.get_room_cleaning_view(),
            ["odaNo", "durum", "enSonTemizlikTarihi"],
            ["Oda No", "Güncel Durum", "Son Temizlik Tarihi"],
        )

        tree_staff = ttk.Treeview(t_staff)
        tree_staff.pack(fill="both", expand=True, padx=10, pady=8)
        fill_tree(tree_staff, self.db.get_staff(), ["personelId", "ad", "soyAd", "gorev", "iseGiris", "otel"],
                  ["ID", "Ad", "Soyad", "Görev", "İşe Giriş", "Otel"])

        rep_box = ctk.CTkFrame(t_rep)
        rep_box.pack(pady=30, padx=30, fill="x")
        hotels = self.db.get_hotels()
        cmb_rep_hotel = ctk.CTkComboBox(rep_box, values=[f"{h['Otelid']} - {h['ad']}" for h in hotels] or ["1 - Otel"])
        cmb_rep_hotel.pack(pady=10)
        lbl_rep = ctk.CTkLabel(rep_box, text="Rapor oluşturmak için butona tıklayın.", font=ctk.CTkFont(size=16))
        lbl_rep.pack(pady=16)

        def calc_report():
            otel_id = int(cmb_rep_hotel.get().split(" - ")[0])
            today = datetime.date.today()
            res = self.db.get_occupancy_revenue_report(otel_id, str(today - datetime.timedelta(days=30)), str(today))
            lbl_rep.configure(
                text=f"Dolu Oda: {res['doluOda']} / {res['toplamOda']}  |  Doluluk Oranı: %{res['dolulukOran']}  |  Son 30 Gün Gelir: {res['toplamGelir']:.2f} TL"
            )

        ctk.CTkButton(rep_box, text="Raporu Hesapla", command=calc_report).pack(pady=10)

        tree_log = ttk.Treeview(t_log)
        tree_log.pack(fill="both", expand=True, padx=10, pady=8)
        fill_tree(tree_log, self.db.get_logs(), ["islemId", "tabloAdi", "kayitId", "islemTarihi"],
                  ["Log ID", "Tablo Adı", "Kayıt ID", "İşlem Tarihi"])

if __name__ == "__main__":
    app = OtelDesktopApp()
    app.mainloop()
