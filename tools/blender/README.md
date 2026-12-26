# Zera'yı Blender'da üretme

Zera'nın modeli, kıyafeti ve 20 animasyonu bu klasördeki betiklerle Blender'da (Python modülü `bpy`, 5.x) üretilir.
Bütün karakterler aynı gövdeyi ve aynı animasyonları kullanır.

```
pip install bpy numpy pillow scipy scikit-image
python build_zera.py eski.glb cikti/                       # model, doku, kıyafet, zera.blend
python animate_zera.py cikti/zera_raw.glb cikti/zera.glb   # 20 animasyon
python install.py cikti/ ESKI_KIMLIK                       # oyuna koyar (as/<kimlik>.txt ve lib/zwear.js)
```

- `eski.glb`: şu anki `as/<kimlik>.txt` dosyasının base64 çözülmüş hali; iskelet ve ağırlıklar buradan alınır.
- Göz biçimi `EYES` ortam değişkeniyle seçilir: `duz` (varsayılan), `boncuk` veya `kapak`.
- `shapes.py`: baş, saç, gövde, atkı, gözlük ve ayakkabının şekilleri.
- `animate_zera.py` içindeki `CLIPS`: hareketler. Adlar, süreler ve vuruş anları oyun kodunda kullanıldığı için değişmemeli.
- El kemiklerinin boşta kalanları göz, kaş, ağız, saç ve atkı için kullanılır (`Eyes`, `Happy`, `Mouth`, `HairF`, `Tail1`...).
- Sonra `sw.js` içindeki sürüm numarasını artır.
- Mağaza, profil ve sezon resimleri (`a/*.webp`) yeni modelle `node tools/blender/pictures.js` komutuyla yeniden çekilir (playwright gerekir).
- ROCK grubunun çalgıları `band.py` ile Blender'da yapılır, hareketli resimleri `band.js` çeker: `python tools/blender/band.py band.glb`, sonra `node tools/blender/band.js band.glb` (Zera'nın modeli değişince yeniden çalıştır).
