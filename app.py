from flask import Flask, render_template, request, redirect, url_for, send_file, session
import pandas as pd
import io
import os

class OgrenciYoneticisi:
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

app = Flask(__name__)
# Oturumlar için gizli anahtar. Bu anahtar, Render'da ortam değişkeni olarak saklanmalıdır.
app.secret_key = os.environ.get('SECRET_KEY', 'default-key-for-local')
ogrenci_yoneticisi = OgrenciYoneticisi()

def login_required(f):
    """Giriş yapılmamışsa login sayfasına yönlendiren decorator."""
    def wrapper(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        # Şifreyi Render'daki ortam değişkeninden alır.
        # Yerel testler için 'your_password' değerini kullanır.
        password = os.environ.get('PASSWORD', 'your_password')
        
        if request.form['password'] == password:
            session['logged_in'] = True
            return redirect(url_for('index'))
        else:
            error = 'Yanlış şifre. Lütfen tekrar deneyin.'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    return render_template('index.html', ogrenciler=ogrenci_yoneticisi.tum_ogrencileri_getir())

@app.route('/degerlendir', methods=['POST'])
@login_required
def degerlendir():
    ogrenci_adi = request.form['ogrenci_adi']
    ogrenci_sinifi = request.form['ogrenci_sinifi']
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
        "Sınıf": ogrenci_sinifi,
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
@login_required
def sil(ogrenci_adi):
    ogrenci_yoneticisi.ogrenci_sil(ogrenci_adi)
    return redirect(url_for('index'))

@app.route('/excel_indir')
@login_required
def excel_indir():
    excel_dosyasi = ogrenci_yoneticisi.verileri_excel_olarak_hazirla()
    
    if excel_dosyasi is None:
        return "Henüz değerlendirme yapılmadı."
        
    return send_file(excel_dosyasi, as_attachment=True, download_name="fll_sonuclari.xlsx", mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

if __name__ == '__main__':
    app.run(debug=True)
