import json
import os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button

VERI_DOSYASI = "lig_tablosu.json"
SUTUNLAR = ["Takım", "G", "B", "M", "AG", "YG", "AV", "P"]


def varsayilan_tablo():
    return [
        {"takim": f"Takım {i + 1}", "g": "0", "b": "0", "m": "0", "ag": "0", "yg": "0", "av": "0", "p": "0"}
        for i in range(12)
    ]


def tablo_yukle():
    if not os.path.exists(VERI_DOSYASI):
        return varsayilan_tablo()
    try:
        with open(VERI_DOSYASI, "r", encoding="utf-8") as f:
            veri = json.load(f)
        if isinstance(veri, list) and len(veri) == 12:
            return veri
    except Exception:
        pass
    return varsayilan_tablo()


def tablo_kaydet(satir_kutulari):
    kayit = []
    for hucreler in satir_kutulari:
        kayit.append({
            "takim": hucreler["takim"].text.strip() or "Takım",
            "g": hucreler["g"].text.strip() or "0",
            "b": hucreler["b"].text.strip() or "0",
            "m": hucreler["m"].text.strip() or "0",
            "ag": hucreler["ag"].text.strip() or "0",
            "yg": hucreler["yg"].text.strip() or "0",
            "av": hucreler["av"].text.strip() or "0",
            "p": hucreler["p"].text.strip() or "0",
        })
    with open(VERI_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(kayit, f, ensure_ascii=False, indent=2)


class LigTablosuApp(App):
    def build(self):
        self.satir_kutulari = []
        veri = tablo_yukle()

        ana_kutu = BoxLayout(orientation="vertical", padding=12, spacing=10)

        ust_bar = BoxLayout(size_hint_y=None, height=64, spacing=8)
        kaydet_btn = Button(text="Kaydet", font_size="18sp")
        kaydet_btn.bind(on_press=self.kaydet_olayi)

        sifirla_btn = Button(text="Sıfırla", font_size="18sp", size_hint_x=0.35)
        sifirla_btn.bind(on_press=self.sifirla_olayi)

        ust_bar.add_widget(kaydet_btn)
        ust_bar.add_widget(sifirla_btn)
        ana_kutu.add_widget(ust_bar)

        self.durum_etiketi = Label(
            text="Düzenle ve 'Kaydet'e bas (AG/YG girince AV ve P otomatik hesaplanır)",
            size_hint_y=None,
            height=36,
            font_size="14sp"
        )
        ana_kutu.add_widget(self.durum_etiketi)

        # Yatay ve dikey kaydırma: küçük telefon ekranlarında sütunlar sıkışmaz
        dikey_kaydir = ScrollView(do_scroll_x=False, do_scroll_y=True)
        yatay_kaydir = ScrollView(do_scroll_x=True, do_scroll_y=False, size_hint=(None, None))

        tablo_izgarasi = GridLayout(cols=len(SUTUNLAR), size_hint=(None, None), row_default_height=56, row_force_default=True, spacing=4)
        genislikler = [170, 56, 56, 56, 62, 62, 66, 62]
        tablo_izgarasi.width = sum(genislikler) + 32
        tablo_izgarasi.height = 56 * 13 + 60
        yatay_kaydir.size = (tablo_izgarasi.width, tablo_izgarasi.height)

        for baslik, genislik in zip(SUTUNLAR, genislikler):
            lbl = Label(text=baslik, bold=True, size_hint_x=None, width=genislik, font_size="16sp")
            tablo_izgarasi.add_widget(lbl)

        alan_anahtarlari = ["takim", "g", "b", "m", "ag", "yg", "av", "p"]

        for satir_veri in veri:
            satir_dict = {}
            for anahtar, genislik in zip(alan_anahtarlari, genislikler):
                ti = TextInput(
                    text=str(satir_veri.get(anahtar, "0")),
                    multiline=False,
                    size_hint_x=None,
                    width=genislik,
                    font_size="16sp",
                    input_filter=None if anahtar == "takim" else "int"
                )
                if anahtar in ("g", "b", "ag", "yg"):
                    ti.bind(text=lambda instance, value, sd=satir_dict: self.otomatik_hesapla(sd))
                satir_dict[anahtar] = ti
                tablo_izgarasi.add_widget(ti)
            self.satir_kutulari.append(satir_dict)

        yatay_kaydir.add_widget(tablo_izgarasi)
        dikey_kaydir.add_widget(yatay_kaydir)
        ana_kutu.add_widget(dikey_kaydir)
        return ana_kutu

    def otomatik_hesapla(self, satir_dict):
        try:
            g = int(satir_dict["g"].text or 0)
            b = int(satir_dict["b"].text or 0)
            ag = int(satir_dict["ag"].text or 0)
            yg = int(satir_dict["yg"].text or 0)
            satir_dict["av"].text = str(ag - yg)
            satir_dict["p"].text = str(g * 3 + b)
        except ValueError:
            pass

    def kaydet_olayi(self, instance):
        tablo_kaydet(self.satir_kutulari)
        self.durum_etiketi.text = "Tablo kaydedildi!"

    def sifirla_olayi(self, instance):
        varsayilan = varsayilan_tablo()
        for hucreler, satir_veri in zip(self.satir_kutulari, varsayilan):
            for anahtar, deger in satir_veri.items():
                hucreler[anahtar].text = deger
        tablo_kaydet(self.satir_kutulari)
        self.durum_etiketi.text = "12 satırlık tablo sıfırlandı."


if __name__ == "__main__":
    LigTablosuApp().run()

