import os
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox
import winreg

APP_NAME = "NoteVault"
EXE_NAME = "NoteVault.exe"


def resource_path(rel):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)


def create_shortcut(target_exe, lnk_path, work_dir):
    ps = (
        f'$s=(New-Object -COM WScript.Shell).CreateShortcut("{lnk_path}");'
        f'$s.TargetPath="{target_exe}";'
        f'$s.WorkingDirectory="{work_dir}";'
        f'$s.IconLocation="{target_exe},0";'
        f'$s.Save()'
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
        creationflags=0x08000000,
        check=False,
    )


def install_notevault():
    local_app = os.environ.get("LOCALAPPDATA", os.path.expanduser("~\\AppData\\Local"))
    install_dir = os.path.join(local_app, "Programs", APP_NAME)
    os.makedirs(install_dir, exist_ok=True)
    dst_exe = os.path.join(install_dir, EXE_NAME)
    src_exe = resource_path(EXE_NAME)

    if not os.path.exists(src_exe):
        raise FileNotFoundError(f"Bundled {EXE_NAME} not found.")

    subprocess.run(
        ["taskkill", "/F", "/IM", EXE_NAME],
        creationflags=0x08000000,
        capture_output=True,
    )
    shutil.copy2(src_exe, dst_exe)

    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    start_menu = os.path.join(
        os.environ.get("APPDATA", os.path.expanduser("~\\AppData\\Roaming")),
        "Microsoft", "Windows", "Start Menu", "Programs"
    )
    os.makedirs(start_menu, exist_ok=True)
    create_shortcut(dst_exe, os.path.join(desktop, f"{APP_NAME}.lnk"), install_dir)
    create_shortcut(dst_exe, os.path.join(start_menu, f"{APP_NAME}.lnk"), install_dir)

    reg_path = f"Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{APP_NAME}"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_path) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
        winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, dst_exe)
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, install_dir)
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, "NoteVault")
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)

    return dst_exe


def main():
    root = tk.Tk()
    root.title("[ NoteVault Setup ]")
    root.geometry("440x235")
    root.resizable(False, False)
    root.configure(bg="#09090b")

    # Header bar (matching NoteVault #0d0d10 + #27272a border)
    header = tk.Frame(root, bg="#0d0d10", height=44)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(
        header, text="[ NoteVault ]", font=("Consolas", 13, "bold"),
        bg="#0d0d10", fg="#f4f4f5"
    ).pack(side="left", padx=16)
    tk.Label(
        header, text="PC Companion Setup", font=("Consolas", 10),
        bg="#0d0d10", fg="#71717a"
    ).pack(side="right", padx=16)

    tk.Frame(root, bg="#27272a", height=1).pack(fill="x")

    # Card body
    body = tk.Frame(root, bg="#121215", highlightbackground="#27272a", highlightthickness=1)
    body.pack(fill="both", expand=True, padx=16, pady=14)

    install_loc = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", APP_NAME)
    tk.Label(
        body,
        text="Install NoteVault to your PC",
        font=("Segoe UI", 12, "bold"),
        bg="#121215", fg="#f4f4f5"
    ).pack(pady=(16, 4))

    tk.Label(
        body,
        text=f"{install_loc}\n+ Desktop & Start Menu shortcuts",
        font=("Consolas", 9),
        bg="#121215", fg="#71717a", justify="center"
    ).pack(pady=(0, 12))

    status_var = tk.StringVar(value="")
    tk.Label(
        body, textvariable=status_var, font=("Consolas", 9),
        bg="#121215", fg="#22c55e"
    ).pack()

    def on_install():
        btn.config(state="disabled", text="[ installing... ]")
        root.update()
        try:
            dst = install_notevault()
            status_var.set("✓ installed")
            if messagebox.askyesno("NoteVault Setup", "NoteVault is installed!\n\nLaunch NoteVault now?"):
                subprocess.Popen([dst], cwd=os.path.dirname(dst))
            root.destroy()
        except Exception as e:
            btn.config(state="normal", text="[ install notevault ]")
            messagebox.showerror("Install Error", str(e))

    btn = tk.Button(
        body, text="[ install notevault ]", command=on_install,
        font=("Consolas", 11, "bold"),
        bg="#f4f4f5", fg="#09090b",
        activebackground="#e4e4e7", activeforeground="#09090b",
        relief="flat", padx=20, pady=7, cursor="hand2"
    )
    btn.pack(pady=(4, 14))

    root.mainloop()


if __name__ == "__main__":
    main()
