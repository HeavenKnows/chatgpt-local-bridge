import json,sys,re,shutil
from pathlib import Path
import tkinter as tk
from tkinter import filedialog,messagebox,ttk
BASE=Path.home()/'.chatgpt-local-bridge'
def setup(workspace,eid):
    if not re.fullmatch('[a-p]{32}',eid): raise ValueError('扩展 ID 不正确')
    root=Path(workspace).resolve(strict=True)
    if not root.is_dir() or root in (Path.home().resolve(),Path(root.anchor)): raise ValueError('请选择专用工作目录')
    BASE.mkdir(exist_ok=True)
    source=Path(sys.executable).parent/('localbridge-host.exe' if sys.platform=='win32' else 'localbridge-host')
    if not source.is_file(): raise ValueError('缺少本地桥接程序')
    target=BASE/source.name
    shutil.copy2(source,target)
    (BASE/'config.json').write_text(json.dumps({'workspace':str(root)}),encoding='utf-8')
    for browser in ('chrome','edge'):
        if sys.platform=='win32':
            import winreg
            dest=BASE/browser
        else:
            dest=Path.home()/'Library'/'Application Support'/('Google/Chrome' if browser=='chrome' else 'Microsoft Edge')/'NativeMessagingHosts'
        dest.mkdir(parents=True,exist_ok=True)
        manifest=dest/'com.localbridge.host.json'
        manifest.write_text(json.dumps(dict(name='com.localbridge.host',description='Local Bridge',path=str(target),type='stdio',allowed_origins=['chrome-extension://'+eid+'/'])),encoding='utf-8')
        if sys.platform=='win32':
            key='Software\\'+('Google\\Chrome' if browser=='chrome' else 'Microsoft\\Edge')+'\\NativeMessagingHosts\\com.localbridge.host'
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER,key) as k: winreg.SetValueEx(k,'',0,winreg.REG_SZ,str(manifest))
def main():
    win=tk.Tk();win.title('ChatGPT Local Bridge 安装配置')
    path=tk.StringVar();eid=tk.StringVar()
    ttk.Label(win,text='先加载安装包中的 extension 文件夹，再复制扩展 ID。').pack(padx=12,pady=10)
    ttk.Entry(win,textvariable=eid,width=45).pack(padx=12)
    ttk.Button(win,text='选择专用工作区',command=lambda:path.set(filedialog.askdirectory())).pack(pady=8)
    ttk.Label(win,textvariable=path).pack()
    def save():
        try:
            if not path.get(): raise ValueError('请选择目录')
            setup(path.get(),eid.get().strip());messagebox.showinfo('完成','桥接已注册，请重新打开扩展')
        except Exception as e: messagebox.showerror('失败',str(e))
    ttk.Button(win,text='注册本地桥接',command=save).pack(pady=12)
    win.mainloop()
if __name__=='__main__':main()
