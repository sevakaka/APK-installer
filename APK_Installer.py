"""
APK Installer — выбрал файл (или вставил ссылку) -> он сам скачался и установился на Android.
Работает через ADB по USB или Wi-Fi. ADB скачивается автоматически.
"""
import os, shutil, subprocess, sys, threading, tempfile, zipfile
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


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("APK Installer")
        self.geometry("560x560")
        self.configure(bg=BG)
        self.adb = None
        self.serial = None
        self.busy = False

        tk.Label(self, text="APK Installer", font=("Segoe UI", 20, "bold"), bg=BG, fg=TXT).pack(pady=(18, 0))
        self.status = tk.Label(self, text="Запуск...", font=("Segoe UI", 11), bg=BG, fg=MUTED)
        self.status.pack(pady=(2, 10))

        self.main_btn = tk.Button(self, text="＋  Выбрать файл и установить", font=("Segoe UI", 14, "bold"),
                                  bg=ACC, fg="white", activebackground="#3a73e0", relief="flat",
                                  cursor="hand2", command=self.pick_install, height=2)
        self.main_btn.pack(fill="x", padx=30, pady=6)

        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", padx=30, pady=6)
        self.url = tk.StringVar()
        e = tk.Entry(row, textvariable=self.url, font=("Segoe UI", 11), bg=CARD, fg=TXT,
                     insertbackground=TXT, relief="flat")
        e.pack(side="left", fill="x", expand=True, ipady=7)
        tk.Button(row, text="Скачать и установить", bg=CARD, fg=TXT, relief="flat", cursor="hand2",
                  command=self.url_install).pack(side="left", padx=(8, 0), ipady=4)

        row2 = tk.Frame(self, bg=BG)
        row2.pack(fill="x", padx=30)
        for t, c in [("Отправить файл на телефон", self.push), ("Wi-Fi подключение", self.wifi),
                     ("Обновить", self.refresh)]:
            tk.Button(row2, text=t, bg=CARD, fg=TXT, relief="flat", cursor="hand2",
                      command=c).pack(side="left", padx=(0, 8), ipady=4)

        self.bar = ttk.Progressbar(self, mode="indeterminate")
        self.bar.pack(fill="x", padx=30, pady=10)
        self.out = tk.Text(self, bg=CARD, fg=TXT, relief="flat", font=("Consolas", 9),
                           state="disabled", wrap="word")
        self.out.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        self.after(200, lambda: self.bg(self.setup))

    # ---- utils ----
    def ui(self, fn):
        self.after(0, fn)

    def log(self, t):
        def w():
            self.out.configure(state="normal"); self.out.insert("end", t.rstrip() + "\n")
            self.out.see("end"); self.out.configure(state="disabled")
        self.ui(w)

    def set_status(self, t, color=MUTED):
        self.ui(lambda: self.status.configure(text=t, fg=color))

    def bg(self, fn):
        def run():
            self.ui(self.bar.start)
            try:
                fn()
            except Exception as e:
                self.log(f"Ошибка: {e}")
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
        self.adb = os.path.join(PT_DIR, EXE) if os.path.exists(os.path.join(PT_DIR, EXE)) else shutil.which("adb")
        if not self.adb:
            self.set_status("Скачиваю ADB (один раз)...")
            os.makedirs(APP_DIR, exist_ok=True)
            z = os.path.join(APP_DIR, "pt.zip")
            urllib.request.urlretrieve(PT_URL, z)
            zipfile.ZipFile(z).extractall(APP_DIR)
            os.remove(z)
            self.adb = os.path.join(PT_DIR, EXE)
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
            self.set_status(f"✔ Телефон подключён: {self.serial}", "#5ad07a")
        elif unauth:
            self.set_status("Подтвердите «Разрешить отладку» на экране телефона", "#ffb454")
        else:
            self.set_status("Телефон не найден. Подключите кабель и включите отладку по USB", "#ff6b6b")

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
        self.set_status(f"Устанавливаю {os.path.basename(path)}...")
        if low.endswith(".apk"):
            r = self.adb_run(["install", "-r", path])
        elif low.endswith((".apks", ".xapk", ".zip")):
            r = self.install_bundle(path)
        else:
            self.adb_run(["push", path, "/sdcard/Download/"])
            self.set_status("Файл отправлен в папку Download", "#5ad07a")
            return
        ok = r is not None and "Success" in (r.stdout + r.stderr)
        self.set_status("✔ Готово, приложение установлено" if ok else "✖ Не удалось установить (см. журнал)",
                        "#5ad07a" if ok else "#ff6b6b")

    def install_bundle(self, path):
        tmp = tempfile.mkdtemp()
        zipfile.ZipFile(path).extractall(tmp)
        apks = [os.path.join(dp, f) for dp, _, fs in os.walk(tmp) for f in fs if f.endswith(".apk")]
        if not apks:
            self.log("В архиве нет APK.")
            return None
        return self.adb_run(["install-multiple", "-r"] + apks)

    def pick_install(self):
        p = filedialog.askopenfilename(filetypes=[("Android", "*.apk *.apks *.xapk"), ("Все файлы", "*.*")])
        if p:
            self.bg(lambda: self.install_path(p))

    def url_install(self):
        u = self.url.get().strip()
        if not u:
            return
        def job():
            self.set_status("Скачиваю файл...")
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
                    self.set_status("✔ Файл отправлен в Download", "#5ad07a")
            self.bg(job)

    def wifi(self):
        addr = simpledialog.askstring("Wi-Fi", "IP:порт с экрана «Беспроводная отладка»:")
        if not addr:
            return
        code = simpledialog.askstring("Сопряжение", "Код сопряжения (если уже сопрягали — оставьте пустым):")
        def job():
            if code:
                pair = simpledialog.askstring("Сопряжение", "IP:порт из окна «Сопряжение по коду»:")
                if pair:
                    self.adb_run(["pair", pair, code], serial=False)
            self.adb_run(["connect", addr], serial=False)
            self.refresh_now()
        self.bg(job)


if __name__ == "__main__":
    App().mainloop()

    from PIL import Image
img = Image.open("android.jpg")
img.save("icon.ico", format="ICO", sizes=[(256, 256)])

