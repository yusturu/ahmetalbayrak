import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QColorDialog, QSlider, QFrame
)
from PyQt6.QtCore import Qt, QPoint, QTimer
from PyQt6.QtGui import QPainter, QPen, QColor, QPixmap, QFont, QRegion


class SplashEkrani(QWidget):
    """5 saniye boyunca ekranın ortasında görünen splash ekranı."""
    def __init__(self, bitince_callback):
        super().__init__()
        self.bitince_callback = bitince_callback
        self.hue = 0
        self.kalan_sn = 5

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.resize(560, 230)

        ekran = QApplication.primaryScreen().availableGeometry()
        self.move(
            ekran.center().x() - self.width() // 2,
            ekran.center().y() - self.height() // 2
        )

        self.setStyleSheet("""
            QWidget {
                background-color: #121216;
                border: 3px solid #3f3f46;
                border-radius: 18px;
            }
            QLabel {
                border: none;
                background: transparent;
            }
        """)

        duzen = QVBoxLayout(self)
        duzen.setAlignment(Qt.AlignmentFlag.AlignCenter)
        duzen.setSpacing(12)

        self.lbl_baslik = QLabel("ahmet albayrak çizim programı")
        self.lbl_baslik.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_baslik.setFont(QFont("Segoe UI", 21, QFont.Weight.Bold))

        self.lbl_alt = QLabel("geliştiren yuşa söğüt")
        self.lbl_alt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_alt.setFont(QFont("Segoe UI", 14))
        self.lbl_alt.setStyleSheet("color: #e4e4e7;")

        self.lbl_sayac = QLabel("5")
        self.lbl_sayac.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_sayac.setFont(QFont("Segoe UI", 11))
        self.lbl_sayac.setStyleSheet("color: #a1a1aa;")

        duzen.addWidget(self.lbl_baslik)
        duzen.addWidget(self.lbl_alt)
        duzen.addWidget(self.lbl_sayac)

        self.rgb_timer = QTimer(self)
        self.rgb_timer.timeout.connect(self.rgb_guncelle)
        self.rgb_timer.start(40)
        self.rgb_guncelle()

        self.sn_timer = QTimer(self)
        self.sn_timer.timeout.connect(self.geri_say)
        self.sn_timer.start(1000)

    def rgb_guncelle(self):
        self.hue = (self.hue + 6) % 360
        renk = QColor.fromHsv(self.hue, 255, 255)
        self.lbl_baslik.setStyleSheet(f"color: {renk.name()}; border: none; background: transparent;")

    def geri_say(self):
        self.kalan_sn -= 1
        if self.kalan_sn <= 0:
            self.sn_timer.stop()
            self.rgb_timer.stop()
            self.close()
            self.bitince_callback()
        else:
            self.lbl_sayac.setText(str(self.kalan_sn))


class CizimAlani(QWidget):
    """Menünün olduğu yeri maskeyle delen şeffaf çizim katmanı."""
    def __init__(self):
        super().__init__()
        self.menu_ref = None

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        ekran = QApplication.primaryScreen().geometry()
        self.setGeometry(ekran)

        self.tuval = QPixmap(ekran.size())
        self.tuval.fill(Qt.GlobalColor.transparent)

        self.gecmis = []
        self.ciziyor = False
        self.son_nokta = QPoint()

        self.mod = "el"
        self.renk = QColor(255, 0, 80)
        self.kalinlik = 5

    def maskeyi_guncelle(self):
        """Menünün bulunduğu dikdörtgeni çizim katmanından fiziksel olarak çıkarır."""
        tam = QRegion(self.rect())
        if self.menu_ref is not None and self.menu_ref.isVisible():
            g_rect = self.menu_ref.frameGeometry().adjusted(-6, -6, 6, 6)
            l_pos = self.mapFromGlobal(g_rect.topLeft())
            delik = QRegion(l_pos.x(), l_pos.y(), g_rect.width(), g_rect.height())
            self.setMask(tam.subtracted(delik))
        else:
            self.setMask(tam)

    def paintEvent(self, event):
        if self.mod == "el":
            return
        painter = QPainter(self)
        # Fare/dokunmatik algılamak için neredeyse görünmez (%1) zemin
        painter.fillRect(self.rect(), QColor(0, 0, 0, 2))
        painter.drawPixmap(0, 0, self.tuval)

    def mousePressEvent(self, event):
        if self.mod == "el" or event.button() != Qt.MouseButton.LeftButton:
            return
        self.gecmis.append(self.tuval.copy())
        if len(self.gecmis) > 25:
            self.gecmis.pop(0)
        self.ciziyor = True
        self.son_nokta = event.position().toPoint()

    def mouseMoveEvent(self, event):
        if not self.ciziyor or self.mod == "el":
            return
        yeni_nokta = event.position().toPoint()
        painter = QPainter(self.tuval)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if self.mod == "silgi":
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            pen = QPen(
                Qt.GlobalColor.transparent, self.kalinlik * 4,
                Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin
            )
        else:
            pen = QPen(
                self.renk, self.kalinlik,
                Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin
            )

        painter.setPen(pen)
        painter.drawLine(self.son_nokta, yeni_nokta)
        painter.end()

        self.son_nokta = yeni_nokta
        self.update()

    def mouseReleaseEvent(self, event):
        self.ciziyor = False

    def geri_al(self):
        if self.gecmis:
            self.tuval = self.gecmis.pop()
            self.update()

    def temizle(self):
        self.gecmis.append(self.tuval.copy())
        self.tuval.fill(Qt.GlobalColor.transparent)
        self.update()


class SolAltMenu(QWidget):
    """Sol altta açılan, sürüklenebilir, RGB başlıklı menü."""
    def __init__(self, cizim_alani: CizimAlani):
        super().__init__()
        self.cizim = cizim_alani
        self.cizim.menu_ref = self
        self.surukleniyor = False
        self.offset = QPoint()
        self.hue = 0

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        ana_duzen = QVBoxLayout(self)
        ana_duzen.setContentsMargins(0, 0, 0, 0)

        self.kutu = QFrame()
        self.kutu.setStyleSheet("""
            QFrame {
                background-color: rgba(24, 24, 28, 245);
                border: 2px solid rgba(255, 255, 255, 60);
                border-radius: 16px;
            }
            QPushButton {
                background-color: rgba(255, 255, 255, 22);
                color: white;
                border: none;
                border-radius: 9px;
                padding: 8px 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 45);
            }
            QPushButton:checked {
                background-color: #2563eb;
            }
        """)
        icerik = QVBoxLayout(self.kutu)
        icerik.setContentsMargins(12, 10, 12, 12)
        icerik.setSpacing(7)

        ust = QHBoxLayout()
        self.baslik = QLabel("ahmetalbayrak")
        self.baslik.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.baslik.setCursor(Qt.CursorShape.SizeAllCursor)

        self.btn_kapat = QPushButton("✖")
        self.btn_kapat.setFixedSize(30, 28)
        self.btn_kapat.setStyleSheet("background-color: #dc2626; border-radius: 7px; padding: 0;")
        self.btn_kapat.clicked.connect(QApplication.quit)

        ust.addWidget(self.baslik)
        ust.addStretch()
        ust.addWidget(self.btn_kapat)
        icerik.addLayout(ust)

        mod_satir = QHBoxLayout()
        self.btn_el = QPushButton("✋ El")
        self.btn_el.setCheckable(True)
        self.btn_el.setChecked(True)
        self.btn_el.clicked.connect(lambda: self.mod_degis("el"))

        self.btn_kalem = QPushButton("✏️ Kalem")
        self.btn_kalem.setCheckable(True)
        self.btn_kalem.clicked.connect(lambda: self.mod_degis("kalem"))

        self.btn_silgi = QPushButton("🧽 Silgi")
        self.btn_silgi.setCheckable(True)
        self.btn_silgi.clicked.connect(lambda: self.mod_degis("silgi"))

        mod_satir.addWidget(self.btn_el)
        mod_satir.addWidget(self.btn_kalem)
        mod_satir.addWidget(self.btn_silgi)
        icerik.addLayout(mod_satir)

        arac_satir = QHBoxLayout()
        self.btn_renk = QPushButton("🎨")
        self.btn_renk.setFixedWidth(38)
        self.btn_renk.setStyleSheet(f"background-color: {self.cizim.renk.name()}; border-radius: 8px;")
        self.btn_renk.clicked.connect(self.renk_sec)

        self.kalinlik_slider = QSlider(Qt.Orientation.Horizontal)
        self.kalinlik_slider.setRange(2, 24)
        self.kalinlik_slider.setValue(self.cizim.kalinlik)
        self.kalinlik_slider.setFixedWidth(75)
        self.kalinlik_slider.valueChanged.connect(lambda v: setattr(self.cizim, "kalinlik", v))

        self.btn_geri = QPushButton("↩️")
        self.btn_geri.setFixedWidth(36)
        self.btn_geri.clicked.connect(self.cizim.geri_al)

        self.btn_temizle = QPushButton("🗑️")
        self.btn_temizle.setFixedWidth(36)
        self.btn_temizle.clicked.connect(self.cizim.temizle)

        arac_satir.addWidget(self.btn_renk)
        arac_satir.addWidget(self.kalinlik_slider)
        arac_satir.addWidget(self.btn_geri)
        arac_satir.addWidget(self.btn_temizle)
        icerik.addLayout(arac_satir)

        ana_duzen.addWidget(self.kutu)
        self.adjustSize()

        self.rgb_timer = QTimer(self)
        self.rgb_timer.timeout.connect(self.rgb_guncelle)
        self.rgb_timer.start(40)

    def sol_alta_yerlestir(self):
        ekran = QApplication.primaryScreen().availableGeometry()
        x = ekran.left() + 20
        y = ekran.bottom() - self.height() - 20
        self.move(x, y)

    def rgb_guncelle(self):
        self.hue = (self.hue + 4) % 360
        renk = QColor.fromHsv(self.hue, 255, 255)
        self.baslik.setStyleSheet(
            f"color: {renk.name()}; background: transparent; border: none;"
        )

    def mod_degis(self, yeni_mod):
        self.cizim.ciziyor = False
        self.cizim.mod = yeni_mod
        self.btn_el.setChecked(yeni_mod == "el")
        self.btn_kalem.setChecked(yeni_mod == "kalem")
        self.btn_silgi.setChecked(yeni_mod == "silgi")

        if yeni_mod == "el":
            self.cizim.hide()
        else:
            self.cizim.show()
            self.cizim.maskeyi_guncelle()
            self.cizim.update()
            self.raise_()

    def renk_sec(self):
        renk = QColorDialog.getColor(self.cizim.renk, self, "Kalem Rengi Seç")
        if renk.isValid():
            self.cizim.renk = renk
            self.btn_renk.setStyleSheet(f"background-color: {renk.name()}; border-radius: 8px;")
            self.mod_degis("kalem")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.surukleniyor = True
            self.offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self.surukleniyor:
            self.move(event.globalPosition().toPoint() - self.offset)
            if self.cizim.isVisible():
                self.cizim.maskeyi_guncelle()

    def mouseReleaseEvent(self, event):
        self.surukleniyor = False
        if self.cizim.isVisible():
            self.cizim.maskeyi_guncelle()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    cizim = CizimAlani()
    menu = SolAltMenu(cizim)

    def menuyu_ac():
        menu.sol_alta_yerlestir()
        menu.show()
        menu.raise_()

    splash = SplashEkrani(menuyu_ac)
    splash.show()
    splash.raise_()

    sys.exit(app.exec())