from flask import Flask, render_template, request, redirect, url_for, send_file
import pandas as pd
import io


class OgrenciYoneticisi:
    """
    Öğrenci verilerini yöneten ve işleyen sınıf.
    Veri listesini, ekleme ve silme metotlarını kapsar.
    """

    def __init__(self):
        self.ogrenci_listesi = []

    def ogrenci_ekle(self, ogrenci_bilgileri):
        self.ogrenci_listesi.append(ogrenci_bilgileri)

    def ogrenci_sil(self, ogrenci_adi):
        self.ogrenci_listesi = [o for o in self.ogrenci_listesi if o['Öğrenci Adı'] != ogrenci_adi]

    def tum_ogrencileri_getir(self):
        return self.ogrenci_listesi

    def verileri_excel_olarak_hazirla(self):
        if not self.ogrenci_listesi:
            return None

        df = pd.DataFrame(self.ogrenci_listesi)
        output = io.BytesIO()
        writer = pd.ExcelWriter(output, engine='openpyxl')
        df.to_excel(writer, index=False)
        writer.close()
        output.seek(0)
        return output


# Uygulama ve veri yöneticisi örneğini oluşturma
app = Flask(__name__)
ogrenci_yoneticisi = OgrenciYoneticisi()


@app.route('/')
def index():
    return render_template('index.html', ogrenciler=ogrenci_yoneticisi.tum_ogrencileri_getir())


@app.route('/degerlendir', methods=['POST'])
def degerlendir():
    ogrenci_adi = request.form['ogrenci_adi']
    ogrenci_sinifi = request.form['ogrenci_sinifi']  # Yeni eklenen sınıf bilgisi
    puanlar = {}
    toplam_puan_25 = 0

    basliklar = [
        "arastirma", "cozum", "anlasilabilirlik", "zaman", "potansiyel"
    ]

    for baslik in basliklar:
        puan = int(request.form[baslik])
        puanlar[baslik] = puan
        toplam_puan_25 += puan

    toplam_puan_100 = toplam_puan_25 * 4

    ogrenci_bilgileri = {
        "Öğrenci Adı": ogrenci_adi,
        "Sınıf": ogrenci_sinifi,  # Sınıf bilgisini sözlüğe ekledik
        "Araştırma": puanlar['arastirma'],
        "Çözüm": puanlar['cozum'],
        "Anlaşılırlık": puanlar['anlasilabilirlik'],
        "Zaman": puanlar['zaman'],
        "Potansiyel": puanlar['potansiyel'],
        "Toplam Puan": toplam_puan_100
    }

    ogrenci_yoneticisi.ogrenci_ekle(ogrenci_bilgileri)

    return redirect(url_for('index'))


@app.route('/sil/<string:ogrenci_adi>')
def sil(ogrenci_adi):
    ogrenci_yoneticisi.ogrenci_sil(ogrenci_adi)
    return redirect(url_for('index'))


@app.route('/excel_indir')
def excel_indir():
    excel_dosyasi = ogrenci_yoneticisi.verileri_excel_olarak_hazirla()

    if excel_dosyasi is None:
        return "Henüz değerlendirme yapılmadı."

    return send_file(excel_dosyasi, as_attachment=True, download_name="fll_sonuclari.xlsx",
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


if __name__ == '__main__':
    app.run(debug=True)