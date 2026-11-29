import argparse,json,sys,re,os,shlex,subprocess
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--extension-id',required=True);p.add_argument('--workspace',required=True);p.add_argument('--browser',choices=['chrome','edge'],default='chrome');a=p.parse_args()
if not re.fullmatch('[a-p]{32}',a.extension_id): p.error('Invalid extension ID')
root=Path(a.workspace).expanduser().resolve(strict=True)
if not root.is_dir() or root in (Path.home().resolve(),Path(root.anchor)): p.error('Choose a dedicated directory')
base=Path.home()/'.chatgpt-local-bridge';base.mkdir(exist_ok=True)
(base/'config.json').write_text(json.dumps({'workspace':str(root)}),encoding='utf-8')
host=Path(__file__).resolve().with_name('native_host.py')
if sys.platform=='win32':
    import winreg
    launcher=base/'host.cmd'
    launcher.write_text('@echo off\r\n"'+sys.executable+'" "'+str(host)+'"\r\n',encoding='utf-8')
    dest=base
elif sys.platform=='darwin':
    launcher=base/'host.sh'
    launcher.write_text('#!/bin/sh\nexec '+shlex.quote(sys.executable)+' '+shlex.quote(str(host))+'\n')
    launcher.chmod(0o700)
    dest=Path.home()/'Library'/'Application Support'/('Google/Chrome' if a.browser=='chrome' else 'Microsoft Edge')/'NativeMessagingHosts'
else: p.error('Windows and macOS only')
dest.mkdir(parents=True,exist_ok=True)
manifest=dest/'com.localbridge.host.json'
manifest.write_text(json.dumps(dict(name='com.localbridge.host',description='Local Bridge',path=str(launcher),type='stdio',allowed_origins=['chrome-extension://'+a.extension_id+'/'])),encoding='utf-8')
if sys.platform=='win32':
    key=r'Software\\'+('Google\\Chrome' if a.browser=='chrome' else 'Microsoft\\Edge')+r'\\NativeMessagingHosts\\com.localbridge.host'
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER,key.replace('\\\\','\\')) as k: winreg.SetValueEx(k,'',0,winreg.REG_SZ,str(manifest))
print('Registered:',manifest)
