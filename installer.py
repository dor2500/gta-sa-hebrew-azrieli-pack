import os
import shutil
import sys
import tkinter as tk
from tkinter import filedialog, messagebox


def resource_path(rel: str) -> str:
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)


def detect_gta_dir() -> str:
    candidates = [
        os.path.join(os.path.expanduser('~'), 'Desktop', 'GTA San Andreas Modded'),
        os.path.join(os.path.expanduser('~'), 'Desktop', 'Grand-Theft-Auto-San-Andreas-AnkerGames', 'Grand Theft Auto San Andreas'),
        r'C:\Program Files (x86)\Rockstar Games\GTA San Andreas',
        r'C:\Program Files\Rockstar Games\GTA San Andreas',
    ]
    for c in candidates:
        if os.path.isfile(os.path.join(c, 'gta_sa.exe')):
            return c
    return ''


def backup_copy(src: str, dst: str):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst) and not os.path.exists(dst + '.bak'):
        shutil.copy2(dst, dst + '.bak')
    shutil.copy2(src, dst)


class InstallerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('GTA San Andreas - Ultimate Hebrew & Azrieli Pack Setup')
        self.geometry('620x470')
        self.configure(bg='#0f172a')
        self.resizable(False, False)

        tk.Label(
            self, text='GTA San Andreas - Ultimate Pack Installer',
            font=('Segoe UI', 16, 'bold'), fg='#f8fafc', bg='#1e3a8a', pady=14
        ).pack(fill='x')

        frame = tk.Frame(self, bg='#0f172a', padx=20, pady=15)
        frame.pack(fill='both', expand=True)

        tk.Label(frame, text='GTA San Andreas Folder (gta_sa.exe):', font=('Segoe UI', 10, 'bold'), fg='#cbd5e1', bg='#0f172a').pack(anchor='w')
        dir_row = tk.Frame(frame, bg='#0f172a', pady=6)
        dir_row.pack(fill='x')
        self.path_var = tk.StringVar(value=detect_gta_dir())
        tk.Entry(dir_row, textvariable=self.path_var, font=('Segoe UI', 10), bg='#1e293b', fg='#f8fafc', insertbackground='white').pack(side='left', fill='x', expand=True, ipady=4)
        tk.Button(dir_row, text='Browse...', command=self.browse, bg='#334155', fg='white', relief='flat', padx=12, pady=4).pack(side='left', padx=(8, 0))

        tk.Label(frame, text='Components to Install:', font=('Segoe UI', 10, 'bold'), fg='#cbd5e1', bg='#0f172a', pady=6).pack(anchor='w')

        self.v_cleo = tk.BooleanVar(value=True)
        self.v_hebrew = tk.BooleanVar(value=False)
        self.v_timecyc = tk.BooleanVar(value=True)
        self.v_controls = tk.BooleanVar(value=True)

        opts = [
            (self.v_cleo, 'CLEO Gameplay Pack (Azrieli Spawn F5, All Weapons F6/F10, God Mode, Tiger Sprint, Unlimited Money, 2.5x Peds, Super Vehicles F8/F9)'),
            (self.v_hebrew, 'Hebrew Font & Fixed GXT (fonts.txd, fonts.dat, american.gxt - for un-translated English GTA SA)'),
            (self.v_timecyc, 'Extended Draw Distance & Clarity (data/timecyc.dat)'),
            (self.v_controls, 'Modern Controls & Max Draw Distance (Space=Jump, Shift=Sprint in gta_sa.set)'),
        ]
        for var, label in opts:
            tk.Checkbutton(
                frame, text=label, variable=var, wraplength=540, justify='left',
                font=('Segoe UI', 9), fg='#e2e8f0', bg='#0f172a', selectcolor='#1e293b',
                activebackground='#0f172a', activeforeground='white', pady=4
            ).pack(anchor='w')

        tk.Button(
            frame, text='Install Selected Add-ons', command=self.install,
            font=('Segoe UI', 12, 'bold'), bg='#2563eb', fg='white', relief='flat', pady=10
        ).pack(fill='x', pady=(18, 6))

        self.status_var = tk.StringVar(value='Ready. Backups (.bak) are created automatically.')
        tk.Label(frame, textvariable=self.status_var, font=('Segoe UI', 9), fg='#94a3b8', bg='#0f172a').pack(anchor='w')

    def browse(self):
        d = filedialog.askdirectory()
        if d:
            self.path_var.set(d)

    def install(self):
        gdir = self.path_var.get().strip()
        if not os.path.isfile(os.path.join(gdir, 'gta_sa.exe')):
            messagebox.showerror('Error', 'gta_sa.exe not found in the selected folder!')
            return

        installed = []
        if self.v_cleo.get():
            cleo_dst = os.path.join(gdir, 'cleo')
            os.makedirs(cleo_dst, exist_ok=True)
            cleo_src = resource_path(os.path.join('payload', 'cleo'))
            for fn in os.listdir(cleo_src):
                shutil.copy2(os.path.join(cleo_src, fn), os.path.join(cleo_dst, fn))
            installed.append('CLEO Scripts (4 scripts)')

        if self.v_hebrew.get():
            hf = resource_path(os.path.join('payload', 'hebrew_font'))
            backup_copy(os.path.join(hf, 'fonts.txd'), os.path.join(gdir, 'models', 'fonts.txd'))
            backup_copy(os.path.join(hf, 'fonts.dat'), os.path.join(gdir, 'data', 'fonts.dat'))
            backup_copy(os.path.join(hf, 'american.gxt'), os.path.join(gdir, 'text', 'american.gxt'))
            installed.append('Hebrew Font & GXT')

        if self.v_timecyc.get():
            tc_src = resource_path(os.path.join('payload', 'config', 'timecyc.dat'))
            backup_copy(tc_src, os.path.join(gdir, 'data', 'timecyc.dat'))
            installed.append('Timecyc Draw Distance')

        if self.v_controls.get():
            set_src = resource_path(os.path.join('payload', 'config', 'gta_sa.set'))
            docs_set = os.path.join(os.path.expanduser('~'), 'Documents', 'GTA San Andreas User Files', 'gta_sa.set')
            backup_copy(set_src, docs_set)
            port_uf = os.path.join(gdir, 'userfiles')
            if os.path.isdir(port_uf):
                backup_copy(set_src, os.path.join(port_uf, 'gta_sa.set'))
            installed.append('Controls & 4K Settings')

        self.status_var.set('Installed: ' + ', '.join(installed))
        messagebox.showinfo('Success', 'Successfully installed:\n- ' + '\n- '.join(installed))


if __name__ == '__main__':
    InstallerApp().mainloop()
