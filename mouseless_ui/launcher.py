# mouseless_ui/launcher.py

import sys
import threading

from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSlider, QComboBox, QFrame,
)
from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QFont

from mouseless_core import GestureController
from mouseless_core.licensing import ensure_license
from mouseless_core.settings_manager import (
    load_settings, save_settings, apply_settings_to_config,
)
from mouseless_core.modes import ControlMode, MODE_LABELS
from mouseless_core.action_feedback import set_action_callback
from mouseless_ui.styles import (
    STYLESHEET, STATUS_IDLE, STATUS_RUNNING, STATUS_STOPPED,
)


def _separator() -> QFrame:
    """Horizontal rule."""
    sep = QFrame()
    sep.setFrameShape(QFrame.HLine)
    sep.setFrameShadow(QFrame.Sunken)
    return sep


class LauncherWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mouseless – সীমাহীন নিয়ন্ত্রণ")
        self.setMinimumWidth(580)

        self.gc_thread  = None
        self.gc_running = False

        self.license_info = ensure_license()
        self.settings     = load_settings()
        apply_settings_to_config(self.settings)

        self.setStyleSheet(STYLESHEET)
        self._build_ui()
        set_action_callback(self._on_action)

    # ── UI construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout()
        root.setContentsMargins(24, 24, 24, 16)
        root.setSpacing(10)

        # Brand header
        root.addLayout(self._header())

        # Main card
        card = QFrame()
        card.setObjectName("Card")
        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(20, 16, 20, 16)
        card_layout.setSpacing(8)

        card_layout.addWidget(self._camera_row())
        card_layout.addWidget(_separator())
        card_layout.addWidget(self._mode_section())
        card_layout.addWidget(_separator())
        card_layout.addLayout(self._slider_section())
        card_layout.addWidget(_separator())
        card_layout.addWidget(self._test_button())
        card_layout.addWidget(_separator())
        card_layout.addLayout(self._action_buttons())
        card_layout.addWidget(self._status_pill())

        card.setLayout(card_layout)
        root.addWidget(card)

        # Footer
        footer = QLabel(
            "Powered by asikdial.tech  •  © 2025 Mouseless  •  All rights reserved"
        )
        footer.setObjectName("FooterLabel")
        footer.setAlignment(Qt.AlignCenter)
        root.addWidget(footer)

        self.setLayout(root)

    # ── header ───────────────────────────────────────────────────────────────

    def _header(self) -> QVBoxLayout:
        layout = QVBoxLayout()
        layout.setSpacing(2)

        title = QLabel("Mouseless")
        title.setObjectName("TitleLabel")

        subtitle = QLabel(
            "ভার্চুয়াল মাউস ইউজিং হ্যান্ড মোশন\n"
            """হাত না থাকলেও স্বপ্ন থাকে – আমরা সেই স্বপ্নকে কার্সার বানিয়ে দিই"""
        )
        subtitle.setObjectName("SubtitleLabel")
        subtitle.setWordWrap(True)

        lic = QLabel(
            f"লাইসেন্স: {self.license_info.get('label')}  "
            f"[{self.license_info.get('type')}]"
        )
        lic.setObjectName("LicenseLabel")

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(lic)
        return layout

    # ── camera row ───────────────────────────────────────────────────────────

    def _camera_row(self) -> QWidget:
        row = QWidget()
        h = QHBoxLayout()
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(10)

        lbl = QLabel("Camera")
        lbl.setObjectName("SectionTitle")
        lbl.setFixedWidth(90)

        self.camera_combo = QComboBox()
        self.camera_combo_items: list[int] = []
        for idx in range(4):
            self.camera_combo.addItem(f"Camera {idx}", userData=idx)
            self.camera_combo_items.append(idx)

        current_cam = int(self.settings.get("camera_index", 0))
        if current_cam in self.camera_combo_items:
            self.camera_combo.setCurrentIndex(current_cam)
        self.camera_combo.currentIndexChanged.connect(self._on_camera)

        hint = QLabel("(restart Mouseless after change)")
        hint.setObjectName("HelpLabel")

        h.addWidget(lbl)
        h.addWidget(self.camera_combo)
        h.addWidget(hint)
        h.addStretch()
        row.setLayout(h)
        return row

    # ── mode section ─────────────────────────────────────────────────────────

    def _mode_section(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout()
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(4)

        lbl = QLabel("Control Mode")
        lbl.setObjectName("SectionTitle")
        v.addWidget(lbl)

        self.mode_combo = QComboBox()
        self.mode_combo_items: list[str] = []
        for value, label in MODE_LABELS.items():
            self.mode_combo.addItem(label, userData=value)
            self.mode_combo_items.append(value)

        current_mode = self.settings.get("control_mode", ControlMode.TWO_HAND.value)
        if current_mode in self.mode_combo_items:
            self.mode_combo.setCurrentIndex(self.mode_combo_items.index(current_mode))
        self.mode_combo.currentIndexChanged.connect(self._on_mode)
        v.addWidget(self.mode_combo)

        hints = QLabel(
            "• Two Hands – সবচেয়ে নির্ভুল  "
            "• One Hand – এক হাতে সব  "
            "• One Finger – এক আঙুলে মুভ+ক্লিক  "
            "• Head – শীঘ্রই আসছে"
        )
        hints.setObjectName("HelpLabel")
        hints.setWordWrap(True)
        v.addWidget(hints)

        w.setLayout(v)
        return w

    # ── slider section ───────────────────────────────────────────────────────

    def _slider_section(self) -> QVBoxLayout:
        layout = QVBoxLayout()
        layout.setSpacing(4)

        # cursor speed
        cursor_lbl = QLabel("Cursor Speed")
        cursor_lbl.setObjectName("SectionTitle")
        layout.addWidget(cursor_lbl)

        self.cursor_slider = QSlider(Qt.Horizontal)
        self.cursor_slider.setMinimum(50)
        self.cursor_slider.setMaximum(200)
        self.cursor_slider.setTickInterval(25)
        self.cursor_slider.setTickPosition(QSlider.TicksBelow)
        init_mult = float(self.settings.get("cursor_speed_multiplier", 1.0))
        self.cursor_slider.setValue(int(init_mult * 100))
        self.cursor_val_lbl = QLabel(f"{init_mult:.2f}×")
        self.cursor_val_lbl.setObjectName("ValueLabel")
        self.cursor_val_lbl.setFixedWidth(52)
        self.cursor_slider.valueChanged.connect(self._on_cursor_speed)

        h1 = QHBoxLayout()
        h1.addWidget(self.cursor_slider)
        h1.addWidget(self.cursor_val_lbl)
        layout.addLayout(h1)

        # scroll speed
        scroll_lbl = QLabel("Scroll Speed")
        scroll_lbl.setObjectName("SectionTitle")
        layout.addWidget(scroll_lbl)

        self.scroll_slider = QSlider(Qt.Horizontal)
        self.scroll_slider.setMinimum(60)
        self.scroll_slider.setMaximum(360)
        self.scroll_slider.setTickInterval(60)
        self.scroll_slider.setTickPosition(QSlider.TicksBelow)
        init_scroll = int(self.settings.get("scroll_step", 120))
        self.scroll_slider.setValue(init_scroll)
        self.scroll_val_lbl = QLabel(str(init_scroll))
        self.scroll_val_lbl.setObjectName("ValueLabel")
        self.scroll_val_lbl.setFixedWidth(52)
        self.scroll_slider.valueChanged.connect(self._on_scroll_speed)

        h2 = QHBoxLayout()
        h2.addWidget(self.scroll_slider)
        h2.addWidget(self.scroll_val_lbl)
        layout.addLayout(h2)

        return layout

    # ── test button ──────────────────────────────────────────────────────────

    def _test_button(self) -> QPushButton:
        self.test_btn = QPushButton("🎯  Click here to test Mouseless")
        self.test_btn.setObjectName("TestButton")
        self.test_btn.clicked.connect(self._on_test_click)
        return self.test_btn

    # ── action buttons ───────────────────────────────────────────────────────

    def _action_buttons(self) -> QHBoxLayout:
        h = QHBoxLayout()
        h.setSpacing(8)

        self.start_btn = QPushButton("▶  Start")
        self.start_btn.setObjectName("PrimaryButton")
        self.start_btn.setMinimumHeight(38)

        self.stop_btn = QPushButton("■  Stop")
        self.stop_btn.setObjectName("SecondaryButton")
        self.stop_btn.setMinimumHeight(38)
        self.stop_btn.setEnabled(False)

        self.exit_btn = QPushButton("✕  Exit")
        self.exit_btn.setObjectName("DangerButton")
        self.exit_btn.setMinimumHeight(38)

        self.start_btn.clicked.connect(self._on_start)
        self.stop_btn.clicked.connect(self._on_stop)
        self.exit_btn.clicked.connect(self._on_exit)

        h.addWidget(self.start_btn)
        h.addWidget(self.stop_btn)
        h.addWidget(self.exit_btn)
        return h

    # ── status pill ──────────────────────────────────────────────────────────

    def _status_pill(self) -> QLabel:
        self.status_lbl = QLabel("● Idle")
        self.status_lbl.setObjectName("StatusPill")
        self.status_lbl.setAlignment(Qt.AlignCenter)
        self.status_lbl.setStyleSheet(
            "background:#F0F0F0; color:#666680; border-radius:10px; padding:4px 12px;"
        )
        return self.status_lbl

    def _set_status(self, text: str, style: str):
        self.status_lbl.setText(text)
        self.status_lbl.setStyleSheet(
            style + " border-radius:10px; padding:4px 12px;"
        )

    # ── slots ────────────────────────────────────────────────────────────────

    def _on_camera(self, index: int):
        cam = self.camera_combo.itemData(index)
        if cam is None:
            return
        self.settings["camera_index"] = int(cam)
        apply_settings_to_config(self.settings)
        save_settings(self.settings)
        self._set_status(f"● Camera {cam} selected (restart to apply)", STATUS_IDLE)

    def _on_mode(self, index: int):
        mode = self.mode_combo.itemData(index)
        if not mode:
            return
        self.settings["control_mode"] = mode
        apply_settings_to_config(self.settings)
        save_settings(self.settings)

    def _on_cursor_speed(self, value: int):
        mult = value / 100.0
        self.cursor_val_lbl.setText(f"{mult:.2f}×")
        self.settings["cursor_speed_multiplier"] = mult
        apply_settings_to_config(self.settings)
        save_settings(self.settings)

    def _on_scroll_speed(self, value: int):
        self.scroll_val_lbl.setText(str(value))
        self.settings["scroll_step"] = int(value)
        apply_settings_to_config(self.settings)
        save_settings(self.settings)

    def _on_test_click(self):
        self._set_status("● Test area clicked ✓", STATUS_RUNNING)
        QTimer.singleShot(2000, lambda: self._set_status("● Idle", STATUS_IDLE))

    def _on_action(self, text: str):
        def update():
            label = f"● {text}"
            style = STATUS_RUNNING if self.gc_running else STATUS_STOPPED
            self._set_status(label, style)
        QTimer.singleShot(0, update)

    def _on_start(self):
        if self.gc_running:
            return
        self.gc_running = True
        self._set_status("● Running  (press 'q' in camera window to stop)", STATUS_RUNNING)
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)

        def worker():
            try:
                gc = GestureController()
                gc.start()
            finally:
                QTimer.singleShot(0, self._on_gc_stopped)

        self.gc_thread = threading.Thread(target=worker, daemon=True)
        self.gc_thread.start()

    def _on_gc_stopped(self):
        self.gc_running = False
        self._set_status("● Stopped", STATUS_STOPPED)
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

    def _on_stop(self):
        if not self.gc_running:
            return
        self._set_status("● Stopping…", STATUS_IDLE)
        GestureController.gc_mode = 0

    def _on_exit(self):
        if self.gc_running:
            GestureController.gc_mode = 0
        self.close()

    def closeEvent(self, event):
        if self.gc_running:
            GestureController.gc_mode = 0
        event.accept()


# ── entry point ──────────────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Mouseless")
    win = LauncherWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()