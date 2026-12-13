"""
APK Installer / Установщик APK
Pick a file (or paste a link) -> it is downloaded and installed on your Android phone.
Выбрал файл (или вставил ссылку) -> он сам скачался и установился на Android.
Works through ADB over USB or Wi-Fi. ADB is downloaded automatically.
"""
import os, shutil, subprocess, sys, threading, tempfile, zipfile, locale
import urllib.request
import tkinter as tk
from tkinter import filedialog, ttk, simpledialog

APP_DIR = os.path.join(os.path.expanduser("~"), ".apk_installer")
PT_DIR = os.path.join(APP_DIR, "platform-tools")
EXE = "adb.exe" if os.name == "nt" else "adb"
PT_URL = "https://dl.google.com/android/repository/platform-tools-latest-" + (
    "windows" if os.name == "nt" else ("darwin" if sys.platform == "darwin" else "linux")) + ".zip"
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)

BG, CARD, ACC, TXT, MUTED = "#12141a", "#1c1f29", "#4f8cff", "#e8eaf0", "#8b93a7"
OK, WARN, BAD = "#5ad07a", "#ffb454", "#ff6b6b"

T = {
    "ru": {
        "starting": "Запуск...",
        "choose": "＋  Выбрать файл и установить",
        "url_btn": "Скачать и установить",
        "send": "Отправить файл на телефон",
        "wifi": "Wi-Fi подключение",
        "refresh": "Обновить",
        "dl_adb": "Скачиваю ADB (один раз)...",
        "connected": "✔ Телефон подключён: {0}",
        "unauth": "Подтвердите «Разрешить отладку» на экране телефона",
        "nodev": "Телефон не найден. Подключите кабель и включите отладку по USB",
        "installing": "Устанавливаю {0}...",
        "sent": "✔ Файл отправлен в папку Download",
        "ok": "✔ Готово, приложение установлено",
        "fail": "✖ Не удалось установить (см. журнал)",
        "no_apk": "В архиве нет APK.",
        "error": "Ошибка: {0}",
        "dl_file": "Скачиваю файл...",
        "ft_android": "Android",
        "ft_all": "Все файлы",
        "wifi_title": "Wi-Fi",
        "wifi_addr": "IP:порт с экрана «Беспроводная отладка»:",
        "pair_title": "Сопряжение",
        "pair_code": "Код сопряжения (если уже сопрягали — оставьте пустым):",
        "pair_addr": "IP:порт из окна «Сопряжение по коду»:",
        "lang_btn": "EN",
    },
    "en": {
        "starting": "Starting...",
        "choose": "＋  Choose file and install",
        "url_btn": "Download and install",
        "send": "Send file to phone",
        "wifi": "Wi-Fi connection",
        "refresh": "Refresh",
        "dl_adb": "Downloading ADB (one time)...",
        "connected": "✔ Phone connected: {0}",
        "unauth": "Tap “Allow USB debugging” on the phone screen",
        "nodev": "Phone not found. Connect the cable and enable USB debugging",
        "installing": "Installing {0}...",
        "sent": "✔ File sent to the Download folder",
        "ok": "✔ Done, app installed",
        "fail": "✖ Installation failed (see log)",
        "no_apk": "No APK found in the archive.",
        "error": "Error: {0}",
        "dl_file": "Downloading file...",
        "ft_android": "Android",
        "ft_all": "All files",
        "wifi_title": "Wi-Fi",
        "wifi_addr": "IP:port from the “Wireless debugging” screen:",
        "pair_title": "Pairing",
        "pair_code": "Pairing code (leave empty if already paired):",
        "pair_addr": "IP:port from the “Pair with pairing code” dialog:",
        "lang_btn": "RU",
    },
}


def detect_lang():
    try:
        if os.name == "nt":
            import ctypes
            if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x19:
                return "ru"
            return "en"
    except Exception:
        pass
    env = (os.environ.get("LANG") or os.environ.get("LC_ALL") or "").lower()
    return "ru" if env.startswith("ru") else "en"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("APK Installer")
        self.geometry("560x580")
        self.configure(bg=BG)
        self.lang = detect_lang()
        self.adb = None
        self.serial = None
        self.status_state = ("starting", (), MUTED)

        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=30, pady=(14, 0))
        tk.Label(top, text="APK Installer", font=("Segoe UI", 20, "bold"), bg=BG, fg=TXT).pack(side="left")
        self.lang_btn = tk.Button(top, bg=CARD, fg=TXT, relief="flat", cursor="hand2",
                                  width=4, command=self.toggle_lang)
        self.lang_btn.pack(side="right")

        self.status = tk.Label(self, font=("Segoe UI", 11), bg=BG, fg=MUTED, wraplength=500)
        self.status.pack(pady=(2, 10))

        self.main_btn = tk.Button(self, font=("Segoe UI", 14, "bold"), bg=ACC, fg="white",
                                  activebackground="#3a73e0", relief="flat", cursor="hand2",
                                  command=self.pick_install, height=2)
        self.main_btn.pack(fill="x", padx=30, pady=6)

        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", padx=30, pady=6)
        self.url = tk.StringVar()
        tk.Entry(row, textvariable=self.url, font=("Segoe UI", 11), bg=CARD, fg=TXT,
                 insertbackground=TXT, relief="flat").pack(side="left", fill="x", expand=True, ipady=7)
        self.url_btn = tk.Button(row, bg=CARD, fg=TXT, relief="flat", cursor="hand2", command=self.url_install)
        self.url_btn.pack(side="left", padx=(8, 0), ipady=4)

        row2 = tk.Frame(self, bg=BG)
        row2.pack(fill="x", padx=30)
        self.send_btn = tk.Button(row2, bg=CARD, fg=TXT, relief="flat", cursor="hand2", command=self.push)
        self.wifi_btn = tk.Button(row2, bg=CARD, fg=TXT, relief="flat", cursor="hand2", command=self.wifi)
        self.refresh_btn = tk.Button(row2, bg=CARD, fg=TXT, relief="flat", cursor="hand2", command=self.refresh)
        for b in (self.send_btn, self.wifi_btn, self.refresh_btn):
            b.pack(side="left", padx=(0, 8), ipady=4)

        self.bar = ttk.Progressbar(self, mode="indeterminate")
        self.bar.pack(fill="x", padx=30, pady=10)
        self.out = tk.Text(self, bg=CARD, fg=TXT, relief="flat", font=("Consolas", 9),
                           state="disabled", wrap="word")
        self.out.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        self.apply_lang()
        self.after(200, lambda: self.bg(self.setup))

    # ---- language ----
    def tr(self, key, *a):
        s = T[self.lang][key]
        return s.format(*a) if a else s

    def apply_lang(self):
        self.main_btn.configure(text=self.tr("choose"))
        self.url_btn.configure(text=self.tr("url_btn"))
        self.send_btn.configure(text=self.tr("send"))
        self.wifi_btn.configure(text=self.tr("wifi"))
        self.refresh_btn.configure(text=self.tr("refresh"))
        self.lang_btn.configure(text=self.tr("lang_btn"))
        k, a, c = self.status_state
        self.status.configure(text=self.tr(k, *a), fg=c)

    def toggle_lang(self):
        self.lang = "en" if self.lang == "ru" else "ru"
        self.apply_lang()

    # ---- utils ----
    def ui(self, fn):
        self.after(0, fn)

    def log(self, t):
        def w():
            self.out.configure(state="normal"); self.out.insert("end", t.rstrip() + "\n")
            self.out.see("end"); self.out.configure(state="disabled")
        self.ui(w)

    def set_status(self, key, color=MUTED, *args):
        self.status_state = (key, args, color)
        self.ui(lambda: self.status.configure(text=self.tr(key, *args), fg=color))

    def bg(self, fn):
        def run():
            self.ui(self.bar.start)
            try:
                fn()
            except Exception as e:
                self.log(self.tr("error", e))
            self.ui(self.bar.stop)
        threading.Thread(target=run, daemon=True).start()

    def adb_run(self, args, serial=True):
        cmd = [self.adb] + (["-s", self.serial] if serial and self.serial else []) + args
        r = subprocess.run(cmd, capture_output=True, text=True, creationflags=NOWIN)
        out = (r.stdout + r.stderr).strip()
        if out:
            self.log(out)
        return r

    # ---- setup ----
    def setup(self):
        local = os.path.join(PT_DIR, EXE)
        self.adb = local if os.path.exists(local) else shutil.which("adb")
        if not self.adb:
            self.set_status("dl_adb")
            os.makedirs(APP_DIR, exist_ok=True)
            z = os.path.join(APP_DIR, "pt.zip")
            urllib.request.urlretrieve(PT_URL, z)
            zipfile.ZipFile(z).extractall(APP_DIR)
            os.remove(z)
            self.adb = local
            if os.name != "nt":
                os.chmod(self.adb, 0o755)
        self.refresh_now()

    def refresh_now(self):
        r = self.adb_run(["devices"], serial=False)
        devs, unauth = [], False
        for line in r.stdout.splitlines()[1:]:
            p = line.split()
            if len(p) >= 2 and p[1] == "device":
                devs.append(p[0])
            elif len(p) >= 2 and p[1] == "unauthorized":
                unauth = True
        self.serial = devs[0] if devs else None
        if self.serial:
            self.set_status("connected", OK, self.serial)
        elif unauth:
            self.set_status("unauth", WARN)
        else:
            self.set_status("nodev", BAD)

    def refresh(self):
        self.bg(self.refresh_now)

    # ---- actions ----
    def ensure_device(self):
        self.refresh_now()
        return bool(self.serial)

    def install_path(self, path):
        if not self.ensure_device():
            return
        low = path.lower()
        self.set_status("installing", MUTED, os.path.basename(path))
        if low.endswith(".apk"):
            r = self.adb_run(["install", "-r", path])
        elif low.endswith((".apks", ".xapk", ".zip")):
            r = self.install_bundle(path)
        else:
            self.adb_run(["push", path, "/sdcard/Download/"])
            self.set_status("sent", OK)
            return
        ok = r is not None and "Success" in (r.stdout + r.stderr)
        self.set_status("ok" if ok else "fail", OK if ok else BAD)

    def install_bundle(self, path):
        tmp = tempfile.mkdtemp()
        zipfile.ZipFile(path).extractall(tmp)
        apks = [os.path.join(dp, f) for dp, _, fs in os.walk(tmp) for f in fs if f.endswith(".apk")]
        if not apks:
            self.log(self.tr("no_apk"))
            return None
        return self.adb_run(["install-multiple", "-r"] + apks)

    def pick_install(self):
        p = filedialog.askopenfilename(filetypes=[(self.tr("ft_android"), "*.apk *.apks *.xapk"),
                                                  (self.tr("ft_all"), "*.*")])
        if p:
            self.bg(lambda: self.install_path(p))

    def url_install(self):
        u = self.url.get().strip()
        if not u:
            return
        def job():
            self.set_status("dl_file")
            name = os.path.basename(u.split("?")[0]) or "app.apk"
            dest = os.path.join(tempfile.gettempdir(), name)
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req) as r, open(dest, "wb") as f:
                shutil.copyfileobj(r, f)
            self.install_path(dest)
        self.bg(job)

    def push(self):
        p = filedialog.askopenfilename()
        if p:
            def job():
                if self.ensure_device():
                    self.adb_run(["push", p, "/sdcard/Download/"])
                    self.set_status("sent", OK)
            self.bg(job)

    def wifi(self):
        addr = simpledialog.askstring(self.tr("wifi_title"), self.tr("wifi_addr"))
        if not addr:
            return
        code = simpledialog.askstring(self.tr("pair_title"), self.tr("pair_code"))
        pair = simpledialog.askstring(self.tr("pair_title"), self.tr("pair_addr")) if code else None
        def job():
            if code and pair:
                self.adb_run(["pair", pair, code], serial=False)
            self.adb_run(["connect", addr], serial=False)
            self.refresh_now()
        self.bg(job)


if __name__ == "__main__":
    App().mainloop()
