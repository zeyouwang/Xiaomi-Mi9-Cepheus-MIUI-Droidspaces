#!/usr/bin/python3
"""Local tray for the Anland KDE session. Only MIUI stores saved profiles."""
import os,sys,time,struct,socket,queue,threading,signal,stat
from pathlib import Path
from PyQt6.QtCore import QObject,Qt,QTimer,pyqtSignal,QSize
from PyQt6.QtWidgets import (QApplication,QSystemTrayIcon,QMenu,QDialog,QLabel,
    QListWidget,QListWidgetItem,QHBoxLayout,QVBoxLayout,QPushButton,QLineEdit,QCheckBox,QAbstractItemView)
from PyQt6.QtGui import QIcon
ROOT=Path(os.environ.get('XDG_RUNTIME_DIR','/invalid'))
END=ROOT/'mi9-wifi.sock'
MODES={'open':'开放网络','psk':'WPA / WPA2','sae':'WPA3','mixed':'WPA2 / WPA3','owe':'增强开放网络','other':'需用 MIUI 设置'}
def icon(db=-999):
    grade='excellent' if db>=-55 else 'good' if db>=-68 else 'ok' if db>=-77 else 'weak' if db>-999 else 'none'
    return QIcon.fromTheme('network-wireless-signal-'+grade,QIcon.fromTheme('network-wireless'))
def printable(s):
    return ''.join(c if c.isprintable() else '�' for c in s)
def label(txt=''):
    w=QLabel(txt)
    w.setTextFormat(Qt.TextFormat.PlainText)
    w.setWordWrap(True)
    return w
def send_field(s):
    b=s.encode()
    return struct.pack('!I',len(b))+b
def read_i(f):
    return struct.unpack('!i',f.read(4))[0]
def read_s(f):
    n=read_i(f)
    if not 0<=n<=512:raise ValueError()
    return f.read(n).decode()
def request(c,f,op,args):
    c.sendall(bytes([op])+b''.join(send_field(v) for v in args))
    state=read_i(f)
    if op in (2,3):return state
    current=read_s(f)
    if op==4:return state,current
    count=read_i(f)
    if not 0<=count<=2048:raise ValueError()
    return state,current,[(read_s(f),read_s(f),read_i(f),read_i(f),read_i(f)) for _ in range(count)]

class Bridge(QObject):
    result=pyqtSignal(int,object)
    def __init__(self):
        super().__init__()
        self.jobs=queue.Queue()
        self.connected=False
    def send(self,op,*args):
        if self.connected:self.jobs.put((op,args))
        else:self.result.emit(0,None)
    def run(self):
        with socket.socket(socket.AF_UNIX) as server:
            if END.exists():
                if not END.is_socket() or END.stat().st_uid!=os.getuid():return
                END.unlink()
            server.bind(str(END));os.chmod(END,0o600);server.listen(1)
            while True:
                c,_=server.accept()
                with c:
                    _,uid,_=struct.unpack('3i',c.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
                    if uid!=0:continue
                    c.settimeout(8)
                    self.connected=True
                    try:
                        with c.makefile('rb') as f:
                            self.result.emit(1,request(c,f,1,()))
                            while True:
                                try:op,args=self.jobs.get(timeout=30)
                                except queue.Empty:op,args=4,()
                                try:self.result.emit(op,request(c,f,op,args))
                                finally:args=None
                    except (OSError,ValueError,struct.error):
                        self.connected=False
                        while not self.jobs.empty():self.jobs.get_nowait()
                        self.result.emit(0,None)
class Confirm(QDialog):
    def __init__(self,parent,row):
        super().__init__(parent)
        ssid,mode,db,mhz,saved=row
        self.mode=mode
        self.setWindowTitle('连接 Wi-Fi')
        self.setMinimumWidth(380)
        v=QVBoxLayout(self)
        v.setSpacing(13)
        v.addWidget(label(printable(ssid)+'  ·  '+MODES[mode]))
        v.addWidget(label('切换后，手机和 Debian 都会使用这个网络。当前 SSH 和 VNC 连接可能中断。'))
        self.saved=saved>=0
        self.secure=mode in ('psk','mixed','sae')
        self.edit=QCheckBox('改用新密码')
        self.edit.setVisible(self.saved and self.secure)
        if self.saved:v.addWidget(label('已保存，可直接使用 MIUI 的连接信息。'))
        elif mode=='open':v.addWidget(label('此网络没有密码保护。请确认你信任它。'))
        v.addWidget(self.edit)
        self.password=QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setMaxLength(63)
        self.password.setPlaceholderText('Wi-Fi 密码')
        self.showkey=QCheckBox('显示密码')
        self.showkey.toggled.connect(lambda on:self.password.setEchoMode(QLineEdit.EchoMode.Normal if on else QLineEdit.EchoMode.Password))
        v.addWidget(self.password);v.addWidget(self.showkey)
        self.hint=label()
        v.addWidget(self.hint)
        btns=QHBoxLayout()
        no=QPushButton('取消');no.clicked.connect(self.reject)
        self.yes=QPushButton('连接');self.yes.clicked.connect(self.accept)
        self.yes.setDefault(True)
        btns.addStretch();btns.addWidget(no);btns.addWidget(self.yes);v.addLayout(btns)
        self.edit.toggled.connect(self.refresh)
        self.password.textChanged.connect(self.refresh)
        self.refresh()
    def needs_key(self):return self.secure and (not self.saved or self.edit.isChecked())
    def refresh(self):
        need=self.needs_key()
        self.password.setVisible(need);self.showkey.setVisible(need)
        x=self.password.text()
        low=1 if self.mode=='sae' else 8
        ok=not need or (low<=len(x)<=63 and all(32<=ord(c)<127 for c in x))
        self.yes.setEnabled(ok)
        self.hint.setText('密码由 MIUI 保存。' if ok else f'请输入 {low} 至 63 位英文、数字或半角符号。')
        self.hint.setVisible(need)

class Panel(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('小米 9 · Wi-Fi')
        self.setWindowIcon(icon(-60))
        self.resize(454,520)
        self.setStyleSheet('QLabel,QPushButton,QLineEdit,QCheckBox,QListWidget{font-size:16px} QPushButton,QLineEdit{min-height:36px;padding:0 10px} QListWidget::item{padding:9px}')
        v=QVBoxLayout(self);v.setSpacing(12);v.setContentsMargins(18,18,18,16)
        bar=QHBoxLayout()
        title=label('Wi-Fi');title.setStyleSheet('font-size:24px;font-weight:bold')
        self.refresh=QPushButton('重新扫描')
        self.refresh.clicked.connect(self.scan)
        bar.addWidget(title);bar.addStretch();bar.addWidget(self.refresh);v.addLayout(bar)
        self.current=label('正在连接 MIUI…')
        self.current.setStyleSheet('font-weight:bold')
        v.addWidget(self.current)
        self.list=QListWidget();self.list.setIconSize(QSize(28,28))
        self.list.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.list.itemClicked.connect(self.pick)
        self.list.itemActivated.connect(self.pick)
        v.addWidget(self.list)
        self.note=label('请稍候…');v.addWidget(self.note)
        self.tray=QSystemTrayIcon(icon(-60),self);self.tray.setToolTip('小米 9 · Wi-Fi')
        self.menu=QMenu()
        self.menu.addAction('查看 Wi-Fi 网络',self.open_panel)
        self.menu.addAction('重新扫描',self.open_scan)
        self.menu.addSeparator()
        self.menu.addAction('隐藏面板',self.hide)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self.activated);self.tray.show()
        self.ssid='';self.rows=[];self.pending=None;self.scanning=False
        self.lastscan=-100;self.popup=False;self.refresh.setEnabled(False)
        self.bridge=Bridge();self.bridge.result.connect(self.on_result)
        threading.Thread(target=self.bridge.run,daemon=True).start()
        self.timer=QTimer(self);self.timer.timeout.connect(self.poll)
        self.open_requested=False
        self.wake=QTimer(self);self.wake.timeout.connect(self.wake_up);self.wake.start(500)
    def wake_up(self):
        if self.open_requested:
            self.open_requested=False;self.open_panel()
    def activated(self,why):
        if why in (QSystemTrayIcon.ActivationReason.Trigger,QSystemTrayIcon.ActivationReason.DoubleClick):
            self.open_panel()
    def open_panel(self):
        self.showNormal();self.raise_();self.activateWindow()
        if self.pending or self.scanning:return
        if self.bridge.connected and time.monotonic()-self.lastscan>20:self.scan()
        else:self.bridge.send(1)
    def open_scan(self):
        self.showNormal();self.raise_();self.activateWindow();self.scan()
    def scan(self):
        if self.pending or self.scanning:return
        self.lastscan=time.monotonic()
        self.scanning=True;self.refresh.setEnabled(False)
        self.note.setText('正在搜索附近的 Wi-Fi…');self.bridge.send(2)
    def pick(self,item):
        if self.popup or self.pending or self.scanning or not self.bridge.connected:return
        row=item.data(Qt.ItemDataRole.UserRole)
        name,mode=row[:2]
        if name==self.ssid:
            self.note.setText('已经连接到这个网络。');return
        if mode=='other':
            self.note.setText('这个网络需要专用认证，请在 MIUI 中连接。');return
        self.popup=True
        dialog=Confirm(self,row)
        if dialog.exec()==QDialog.DialogCode.Accepted and self.bridge.connected:
            self.pending=name;self.deadline=time.monotonic()+26
            self.note.setText('正在连接 '+printable(name)+'…')
            self.list.setEnabled(False);self.refresh.setEnabled(False)
            self.bridge.send(3,name,mode,dialog.password.text() if dialog.needs_key() else '')
        dialog.password.clear();dialog.deleteLater();self.popup=False
    def poll(self):self.bridge.send(4)
    def finish(self,msg):
        self.timer.stop();self.pending=None;self.scanning=False
        self.list.setEnabled(True);self.refresh.setEnabled(self.bridge.connected)
        self.note.setText(msg);self.draw()
    def on_result(self,op,data):
        if op==0:
            self.current.setText('未连接到 MIUI');self.ssid='';self.rows=[]
            self.tray.setToolTip('小米 9 · 正在等待 Wi-Fi 服务')
            self.finish('手机端服务暂时不可用，正在自动重连。');return
        if op==2:
            self.note.setText('正在搜索附近的 Wi-Fi…' if data else '扫描受限，正在读取上次的结果。')
            self.throttled=not bool(data)
            QTimer.singleShot(3400 if data else 300,lambda:self.bridge.send(1));return
        if op==3:
            if not data:self.finish('MIUI 未接受请求，请重新扫描并核对网络。')
            else:self.timer.start(1400)
            return
        enabled,self.ssid=data[:2]
        msg=('已连接 · '+printable(self.ssid) if self.ssid else '未连接 Wi-Fi') if enabled else '请先在 MIUI 中打开 Wi-Fi'
        self.current.setText(msg);self.tray.setToolTip('小米 9 · '+msg)
        if op==1:
            self.rows=data[2] if enabled else []
            note='点击网络即可连接，切换前会请你确认。' if self.rows else '没有找到热点，请稍后重新扫描。'
            if self.scanning and getattr(self,'throttled',False):note='MIUI 暂未开始新扫描，显示上次结果。'
            if not self.pending:self.finish(note if enabled else '打开 Wi-Fi 后再点「重新扫描」。')
        elif self.pending:
            if self.pending==self.ssid:self.finish('已确认 MIUI 连接成功。')
            elif time.monotonic()>self.deadline:self.finish('尚未确认连接，请检查密码、信号或 MIUI 提示。')
        elif not self.popup:self.draw()
    def draw(self):
        self.list.clear()
        level=-999
        for row in sorted(self.rows,key=lambda x:(x[0]!=self.ssid,-x[2])):
            name,mode,db,freq,saved=row
            active=name==self.ssid
            if active:level=db
            state='已连接 · ' if active else '已保存 · ' if saved>=0 else ''
            band='2.4 GHz' if freq<3000 else '5 GHz' if freq<5925 else '6 GHz'
            text=printable(name)+'\n'+state+MODES[mode]+' · '+band+' · '+str(db)+' dBm'
            item=QListWidgetItem(icon(db),text)
            item.setData(Qt.ItemDataRole.UserRole,row)
            self.list.addItem(item)
        self.tray.setIcon(icon(level if not self.ssid or level!=-999 else -62))

def main():
    import fcntl

    if (os.getuid()==0 or os.environ.get('XDG_SESSION_TYPE')!='wayland'
            or os.environ.get('XDG_CURRENT_DESKTOP')!='KDE' or not ROOT.is_dir()
            or ROOT.is_symlink() or ROOT.stat().st_uid!=os.getuid()
            or stat.S_IMODE(ROOT.stat().st_mode)!=0o700):
        print('Run this in the Anland KDE Wayland session.',file=sys.stderr)
        return 2
    os.umask(0o077)
    lock=(ROOT/'mi9-wifi.lock').open('a+')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        if '--open' in sys.argv:
            lock.seek(0);p=int(lock.read())
            if p>1 and os.fsencode(Path(__file__).resolve()) in Path(f'/proc/{p}/cmdline').read_bytes().split(b'\0'):
                os.kill(p,signal.SIGUSR1)
        return 0
    lock.seek(0);lock.truncate();lock.write(str(os.getpid()));lock.flush()
    app=QApplication(['mi9-wifi'])
    app.setApplicationName('mi9-wifi');app.setApplicationDisplayName('小米 9 Wi-Fi')
    app.setDesktopFileName('mi9-wifi')
    app.setQuitOnLastWindowClosed(False)
    panel=Panel()
    signal.signal(signal.SIGUSR1,lambda *_:setattr(panel,'open_requested',True))
    signal.signal(signal.SIGTERM,lambda *_:app.quit())
    if '--open' in sys.argv:panel.open_panel()
    if '--check' in sys.argv:
        def check():
            print('tray',panel.tray.isVisible(),'peer',panel.bridge.connected,'rows',panel.list.count(),'current',bool(panel.ssid),flush=True)
            app.exit(0 if panel.bridge.connected and panel.list.count()>0 else 1)
        QTimer.singleShot(6800,check)
    return app.exec()
if __name__=='__main__':sys.exit(main())
