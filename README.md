# MP3 Çevirici

YouTube linkini yapıştır, MP3 (320 kbps) olarak indir. Windows için basit bir masaüstü aracı.

## Gerekenler

- [Python 3](https://www.python.org) (kurarken "Add to PATH" kutusunu işaretle)
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/), kurmak için: `winget install Gyan.FFmpeg`

yt-dlp ve Deno ilk açılışta kendiliğinden kurulur.

## Kullanım

1. `MP3 Cevir.bat` dosyasına çift tıkla.
2. Linki yapıştır, **MP3'e Çevir**'e bas.
3. MP3'ler **İndirilenler\YouTube MP3** klasörüne kaydedilir.

Pencere istemiyorsan `python yt_mp3.py` ile komut satırından da kullanabilirsin.

## Sorun çıkarsa

YouTube sık sık değişiyor. İndirme bozulursa (ör. 403 hatası) şunu çalıştır:

```
python -m pip install -U "yt-dlp[default]"
```

## Not

Bu aracı sadece indirme hakkın olan içerikler için kullan. Telifli içerik indirmek YouTube'un kullanım koşullarına aykırı olabilir.

Altyapı: [yt-dlp](https://github.com/yt-dlp/yt-dlp), [ffmpeg](https://ffmpeg.org).
