# voio · design system

Bu sayfa voio uygulamasının iPad hazırlığı için yapıldı: bugünkü iPhone ekranları, iPad'de bugün nasıl göründüğü ve
iPad için önerilen düzen. Kartlar uygulamanın kendi token'ları (renk, Poppins, ikon seti) ile çizildi; canvas
çerçeveleri de aynı parçalarla çiziliyor (`design/tools/`).

## Sayfalar (App)

- **iPad · öneri** — 28 ekran. Editör önce: yatay (10 durum + dışa aktarma + menü çubuğu), dikey, dar pencere. Sonra
  ana ekran, kenar çubuğu, Tüm araçlar, Projeler, Ayarlar, Yardım, video fikri ve akışlar.
- **iPad · bugün** — build 24, iPad Pro 11 (M5) simülatörü, iPadOS 27.2. Uygulama yalnız iPhone için derleniyor
  (`UIDeviceFamily = [1]`), iPad onu telefon boyutlu bir pencerede açıyor.
- **iPhone · mevcut** — uygulamanın bugünkü iPhone ekranları (iPhone simülatörü, prod'a giriş yapmamış kullanıcı,
  hiçbir AI aracı çalıştırılmadı). Sarı notlar yakalama sırasında görülen sorunlar.

## iPad önerisinin ilkeleri

1. **Her araç tek dokunuş.** Editörde soldaki araç çubuğu iPhone'daki “+” menüsü ile alt araç satırının hepsini tutar.
2. **Önizleme küçülmez.** Paneller önizlemenin ya da zaman çizelgesinin yerini almaz; zaman çizelgesi bütün satırları
   aynı anda gösterir.
3. **Sayfa değil panel.** iPhone'da alttan açılan her sayfa iPad'de inspector paneli, form sayfası ya da popover olur.
4. **Klavye ve imleç.** Space, ⌘B, ⌘Z…; menü çubuğu her komutu listeler; sağ tık menüsü; Photos/Files'tan sürükle-bırak.
5. **Pencere genişliği karar verir.** ≥ 1024 pt geniş, 700–1023 pt orta, < 700 pt iPhone düzeni (Split View, Slide Over).

## Uygulamaya geçiş (kod)

- Hedef aile: `TARGETED_DEVICE_FAMILY = "1,2"`; iPad için yön kilidi yok, `UIRequiresFullScreen` yok.
- `src/constants/layout.ts` ekran boyutunu bir kez okuyor (67 kullanım): `useWindowDimensions` üzerinden canlı
  ölçüye geçmeli; editör araç satırı (`width / 3.5`), Home'un 2 sütunu ve 300 pt çekmece buna bağlı.
- Sayfalar: gorhom route sheet'leri iPad'de form sheet / popover olarak sunulmalı; `fitToContents` formSheet'ler
  geniş ekranda sabit boyut almalı.
- Editör: yeni bir “regular” düzen (rail + inspector) mevcut bileşenleri yeniden kullanır; sheetContents/* içerikleri
  inspector panellerine taşınır.
- Klavye: `UIKeyCommand` + menü çubuğu; sürükle-bırak: `UIDropInteraction`.
- Adapty akışları telefon için tasarlı: iPad'de telefon genişliğinde bir sayfada sunulur (dashboard'da iPad düzeni ayrıca kurulabilir).

## Yeni metinler

iPad'e özgü metinler henüz `en.json` / `tr.json`'da yok: “or drop a video here”, “Drop to open in the editor”,
“Uploads”, “1 running”, “See all”, menü çubuğu komut adları, kısayol ipuçları.

## Yeniden üretmek

```
python3 design/tools/gen_app.py --captures <yakalama klasörü>   # app canvas + çerçeveler
python3 design/tools/gen_system.py                               # bu sayfa
python3 design/tools/build_data.py && python3 design/tools/render.py   # görüntüleyici verisi ve küçük resimler
```
