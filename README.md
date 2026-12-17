# Учим слова — o'yin 1–5 yoshli bolalar uchun (Android)

Bolalarga rus tilida so'zlarni o'rgatadigan o'yin: **uy hayvonlari, yovvoyi hayvonlar, oshxona buyumlari, ranglar va buyumlar** (jami 54 ta so'z).

## Qanday o'ynaladi
1. Bosh menyuda kategoriya tanlanadi (katta yorqin plitkalar).
2. Ekranda katta **3D rasm**, uning ostida **so'z** yoziladi va ovozda aytiladi: «Кошка. Повтори!».
3. Mikrofon o'zi yoqiladi — bola so'zni qaytaradi.
   - **To'g'ri** aytsa: konfetti, «Молодец!», yulduzcha beriladi va **keyingi rasm ochiladi**.
   - Noto'g'ri bo'lsa: «Попробуй ещё раз!» (3 marta), keyin mikrofon tugmasi bilan qayta urinish mumkin.
4. Tugmalar: ◀ oldingi, 🔊 yana eshitish, 🎤 gapirish, ▶ **keyingisiga o'tish** (har doim ishlaydi).
5. Kategoriya oxirida kubok va maqtov.

Ota-onalar uchun: bosh menyudagi sarlavhani uzoq bosib, yulduzchalarni nolga tushirish mumkin.

## Texnik
- Rasmlar: Microsoft Fluent Emoji 3D (MIT) — Real-ESRGAN bilan 768 px gacha kattalashtirilgan; ranglar uchun 3D shar qayta bo'yalgan.
- Ovoz: Piper TTS, ruscha `ru_RU-irina-medium` ayol ovozi — oflayn, ilova ichida.
- Nutqni tanish: Android `SpeechRecognizer` (ru-RU). Telefonda Google ilovasi/ovozli kiritish kerak;
  bo'lmasa o'yin «tingla va ▶ bos» rejimida ishlaydi. Bolalar talaffuzi uchun tekshirish yumshoq («кошечка», «красная» ham qabul qilinadi).
- Internet ruxsati yo'q, reklama yo'q. Faqat mikrofon ruxsati.

## Yig'ish
```bash
./build.sh                      # Gradle'siz: build/UchimSlova.apk
gradle :app:assembleDebug       # yoki Android Studio'da ochish
gradle :app:testDebugUnitTest   # Robolectric testlari + ekran skrinshotlari (app/build/screens)
python3 tools/make_assets.py --emoji <fluent-emoji-3d/assets> --upscaler <RealESRGAN_x4plus_anime_6B.onnx> --voice <ru_RU-irina-medium.onnx>
```
