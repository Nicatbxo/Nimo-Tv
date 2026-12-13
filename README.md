# M3U8 Kanal Sistemi (Python + Flask + HLS)

Bu paketdə tam işlək kanal sistemi var:
- `app.py` — `/stream.m3u8` daimi linkini idarə edir, pleylist dəyişəndə avtomatik yeniləyir və `ffmpeg` ilə videodan `.m3u8` + `.ts` faylları yaradır.
- `index.html` — pleyer, loqo/saat, boş olanda `SINAY` rejimi və idarəetmə paneli.
- `requirements.txt` və `Procfile` — işəsalma və hosting konfiqurasiyası.

## İşə salmaq
1. `pip install -r requirements.txt`
2. `python app.py`
3. Brauzerdə `http://127.0.0.1:5000` aç. Daimi M3U8 linki: `http://127.0.0.1:5000/stream.m3u8`.
