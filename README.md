# Mənim TV Kanalım — Sayt Paketi

Bu ZIP arxivinin içində `index.html` faylı var. Saytı açmaq üçün əlavə quraşdırma tələb olunmur.

## Necə istifadə etməli?
1. ZIP-dən çıxarılmış `index.html` faylını brauzerdə (və ya Acode / QuickEdit-də) aç.
2. **İdarəetmə Paneli**ndən:
   - Kanal adını, loqo yazısını və ya loqo şəklini (PNG/JPG/SVG) dəyiş.
   - Saatın ekranda görünüb-görünməməsini seç.
   - **Yeni Video / Yayım Əlavə Et** bölməsindən `.mp4` və ya `.m3u8` linki əlavə et və müddəti saniyə ilə yaz (məsələn, 3 saat = `10800` saniyə).
3. Dəyişiklikləri başqa cihazda və ya GitHub-da saxlamaq üçün **JSON İxrac** düyməsi ilə `kanal-ayarlar.json` faylını yadda saxla.

## GitHub Pages üzərindən paylaşmaq
- `index.html` faylını GitHub repozitoriyana yüklə.
- Repozitoriyada **Settings -> Pages** bölməsindən branch seçib saytı aktiv et.
- Qeyd: GitHub-da fayl ölçüsü limitlərinə görə böyük videoları ayrıca hosting/CDN linki kimi pleylistə əlavə etmək daha rahatdır.
