# Tripo karakterini Blaze iskeletine çevirme

Tripo'dan gelen riglenmiş bir GLB'yi (BoneRoot/Pelvis/L_Thigh... kemikleri) Blaze'in
Mixamo iskeletine (mixamorig:Hips, LeftUpLeg...) çevirir. Böylece karakter Blaze'in
20 animasyonunu (idle, run, jump, victory...) ayrıca animasyon dosyası taşımadan kullanır.

```
python3 tools/rig/tripo_to_blaze.py yeni.glb blaze.glb cikti_raw.glb 1024
npx gltfpack -i cikti_raw.glb -o cikti.glb -cc -kn
```

- `blaze.glb`: `lib/zcore.js` içindeki kahraman modelinin (`as/<kimlik>.txt`) base64 çözülmüş hali.
- Son sayı doku boyutu (1024 telefonda yeterli). Normal/roughness dokuları atılır.
- Çıkan dosyayı `a/<sha1 ilk 12>.glb` olarak koy, `lib/zcore.js` içindeki `CHARS` listesine ekle.

Nasıl çalışır: her kemik Blaze'deki ile aynı yöne bakacak şekilde (yalnızca uzunluk farklı)
yeniden kurulur, Tripo ağırlıkları yeni kemiklere taşınır (twist/parmak kemikleri ana kemiğe
birleşir), kalça yüksekliği Blaze ile eşitlenir ki ayaklar yere bassın.

`fix_run.py`: Blaze'in koşu hareketindeki ters dönen dizleri düzeltir (`python3 tools/rig/fix_run.py blaze.glb cikti.glb`). Model yeniden yapılırsa bir kez daha çalıştır.
