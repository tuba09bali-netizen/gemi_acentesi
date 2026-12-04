import os
import tkinter as tk
from tkinter import messagebox, ttk  # ttk: gelişmiş arayüz bileşenleri (Combobox vb.)


# --- MODEL KATMANI (OOP Prensipleri) ---

class Gemi:
    """
    Üst Sınıf: Tüm gemi tipleri için ortak özellikleri ve temel maliyeti barındırır.
    """

    def __init__(self, ad, tonaj, tip):
        self._ad = ad                  # Kapsülleme: Protected öznitelik
        self.__tonaj = 0               # Kapsülleme: Private öznitelik
        self.set_tonaj(tonaj)          # Doğrulama kuralını baştan işletir
        self.tip = tip
        self.ortak_hizmetler = ["Fener Ücreti", "Pilotaj", "Römorkaj", "Palamar"]
        self.ozel_kalemler = []

    def get_ad(self):
        return self._ad

    def get_tonaj(self):
        return self.__tonaj

    def set_tonaj(self, yeni_tonaj):
        if yeni_tonaj > 0:
            self.__tonaj = yeni_tonaj
        else:
            raise ValueError("Tonaj sıfırdan büyük olmalıdır!")

    def maliyet_hesapla(self):
        # Polimorfizm için temel maliyet: Her gemi tipinde 8 TL temel tonaj ücreti
        return self.__tonaj * 8


class YukGemisi(Gemi):
    """Alt Sınıf (Kalıtım): Yük gemisi sınıfı."""

    def __init__(self, ad, tonaj):
        super().__init__(ad, tonaj, "Yuk")
        self.ozel_kalemler = ["Vinç Kullanımı", "Lashing", "Ambar Operasyonu"]
        self.birim_fiyat = 12

    def maliyet_hesapla(self):
        return super().maliyet_hesapla() + (self.get_tonaj() * self.birim_fiyat)


class YolcuGemisi(Gemi):
    """Alt Sınıf (Kalıtım): Yolcu gemisi sınıfı."""

    def __init__(self, ad, tonaj):
        super().__init__(ad, tonaj, "Yolcu")
        self.ozel_kalemler = ["Terminal Kullanımı", "Bagaj Hizmetleri", "Güvenlik"]
        self.birim_fiyat = 45

    def maliyet_hesapla(self):
        return super().maliyet_hesapla() + (self.get_tonaj() * self.birim_fiyat)


class TankerGemisi(Gemi):
    """Alt Sınıf (Kalıtım): Tanker gemisi sınıfı."""

    def __init__(self, ad, tonaj):
        super().__init__(ad, tonaj, "Tanker")
        self.ozel_kalemler = ["Tehlikeli Madde Denetimi", "Hortum Bağlantısı", "Acil Bot"]
        self.birim_fiyat = 28

    def maliyet_hesapla(self):
        return super().maliyet_hesapla() + (self.get_tonaj() * self.birim_fiyat)


# --- ARAYÜZ VE İŞLEM KATMANI ---

class AcenteUygulamasi:
    def __init__(self, root):
        self.root = root
        self.root.title("Gemi Acente Otomasyonu")
        self.root.geometry("520x700")
        self.dosya_yolu = "gemi_kayitlari.txt"

        self.arayuz_olustur()
        self.dosyadan_verileri_yukle()

    def arayuz_olustur(self):
        """Kullanıcı arayüzü bileşenlerini oluşturur."""
        tk.Label(
            self.root,
            text="GEMİ ACENTE SİSTEMİ",
            font=("Helvetica", 16, "bold"),
            bg="#34495e",
            fg="white",
            pady=15
        ).pack(fill="x")

        self.entry_ad = self.form_alani_olustur("Gemi Adı:")

        tk.Label(self.root, text="Gemi Tipi:", font=("Arial", 9, "bold")).pack(pady=(10, 0))
        self.combo_tip = ttk.Combobox(
            self.root,
            values=["Yuk", "Yolcu", "Tanker"],
            state="readonly",
            width=32
        )
        self.combo_tip.pack(pady=5)
        self.combo_tip.set("Yuk")

        self.entry_tonaj = self.form_alani_olustur("Gros Tonaj (GRT):")

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=20)

        tk.Button(
            btn_frame,
            text="HESAPLA VE KAYDET",
            command=self.islemi_baslat,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=10
        ).pack(side="left", padx=5)

        self.txt_liste = tk.Text(self.root, height=16, width=60, font=("Consolas", 9))
        self.txt_liste.pack(pady=10, padx=20)

    def form_alani_olustur(self, metin):
        tk.Label(self.root, text=metin, font=("Arial", 9, "bold")).pack(pady=(10, 0))
        entry = tk.Entry(self.root, width=35)
        entry.pack(pady=5)
        return entry

    def dosyadan_verileri_yukle(self):
        """Program açıldığında varsa eski kayıtları dosyadan okur."""
        if os.path.exists(self.dosya_yolu):
            try:
                with open(self.dosya_yolu, "r", encoding="utf-8") as f:
                    veriler = f.read().strip()
                    if veriler:
                        self.txt_liste.insert(tk.END, "--- ESKİ KAYITLAR YÜKLENDİ ---\n" + veriler + "\n")
            except Exception as e:
                messagebox.showerror("Hata", f"Dosya okunurken hata oluştu: {e}")

    def islemi_baslat(self):
        """Girişleri doğrular, gemi nesnesini üretir, maliyeti hesaplar ve kaydeder."""
        try:
            ad = self.entry_ad.get().strip()
            tip = self.combo_tip.get().lower()
            tonaj_str = self.entry_tonaj.get().strip()

            if not ad or not tonaj_str:
                raise ValueError("Lütfen tüm alanları doldurun!")

            tonaj = float(tonaj_str)

            # Polimorfizm: Seçilen gemi tipine göre alt sınıf nesnesi üretimi
            if tip == "yuk":
                gemi_obj = YukGemisi(ad, tonaj)
            elif tip == "yolcu":
                gemi_obj = YolcuGemisi(ad, tonaj)
            elif tip == "tanker":
                gemi_obj = TankerGemisi(ad, tonaj)
            else:
                raise ValueError("Geçersiz gemi tipi seçildi!")

            maliyet = gemi_obj.maliyet_hesapla()
            ozel_hizmetler_str = ", ".join(gemi_obj.ozel_kalemler)
            rapor = (
                f"Gemi: {gemi_obj.get_ad()} | Tip: {gemi_obj.tip} | "
                f"Tonaj: {gemi_obj.get_tonaj()} | Maliyet: {maliyet:,.2f} TL | "
                f"Özel Hizmetler: {ozel_hizmetler_str}\n"
            )

            self.txt_liste.insert(tk.END, rapor)
            self.dosyaya_kaydet(rapor)

            self.entry_ad.delete(0, tk.END)
            self.entry_tonaj.delete(0, tk.END)

            messagebox.showinfo("Başarılı", "Kayıt oluşturuldu ve dosyaya yazıldı.")

        except ValueError as e:
            messagebox.showerror("Giriş Hatası", f"Hata: {e}")
        except Exception as e:
            messagebox.showerror("Sistem Hatası", f"Beklenmedik bir hata oluştu: {e}")

    def dosyaya_kaydet(self, veri):
        """Kayıt satırını metin dosyasına ekler."""
        try:
            with open(self.dosya_yolu, "a", encoding="utf-8") as f:
                f.write(veri)
        except Exception as e:
            messagebox.showerror("Dosya Hatası", f"Dosyaya yazılırken hata oluştu: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AcenteUygulamasi(root)
    root.mainloop()