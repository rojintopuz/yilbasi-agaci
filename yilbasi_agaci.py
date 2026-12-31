import json
import math
import os
import random
import sys
from datetime import datetime

from PyQt5.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt5.QtGui import (
    QBrush,
    QColor,
    QFont,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QRadialGradient,
)
from PyQt5.QtWidgets import (
    QAction,
    QActionGroup,
    QApplication,
    QMenu,
    QSystemTrayIcon,
    QWidget,
)

BASE_W = 320
BASE_H = 380

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".yilbasi_agaci_config.json")

THEMES = [
    ("kawaii", "🧁 Pastel & Kawaii"),
    ("pixel", "👾 Cozy Pixel Art"),
    ("classic", "✨ Klasik Sıcak & Işıl Işıl"),
    ("diorama", "❄️ Mini Kış Dioraması"),
    ("modern", "🌙 Modern Buz & Altın"),
]

SIZES = [
    ("Küçük", 0.72),
    ("Orta", 1.0),
    ("Büyük", 1.28),
    ("Çok Büyük", 1.55),
]

LIGHT_MODES = [
    ("soft", "Yumuşak"),
    ("lively", "Canlı"),
    ("party", "Parti"),
    ("steady", "Sabit"),
]

MESSAGES = [
    "Yeni yılda kalbin hep sıcacık olsun! ✨",
    "Bu yıl tüm güzel dileklerin gerçek olsun 💛",
    "Sıcacık çaylar, bol kahkahalı günler seninle olsun ☕",
    "Küçük mutlulukların büyük anılara dönüşsün 🎁",
    "Kendine iyi davran, harika gidiyorsun! 🌟",
    "Sağlık, huzur ve tatlı sürprizlerle dolu bir yıl olsun 🍀",
    "En güzel hayallerinin kapıları açılsın 🚀",
    "Bugün gülümsemek için minik bir sebebin daha var 😊",
    "Kar taneleri kadar zarif ve benzersiz bir yıl dilerim ❄️",
    "Yeni yıl sana kocaman bir şans getirsin! 🎉",
    "İyi ki varsın, masaüstüne biraz neşe bırakıyorum 💖",
    "Sevdiklerinle dolu, huzurlu akşamlar seninle olsun 🕯️",
]

DEFAULT_CONFIG = {
    "theme": "classic",
    "scale": 1.0,
    "light_mode": "soft",
    "snow": True,
    "countdown": True,
    "on_top": True,
    "x": None,
    "y": None,
}


def load_config():
    cfg = DEFAULT_CONFIG.copy()
    try:
        if os.path.exists(CONFIG_PATH):
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                cfg.update(loaded)
    except Exception:
        pass
    valid_themes = {k for k, _ in THEMES}
    if cfg.get("theme") not in valid_themes:
        cfg["theme"] = "classic"
    valid_modes = {k for k, _ in LIGHT_MODES}
    if cfg.get("light_mode") not in valid_modes:
        cfg["light_mode"] = "soft"
    return cfg


def save_config(cfg):
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def c(r, g, b, a=255):
    return QColor(
        max(0, min(255, int(r))),
        max(0, min(255, int(g))),
        max(0, min(255, int(b))),
        max(0, min(255, int(a))),
    )


def star_polygon(cx, cy, r_outer, r_inner, points=5, start_angle=-math.pi / 2):
    poly = QPolygonF()
    for i in range(points * 2):
        angle = start_angle + i * math.pi / points
        r = r_outer if i % 2 == 0 else r_inner
        poly.append(QPointF(cx + math.cos(angle) * r, cy + math.sin(angle) * r))
    return poly


def diamond_star_polygon(cx, cy, r_outer, r_inner):
    return star_polygon(cx, cy, r_outer, r_inner, points=4)


def make_tray_icon():
    pix = QPixmap(32, 32)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(c(109, 76, 65))
    p.drawRect(QRectF(13, 24, 6, 5))
    p.setBrush(c(46, 125, 82))
    p.drawPolygon(QPolygonF([QPointF(16, 6), QPointF(5, 25), QPointF(27, 25)]))
    p.setBrush(c(62, 158, 102))
    p.drawPolygon(QPolygonF([QPointF(16, 4), QPointF(8, 18), QPointF(24, 18)]))
    p.setBrush(c(255, 215, 79))
    p.drawPolygon(star_polygon(16, 6, 4.5, 2.0))
    p.setBrush(c(239, 83, 80))
    p.drawEllipse(QPointF(12, 21), 1.8, 1.8)
    p.setBrush(c(255, 213, 79))
    p.drawEllipse(QPointF(20, 19), 1.8, 1.8)
    p.setBrush(c(255, 138, 101))
    p.drawEllipse(QPointF(16, 14), 1.5, 1.5)
    p.end()
    return QIcon(pix)


class ChristmasTreeWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.cfg = load_config()
        self.theme = self.cfg["theme"]
        self.scale_factor = float(self.cfg["scale"])
        self.light_mode = self.cfg["light_mode"]
        self.show_snow = bool(self.cfg["snow"])
        self.show_countdown = bool(self.cfg["countdown"])
        self.on_top = bool(self.cfg["on_top"])

        self.t = 0.0
        self.drag_offset = None
        self.press_global = None
        self.drag_moved = False

        self.msg_text = ""
        self.msg_timer = 0.0
        self.msg_duration = 4.2
        self.msg_idx = random.randint(0, len(MESSAGES) - 1)
        self.celebrated_new_year = False

        self.gift_hitboxes = []
        self.confetti = []
        self.snowflakes = self._create_snow(28)

        self._apply_window_flags(initial=True)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setCursor(Qt.OpenHandCursor)
        self.setWindowTitle("Yılbaşı Ağacı")
        self._apply_size()
        self._restore_or_default_pos()

        self.tray = None
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray = QSystemTrayIcon(make_tray_icon(), self)
            self.tray.setToolTip("Tatlış Yılbaşı Ağacı 🎄")
            self.tray.activated.connect(self._on_tray_activated)
            self._rebuild_tray_menu()
            self.tray.show()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(33)  # ~30 FPS

    def _create_snow(self, count):
        flakes = []
        for _ in range(count):
            flakes.append(
                {
                    "x": random.uniform(22, BASE_W - 22),
                    "y": random.uniform(10, 325),
                    "r": random.uniform(1.5, 3.6),
                    "vy": random.uniform(0.45, 1.25),
                    "sway": random.uniform(0.5, 1.8),
                    "phase": random.uniform(0, math.tau),
                    "alpha": random.uniform(135, 235),
                }
            )
        return flakes

    def _apply_window_flags(self, initial=False):
        flags = Qt.FramelessWindowHint
        if sys.platform != "darwin":
            flags |= Qt.Tool
        if self.on_top:
            flags |= Qt.WindowStaysOnTopHint
        pos = self.pos() if not initial else None
        self.setWindowFlags(flags)
        if not initial:
            self.move(pos)
            self.show()

    def _apply_size(self):
        w = int(BASE_W * self.scale_factor)
        h = int(BASE_H * self.scale_factor)
        self.setFixedSize(w, h)

    def _restore_or_default_pos(self):
        screen = QApplication.primaryScreen()
        geo = screen.availableGeometry() if screen else QRectF(0, 0, 1280, 720).toRect()
        if self.cfg.get("x") is not None and self.cfg.get("y") is not None:
            x = int(self.cfg["x"])
            y = int(self.cfg["y"])
            x = max(geo.left() - 60, min(geo.right() - self.width() + 60, x))
            y = max(geo.top() - 40, min(geo.bottom() - self.height() + 40, y))
            self.move(x, y)
        else:
            self.move(geo.right() - self.width() - 28, geo.bottom() - self.height() - 18)

    def _persist(self):
        self.cfg.update(
            {
                "theme": self.theme,
                "scale": self.scale_factor,
                "light_mode": self.light_mode,
                "snow": self.show_snow,
                "countdown": self.show_countdown,
                "on_top": self.on_top,
                "x": self.x(),
                "y": self.y(),
            }
        )
        save_config(self.cfg)

    def _light_val(self, seed):
        if self.light_mode == "steady":
            return 0.88
        if self.light_mode == "lively":
            return 0.30 + 0.70 * (0.5 + 0.5 * math.sin(self.t * 4.5 + seed * 2.1))
        if self.light_mode == "party":
            return 0.15 + 0.85 * (0.5 + 0.5 * math.sin(self.t * 8.5 + seed * 3.7))
        # soft
        return 0.45 + 0.55 * (0.5 + 0.5 * math.sin(self.t * 2.2 + seed * 1.7))

    def _party_color(self, base_color, seed):
        if self.light_mode != "party":
            return base_color
        palette = [
            c(255, 105, 135),
            c(255, 224, 92),
            c(102, 232, 255),
            c(162, 255, 146),
            c(209, 145, 255),
        ]
        idx = int((self.t * 2.8 + seed) % len(palette))
        return palette[idx]

    def _spawn_confetti(self, cx, cy, count=26):
        palettes = {
            "kawaii": [
                c(255, 179, 198),
                c(255, 214, 165),
                c(189, 224, 254),
                c(212, 189, 255),
                c(255, 240, 150),
            ],
            "pixel": [
                c(255, 82, 82),
                c(255, 215, 64),
                c(64, 210, 255),
                c(110, 235, 131),
                c(255, 128, 213),
            ],
            "classic": [
                c(239, 68, 68),
                c(251, 191, 36),
                c(255, 248, 220),
                c(34, 197, 94),
                c(245, 158, 11),
            ],
            "diorama": [
                c(239, 68, 68),
                c(255, 255, 255),
                c(147, 197, 253),
                c(251, 191, 36),
                c(52, 211, 153),
            ],
            "modern": [
                c(186, 230, 253),
                c(245, 222, 158),
                c(255, 255, 255),
                c(125, 211, 252),
                c(216, 180, 254),
            ],
        }
        cols = palettes.get(self.theme, palettes["classic"])
        for _ in range(count):
            ang = random.uniform(-math.pi * 0.92, -math.pi * 0.08)
            spd = random.uniform(2.2, 6.2)
            self.confetti.append(
                {
                    "x": cx + random.uniform(-8, 8),
                    "y": cy + random.uniform(-6, 4),
                    "vx": math.cos(ang) * spd + random.uniform(-1.0, 1.0),
                    "vy": math.sin(ang) * spd - random.uniform(0.5, 2.0),
                    "size": random.uniform(3.2, 5.8),
                    "rot": random.uniform(0, 360),
                    "vrot": random.uniform(-12, 12),
                    "color": random.choice(cols),
                    "life": 1.0,
                    "decay": random.uniform(0.014, 0.026),
                    "square": self.theme == "pixel" or random.random() < 0.65,
                }
            )

    def _trigger_gift_wish(self, cx=160, cy=272):
        self.msg_idx = (self.msg_idx + 1) % len(MESSAGES)
        self.msg_text = MESSAGES[self.msg_idx]
        self.msg_timer = self.msg_duration
        self._spawn_confetti(cx, cy, count=28)

    def _cycle_theme(self):
        ids = [k for k, _ in THEMES]
        nxt = ids[(ids.index(self.theme) + 1) % len(ids)]
        self.set_theme(nxt)

    def set_theme(self, theme_id):
        self.theme = theme_id
        self._spawn_confetti(160, 175, count=22)
        self._persist()
        self._rebuild_tray_menu()
        self.update()

    def set_scale(self, s):
        center_x = self.x() + self.width() / 2
        bottom_y = self.y() + self.height()
        self.scale_factor = float(s)
        self._apply_size()
        self.move(int(center_x - self.width() / 2), int(bottom_y - self.height()))
        self._persist()
        self._rebuild_tray_menu()
        self.update()

    def set_light_mode(self, mode):
        self.light_mode = mode
        self._persist()
        self._rebuild_tray_menu()
        self.update()

    def toggle_snow(self, checked):
        self.show_snow = bool(checked)
        self._persist()
        self._rebuild_tray_menu()
        self.update()

    def toggle_countdown(self, checked):
        self.show_countdown = bool(checked)
        self._persist()
        self._rebuild_tray_menu()
        self.update()

    def toggle_on_top(self, checked):
        self.on_top = bool(checked)
        self._apply_window_flags(initial=False)
        self._persist()
        self._rebuild_tray_menu()

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.show()
            self.raise_()
            self._cycle_theme()

    def _build_menu(self, parent=None):
        menu = QMenu(parent)
        menu.setStyleSheet(
            """
            QMenu {
                background-color: #1f2430;
                color: #f3f4f6;
                border: 1px solid #3c465a;
                border-radius: 8px;
                padding: 6px;
                font-family: "Segoe UI", sans-serif;
                font-size: 9.5pt;
            }
            QMenu::item {
                padding: 6px 22px 6px 14px;
                border-radius: 5px;
            }
            QMenu::item:selected {
                background-color: #355070;
            }
            QMenu::separator {
                height: 1px;
                background: #333c4d;
                margin: 4px 8px;
            }
            """
        )

        # Themes submenu
        t_menu = menu.addMenu("🎨 Tema Seç")
        t_group = QActionGroup(t_menu)
        t_group.setExclusive(True)
        for tid, label in THEMES:
            act = QAction(label, t_menu, checkable=True)
            act.setChecked(self.theme == tid)
            act.triggered.connect(lambda checked=False, k=tid: self.set_theme(k))
            t_group.addAction(act)
            t_menu.addAction(act)

        nxt_act = QAction("🔀 Sonraki Tema (Çift Tık)", menu)
        nxt_act.triggered.connect(self._cycle_theme)
        menu.addAction(nxt_act)

        wish_act = QAction("🎁 Hediye Aç / Dilek Al", menu)
        wish_act.triggered.connect(lambda: self._trigger_gift_wish(160, 270))
        menu.addAction(wish_act)

        menu.addSeparator()

        # Light modes submenu
        l_menu = menu.addMenu("✨ Işık Modu")
        l_group = QActionGroup(l_menu)
        l_group.setExclusive(True)
        for lid, label in LIGHT_MODES:
            act = QAction(label, l_menu, checkable=True)
            act.setChecked(self.light_mode == lid)
            act.triggered.connect(lambda checked=False, k=lid: self.set_light_mode(k))
            l_group.addAction(act)
            l_menu.addAction(act)

        # Size submenu
        s_menu = menu.addMenu("📏 Boyut")
        s_group = QActionGroup(s_menu)
        s_group.setExclusive(True)
        for label, val in SIZES:
            act = QAction(label, s_menu, checkable=True)
            act.setChecked(abs(self.scale_factor - val) < 0.05)
            act.triggered.connect(lambda checked=False, v=val: self.set_scale(v))
            s_group.addAction(act)
            s_menu.addAction(act)

        menu.addSeparator()

        snow_act = QAction("❄️ Kar Yağışı", menu, checkable=True)
        snow_act.setChecked(self.show_snow)
        snow_act.triggered.connect(self.toggle_snow)
        menu.addAction(snow_act)

        cd_act = QAction("⏰ 2027 Geri Sayım", menu, checkable=True)
        cd_act.setChecked(self.show_countdown)
        cd_act.triggered.connect(self.toggle_countdown)
        menu.addAction(cd_act)

        top_act = QAction("📌 Her Zaman Üstte", menu, checkable=True)
        top_act.setChecked(self.on_top)
        top_act.triggered.connect(self.toggle_on_top)
        menu.addAction(top_act)

        menu.addSeparator()

        quit_act = QAction("❌ Kapat", menu)
        quit_act.triggered.connect(QApplication.quit)
        menu.addAction(quit_act)

        return menu

    def _rebuild_tray_menu(self):
        if self.tray is not None:
            self.tray.setContextMenu(self._build_menu())

    def _tick(self):
        dt = 0.033
        self.t += dt

        if self.msg_timer > 0:
            self.msg_timer = max(0.0, self.msg_timer - dt)

        # Update snowflakes
        if self.show_snow:
            for f in self.snowflakes:
                f["y"] += f["vy"]
                f["x"] += math.sin(self.t * f["sway"] + f["phase"]) * 0.42
                if f["y"] > 330:
                    f["y"] = random.uniform(4, 24)
                    f["x"] = random.uniform(22, BASE_W - 22)

        # Update confetti
        alive = []
        for p in self.confetti:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vy"] += 0.16
            p["vx"] *= 0.985
            p["rot"] += p["vrot"]
            p["life"] -= p["decay"]
            if p["life"] > 0:
                alive.append(p)
        self.confetti = alive

        # Midnight celebration check
        now = datetime.now()
        if (
            now.year == 2027
            and now.month == 1
            and now.day == 1
            and now.hour == 0
            and now.minute < 5
            and not self.celebrated_new_year
        ):
            self.celebrated_new_year = True
            self.msg_text = "🎉 Mutlu Yıllar 2027! 🎉"
            self.msg_timer = 8.0
            self._spawn_confetti(160, 140, count=50)

        self.update()

    # ---------- Mouse events ----------
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_offset = event.globalPos() - self.pos()
            self.press_global = event.globalPos()
            self.drag_moved = False
            self.setCursor(Qt.ClosedHandCursor)
            event.accept()

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None and (event.buttons() & Qt.LeftButton):
            delta = event.globalPos() - self.press_global
            if delta.manhattanLength() > 5:
                self.drag_moved = True
            self.move(event.globalPos() - self.drag_offset)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.setCursor(Qt.OpenHandCursor)
            if self.drag_moved:
                self._persist()
            else:
                lx = event.pos().x() / self.scale_factor
                ly = event.pos().y() / self.scale_factor
                for rect in self.gift_hitboxes:
                    if rect.contains(QPointF(lx, ly)):
                        self._trigger_gift_wish(rect.center().x(), rect.top())
                        break
            self.drag_offset = None
            self.press_global = None
            event.accept()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._cycle_theme()
            event.accept()

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta > 0:
            new_s = min(1.65, self.scale_factor + 0.08)
        else:
            new_s = max(0.62, self.scale_factor - 0.08)
        self.set_scale(round(new_s, 2))
        event.accept()

    def contextMenuEvent(self, event):
        menu = self._build_menu(self)
        menu.exec_(event.globalPos())

    # ---------- Shared drawing helpers ----------
    def _draw_glow(self, p, cx, cy, radius, col, alpha=120):
        grad = QRadialGradient(QPointF(cx, cy), radius)
        grad.setColorAt(0.0, c(col.red(), col.green(), col.blue(), alpha))
        grad.setColorAt(0.45, c(col.red(), col.green(), col.blue(), alpha * 0.35))
        grad.setColorAt(1.0, c(col.red(), col.green(), col.blue(), 0))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(grad))
        p.drawEllipse(QPointF(cx, cy), radius, radius)

    def _draw_gift_box(self, p, x, y, w, h, box_col, ribbon_col, soft=False, outline=None):
        p.setPen(QPen(outline, 1.2) if outline else Qt.NoPen)
        r = 5.0 if soft else 2.2
        # Main box
        grad = QLinearGradient(x, y, x, y + h)
        grad.setColorAt(0.0, box_col.lighter(112))
        grad.setColorAt(1.0, box_col.darker(110))
        p.setBrush(QBrush(grad))
        p.drawRoundedRect(QRectF(x, y + 6, w, h - 6), r, r)

        # Lid
        lid_h = 8.5 if soft else 7.5
        p.setBrush(box_col.lighter(118))
        p.drawRoundedRect(QRectF(x - 2, y, w + 4, lid_h), r * 0.85, r * 0.85)

        # Lid shadow
        p.setPen(Qt.NoPen)
        p.setBrush(c(0, 0, 0, 32))
        p.drawRect(QRectF(x, y + lid_h, w, 2.2))

        # Ribbon vertical + horizontal
        rw = max(4.5, w * 0.17)
        p.setBrush(ribbon_col)
        p.drawRect(QRectF(x + (w - rw) / 2, y, rw, h))
        p.drawRect(QRectF(x, y + lid_h + (h - lid_h - rw) / 2 - 1, w, rw * 0.82))

        # Bow loops
        bx = x + w / 2
        by = y + 1.0
        p.setBrush(ribbon_col.lighter(110))
        p.drawEllipse(QRectF(bx - 10, by - 7.5, 10.5, 7.5))
        p.drawEllipse(QRectF(bx - 0.5, by - 7.5, 10.5, 7.5))
        p.setBrush(ribbon_col.darker(108))
        p.drawEllipse(QRectF(bx - 3.0, by - 3.5, 6.0, 5.5))

    def _draw_light_bulb(self, p, x, y, r, col, seed):
        lv = self._light_val(seed)
        draw_col = self._party_color(col, seed)
        self._draw_glow(p, x, y, r * 3.6, draw_col, int(135 * lv))
        p.setPen(Qt.NoPen)
        p.setBrush(c(draw_col.red(), draw_col.green(), draw_col.blue(), int(145 + 110 * lv)))
        p.drawEllipse(QPointF(x, y), r, r)
        p.setBrush(c(255, 255, 255, int(170 * lv)))
        p.drawEllipse(QPointF(x - r * 0.25, y - r * 0.28), r * 0.42, r * 0.42)

    # ---------- Theme 1: Pastel & Kawaii ----------
    def _draw_kawaii(self, p):
        # Soft ground shadow + snowy cushion
        p.setPen(Qt.NoPen)
        p.setBrush(c(90, 110, 130, 42))
        p.drawEllipse(QRectF(56, 294, 208, 34))
        snow_grad = QLinearGradient(160, 276, 160, 322)
        snow_grad.setColorAt(0.0, c(255, 252, 253))
        snow_grad.setColorAt(1.0, c(232, 240, 250))
        p.setBrush(QBrush(snow_grad))
        p.drawEllipse(QRectF(62, 282, 196, 38))

        # Cute rounded trunk
        p.setBrush(c(196, 154, 128))
        p.drawRoundedRect(QRectF(144, 246, 32, 46), 9, 9)
        p.setBrush(c(214, 174, 148))
        p.drawRoundedRect(QRectF(148, 250, 9, 34), 4, 4)

        # Gentle scalloped pastel sage tiers
        tiers = [
            (256, 90, 112, c(154, 212, 184), c(122, 189, 158)),
            (204, 72, 92, c(169, 222, 196), c(135, 199, 169)),
            (152, 54, 78, c(186, 232, 209), c(149, 210, 182)),
        ]
        for base_y, half_w, height, top_c, bot_c in tiers:
            top_y = base_y - height
            path = QPainterPath()
            path.moveTo(160, top_y)
            path.cubicTo(160 - half_w * 0.45, top_y + height * 0.25, 160 - half_w * 1.04, base_y - 24, 160 - half_w, base_y - 8)
            # Soft scalloped bottom edge
            segs = 4
            for i in range(segs):
                x0 = (160 - half_w) + (2 * half_w) * i / segs
                x1 = (160 - half_w) + (2 * half_w) * (i + 1) / segs
                xm = (x0 + x1) / 2
                path.quadTo(xm, base_y + 13, x1, base_y - 6)
            path.cubicTo(160 + half_w * 1.04, base_y - 24, 160 + half_w * 0.45, top_y + height * 0.25, 160, top_y)
            path.closeSubpath()

            grad = QLinearGradient(160, top_y, 160, base_y + 8)
            grad.setColorAt(0.0, top_c)
            grad.setColorAt(1.0, bot_c)
            p.setBrush(QBrush(grad))
            p.setPen(QPen(c(255, 255, 255, 150), 1.6))
            p.drawPath(path)

        # Pearl garlands
        p.setPen(Qt.NoPen)
        for gy, gw, sag in [(136, 36, 12), (186, 54, 15), (236, 72, 18)]:
            for i in range(9):
                u = i / 8.0
                px = (160 - gw) + 2 * gw * u
                py = gy + math.sin(u * math.pi) * sag
                p.setBrush(c(255, 250, 240, 235))
                p.drawEllipse(QPointF(px, py), 3.0, 3.0)

        # Pastel baubles + gentle lights
        baubles = [
            (142, 114, 7.0, c(255, 179, 198)),
            (180, 122, 6.5, c(255, 224, 158)),
            (126, 168, 7.5, c(186, 225, 255)),
            (162, 162, 7.0, c(219, 192, 255)),
            (196, 174, 7.5, c(255, 193, 166)),
            (108, 224, 8.0, c(255, 179, 198)),
            (142, 214, 7.5, c(255, 236, 168)),
            (178, 222, 8.0, c(186, 225, 255)),
            (214, 228, 7.5, c(219, 192, 255)),
        ]
        for bx, by, br, bc in baubles:
            p.setPen(Qt.NoPen)
            p.setBrush(bc)
            p.drawEllipse(QPointF(bx, by), br, br)
            p.setBrush(c(255, 255, 255, 160))
            p.drawEllipse(QPointF(bx - br * 0.3, by - br * 0.3), br * 0.32, br * 0.32)

        # Pastel fairy lights
        lights = [
            (160, 96, c(255, 241, 170)),
            (132, 146, c(255, 196, 220)),
            (188, 148, c(186, 236, 255)),
            (114, 198, c(255, 238, 178)),
            (162, 196, c(228, 201, 255)),
            (208, 200, c(255, 205, 178)),
            (126, 246, c(255, 204, 220)),
            (194, 246, c(195, 245, 220)),
        ]
        for i, (lx, ly, lc) in enumerate(lights):
            self._draw_light_bulb(p, lx, ly, 3.6, lc, i)

        # Kawaii cute smiling plump star on top
        lv = self._light_val(9.0)
        self._draw_glow(p, 160, 62, 34, c(255, 230, 140), int(125 * lv))
        star = star_polygon(160, 62, 24, 13.5)
        p.setPen(QPen(c(245, 190, 96), 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        sgrad = QRadialGradient(QPointF(156, 56), 24)
        sgrad.setColorAt(0.0, c(255, 248, 196))
        sgrad.setColorAt(1.0, c(255, 214, 112))
        p.setBrush(QBrush(sgrad))
        p.drawPolygon(star)

        # Tiny rosy cheeks, eyes & smile
        p.setPen(Qt.NoPen)
        p.setBrush(c(255, 152, 174, 180))
        p.drawEllipse(QPointF(150.5, 65.5), 3.3, 2.0)
        p.drawEllipse(QPointF(169.5, 65.5), 3.3, 2.0)
        p.setBrush(c(104, 72, 62))
        p.drawEllipse(QPointF(153.5, 61.5), 2.0, 2.2)
        p.drawEllipse(QPointF(166.5, 61.5), 2.0, 2.2)
        p.setBrush(c(255, 255, 255))
        p.drawEllipse(QPointF(152.9, 60.8), 0.75, 0.75)
        p.drawEllipse(QPointF(165.9, 60.8), 0.75, 0.75)
        p.setPen(QPen(c(104, 72, 62), 1.5, Qt.SolidLine, Qt.RoundCap))
        p.setBrush(Qt.NoBrush)
        smile = QPainterPath()
        smile.moveTo(156.5, 66.0)
        smile.quadTo(160, 69.2, 163.5, 66.0)
        p.drawPath(smile)

        # Cute pink ribbon bow on upper tree
        p.setPen(Qt.NoPen)
        p.setBrush(c(255, 168, 196))
        p.drawEllipse(QRectF(148, 86, 12, 9))
        p.drawEllipse(QRectF(160, 86, 12, 9))
        p.setBrush(c(246, 134, 172))
        p.drawEllipse(QRectF(156, 87, 8, 7.5))

        # Matte pastel plump gifts
        gifts = [
            (78, 272, 46, 36, c(255, 184, 204), c(255, 248, 250)),
            (130, 278, 42, 34, c(255, 224, 168), c(255, 152, 178)),
            (178, 266, 54, 46, c(186, 222, 255), c(255, 245, 210)),
            (220, 282, 32, 30, c(222, 196, 255), c(255, 248, 250)),
        ]
        self.gift_hitboxes = []
        for gx, gy, gw, gh, bc, rc in gifts:
            self._draw_gift_box(p, gx, gy, gw, gh, bc, rc, soft=True, outline=c(255, 255, 255, 140))
            self.gift_hitboxes.append(QRectF(gx - 2, gy - 8, gw + 4, gh + 8))

    # ---------- Theme 2: Cozy Pixel Art ----------
    def _draw_pixel(self, p):
        px = 6
        ox = 160
        # Soft glow behind pixel star (smooth before pixel pass)
        lv = self._light_val(4.0)
        self._draw_glow(p, 160, 56, 34, c(255, 220, 80), int(120 * lv))

        p.setRenderHint(QPainter.Antialiasing, False)
        p.setPen(Qt.NoPen)

        def block(gx, gy, col, w=1, h=1):
            p.setBrush(col)
            p.drawRect(QRectF(ox + gx * px, gy * px, w * px, h * px))

        # Ground snow platform
        block(-17, 50, c(220, 232, 246), 34, 2)
        block(-14, 52, c(186, 206, 228), 28, 1)
        block(-15, 49, c(245, 250, 255), 30, 1)

        # Trunk
        block(-2, 42, c(110, 68, 42), 4, 7)
        block(-1, 42, c(140, 92, 58), 2, 7)

        # Blocky pine tree rows: (gy, half_width)
        rows = [
            (13, 1),
            (14, 2),
            (15, 3),
            (16, 4),
            (17, 5),
            (18, 3),
            (19, 4),
            (20, 5),
            (21, 7),
            (22, 8),
            (23, 9),
            (24, 6),
            (25, 7),
            (26, 8),
            (27, 10),
            (28, 11),
            (29, 12),
            (30, 8),
            (31, 9),
            (32, 11),
            (33, 12),
            (34, 14),
            (35, 15),
            (36, 13),
            (37, 14),
            (38, 15),
            (39, 16),
            (40, 15),
            (41, 13),
        ]
        for gy, hw in rows:
            for gx in range(-hw, hw + 1):
                if gx == -hw or gx == hw or gy == 41:
                    col = c(24, 88, 56)
                elif (gx + gy * 3) % 5 == 0:
                    col = c(58, 162, 96)
                elif gx < 0:
                    col = c(44, 136, 80)
                else:
                    col = c(34, 114, 68)
                block(gx, gy, col)

        # Snow edge pixels
        snow_pts = [
            (-5, 17), (5, 17), (-9, 23), (9, 23), (-8, 22), (8, 22),
            (-12, 29), (12, 29), (-15, 35), (15, 35), (-16, 39), (16, 39),
        ]
        for gx, gy in snow_pts:
            block(gx, gy, c(240, 248, 255))

        # Pixel garlands (diagonal bands)
        garland_pts = [
            (-3, 19), (-1, 20), (1, 20), (3, 19),
            (-7, 26), (-4, 27), (-1, 27), (2, 27), (5, 26), (8, 25),
            (-10, 33), (-6, 34), (-2, 34), (2, 34), (6, 33), (10, 32),
        ]
        for gx, gy in garland_pts:
            block(gx, gy, c(255, 214, 92))

        # Pixel star
        star_c = c(255, 232, 82) if lv > 0.55 else c(255, 206, 56)
        block(0, 7, star_c, 1, 6)
        block(-2, 9, star_c, 5, 2)
        block(-1, 8, c(255, 250, 178), 3, 4)
        block(-3, 10, star_c, 1, 1)
        block(3, 10, star_c, 1, 1)

        # Blinking pixel lights & ornaments
        px_lights = [
            (-2, 16, c(255, 76, 76)),
            (2, 16, c(80, 216, 255)),
            (-4, 21, c(255, 228, 76)),
            (1, 22, c(255, 118, 202)),
            (6, 21, c(255, 76, 76)),
            (-7, 28, c(80, 216, 255)),
            (-2, 29, c(255, 76, 76)),
            (4, 28, c(255, 228, 76)),
            (9, 28, c(255, 118, 202)),
            (-11, 36, c(255, 228, 76)),
            (-5, 37, c(80, 216, 255)),
            (0, 36, c(255, 76, 76)),
            (5, 37, c(255, 228, 76)),
            (11, 36, c(255, 118, 202)),
            (-14, 39, c(255, 76, 76)),
            (13, 39, c(80, 216, 255)),
        ]
        for i, (gx, gy, col) in enumerate(px_lights):
            v = self._light_val(i * 1.1)
            dc = self._party_color(col, i)
            if v > 0.58:
                block(gx, gy, dc.lighter(135))
            else:
                block(gx, gy, dc.darker(145))

        # Pixel gifts
        def px_gift(gx, gy, gw, gh, bc, rc):
            block(gx, gy, bc, gw, gh)
            block(gx - 0.5, gy, bc.lighter(120), gw + 1, 1)
            block(gx + gw // 2, gy, rc, 1, gh)
            block(gx, gy + gh // 2, rc, gw, 1)
            block(gx + gw // 2 - 1, gy - 1, rc.lighter(115), 1, 1)
            block(gx + gw // 2 + 1, gy - 1, rc.lighter(115), 1, 1)

        px_gift(-14, 44, 6, 5, c(229, 57, 53), c(255, 224, 92))
        px_gift(-7, 45, 5, 4, c(41, 182, 246), c(255, 248, 255))
        px_gift(0, 43, 6, 6, c(255, 183, 77), c(229, 57, 53))

        # Cute sleeping orange pixel cat on the right!
        cat_x = 8
        cat_y = 45
        block(cat_x, cat_y + 1, c(242, 146, 62), 6, 3)  # body
        block(cat_x + 1, cat_y, c(242, 146, 62), 4, 1)
        block(cat_x + 2, cat_y + 1, c(196, 98, 36), 1, 2)  # stripe
        block(cat_x + 4, cat_y + 1, c(196, 98, 36), 1, 2)  # stripe
        block(cat_x + 5, cat_y + 3, c(242, 146, 62), 2, 1)  # tail
        block(cat_x + 6, cat_y + 2, c(242, 146, 62), 1, 1)
        # Head
        block(cat_x - 2, cat_y + 1, c(248, 162, 78), 3, 3)
        block(cat_x - 2, cat_y, c(248, 162, 78), 1, 1)  # ear L
        block(cat_x, cat_y, c(248, 162, 78), 1, 1)  # ear R
        block(cat_x - 1, cat_y + 2, c(82, 48, 34), 1, 1)  # closed eye
        block(cat_x - 2, cat_y + 3, c(255, 210, 200), 1, 1)  # nose/cheek

        # Floating animated pixel Zzz
        p.setRenderHint(QPainter.Antialiasing, True)
        z_shift = (self.t * 14) % 18
        p.setFont(QFont("Courier New", 8, QFont.Bold))
        z_alpha = int(230 * (1.0 - z_shift / 18.0))
        p.setPen(c(255, 244, 196, z_alpha))
        p.drawText(QPointF(ox + (cat_x - 2) * px + z_shift * 0.4, (cat_y - 1) * px - z_shift), "z")
        p.setFont(QFont("Courier New", 10, QFont.Bold))
        z2_shift = ((self.t + 0.65) * 14) % 18
        z2_alpha = int(230 * (1.0 - z2_shift / 18.0))
        p.setPen(c(255, 244, 196, z2_alpha))
        p.drawText(QPointF(ox + (cat_x) * px + z2_shift * 0.5, (cat_y - 3) * px - z2_shift), "Z")

        self.gift_hitboxes = [
            QRectF(ox - 14 * px, 43 * px, 6 * px, 6 * px),
            QRectF(ox - 7 * px, 44 * px, 5 * px, 5 * px),
            QRectF(ox + 0 * px, 42 * px, 6 * px, 7 * px),
        ]

    # ---------- Theme 3: Klasik Sıcak & Işıl Işıl ----------
    def _draw_classic(self, p):
        # Soft warm ambient tree glow
        self._draw_glow(p, 160, 185, 130, c(255, 205, 105), 42)

        # Ground shadow & snowy base
        p.setPen(Qt.NoPen)
        p.setBrush(c(0, 0, 0, 62))
        p.drawEllipse(QRectF(56, 294, 208, 32))

        # Trunk
        t_grad = QLinearGradient(144, 250, 176, 250)
        t_grad.setColorAt(0.0, c(88, 52, 32))
        t_grad.setColorAt(0.5, c(128, 78, 48))
        t_grad.setColorAt(1.0, c(74, 42, 26))
        p.setBrush(QBrush(t_grad))
        p.drawRoundedRect(QRectF(144, 246, 32, 54), 5, 5)

        # Layered organic pine tiers with frosted snow tips
        tiers = [
            (262, 100, 106, c(32, 114, 68), c(12, 62, 38)),
            (218, 84, 96, c(38, 128, 76), c(16, 74, 44)),
            (172, 66, 86, c(44, 142, 84), c(18, 82, 48)),
            (126, 46, 68, c(52, 156, 92), c(24, 96, 56)),
        ]
        for base_y, half_w, height, top_c, bot_c in tiers:
            top_y = base_y - height
            path = QPainterPath()
            path.moveTo(160, top_y)
            path.quadTo(160 - half_w * 0.65, top_y + height * 0.58, 160 - half_w, base_y - 10)
            segs = 5
            for i in range(segs):
                x0 = (160 - half_w) + (2 * half_w) * i / segs
                x1 = (160 - half_w) + (2 * half_w) * (i + 1) / segs
                xm = (x0 + x1) / 2
                path.quadTo(xm, base_y + 11, x1, base_y - 8)
            path.quadTo(160 + half_w * 0.65, top_y + height * 0.58, 160, top_y)
            path.closeSubpath()

            grad = QLinearGradient(160, top_y, 160, base_y + 10)
            grad.setColorAt(0.0, top_c)
            grad.setColorAt(1.0, bot_c)
            p.setBrush(QBrush(grad))
            p.setPen(QPen(c(12, 52, 32, 160), 1.0))
            p.drawPath(path)

            # Soft frosted snow on lower branch tips
            p.setPen(Qt.NoPen)
            p.setBrush(c(242, 248, 255, 195))
            p.drawEllipse(QRectF(160 - half_w - 2, base_y - 14, 16, 7))
            p.drawEllipse(QRectF(160 + half_w - 14, base_y - 14, 16, 7))

        # Sweeping golden fairy-light garlands
        garlands = [
            (112, 34, 14),
            (158, 54, 18),
            (204, 72, 20),
            (244, 86, 20),
        ]
        p.setPen(QPen(c(248, 212, 128, 190), 1.6))
        p.setBrush(Qt.NoBrush)
        for gy, gw, sag in garlands:
            gp = QPainterPath()
            gp.moveTo(160 - gw, gy)
            gp.quadTo(160, gy + sag, 160 + gw, gy)
            p.drawPath(gp)

        # Glowing warm bulbs along garlands
        warm_cols = [c(255, 224, 120), c(255, 186, 86), c(255, 246, 202), c(255, 128, 108)]
        seed = 0
        for gy, gw, sag in garlands:
            cnt = 5 if gw < 60 else 7
            for i in range(cnt):
                u = (i + 0.5) / cnt
                lx = (160 - gw) + 2 * gw * u
                ly = gy + math.sin(u * math.pi) * sag * 0.5 + 1.5
                self._draw_light_bulb(p, lx, ly, 3.3, warm_cols[seed % len(warm_cols)], seed)
                seed += 1

        # Glossy red & gold baubles
        baubles = [
            (142, 98, 6.2, c(220, 48, 54)),
            (178, 106, 6.0, c(246, 194, 62)),
            (130, 148, 7.0, c(246, 194, 62)),
            (166, 142, 6.8, c(220, 48, 54)),
            (194, 152, 6.4, c(220, 48, 54)),
            (116, 198, 7.4, c(220, 48, 54)),
            (152, 188, 7.2, c(246, 194, 62)),
            (188, 198, 7.2, c(220, 48, 54)),
            (102, 242, 7.8, c(246, 194, 62)),
            (140, 232, 7.6, c(220, 48, 54)),
            (176, 238, 7.6, c(246, 194, 62)),
            (218, 244, 7.4, c(220, 48, 54)),
        ]
        for bx, by, br, bc in baubles:
            grad = QRadialGradient(QPointF(bx - br * 0.3, by - br * 0.3), br * 1.2)
            grad.setColorAt(0.0, bc.lighter(145))
            grad.setColorAt(1.0, bc.darker(125))
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(grad))
            p.drawEllipse(QPointF(bx, by), br, br)
            p.setBrush(c(255, 255, 255, 190))
            p.drawEllipse(QPointF(bx - br * 0.32, by - br * 0.32), br * 0.28, br * 0.28)

        # Tiny candy canes
        for cx, cy, flip in [(136, 174, 1), (196, 224, -1)]:
            p.save()
            p.translate(cx, cy)
            p.scale(flip, 1)
            p.rotate(18)
            cp = QPainterPath()
            cp.moveTo(0, 14)
            cp.lineTo(0, 2)
            cp.arcTo(QRectF(0, -6, 9, 9), 180, -180)
            p.setPen(QPen(c(255, 250, 250), 4.0, Qt.SolidLine, Qt.RoundCap))
            p.setBrush(Qt.NoBrush)
            p.drawPath(cp)
            p.setPen(QPen(c(220, 42, 46), 4.0, Qt.DashLine, Qt.RoundCap))
            p.drawPath(cp)
            p.restore()

        # Classic glowing gold star on top
        lv = self._light_val(12.0)
        self._draw_glow(p, 160, 56, 38, c(255, 218, 86), int(155 * lv))
        sgrad = QRadialGradient(QPointF(158, 52), 24)
        sgrad.setColorAt(0.0, c(255, 252, 210))
        sgrad.setColorAt(0.6, c(255, 206, 62))
        sgrad.setColorAt(1.0, c(218, 146, 24))
        p.setPen(QPen(c(255, 246, 198), 1.0))
        p.setBrush(QBrush(sgrad))
        p.drawPolygon(star_polygon(160, 56, 24, 10.5))

        # Shiny classic wrapped gifts
        gifts = [
            (72, 270, 50, 38, c(206, 40, 46), c(250, 204, 72)),
            (126, 280, 42, 32, c(24, 118, 72), c(232, 68, 72)),
            (172, 268, 56, 44, c(236, 184, 56), c(196, 34, 42)),
            (222, 284, 34, 28, c(192, 36, 52), c(255, 244, 212)),
        ]
        self.gift_hitboxes = []
        for gx, gy, gw, gh, bc, rc in gifts:
            self._draw_gift_box(p, gx, gy, gw, gh, bc, rc, soft=False)
            self.gift_hitboxes.append(QRectF(gx - 2, gy - 8, gw + 4, gh + 8))

    # ---------- Theme 4: Mini Kış Dioraması ----------
    def _draw_diorama(self, p):
        # Drop shadow under wooden base
        p.setPen(Qt.NoPen)
        p.setBrush(c(0, 0, 0, 58))
        p.drawEllipse(QRectF(42, 300, 236, 34))

        # Warm wooden diorama base slice
        wood_grad = QLinearGradient(44, 294, 276, 322)
        wood_grad.setColorAt(0.0, c(120, 74, 44))
        wood_grad.setColorAt(0.5, c(158, 102, 62))
        wood_grad.setColorAt(1.0, c(102, 60, 34))
        p.setBrush(QBrush(wood_grad))
        p.drawRoundedRect(QRectF(46, 292, 228, 30), 14, 14)

        # Fluffy snow mound covering the wood slice
        mound_grad = QLinearGradient(160, 260, 160, 308)
        mound_grad.setColorAt(0.0, c(255, 255, 255))
        mound_grad.setColorAt(1.0, c(212, 228, 246))
        p.setBrush(QBrush(mound_grad))
        p.drawEllipse(QRectF(42, 266, 236, 46))

        # Tree slightly centered at x=162
        p.setBrush(c(112, 72, 46))
        p.drawRoundedRect(QRectF(149, 240, 26, 42), 5, 5)

        # Heavily snow-dusted winter pine tiers
        tiers = [
            (250, 82, 92, c(42, 114, 96), c(20, 68, 58)),
            (208, 68, 82, c(50, 128, 106), c(26, 78, 66)),
            (166, 52, 74, c(58, 142, 118), c(32, 90, 76)),
            (124, 38, 62, c(68, 156, 130), c(38, 102, 86)),
        ]
        for base_y, half_w, height, top_c, bot_c in tiers:
            top_y = base_y - height
            path = QPainterPath()
            path.moveTo(162, top_y)
            path.lineTo(162 - half_w, base_y - 6)
            path.quadTo(162, base_y + 12, 162 + half_w, base_y - 6)
            path.closeSubpath()
            grad = QLinearGradient(162, top_y, 162, base_y + 8)
            grad.setColorAt(0.0, top_c)
            grad.setColorAt(1.0, bot_c)
            p.setBrush(QBrush(grad))
            p.drawPath(path)

            # Thick snowy cap across tier edge
            sp = QPainterPath()
            sp.moveTo(162 - half_w - 2, base_y - 5)
            sp.quadTo(162 - half_w * 0.5, base_y + 6, 162, base_y + 2)
            sp.quadTo(162 + half_w * 0.5, base_y + 9, 162 + half_w + 2, base_y - 5)
            sp.quadTo(162, base_y - 14, 162 - half_w - 2, base_y - 5)
            p.setBrush(c(246, 251, 255, 225))
            p.drawPath(sp)

        # Gentle ice-white & warm lights
        d_lights = [
            (162, 96, c(255, 232, 150)),
            (142, 140, c(174, 228, 255)),
            (182, 146, c(255, 232, 150)),
            (126, 188, c(255, 198, 178)),
            (164, 182, c(255, 238, 172)),
            (198, 192, c(174, 228, 255)),
            (116, 228, c(255, 232, 150)),
            (158, 224, c(255, 164, 154)),
            (208, 232, c(255, 238, 172)),
        ]
        for i, (lx, ly, lc) in enumerate(d_lights):
            self._draw_light_bulb(p, lx, ly, 3.3, lc, i)

        # Soft snow-star on top
        lv = self._light_val(7.0)
        self._draw_glow(p, 162, 58, 30, c(255, 236, 160), int(130 * lv))
        p.setBrush(c(255, 234, 132))
        p.setPen(QPen(c(255, 252, 230), 1.2))
        p.drawPolygon(star_polygon(162, 58, 19, 8.8))

        # Adorable snowman on the left (x=78)
        sx = 78
        p.setPen(QPen(c(200, 218, 238), 1.0))
        p.setBrush(c(252, 254, 255))
        p.drawEllipse(QPointF(sx, 274), 19, 17)
        p.drawEllipse(QPointF(sx, 248), 13.5, 12.5)
        # Coal buttons & eyes
        p.setPen(Qt.NoPen)
        p.setBrush(c(42, 48, 56))
        p.drawEllipse(QPointF(sx, 268), 2.0, 2.0)
        p.drawEllipse(QPointF(sx, 276), 2.0, 2.0)
        p.drawEllipse(QPointF(sx - 4.5, 245), 1.8, 1.8)
        p.drawEllipse(QPointF(sx + 4.5, 245), 1.8, 1.8)
        # Carrot nose
        p.setBrush(c(246, 128, 42))
        p.drawPolygon(QPolygonF([QPointF(sx, 248), QPointF(sx + 10, 250.5), QPointF(sx, 252.5)]))
        # Red scarf
        p.setBrush(c(222, 54, 58))
        p.drawRoundedRect(QRectF(sx - 12, 256, 24, 6), 3, 3)
        p.drawRoundedRect(QRectF(sx + 5, 259, 6, 15), 2.5, 2.5)
        # Top hat
        p.setBrush(c(42, 48, 58))
        p.drawRoundedRect(QRectF(sx - 14, 235, 28, 4.5), 2, 2)
        p.drawRoundedRect(QRectF(sx - 9, 221, 18, 16), 2, 2)
        p.setBrush(c(222, 54, 58))
        p.drawRect(QRectF(sx - 9, 231, 18, 3.5))

        # Cozy glowing mini lantern on the right (x=244)
        lx, ly = 242, 258
        lv_lan = 0.72 + 0.28 * math.sin(self.t * 3.1)
        self._draw_glow(p, lx, ly + 12, 34, c(255, 200, 90), int(140 * lv_lan))
        p.setPen(Qt.NoPen)
        p.setBrush(c(56, 60, 70))
        p.drawRoundedRect(QRectF(lx - 9, ly, 18, 4), 2, 2)
        p.drawRoundedRect(QRectF(lx - 8, ly + 22, 16, 4), 2, 2)
        p.drawPolygon(QPolygonF([QPointF(lx, ly - 8), QPointF(lx - 8, ly), QPointF(lx + 8, ly)]))
        p.setBrush(c(255, 226, 128, int(210 + 40 * lv_lan)))
        p.drawRoundedRect(QRectF(lx - 6.5, ly + 4, 13, 18), 2, 2)
        p.setBrush(c(255, 250, 214))
        p.drawEllipse(QPointF(lx, ly + 13), 3.2, 4.2)

        # Gifts nestled on the snowy mound
        gifts = [
            (108, 266, 38, 30, c(218, 62, 68), c(255, 234, 166)),
            (150, 272, 36, 28, c(74, 146, 218), c(255, 255, 255)),
            (190, 262, 40, 34, c(242, 188, 72), c(202, 52, 58)),
        ]
        self.gift_hitboxes = []
        for gx, gy, gw, gh, bc, rc in gifts:
            self._draw_gift_box(p, gx, gy, gw, gh, bc, rc, soft=True)
            self.gift_hitboxes.append(QRectF(gx - 2, gy - 8, gw + 4, gh + 8))

    # ---------- Theme 5: Modern Buz & Altın ----------
    def _draw_modern(self, p):
        # Soft luminous ambient frost glow
        self._draw_glow(p, 160, 178, 130, c(120, 200, 255), 38)

        # Sleek shadow ellipse
        p.setPen(Qt.NoPen)
        p.setBrush(c(20, 38, 68, 72))
        p.drawEllipse(QRectF(72, 296, 176, 22))

        # Geometric minimalist champagne-gold trunk
        p.setBrush(QBrush(QLinearGradient(152, 256, 168, 298)))
        p.setPen(QPen(c(242, 214, 142, 200), 1.4))
        p.setBrush(c(22, 36, 58, 180))
        p.drawRoundedRect(QRectF(152, 256, 16, 42), 3, 3)

        # Translucent frosty glass geometric cones
        tiers = [
            (256, 92, 114, 130),
            (204, 72, 102, 115),
            (152, 50, 86, 100),
        ]
        for base_y, half_w, height, alpha in tiers:
            top_y = base_y - height
            tri = QPolygonF([
                QPointF(160, top_y),
                QPointF(160 - half_w, base_y),
                QPointF(160 + half_w, base_y),
            ])
            grad = QLinearGradient(160 - half_w, top_y, 160 + half_w, base_y)
            grad.setColorAt(0.0, c(140, 214, 255, alpha))
            grad.setColorAt(0.5, c(28, 52, 88, alpha + 45))
            grad.setColorAt(1.0, c(242, 214, 142, alpha - 25))
            p.setBrush(QBrush(grad))
            p.setPen(QPen(c(196, 232, 255, 220), 1.8))
            p.drawPolygon(tri)

            # Diagonal geometric gold facet line
            p.setPen(QPen(c(245, 216, 142, 150), 1.2))
            p.drawLine(QPointF(160, top_y + 2), QPointF(160 + half_w * 0.28, base_y))

        # Delicate cascading champagne-gold arcs
        p.setBrush(Qt.NoBrush)
        for gy, gw, sag in [(126, 32, 14), (176, 56, 18), (226, 76, 22)]:
            p.setPen(QPen(c(245, 220, 146, 200), 1.5))
            gp = QPainterPath()
            gp.moveTo(160 - gw, gy)
            gp.quadTo(160, gy + sag, 160 + gw, gy)
            p.drawPath(gp)

        # Crisp diamond sparks & ice-blue/gold lights
        sparks = [
            (144, 114, c(186, 236, 255), 4.8),
            (178, 120, c(248, 222, 146), 4.5),
            (126, 168, c(248, 222, 146), 5.2),
            (164, 162, c(255, 255, 255), 4.8),
            (194, 174, c(186, 236, 255), 5.0),
            (108, 222, c(186, 236, 255), 5.6),
            (144, 216, c(248, 222, 146), 5.2),
            (178, 224, c(255, 255, 255), 5.4),
            (214, 228, c(248, 222, 146), 5.0),
        ]
        for i, (sx, sy, sc, sr) in enumerate(sparks):
            lv = self._light_val(i * 1.4)
            dc = self._party_color(sc, i)
            self._draw_glow(p, sx, sy, sr * 3.4, dc, int(130 * lv))
            p.setPen(Qt.NoPen)
            p.setBrush(c(dc.red(), dc.green(), dc.blue(), int(170 + 85 * lv)))
            p.drawPolygon(diamond_star_polygon(sx, sy, sr * (0.75 + 0.35 * lv), sr * 0.28))

        # Minimalist 4-point diamond star on top
        lv = self._light_val(10.0)
        self._draw_glow(p, 160, 56, 38, c(196, 234, 255), int(145 * lv))
        p.setPen(QPen(c(255, 255, 255, 220), 1.0))
        p.setBrush(c(248, 226, 158))
        p.drawPolygon(diamond_star_polygon(160, 56, 26, 7.2))
        p.setBrush(c(230, 246, 255))
        p.drawPolygon(diamond_star_polygon(160, 56, 14, 4.0))

        # Sleek dark-mode gift boxes with thin gold ribbons
        gifts = [
            (84, 272, 46, 34, c(26, 44, 78), c(244, 214, 134)),
            (136, 278, 42, 30, c(238, 244, 252), c(222, 186, 102)),
            (184, 268, 50, 40, c(116, 32, 56), c(244, 214, 134)),
        ]
        self.gift_hitboxes = []
        for gx, gy, gw, gh, bc, rc in gifts:
            self._draw_gift_box(p, gx, gy, gw, gh, bc, rc, soft=False, outline=c(244, 214, 134, 135))
            self.gift_hitboxes.append(QRectF(gx - 2, gy - 8, gw + 4, gh + 8))

    # ---------- Shared overlays ----------
    def _draw_snow(self, p):
        p.setPen(Qt.NoPen)
        for f in self.snowflakes:
            col = c(255, 255, 255, f["alpha"])
            if self.theme == "modern":
                col = c(210, 240, 255, f["alpha"])
            p.setBrush(col)
            if self.theme == "pixel":
                s = round(f["r"] * 1.45)
                p.drawRect(QRectF(f["x"], f["y"], s, s))
            else:
                p.drawEllipse(QPointF(f["x"], f["y"]), f["r"], f["r"])

    def _draw_confetti(self, p):
        p.setPen(Qt.NoPen)
        for pt in self.confetti:
            p.save()
            p.translate(pt["x"], pt["y"])
            p.rotate(pt["rot"])
            col = pt["color"]
            p.setBrush(c(col.red(), col.green(), col.blue(), int(255 * pt["life"])))
            s = pt["size"]
            if pt["square"]:
                p.drawRect(QRectF(-s / 2, -s / 2, s, s * 0.72))
            else:
                p.drawEllipse(QPointF(0, 0), s * 0.52, s * 0.52)
            p.restore()

    def _draw_countdown(self, p):
        now = datetime.now()
        if now.year == 2027 and now.month == 1 and now.day <= 7:
            text = "🎉 Mutlu Yıllar 2027! 🎉"
        else:
            target = datetime(now.year + 1, 1, 1, 0, 0, 0)
            diff = int((target - now).total_seconds())
            if diff <= 0:
                text = f"🎉 Mutlu Yıllar {now.year + 1}! 🎉"
            else:
                days = diff // 86400
                hours = (diff % 86400) // 3600
                mins = (diff % 3600) // 60
                secs = diff % 60
                if days > 0:
                    text = f"{now.year + 1}'e {days}g {hours:02d}:{mins:02d}:{secs:02d}"
                else:
                    text = f"{now.year + 1}'e  {hours:02d}:{mins:02d}:{secs:02d}"

        bg_map = {
            "kawaii": (c(255, 246, 250, 232), c(242, 186, 206, 220), c(116, 78, 92)),
            "pixel": (c(24, 30, 44, 228), c(255, 214, 92, 220), c(255, 244, 210)),
            "classic": (c(28, 36, 32, 225), c(246, 198, 90, 210), c(255, 244, 212)),
            "diorama": (c(36, 52, 68, 222), c(212, 232, 252, 210), c(248, 252, 255)),
            "modern": (c(18, 28, 48, 225), c(196, 226, 255, 195), c(242, 222, 166)),
        }
        bg, border, fg = bg_map.get(self.theme, bg_map["classic"])

        pill = QRectF(72, 336, 176, 28)
        p.setBrush(bg)
        p.setPen(QPen(border, 1.4))
        p.drawRoundedRect(pill, 14, 14)

        font_name = "Courier New" if self.theme == "pixel" else "Segoe UI"
        p.setFont(QFont(font_name, 9, QFont.Bold))
        p.setPen(fg)
        p.drawText(pill, Qt.AlignCenter, text)

    def _draw_message_bubble(self, p):
        if self.msg_timer <= 0 or not self.msg_text:
            return
        if self.msg_timer > self.msg_duration - 0.25:
            alpha_f = (self.msg_duration - self.msg_timer) / 0.25
        elif self.msg_timer < 0.7:
            alpha_f = self.msg_timer / 0.7
        else:
            alpha_f = 1.0
        alpha_f = max(0.0, min(1.0, alpha_f))

        bubble = QRectF(18, 6, 284, 38)
        p.setBrush(c(28, 32, 46, int(235 * alpha_f)))
        p.setPen(QPen(c(255, 222, 142, int(225 * alpha_f)), 1.5))
        p.drawRoundedRect(bubble, 12, 12)

        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(c(255, 248, 232, int(255 * alpha_f)))
        p.drawText(bubble.adjusted(8, 2, -8, -2), Qt.AlignCenter | Qt.TextWordWrap, self.msg_text)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.scale(self.scale_factor, self.scale_factor)

        if self.theme == "kawaii":
            self._draw_kawaii(p)
        elif self.theme == "pixel":
            self._draw_pixel(p)
        elif self.theme == "diorama":
            self._draw_diorama(p)
        elif self.theme == "modern":
            self._draw_modern(p)
        else:
            self._draw_classic(p)

        if self.show_snow:
            self._draw_snow(p)

        if self.confetti:
            self._draw_confetti(p)

        if self.show_countdown:
            self._draw_countdown(p)

        self._draw_message_bubble(p)
        p.end()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    w = ChristmasTreeWidget()
    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()