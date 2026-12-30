"""Render the actual two dialogs in memory with sample networks and no Wi-Fi access."""
import importlib.util, os, sys
os.environ["QT_QPA_PLATFORM"]="offscreen"
from PyQt6.QtGui import QPainter,QColor,QImage,QIcon,QFont
from PyQt6.QtWidgets import QApplication,QSystemTrayIcon
spec=importlib.util.spec_from_file_location("tray",sys.argv[1])
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
app=QApplication(['preview'])
QIcon.setThemeName('breeze')
app.setStyle('Breeze')
t.Bridge.run=lambda self:None
t.Bridge.send=lambda *args:None
QSystemTrayIcon.show=lambda self:None
panel=t.Panel()
panel.bridge.connected=True
rows=[('Home_5G','psk',-43,5220,1),('Studio','sae',-53,5180,2),('Garden','psk',-63,2412,-1),('Coffee_Guest','open',-69,2437,-1),('Library','mixed',-76,5180,-1)]
panel.on_result(1,(1,'Home_5G',rows))
panel.resize(460,546)
panel.show()
panel.list.setCurrentRow(2)
dlg=t.Confirm(panel,rows[2])
dlg.resize(398,dlg.sizeHint().height())
dlg.show()
app.processEvents()
imgs=[w.grab() for w in (panel,dlg)]
gap=32
width=sum(im.width() for im in imgs)+gap*3
height=max(im.height() for im in imgs)+108
canvas=QImage(width,height,QImage.Format.Format_RGB32)
canvas.fill(QColor('#e7edf4'))
p=QPainter(canvas)
p.setRenderHint(QPainter.RenderHint.Antialiasing)
x=gap
for caption,im in zip(('01   选择 Wi-Fi','02   确认连接'),imgs):
    p.setPen(QColor('#17355b'))
    p.setFont(QFont('Noto Sans CJK SC',15,QFont.Weight.Bold))
    p.drawText(x,43,caption)
    p.setPen(QColor('#bccbdb'))
    p.drawRect(x-1,63,im.width()+1,im.height()+1)
    p.drawPixmap(x,64,im)
    x+=im.width()+gap
p.setFont(QFont("Noto Sans CJK SC",10))
p.setPen(QColor('#4d6279'))
p.drawText(gap,height-15,"小米 9  /  KDE     ·     界面预览，使用模拟网络")
p.end()
assert canvas.save(sys.argv[2] if len(sys.argv)>2 else "preview.png","PNG")
