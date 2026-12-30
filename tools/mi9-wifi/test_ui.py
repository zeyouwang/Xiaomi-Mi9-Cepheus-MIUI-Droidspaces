"""Offscreen GUI tests only. No connection to Android or real network changes."""
import sys,os,importlib.util
os.environ['QT_QPA_PLATFORM']='offscreen'
spec=importlib.util.spec_from_file_location("tray",sys.argv[1])
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
app=t.QApplication(['mi9wifi-test'])
t.Bridge.run=lambda self:None
t.QSystemTrayIcon.show=lambda self:None
panel=t.Panel()
sent=[]
panel.bridge.send=lambda *args:sent.append(args)
panel.bridge.connected=True
rows=[('Home','psk',-65,5200,3),('Coffee','open',-42,2412,-1),('测试','mixed',-48,2412,-1),('Saved','sae',-66,5240,2),('Enterprise','other',-77,2400,-1)]
panel.on_result(1,(1,'Home',rows))
assert panel.list.count()==5
def pick(name):
    item=next(panel.list.item(i) for i in range(5) if panel.list.item(i).data(t.Qt.ItemDataRole.UserRole)[0]==name)
    panel.pick(item)
pick('Home');pick('Enterprise')
assert not sent
def dialog():return app.activeModalWidget()
def cancel():
    d=dialog()
    assert not d.yes.isEnabled()
    d.password.setText('short')
    assert not d.yes.isEnabled()
    d.password.setText('demo-only')
    assert d.yes.isEnabled()
    d.reject()
t.QTimer.singleShot(20,cancel);pick('测试')
assert not sent
for name,mode,pw in [('测试','mixed','demo-only'),('Saved','sae',''),('Coffee','open','')]:
    def accept():
        d=dialog()
        if pw:d.password.setText(pw)
        assert d.yes.isEnabled()
        d.yes.click()
    t.QTimer.singleShot(20,accept);pick(name)
    assert sent.pop()==(3,name,mode,pw)
    panel.on_result(3,1)
    if name=='Saved':
        panel.deadline=0;panel.on_result(4,(1,'Home'))
        assert '尚未' in panel.note.text()
    else:
        panel.on_result(4,(1,name))
        assert '成功' in panel.note.text()
    assert not panel.pending
    panel.on_result(1,(1,'Home',rows))
panel.on_result(0,None)
assert panel.list.count()==0
print('PASS: already connected, unsupported, password length, cancel, saved, protected, open, success, timeout, offline')
