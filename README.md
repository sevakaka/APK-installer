# APK Installer

**Русский** · [English](#english)

---

## Русский

Программа для Windows: выбираете APK-файл (или вставляете ссылку), и он сам скачивается и устанавливается на Android-телефон. Работает через ADB по USB-кабелю или Wi-Fi.

### Возможности

- установка `.apk`, `.apks` и `.xapk`
- скачивание файла по ссылке и установка
- отправка любых файлов в папку Download на телефоне
- подключение по Wi-Fi (беспроводная отладка)
- ADB скачивается автоматически при первом запуске

### Быстрый старт

1. Скачайте `APK_Installer.exe` из раздела [Releases](../../releases).
2. На телефоне включите режим разработчика: *Настройки → О телефоне* → 7 раз нажмите на «Номер сборки».
3. В *Настройки → Для разработчиков* включите **Отладку по USB**.
4. Подключите телефон кабелем и подтвердите запрос «Разрешить отладку» на экране телефона.
5. Запустите программу и нажмите **«Выбрать файл и установить»**.

### Подключение по Wi-Fi (Android 11 и новее)

1. Включите **Беспроводную отладку** в меню для разработчиков.
2. В программе нажмите **«Wi-Fi подключение»** и введите IP:порт с экрана телефона.
3. Если телефон просит сопряжение, введите код и адрес из окна «Сопряжение по коду».

### Запуск из исходников

Нужен Python 3.8 или новее.

```
python APK_Installer.py
```

Собрать `.exe` самостоятельно: запустите `build_exe.bat` (результат будет в `dist\APK_Installer.exe`).

Также сборка автоматически выполняется на GitHub: вкладка **Actions → Build Windows exe → Run workflow**, а при создании тега вида `v1.0` файл прикрепляется к релизу.

### Важно

- Устанавливайте только приложения из надёжных источников: программа не проверяет файлы.
- Когда не пользуетесь программой, отключайте «Отладку по USB».
- Windows SmartScreen или антивирус могут предупреждать о неподписанном `.exe`, собранном через PyInstaller.
- Правила Android по установке приложений вне магазина меняются, поэтому поведение на вашем телефоне может отличаться.

---

<a name="english"></a>

## English

A Windows app: pick an APK file (or paste a link) and it is downloaded and installed on your Android phone automatically. It works through ADB over a USB cable or Wi-Fi.

### Features

- installs `.apk`, `.apks` and `.xapk` files
- downloads a file from a link and installs it
- sends any file to the phone's Download folder
- Wi-Fi connection (wireless debugging)
- ADB is downloaded automatically on first launch

### Quick start

1. Download `APK_Installer.exe` from [Releases](../../releases).
2. On your phone, enable Developer options: *Settings → About phone* → tap "Build number" 7 times.
3. In *Settings → Developer options*, turn on **USB debugging**.
4. Connect the phone with a cable and accept the "Allow USB debugging" prompt on the phone.
5. Run the app and click **"Выбрать файл и установить"** (Choose file and install).

### Wi-Fi connection (Android 11 and newer)

1. Turn on **Wireless debugging** in Developer options.
2. In the app, click **"Wi-Fi подключение"** (Wi-Fi connection) and enter the IP:port shown on the phone.
3. If the phone asks for pairing, enter the code and address from the "Pair with pairing code" dialog.

### Run from source

Requires Python 3.8 or newer.

```
python APK_Installer.py
```

To build the `.exe` yourself, run `build_exe.bat` (the result is in `dist\APK_Installer.exe`).

The build also runs on GitHub: **Actions → Build Windows exe → Run workflow**, and pushing a tag like `v1.0` attaches the file to a release.

### Notes

- Only install apps from sources you trust: the program does not scan files.
- Turn USB debugging off when you are not using the app.
- Windows SmartScreen or your antivirus may warn about an unsigned `.exe` built with PyInstaller.
- Android's rules for installing apps from outside the store are changing, so behavior on your phone may differ.

---

License: MIT
