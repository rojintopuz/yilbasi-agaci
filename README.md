# 🎄 Yılbaşı Ağacı

Masaüstünde duran, ışıkları yanıp sönen, kar yağdıran ve yeni yıla geri sayan küçük bir yılbaşı ağacı. Windows ve Mac'te çalışır.

## İndir

| Sistem | Dosya | Gereken sürüm |
| --- | --- | --- |
| Windows | [YilbasiAgaci.exe](https://github.com/rojintopuz/yilbasi-agaci/raw/main/indir/YilbasiAgaci.exe) (38 MB) | Windows 10 veya 11, 64 bit |
| Mac | [YilbasiAgaci-Mac.zip](https://github.com/rojintopuz/yilbasi-agaci/raw/main/indir/YilbasiAgaci-Mac.zip) (34 MB) | macOS 11 veya üstü, Apple Silicon ve Intel |

Python ya da başka bir şey kurmana gerek yok. iPad'de ve telefonda çalışmaz.

## Kurulum

### Windows

1. `YilbasiAgaci.exe` dosyasını indir ve çift tıkla.
2. "Windows bilgisayarınızı korudu" uyarısı çıkarsa **Ek bilgi**'ye, sonra **Yine de çalıştır**'a bas.
3. Ağaç ekranın sağ altında çıkar. İlk açılış birkaç saniye sürebilir.

### Mac

1. `YilbasiAgaci-Mac.zip` dosyasını indir ve çift tıklayarak aç. Zip'i Windows'ta açıp Mac'e taşıma, uygulama çalışmayabilir.
2. Çıkan `YilbasiAgaci.app` dosyasını **Uygulamalar** klasörüne taşı ve çift tıkla.
3. Mac uygulamayı engellerse uyarıda **Bitti** (Done) düğmesine bas. Mavi **Çöp Sepeti'ne Taşı** (Move to Trash) düğmesine basma, uygulama silinir. Sonra **Sistem Ayarları → Gizlilik ve Güvenlik** bölümünde aşağı in ve **Yine de Aç**'a bas. Bu düğme, uygulamayı açmayı denedikten sonra yaklaşık bir saat görünür.
4. Ağaç ekranın sağ altında çıkar. Dock'ta simgesi olmaz, menü çubuğunda küçük bir ağaç simgesi görünür.

Uyarıların nedeni, uygulamanın ücretli bir geliştirici sertifikasıyla imzalanmamış olması.

## Kullanım

| Ne yapmak istiyorsun? | Nasıl? |
| --- | --- |
| Taşımak | Ağacı tutup sürükle |
| Temayı değiştirmek | Ağaca çift tıkla (5 tema var) |
| Boyutu değiştirmek | Ağacın üstünde fare tekerleğini çevir |
| Dilek almak | Hediyelerden birine tıkla |
| Işık, kar, geri sayım ayarları | Ağaca sağ tıkla |
| Kapatmak | Ağaca sağ tıkla, **Kapat**'ı seç |

## Kaldırma

Uygulamayı kapatıp indirdiğin dosyayı sil. Ayarları da silmek istersen kullanıcı klasöründeki `.yilbasi_agaci_config.json` dosyasını sil.

## Sorun olursa

Mac'te uygulama açılmazsa `~/Library/Logs/YilbasiAgaci.log` dosyasını ekleyip [Issues](https://github.com/rojintopuz/yilbasi-agaci/issues) bölümüne yaz.

## Koddan çalıştırma

Python 3 kuruluysa:

```bash
pip install PyQt5==5.15.11
python yilbasi_agaci.py
```
