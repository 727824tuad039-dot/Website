"""
Main application window with sidebar, themes, chat history, and advanced capture.
"""

import ctypes
from ctypes import wintypes
import traceback
from PySide6.QtCore import Qt, QThread, Signal, Slot, QTimer, QPoint, QRect, QSize
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QComboBox,
    QCheckBox,
    QTextEdit,
    QLabel,
    QSplitter,
    QMessageBox,
    QStatusBar,
    QFrame,
    QStackedWidget,
    QListWidget,
    QLineEdit,
    QApplication,
)
from PySide6.QtGui import QFont, QColor, QPainter, QPen, QBrush, QIcon, QPixmap

from core.workflow import Workflow
from ui.region_selector import RegionSelector
from core.clipboard import ClipboardManager
from core.ai.prompts import SYSTEM_PROMPT, PROMPTS
import mss

# ==============================================================================
# Theme Definitions
# ==============================================================================
THEMES = {
    "Deep Space (Dark)": {
        "window_bg": "#1a1b26",
        "card_bg": "#24283b",
        "card_border": "#414868",
        "text_primary": "#c0caf5",
        "text_secondary": "#a9b1d6",
        "accent": "#7c4dff",
        "accent_hover": "#9162ff",
        "accent_pressed": "#651fff",
        "accent_disabled": "#312e4f",
        "input_bg": "#1a1b26",
        "sidebar_bg": "#1f2335",
        "sidebar_active": "#2f344f",
        "button_bg": "#3b4261",
        "button_hover": "#444b6a",
        "scrollbar_bg": "#1a1b26",
        "scrollbar_handle": "#414868",
        "bubble_user": "#7c4dff",
        "bubble_user_text": "#ffffff",
        "bubble_ai": "#24283b",
        "bubble_ai_text": "#c0caf5",
    },
    "Cyberpunk (Dark)": {
        "window_bg": "#0f0f1a",
        "card_bg": "#18182d",
        "card_border": "#2c2c4e",
        "text_primary": "#e0e0ff",
        "text_secondary": "#00f0ff",
        "accent": "#ff007f",
        "accent_hover": "#ff3399",
        "accent_pressed": "#cc0066",
        "accent_disabled": "#33001a",
        "input_bg": "#0d0d1f",
        "sidebar_bg": "#141424",
        "sidebar_active": "#22223c",
        "button_bg": "#1f1f3a",
        "button_hover": "#2a2a4e",
        "scrollbar_bg": "#0f0f1a",
        "scrollbar_handle": "#2c2c4e",
        "bubble_user": "#ff007f",
        "bubble_user_text": "#ffffff",
        "bubble_ai": "#18182d",
        "bubble_ai_text": "#e0e0ff",
    },
    "Nord Light (Light)": {
        "window_bg": "#e5e9f0",
        "card_bg": "#eceff4",
        "card_border": "#d8dee9",
        "text_primary": "#2e3440",
        "text_secondary": "#4c566a",
        "accent": "#5e81ac",
        "accent_hover": "#81a1c1",
        "accent_pressed": "#4c566a",
        "accent_disabled": "#d8dee9",
        "input_bg": "#ffffff",
        "sidebar_bg": "#d8dee9",
        "sidebar_active": "#e5e9f0",
        "button_bg": "#d8dee9",
        "button_hover": "#e5e9f0",
        "scrollbar_bg": "#e5e9f0",
        "scrollbar_handle": "#c8ced7",
        "bubble_user": "#5e81ac",
        "bubble_user_text": "#ffffff",
        "bubble_ai": "#eceff4",
        "bubble_ai_text": "#2e3440",
    },
    "Cyber Minimal (Premium)": {
        "window_bg": "#0B0D10",
        "card_bg": "#1B2027",
        "card_border": "#22262B",
        "text_primary": "#F5F7FA",
        "text_secondary": "#A4ADB8",
        "accent": "#C8FF2E",
        "accent_hover": "#D4FF52",
        "accent_pressed": "#B2E61F",
        "accent_disabled": "#2A3314",
        "input_bg": "#14181D",
        "sidebar_bg": "#14181D",
        "sidebar_active": "#1B2027",
        "button_bg": "#14181D",
        "button_hover": "#1B2027",
        "scrollbar_bg": "#0B0D10",
        "scrollbar_handle": "#1B2027",
        "bubble_user": "#C8FF2E",
        "bubble_user_text": "#0B0D10",
        "bubble_ai": "#14181D",
        "bubble_ai_text": "#F5F7FA",
    }
}

def get_qss(palette):
    return f"""
    QMainWindow {{
        background-color: {palette["window_bg"]};
    }}
    
    QWidget#sidebar {{
        background-color: {palette["sidebar_bg"]};
        border-right: 1px solid {palette["card_border"]};
    }}
    
    QPushButton#sidebar-btn {{
        background-color: transparent;
        color: {palette["text_secondary"]};
        border: none;
        border-radius: 8px;
        padding: 10px 15px;
        text-align: left;
        font-family: "SF Pro Rounded", "Nunito", "Quicksand", "Arial Rounded MT Bold", sans-serif;
        font-size: 13px;
        font-weight: 600;
    }}
    
    QPushButton#sidebar-btn:hover {{
        background-color: {palette["button_hover"]};
        color: {palette["text_primary"]};
    }}
    
    QPushButton#sidebar-btn[active="true"] {{
        background-color: {palette["sidebar_active"]};
        color: {palette["accent"]};
        border-left: 4px solid {palette["accent"]};
    }}
    
    QLabel {{
        color: {palette["text_primary"]};
        font-family: "SF Pro Rounded", "Nunito", "Quicksand", "Arial Rounded MT Bold", sans-serif;
        font-weight: 600;
    }}
    
    QFrame#card {{
        background-color: {palette["card_bg"]};
        border-radius: 12px;
        border: 1px solid {palette["card_border"]};
    }}
    
    QLabel#card-title {{
        font-size: 13px;
        font-weight: 600;
        color: {palette["text_primary"]};
    }}
    
    QPushButton {{
        background-color: {palette["button_bg"]};
        color: {palette["text_primary"]};
        border: 1px solid {palette["card_border"]};
        border-radius: 8px;
        padding: 8px 16px;
        font-family: "SF Pro Rounded", "Nunito", "Quicksand", "Arial Rounded MT Bold", sans-serif;
        font-size: 12px;
        font-weight: 600;
    }}
    
    QPushButton:hover {{
        background-color: {palette["button_hover"]};
        border-color: {palette["accent"]};
        color: {palette["accent"]};
    }}
    
    QPushButton:pressed {{
        background-color: {palette["accent_pressed"]};
        color: {palette["window_bg"]};
    }}
    
    QPushButton:disabled {{
        background-color: {palette["window_bg"]};
        color: {palette["text_secondary"]};
        border-color: {palette["card_border"]};
    }}
    
    QPushButton#primary-btn {{
        background-color: {palette["accent"]};
        color: {palette["bubble_user_text"]};
        border: 1px solid {palette["accent"]};
        border-radius: 8px;
        font-weight: 600;
    }}
    
    QPushButton#primary-btn:hover {{
        background-color: {palette["accent_hover"]};
        border-color: {palette["accent_hover"]};
    }}
    
    QPushButton#primary-btn:pressed {{
        background-color: {palette["accent_pressed"]};
    }}
    
    QPushButton#primary-btn:disabled {{
        background-color: {palette["accent_disabled"]};
        color: {palette["text_secondary"]};
    }}
    
    QComboBox {{
        background-color: {palette["card_bg"]};
        color: {palette["text_primary"]};
        border: 1px solid {palette["card_border"]};
        border-radius: 8px;
        padding: 6px 12px;
        font-family: "SF Pro Rounded", "Nunito", "Quicksand", "Arial Rounded MT Bold", sans-serif;
        font-weight: 600;
    }}
    
    QComboBox:hover {{
        border-color: {palette["accent"]};
    }}
    
    QComboBox::drop-down {{
        border: none;
        width: 0px;
    }}
    
    QComboBox::down-arrow {{
        image: none;
        width: 0px;
        height: 0px;
    }}
    
    QComboBox QAbstractItemView {{
        background-color: {palette["card_bg"]};
        color: {palette["text_primary"]};
        selection-background-color: {palette["accent"]};
        selection-color: {palette["bubble_user_text"]};
        border: 1px solid {palette["card_border"]};
    }}
    
    QCheckBox {{
        color: {palette["text_primary"]};
        spacing: 8px;
        font-family: "SF Pro Rounded", "Nunito", "Quicksand", "Arial Rounded MT Bold", sans-serif;
        font-size: 12px;
        font-weight: 600;
    }}
    
    QCheckBox::indicator {{
        width: 14px;
        height: 14px;
        border: 1px solid {palette["card_border"]};
        border-radius: 4px;
        background-color: {palette["input_bg"]};
    }}
    
    QCheckBox::indicator:hover {{
        border-color: {palette["accent"]};
    }}
    
    QCheckBox::indicator:checked {{
        background-color: {palette["accent"]};
        border: 3px solid {palette["input_bg"]};
        border-radius: 4px;
    }}
    
    QCheckBox::indicator:disabled {{
        background-color: {palette["window_bg"]};
        border-color: {palette["card_border"]};
    }}
    
    QTextEdit, QLineEdit, QListWidget {{
        background-color: {palette["input_bg"]};
        color: {palette["text_primary"]};
        border: 1px solid {palette["card_border"]};
        border-radius: 8px;
        padding: 10px;
        font-family: "Consolas", "Courier New", monospace;
        font-size: 13px;
    }}
    
    QTextEdit:focus, QLineEdit:focus, QListWidget:focus {{
        border-color: {palette["accent"]};
    }}
    
    QTextEdit#chat-area {{
        background-color: {palette["input_bg"]};
        color: {palette["text_primary"]};
        border: 1px solid {palette["card_border"]};
        border-radius: 12px;
        padding: 12px;
        font-family: "SF Pro Rounded", "Nunito", "Quicksand", "Arial Rounded MT Bold", sans-serif;
        font-size: 13px;
    }}
    
    QTextEdit#chat-area:focus {{
        border-color: {palette["card_border"]};
    }}
    
    QScrollBar:vertical {{
        border: none;
        background: {palette["scrollbar_bg"]};
        width: 6px;
        margin: 0px;
    }}
    
    QScrollBar::handle:vertical {{
        background: {palette["scrollbar_handle"]};
        min-height: 20px;
        border-radius: 3px;
    }}
    
    QScrollBar::handle:vertical:hover {{
        background: {palette["accent"]};
    }}
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    
    QStatusBar {{
        background-color: {palette["sidebar_bg"]};
        color: {palette["text_secondary"]};
        border-top: 1px solid {palette["card_border"]};
    }}
    """

# ==============================================================================
# Draggable Screen Marker Widget
# ==============================================================================
class DragMarker(QWidget):
    def __init__(self, label, parent_main):
        super().__init__()
        self.label = label
        self.parent_main = parent_main
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(44, 44)
        self.drag_position = QPoint()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Next button has a distinct pink/red color; options have theme accent or violet
        if self.label == "NEXT":
            color = QColor(247, 118, 142, 210)
            text_color = Qt.white
        else:
            try:
                theme_name = self.parent_main.current_theme
                accent_hex = THEMES[theme_name]["accent"]
                color = QColor(accent_hex)
                color.setAlpha(210)
                
                text_hex = THEMES[theme_name]["bubble_user_text"]
                text_color = QColor(text_hex)
            except Exception:
                color = QColor(124, 77, 255, 210)
                text_color = Qt.white
            
        painter.setBrush(color)
        painter.setPen(QPen(Qt.white, 2))
        painter.drawEllipse(2, 2, 40, 40)
        
        painter.setPen(text_color)
        font = QFont("Segoe UI", 10, QFont.Bold)
        painter.setFont(font)
        painter.drawText(self.rect(), Qt.AlignCenter, self.label)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
            
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

# ==============================================================================
# Automation Control Overlay (Stop Panel)
# ==============================================================================
class AutomationStopBar(QWidget):
    stop_clicked = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(220, 60)
        
        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() // 2 - 110, 15)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        self.btn = QPushButton("STOP AUTOMATOR")
        self.btn.setIcon(QIcon("assets/icons/stop.svg"))
        self.btn.setIconSize(QSize(14, 14))
        self.btn.setStyleSheet("""
            background-color: #f7768e;
            color: white;
            font-size: 13px;
            font-weight: bold;
            border: 2px solid white;
            border-radius: 8px;
            padding: 8px;
        """)
        self.btn.clicked.connect(self.stop_clicked.emit)
        layout.addWidget(self.btn)

# ==============================================================================
# Worker Threads
# ==============================================================================
class OCRWorker(QThread):
    finished = Signal(dict)

    def __init__(self, workflow, left, top, width, height):
        super().__init__()
        self.workflow = workflow
        self.left = left
        self.top = top
        self.width = width
        self.height = height

    def run(self):
        try:
            result = self.workflow.capture_and_extract(
                self.left, self.top, self.width, self.height
            )
            self.finished.emit(result)
        except Exception as e:
            self.finished.emit({"success": False, "error": str(e), "ocr_text": ""})

class AIWorker(QThread):
    finished = Signal(dict)

    def __init__(self, workflow, text, mode):
        super().__init__()
        self.workflow = workflow
        # Text can be a string or a conversation history list
        self.text = text
        self.mode = mode

    def run(self):
        try:
            result = self.workflow.generate_response(self.text, self.mode)
            self.finished.emit(result)
        except Exception as e:
            self.finished.emit({"success": False, "error": str(e), "ai_response": ""})

class QuotaWorker(QThread):
    finished = Signal(dict)

    def __init__(self, api_key):
        super().__init__()
        self.api_key = api_key

    def run(self):
        if not self.api_key:
            self.finished.emit({"success": False, "error": "No API Key"})
            return

        import config
        # If using a custom endpoint, bypass OpenRouter quota API check
        if "openrouter.ai" not in config.OPENROUTER_URL:
            self.finished.emit({"success": True, "custom_endpoint": True})
            return

        import urllib.request
        import json
        url = "https://openrouter.ai/api/v1/key"
        req = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://github.com/mello/assistant",
                "X-Title": "Mello Assistant"
            }
        )
        try:
            # Add timeout to avoid hanging if network is offline
            with urllib.request.urlopen(req, timeout=6) as response:
                data = json.loads(response.read().decode())
                self.finished.emit({"success": True, "data": data.get("data", {})})
        except Exception as e:
            self.finished.emit({"success": False, "error": str(e)})

# ==============================================================================
# MainWindow Class
# ==============================================================================
class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.workflow = Workflow()
        self.selector = None
        self.ocr_thread = None
        self.ai_thread = None
        self.quota_thread = None
        
        # State variables
        self.chat_history = []
        self.editor_font_size = 13
        self.editor_font_family = "Consolas"
        self.current_theme = "Cyber Minimal (Premium)"

        # Loading/thinking animation states
        self.loading_timer = QTimer(self)
        self.loading_timer.setInterval(400)
        self.loading_timer.timeout.connect(self.animate_loading)
        self.loading_index = 0

        # MCQ Automation states
        self.auto_capture_rect = None
        self.automation_active = False
        self.setting_question_area = False
        self.markers = {}
        self.marker_coords = {}
        self.stop_bar = None

        self.setWindowTitle("Mello Screen Assistant")
        self.resize(1150, 780)

        self.build_ui()
        self.apply_theme(self.current_theme)
        self.statusBar().showMessage("Ready")

    def apply_theme(self, theme_name):
        self.current_theme = theme_name
        palette = THEMES[theme_name]
        self.setStyleSheet(get_qss(palette))
        
        # Dynamically style brand label if constructed
        if hasattr(self, 'brand_label'):
            self.brand_label.setStyleSheet(f"font-family: 'SF Pro Rounded', 'Nunito', 'Quicksand', 'Arial Rounded MT Bold', sans-serif; font-size: 18px; font-weight: 800; letter-spacing: 2px; color: {palette['accent']};")
            
        # Dynamically style settings view title if constructed
        if hasattr(self, 'settings_title'):
            self.settings_title.setStyleSheet(f"font-family: 'SF Pro Rounded', 'Nunito', 'Quicksand', 'Arial Rounded MT Bold', sans-serif; font-size: 16px; font-weight: 700; color: {palette['accent']};")
            
        # Dynamically style quota label if constructed
        if hasattr(self, 'quota_val'):
            self.quota_val.setStyleSheet(f"font-family: 'SF Pro Rounded', 'Nunito', 'Quicksand', 'Arial Rounded MT Bold', sans-serif; font-size: 11px; font-weight: 700; color: {palette['accent']};")
            
        # Dynamically style MCQ Automator sub-toolbar if constructed
        if hasattr(self, 'auto_toolbar_widget'):
            self.auto_toolbar_widget.setStyleSheet(f"""
                QWidget {{
                    background-color: {palette["input_bg"]};
                    border: 1px solid {palette["card_border"]};
                    border-radius: 8px;
                }}
                QLabel {{
                    border: none;
                    color: {palette["text_secondary"]};
                }}
                QPushButton {{
                    padding: 4px 8px;
                }}
            """)

    def build_ui(self):
        # Central Main Widget
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ----------------------------------------------------
        # Left Sidebar Navigation Rail
        # ----------------------------------------------------
        self.sidebar = QWidget()
        self.sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(8, 20, 8, 20)
        sidebar_layout.setSpacing(10)

        # App Brand Layout
        brand_layout = QHBoxLayout()
        brand_layout.setContentsMargins(10, 0, 10, 15)
        brand_layout.setSpacing(8)
        
        self.brand_icon = QLabel()
        self.brand_icon.setPixmap(QIcon("assets/icons/brand.svg").pixmap(24, 24))
        
        self.brand_label = QLabel("MELLO")
        self.brand_label.setStyleSheet(f"font-family: 'SF Pro Rounded', 'Nunito', 'Quicksand', 'Arial Rounded MT Bold', sans-serif; font-size: 18px; font-weight: 800; letter-spacing: 2px; color: {THEMES[self.current_theme]['accent']};")
        
        brand_layout.addWidget(self.brand_icon)
        brand_layout.addWidget(self.brand_label)
        brand_layout.addStretch()
        sidebar_layout.addLayout(brand_layout)

        # Navigation buttons
        self.sidebar_buttons = []
        nav_items = [
            ("Workspace", "assets/icons/workspace.svg", 0),
            ("History Log", "assets/icons/history.svg", 1),
            ("Settings", "assets/icons/settings.svg", 2)
        ]
        for label, icon_path, idx in nav_items:
            btn = QPushButton(label)
            btn.setObjectName("sidebar-btn")
            btn.setIcon(QIcon(icon_path))
            btn.setIconSize(QSize(16, 16))
            btn.setProperty("active", idx == 0)
            btn.clicked.connect(self.on_sidebar_click)
            sidebar_layout.addWidget(btn)
            self.sidebar_buttons.append(btn)

        sidebar_layout.addStretch()



        main_layout.addWidget(self.sidebar)

        # ----------------------------------------------------
        # Right Side Content Stack
        # ----------------------------------------------------
        self.views = QStackedWidget()
        main_layout.addWidget(self.views)

        # Initialize the views
        self.init_workspace_view()
        self.init_history_view()
        self.init_settings_view()

        # Apply default fonts
        self.apply_editor_font()

    def on_sidebar_click(self):
        sender = self.sender()
        idx = self.sidebar_buttons.index(sender)
        self.views.setCurrentIndex(idx)

        # Update visual states
        for i, btn in enumerate(self.sidebar_buttons):
            btn.setProperty("active", i == idx)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        # Action on view change
        if idx == 1:
            self.refresh_history()

    # ==============================================================================
    # View 1: Workspace Tab
    # ==============================================================================
    def init_workspace_view(self):
        view = QWidget()
        layout = QVBoxLayout(view)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # --- Toolbar ---
        toolbar = QHBoxLayout()

        # Capture Type Choice
        toolbar.addWidget(QLabel("Capture Type:"))
        self.capture_type_box = QComboBox()
        self.capture_type_box.addItems(["Select Area", "Active Window", "Fullscreen"])
        toolbar.addWidget(self.capture_type_box)

        # Capture Trigger Button
        self.capture_btn = QPushButton("Capture")
        self.capture_btn.setObjectName("primary-btn")
        self.capture_btn.setIcon(QIcon("assets/icons/capture.svg"))
        self.capture_btn.setIconSize(QSize(14, 14))
        self.capture_btn.clicked.connect(self.start_capture)
        toolbar.addWidget(self.capture_btn)

        toolbar.addSpacing(10)

        # Mode Selector
        toolbar.addWidget(QLabel("Mode:"))
        self.mode_box = QComboBox()
        self.mode_box.addItems([
            "Explain",
            "Summarize",
            "Solve",
            "Translate",
            "Grammar",
            "Notes",
            "MCQ"
        ])
        toolbar.addWidget(self.mode_box)

        toolbar.addSpacing(10)

        # Model Selector
        toolbar.addWidget(QLabel("Model:"))
        self.model_box = QComboBox()
        self.model_box.addItems(self.load_models())
        
        # Load active model from config dynamically
        from config import OPENROUTER_MODEL
        model_list = [self.model_box.itemText(i) for i in range(self.model_box.count())]
        if OPENROUTER_MODEL in model_list:
            self.model_box.setCurrentText(OPENROUTER_MODEL)
        else:
            self.model_box.addItem(OPENROUTER_MODEL)
            self.model_box.setCurrentText(OPENROUTER_MODEL)
            
        self.model_box.currentTextChanged.connect(self.on_model_changed)
        toolbar.addWidget(self.model_box)

        toolbar.addSpacing(10)

        # Auto-Gen checkbox
        self.auto_gen_checkbox = QCheckBox("Auto-Send after capture")
        self.auto_gen_checkbox.setChecked(True)
        toolbar.addWidget(self.auto_gen_checkbox)

        toolbar.addSpacing(15)

        # MCQ Automator Checkbox
        self.mcq_auto_toggle = QCheckBox("MCQ Automator Mode")
        toolbar.addWidget(self.mcq_auto_toggle)

        toolbar.addStretch()
        layout.addLayout(toolbar)

        # --- MCQ Automation Sub-Toolbar ---
        self.auto_toolbar_widget = QWidget()
        self.auto_toolbar_widget.setStyleSheet("""
            QWidget {
                background-color: #1a1b26;
                border: 1px solid #292e42;
                border-radius: 8px;
            }
            QLabel {
                border: none;
                color: #a9b1d6;
            }
            QPushButton {
                padding: 4px 8px;
            }
        """)
        auto_lay = QHBoxLayout(self.auto_toolbar_widget)
        auto_lay.setContentsMargins(10, 6, 10, 6)
        auto_lay.setSpacing(10)
        
        auto_lay.addWidget(QLabel("MCQ Automator:"))
        
        self.set_area_btn = QPushButton("Set Question Area")
        self.set_area_btn.setIcon(QIcon("assets/icons/marker.svg"))
        self.set_area_btn.setIconSize(QSize(14, 14))
        self.set_area_btn.clicked.connect(self.set_auto_question_area)
        auto_lay.addWidget(self.set_area_btn)
        
        auto_lay.addWidget(QLabel("Options:"))
        self.num_options_combo = QComboBox()
        self.num_options_combo.addItems(["2", "3", "4", "5", "6"])
        self.num_options_combo.setCurrentText("4")
        auto_lay.addWidget(self.num_options_combo)
        
        self.setup_markers_btn = QPushButton("Setup Markers")
        self.setup_markers_btn.setIcon(QIcon("assets/icons/marker.svg"))
        self.setup_markers_btn.setIconSize(QSize(14, 14))
        self.setup_markers_btn.clicked.connect(self.setup_automation_markers)
        auto_lay.addWidget(self.setup_markers_btn)
        
        self.start_auto_btn = QPushButton("Start MCQ Automator")
        self.start_auto_btn.setObjectName("primary-btn")
        self.start_auto_btn.setIcon(QIcon("assets/icons/play.svg"))
        self.start_auto_btn.setIconSize(QSize(14, 14))
        self.start_auto_btn.setStyleSheet("background-color: #419cff; color: white;")
        self.start_auto_btn.clicked.connect(self.start_mcq_automation)
        self.start_auto_btn.setEnabled(False)
        auto_lay.addWidget(self.start_auto_btn)
        
        auto_lay.addStretch()
        
        layout.addWidget(self.auto_toolbar_widget)
        self.auto_toolbar_widget.setVisible(False)
        
        # Connect toggle action
        self.mcq_auto_toggle.toggled.connect(self.on_mcq_auto_toggled)

        # --- Horizontal Splitter for Dual-Pane ---
        splitter = QSplitter(Qt.Horizontal)
        splitter.setStyleSheet("QSplitter::handle { background-color: #292e42; width: 4px; }")

        # Left Card: OCR
        ocr_card = QFrame()
        ocr_card.setObjectName("card")
        ocr_lay = QVBoxLayout(ocr_card)
        ocr_lay.setContentsMargins(10, 10, 10, 10)
        ocr_lay.setSpacing(8)

        ocr_header = QHBoxLayout()
        ocr_title = QLabel("Extracted OCR Text")
        ocr_title.setObjectName("card-title")
        self.copy_ocr_btn = QPushButton("Copy")
        self.copy_ocr_btn.clicked.connect(self.copy_ocr_text)
        ocr_header.addWidget(ocr_title)
        ocr_header.addStretch()
        ocr_header.addWidget(self.copy_ocr_btn)
        ocr_lay.addLayout(ocr_header)

        self.ocr_box = QTextEdit()
        self.ocr_box.textChanged.connect(self.on_ocr_text_changed)
        ocr_lay.addWidget(self.ocr_box)

        # Clear and Send buttons nested under the OCR editor
        ocr_actions = QHBoxLayout()
        self.clear_btn = QPushButton("Clear All")
        self.clear_btn.setIcon(QIcon("assets/icons/clear.svg"))
        self.clear_btn.setIconSize(QSize(14, 14))
        self.clear_btn.clicked.connect(self.clear_all)

        self.send_btn = QPushButton("Send to AI")
        self.send_btn.setIcon(QIcon("assets/icons/send.svg"))
        self.send_btn.setIconSize(QSize(14, 14))
        self.send_btn.setObjectName("primary-btn")
        self.send_btn.clicked.connect(self.start_ai_generation)
        self.send_btn.setEnabled(False)

        ocr_actions.addWidget(self.clear_btn)
        ocr_actions.addStretch()
        ocr_actions.addWidget(self.send_btn)
        ocr_lay.addLayout(ocr_actions)

        splitter.addWidget(ocr_card)

        # Right Card: Chat System (AI Response)
        ai_card = QFrame()
        ai_card.setObjectName("card")
        ai_lay = QVBoxLayout(ai_card)
        ai_lay.setContentsMargins(10, 10, 10, 10)
        ai_lay.setSpacing(8)

        ai_header = QHBoxLayout()
        ai_title = QLabel("Response")
        ai_title.setObjectName("card-title")
        self.copy_ai_btn = QPushButton("Copy Response")
        self.copy_ai_btn.clicked.connect(self.copy_ai_response)
        ai_header.addWidget(ai_title)
        ai_header.addStretch()
        ai_header.addWidget(self.copy_ai_btn)
        ai_lay.addLayout(ai_header)

        # Conversation display area
        self.ai_box = QTextEdit()
        self.ai_box.setObjectName("chat-area")
        self.ai_box.setReadOnly(True)
        self.ai_box.setHtml("<div style='color: #565f89; text-align: center; margin-top: 100px;'>Capture a screen area to start conversation.</div>")
        ai_lay.addWidget(self.ai_box)

        # Conversational follow-up bar
        followup_bar = QHBoxLayout()
        self.followup_input = QLineEdit()
        self.followup_input.setPlaceholderText("Ask a follow-up question...")
        self.followup_input.returnPressed.connect(self.send_followup)
        self.followup_input.setEnabled(False) # Enabled after initial response is generated
        self.followup_send_btn = QPushButton("Send")
        self.followup_send_btn.setIcon(QIcon("assets/icons/send.svg"))
        self.followup_send_btn.setIconSize(QSize(14, 14))
        self.followup_send_btn.clicked.connect(self.send_followup)
        self.followup_send_btn.setEnabled(False)
        followup_bar.addWidget(self.followup_input)
        followup_bar.addWidget(self.followup_send_btn)
        ai_lay.addLayout(followup_bar)

        splitter.addWidget(ai_card)

        splitter.setSizes([500, 600])
        layout.addWidget(splitter)
        self.views.addWidget(view)

    # ==============================================================================
    # View 2: History Tab
    # ==============================================================================
    def init_history_view(self):
        view = QWidget()
        layout = QVBoxLayout(view)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # Header with actions
        header = QHBoxLayout()
        title = QLabel("Scan History Log")
        title.setStyleSheet("font-size: 15px; font-weight: bold;")
        self.clear_history_btn = QPushButton("Clear History")
        self.clear_history_btn.setIcon(QIcon("assets/icons/clear.svg"))
        self.clear_history_btn.setIconSize(QSize(14, 14))
        self.clear_history_btn.clicked.connect(self.clear_history)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.clear_history_btn)
        layout.addLayout(header)

        # Splitter
        splitter = QSplitter(Qt.Horizontal)
        splitter.setStyleSheet("QSplitter::handle { background-color: #292e42; width: 4px; }")

        # Left list
        self.history_list = QListWidget()
        self.history_list.itemClicked.connect(self.on_history_item_clicked)
        splitter.addWidget(self.history_list)

        # Right detailed cards
        detail_card = QFrame()
        detail_card.setObjectName("card")
        det_lay = QVBoxLayout(detail_card)
        det_lay.setContentsMargins(10, 10, 10, 10)
        det_lay.setSpacing(8)

        # OCR Display
        det_lay.addWidget(QLabel("Captured OCR Text:"))
        self.hist_ocr_box = QTextEdit()
        self.hist_ocr_box.setReadOnly(True)
        det_lay.addWidget(self.hist_ocr_box)

        # AI Display
        det_lay.addWidget(QLabel("AI Conversation History:"))
        self.hist_ai_box = QTextEdit()
        self.hist_ai_box.setReadOnly(True)
        det_lay.addWidget(self.hist_ai_box)

        # Load/Action buttons
        act_row = QHBoxLayout()
        self.load_to_workspace_btn = QPushButton("Load into Workspace")
        self.load_to_workspace_btn.setIcon(QIcon("assets/icons/workspace.svg"))
        self.load_to_workspace_btn.setIconSize(QSize(14, 14))
        self.load_to_workspace_btn.clicked.connect(self.load_history_to_workspace)
        self.copy_hist_ocr_btn = QPushButton("Copy OCR")
        self.copy_hist_ocr_btn.clicked.connect(lambda: ClipboardManager.copy(self.hist_ocr_box.toPlainText()))
        self.copy_hist_ai_btn = QPushButton("Copy AI Response")
        self.copy_hist_ai_btn.clicked.connect(lambda: ClipboardManager.copy(self.hist_ai_box.toPlainText()))

        act_row.addWidget(self.load_to_workspace_btn)
        act_row.addWidget(self.copy_hist_ocr_btn)
        act_row.addWidget(self.copy_hist_ai_btn)
        det_lay.addLayout(act_row)

        splitter.addWidget(detail_card)
        splitter.setSizes([350, 750])
        layout.addWidget(splitter)
        self.views.addWidget(view)

    # ==============================================================================
    # View 3: Settings Tab
    # ==============================================================================
    def init_settings_view(self):
        view = QWidget()
        layout = QVBoxLayout(view)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(20)

        self.settings_title = QLabel("System Settings")
        self.settings_title.setStyleSheet(f"font-family: 'Geist', 'Inter', 'Segoe UI', sans-serif; font-size: 16px; font-weight: 700; color: {THEMES[self.current_theme]['accent']};")
        layout.addWidget(self.settings_title)

        # Styling Group Card
        style_group = QFrame()
        style_group.setObjectName("card")
        style_lay = QVBoxLayout(style_group)
        style_lay.addWidget(QLabel("<b>Aesthetic Preferences</b>"))

        # Theme dropdown
        theme_row = QHBoxLayout()
        theme_row.addWidget(QLabel("UI Styling Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(list(THEMES.keys()))
        self.theme_combo.setCurrentText(self.current_theme)
        self.theme_combo.currentTextChanged.connect(self.on_theme_changed)
        theme_row.addWidget(self.theme_combo)
        theme_row.addStretch()
        style_lay.addLayout(theme_row)

        # Font Family dropdown
        font_row = QHBoxLayout()
        font_row.addWidget(QLabel("Editor Font Family:"))
        self.font_combo = QComboBox()
        self.font_combo.addItems(["Consolas", "Courier New", "Segoe UI", "Inter", "Arial"])
        self.font_combo.setCurrentText(self.editor_font_family)
        self.font_combo.currentTextChanged.connect(self.on_font_family_changed)
        font_row.addWidget(self.font_combo)
        font_row.addStretch()
        style_lay.addLayout(font_row)

        # Font Size dropdown
        font_sz_row = QHBoxLayout()
        font_sz_row.addWidget(QLabel("Editor Font Size:"))
        self.font_sz_combo = QComboBox()
        self.font_sz_combo.addItems([str(x) for x in range(10, 25)])
        self.font_sz_combo.setCurrentText(str(self.editor_font_size))
        self.font_sz_combo.currentTextChanged.connect(self.on_font_size_changed)
        font_sz_row.addWidget(self.font_sz_combo)
        font_sz_row.addStretch()
        style_lay.addLayout(font_sz_row)

        layout.addWidget(style_group)

        # OCR Group Card
        ocr_group = QFrame()
        ocr_group.setObjectName("card")
        ocr_lay = QVBoxLayout(ocr_group)
        ocr_lay.addWidget(QLabel("<b>OCR Processing Preferences</b>"))

        # OCR Scale dropdown
        ocr_scale_row = QHBoxLayout()
        ocr_scale_row.addWidget(QLabel("Image Scaling Factor:"))
        self.ocr_scale_combo = QComboBox()
        self.ocr_scale_combo.addItems(["1.0", "1.5", "2.0", "3.0"])
        self.ocr_scale_combo.setCurrentText("2.0")
        self.ocr_scale_combo.currentTextChanged.connect(self.on_ocr_settings_changed)
        ocr_scale_row.addWidget(self.ocr_scale_combo)
        ocr_scale_row.addStretch()
        ocr_lay.addLayout(ocr_scale_row)

        # Preprocessing filters checkboxes
        ocr_filters_row = QHBoxLayout()
        self.ocr_gray_check = QCheckBox("Grayscale")
        self.ocr_gray_check.setChecked(False)
        self.ocr_gray_check.toggled.connect(self.on_ocr_settings_changed)

        self.ocr_clahe_check = QCheckBox("Contrast (CLAHE)")
        self.ocr_clahe_check.setChecked(False)
        self.ocr_clahe_check.toggled.connect(self.on_ocr_settings_changed)

        self.ocr_denoise_check = QCheckBox("Denoise")
        self.ocr_denoise_check.setChecked(False)
        self.ocr_denoise_check.toggled.connect(self.on_ocr_settings_changed)

        self.ocr_threshold_check = QCheckBox("Adaptive Threshold")
        self.ocr_threshold_check.setChecked(False)
        self.ocr_threshold_check.toggled.connect(self.on_ocr_settings_changed)

        self.ocr_sharp_check = QCheckBox("Sharpen")
        self.ocr_sharp_check.setChecked(False)
        self.ocr_sharp_check.toggled.connect(self.on_ocr_settings_changed)

        ocr_filters_row.addWidget(self.ocr_gray_check)
        ocr_filters_row.addWidget(self.ocr_clahe_check)
        ocr_filters_row.addWidget(self.ocr_denoise_check)
        ocr_filters_row.addWidget(self.ocr_threshold_check)
        ocr_filters_row.addWidget(self.ocr_sharp_check)
        ocr_filters_row.addStretch()
        ocr_lay.addLayout(ocr_filters_row)

        layout.addWidget(ocr_group)

        # API Group Card
        api_group = QFrame()
        api_group.setObjectName("card")
        api_lay = QVBoxLayout(api_group)
        api_lay.addWidget(QLabel("<b>OpenRouter API Credentials</b>"))

        from config import OPENROUTER_MODEL
        
        # API Key input
        api_key_row = QHBoxLayout()
        api_key_row.addWidget(QLabel("API Key Override:"))
        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.Password)
        self.api_key_input.setPlaceholderText("Paste OpenRouter API Key (loads from .env if empty)...")
        api_key_row.addWidget(self.api_key_input)
        api_lay.addLayout(api_key_row)

        # API Model Selector (QComboBox set to editable so it allows selecting defaults or typing custom models)
        api_model_row = QHBoxLayout()
        api_model_row.addWidget(QLabel("Active Model:"))
        self.api_model_combo = QComboBox()
        self.api_model_combo.setEditable(True)
        self.api_model_combo.addItems(self.load_models())
        self.api_model_combo.setCurrentText(OPENROUTER_MODEL)
        api_model_row.addWidget(self.api_model_combo)
        api_lay.addLayout(api_model_row)

        # Endpoint URL input
        from config import OPENROUTER_URL
        api_url_row = QHBoxLayout()
        api_url_row.addWidget(QLabel("Endpoint URL:"))
        self.api_url_input = QLineEdit()
        self.api_url_input.setText(OPENROUTER_URL)
        self.api_url_input.setPlaceholderText("Enter API base URL (e.g., https://openrouter.ai/api/v1)...")
        api_url_row.addWidget(self.api_url_input)
        api_lay.addLayout(api_url_row)

        # Save Button
        save_btn_row = QHBoxLayout()
        save_btn = QPushButton("Save Configurations")
        save_btn.clicked.connect(self.save_api_settings)
        save_btn_row.addWidget(save_btn)
        save_btn_row.addStretch()
        api_lay.addLayout(save_btn_row)

        layout.addWidget(api_group)
        layout.addStretch()
        self.views.addWidget(view)

    def on_theme_changed(self, theme_name):
        self.apply_theme(theme_name)

    def on_font_family_changed(self, font_name):
        self.editor_font_family = font_name
        self.apply_editor_font()

    def on_font_size_changed(self, size_str):
        self.editor_font_size = int(size_str)
        self.apply_editor_font()

    def on_ocr_settings_changed(self):
        try:
            scale = float(self.ocr_scale_combo.currentText())
            self.workflow.processor.scale = scale
            self.workflow.processor.use_grayscale = self.ocr_gray_check.isChecked()
            self.workflow.processor.use_clahe = self.ocr_clahe_check.isChecked()
            self.workflow.processor.use_denoise = self.ocr_denoise_check.isChecked()
            self.workflow.processor.use_threshold = self.ocr_threshold_check.isChecked()
            self.workflow.processor.use_sharpen = self.ocr_sharp_check.isChecked()
        except Exception as e:
            traceback.print_exc()

    def on_model_changed(self, model_name):
        import config
        config.OPENROUTER_MODEL = model_name
        # Update settings view model combo box if it exists
        if hasattr(self, 'api_model_combo'):
            self.api_model_combo.blockSignals(True)
            self.api_model_combo.setCurrentText(model_name)
            self.api_model_combo.blockSignals(False)

    def load_models(self):
        import json
        from pathlib import Path
        from config import BASE_DIR
        models_file = BASE_DIR / "models.json"
        
        default_models = [
            "gemini-1.5-flash",
            "openrouter/free",
            "meta-llama/llama-3.1-8b-instruct:free",
            "google/gemma-2-9b-it:free",
            "qwen/qwen-2-7b-instruct:free",
            "mistralai/mistral-7b-instruct:free",
            "nvidia/nemotron-4-340b-instruct:free",
            "microsoft/phi-3-medium-128k-instruct:free",
            "openai/gpt-4o-mini",
            "google/gemini-flash-1.5"
        ]
        
        if not models_file.exists():
            return default_models
            
        try:
            with open(models_file, "r", encoding="utf-8") as f:
                user_models = json.load(f)
                if isinstance(user_models, list) and user_models:
                    return [str(m).strip() for m in user_models if str(m).strip()]
                return default_models
        except Exception:
            return default_models

    def apply_editor_font(self):
        font = QFont(self.editor_font_family, self.editor_font_size)
        self.ocr_box.setFont(font)
        self.ai_box.setFont(font)
        self.hist_ocr_box.setFont(font)
        self.hist_ai_box.setFont(font)

    def save_api_settings(self):
        key = self.api_key_input.text().strip()
        url = self.api_url_input.text().strip()
        model = self.api_model_combo.currentText().strip()

        # If a Google API URL is entered, auto-correct it to the OpenAI compatibility endpoint
        if "googleapis.com" in url and not url.endswith("/openai/") and not url.endswith("/openai"):
            url = "https://generativelanguage.googleapis.com/v1beta/openai/"
            if hasattr(self, 'api_url_input'):
                self.api_url_input.setText(url)

        import config
        if key:
            config.OPENROUTER_API_KEY = key
        if url:
            config.OPENROUTER_URL = url
        if model:
            config.OPENROUTER_MODEL = model

        # Persist values back to .env file
        try:
            import os
            env_path = r"c:\Users\hp\Documents\App Projects\AI-Screen Assistant\.env"
            lines = []
            if os.path.exists(env_path):
                with open(env_path, "r", encoding="utf-8") as f:
                    lines = f.readlines()
            
            key_exists, url_exists, model_exists = False, False, False
            new_lines = []
            for line in lines:
                stripped = line.strip()
                if stripped.startswith("OPENROUTER_API_KEY="):
                    if key:
                        new_lines.append(f"OPENROUTER_API_KEY={key}\n")
                    else:
                        new_lines.append(line)
                    key_exists = True
                elif stripped.startswith("OPENROUTER_URL="):
                    if url:
                        new_lines.append(f"OPENROUTER_URL={url}\n")
                    else:
                        new_lines.append(line)
                    url_exists = True
                elif stripped.startswith("OPENROUTER_MODEL="):
                    if model:
                        new_lines.append(f"OPENROUTER_MODEL={model}\n")
                    else:
                        new_lines.append(line)
                    model_exists = True
                else:
                    new_lines.append(line)
                    
            if not key_exists and key:
                new_lines.append(f"OPENROUTER_API_KEY={key}\n")
            if not url_exists and url:
                new_lines.append(f"OPENROUTER_URL={url}\n")
            if not model_exists and model:
                new_lines.append(f"OPENROUTER_MODEL={model}\n")
                
            with open(env_path, "w", encoding="utf-8") as f:
                f.writelines(new_lines)
        except Exception as e:
            print(f"Error persisting .env configuration: {e}")

        # Re-instantiate OpenAI client with updated config credentials
        try:
            from openai import OpenAI
            self.workflow.ai.client = OpenAI(
                api_key=config.OPENROUTER_API_KEY,
                base_url=config.OPENROUTER_URL
            )
        except Exception as e:
            print(f"Error initializing OpenAI client: {e}")

        # Update toolbar dropdown
        if model:
            if hasattr(self, 'model_box'):
                self.model_box.blockSignals(True)
                model_list = [self.model_box.itemText(i) for i in range(self.model_box.count())]
                if model not in model_list:
                    self.model_box.addItem(model)
                self.model_box.setCurrentText(model)
                self.model_box.blockSignals(False)

        self.statusBar().showMessage("Configuration saved successfully!", 3000)

    # ==============================================================================
    # Capture Pipelines (Area, Window, Fullscreen)
    # ==============================================================================
    def start_capture(self):
        capture_type = self.capture_type_box.currentText()
        self.statusBar().showMessage(f"Capturing ({capture_type})...")
        self.hide()

        if capture_type == "Select Area":
            QTimer.singleShot(400, self.do_area_capture)
        elif capture_type == "Active Window":
            QTimer.singleShot(400, self.do_active_window_capture)
        else: # Fullscreen
            QTimer.singleShot(400, self.do_fullscreen_capture)

    def do_area_capture(self):
        self.selector = RegionSelector()
        self.selector.selection_finished.connect(self.process_capture)
        self.selector.selection_cancelled.connect(self.on_capture_cancelled)

    def on_capture_cancelled(self):
        self.show()
        self.statusBar().showMessage("Ready")

    def do_active_window_capture(self):
        try:
            # We fetch the active window immediately behind the assistant (now hidden)
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            
            # Retrieve exact visual coordinates (excluding shadow borders)
            rect = wintypes.RECT()
            DWMWA_EXTENDED_FRAME_BOUNDS = 9
            hr = ctypes.windll.dwmapi.DwmGetWindowAttribute(
                hwnd, DWMWA_EXTENDED_FRAME_BOUNDS, ctypes.byref(rect), ctypes.sizeof(rect)
            )
            if hr != 0:
                # Fallback to standard coordinates
                ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
            
            left = rect.left
            top = rect.top
            width = rect.right - rect.left
            height = rect.bottom - rect.top

            self.process_capture(left, top, width, height)

        except Exception as e:
            self.show()
            self.statusBar().showMessage("Error")
            QMessageBox.critical(self, "Capture Error", f"Active window capture failed: {e}")

    def do_fullscreen_capture(self):
        try:
            with mss.mss() as sct:
                monitor = sct.monitors[1]
                left = monitor["left"]
                top = monitor["top"]
                width = monitor["width"]
                height = monitor["height"]
            
            self.process_capture(left, top, width, height)

        except Exception as e:
            self.show()
            self.statusBar().showMessage("Error")
            QMessageBox.critical(self, "Capture Error", f"Fullscreen capture failed: {e}")

    def process_capture(self, left, top, width, height):
        if self.setting_question_area:
            self.setting_question_area = False
            self.show()
            if width <= 0 or height <= 0:
                self.statusBar().showMessage("MCQ: Cancelled area selection.")
                return
            self.auto_capture_rect = (left, top, width, height)
            self.statusBar().showMessage(f"MCQ: Question Area set to {width}x{height} pixels.")
            self.check_start_automator_ready()
            return

        if width <= 0 or height <= 0:
            self.show()
            self.statusBar().showMessage("Ready")
            return

        if self.ocr_thread is not None and self.ocr_thread.isRunning():
            return

        self.statusBar().showMessage("Running OCR...")
        self.set_ui_enabled(False)

        # Clear old states
        self.ocr_box.clear()
        self.ocr_box.setPlaceholderText("Extracting text from screen area...")
        self.chat_history = []
        self.ai_box.setHtml("<div style='color: #565f89; text-align: center; margin-top: 100px;'>Running OCR on screen area...</div>")

        # Start OCRWorker background thread
        self.ocr_thread = OCRWorker(self.workflow, left, top, width, height)
        self.ocr_thread.finished.connect(self.on_ocr_finished)
        self.ocr_thread.start()

    def on_ocr_finished(self, result):
        self.show()

        if not result["success"]:
            self.set_ui_enabled(True)
            self.statusBar().showMessage("Error")
            self.ai_box.setHtml("<div style='color: #f7768e; text-align: center; margin-top: 100px;'>OCR failed: no text detected.</div>")
            QMessageBox.warning(self, "OCR Failed", result.get("error", "No text detected in selected region."))
            return

        ocr_text = result["ocr_text"]
        self.ocr_box.setPlainText(ocr_text)

        if self.auto_gen_checkbox.isChecked():
            self.start_ai_generation()
        else:
            self.set_ui_enabled(True)
            self.statusBar().showMessage("Ready (Edit text & click Send)")
            self.ai_box.setHtml("<div style='color: #565f89; text-align: center; margin-top: 100px;'>Text extracted. Edit OCR content and click Send.</div>")

    # ==============================================================================
    # AI response pipelines (Initial and Chat Follow-ups)
    # ==============================================================================
    def start_ai_generation(self):
        if self.ai_thread is not None and self.ai_thread.isRunning():
            return

        text = self.ocr_box.toPlainText().strip()
        if not text:
            return

        model = self.model_box.currentText()
        self.statusBar().showMessage(f"Generating AI response using {model}...")
        self.set_ui_enabled(False)

        mode = self.mode_box.currentText().lower()

        # Build initial Chat History list (User first query)
        self.chat_history = []
        self.chat_history.append({"role": "system", "content": SYSTEM_PROMPT})
        
        # Formulate initial prompt
        template = PROMPTS.get(mode, PROMPTS["explain"])
        initial_prompt = template.format(text=text)
        self.chat_history.append({"role": "user", "content": initial_prompt})

        self.loading_index = 0
        self.loading_timer.start()
        self.update_chat_display()

        # Start AIWorker background thread
        self.ai_thread = AIWorker(self.workflow, self.chat_history, mode)
        self.ai_thread.finished.connect(self.on_ai_finished)
        self.ai_thread.start()

    def on_ai_finished(self, result):
        self.loading_timer.stop()
        self.set_ui_enabled(True)

        if not result["success"]:
            self.statusBar().showMessage("Error")
            # Remove the last user message from chat since it failed to generate response
            if self.chat_history and self.chat_history[-1]["role"] == "user":
                self.chat_history.pop()
            self.update_chat_display()
            QMessageBox.critical(self, "AI Generation Failed", result.get("error", "Failed to generate response."))
            return

        ai_response = result["ai_response"]
        self.chat_history.append({"role": "assistant", "content": ai_response})
        
        self.update_chat_display()
        self.statusBar().showMessage("Completed")

        # Save to history automatically (as required by original core/workflow)
        # We save the OCR text and the formatted chat text
        ocr_text = self.ocr_box.toPlainText().strip()
        self.workflow.history.save(ocr_text, self.get_chat_text())

        # Enable follow-up text fields
        self.followup_input.setEnabled(True)
        self.followup_send_btn.setEnabled(True)

    def send_followup(self):
        query = self.followup_input.text().strip()
        if not query or self.ai_thread is not None:
            return

        model = self.model_box.currentText()
        self.statusBar().showMessage(f"Generating response using {model}...")
        self.set_ui_enabled(False)
        self.followup_input.clear()

        # Add user query to conversation history
        self.chat_history.append({"role": "user", "content": query})
        self.loading_index = 0
        self.loading_timer.start()
        self.update_chat_display()

        # Run AIWorker
        mode = self.mode_box.currentText().lower()
        self.ai_thread = AIWorker(self.workflow, self.chat_history, mode)
        self.ai_thread.finished.connect(self.on_ai_finished)
        self.ai_thread.start()

    # ==============================================================================
    # Chat display and text generation utilities
    # ==============================================================================


    def animate_loading(self):
        self.loading_index = (self.loading_index + 1) % 4
        self.update_chat_display()

    def update_chat_display(self):
        """Generates HTML rendering of chat bubbles in a premium card structure."""
        theme_palette = THEMES[self.current_theme]
        html = ""

        for msg in self.chat_history:
            role = msg["role"]
            content = msg["content"].replace("\n", "<br>")

            if role == "system":
                continue

            if role == "user":
                html += f"""
                <div style="margin: 10px 0; text-align: right;">
                     <div style="background-color: {theme_palette["bubble_user"]}; 
                                 color: {theme_palette["bubble_user_text"]}; 
                                 border-radius: 12px; 
                                 padding: 10px 14px; 
                                 display: inline-block; 
                                 text-align: left; 
                                 max-width: 80%; 
                                 font-family: 'SF Pro Rounded', 'Nunito', 'Quicksand', 'Arial Rounded MT Bold', sans-serif;
                                 font-size: 13px;">
                         <b>You:</b><br>{content}
                     </div>
                </div>
                """
            else:
                html += f"""
                <div style="margin: 10px 0; text-align: left;">
                     <div style="background-color: {theme_palette["bubble_ai"]}; 
                                 color: {theme_palette["bubble_ai_text"]}; 
                                 border: 1px solid {theme_palette["card_border"]};
                                 border-radius: 12px; 
                                 padding: 10px 14px; 
                                 display: inline-block; 
                                 max-width: 85%;
                                 font-family: 'SF Pro Rounded', 'Nunito', 'Quicksand', 'Arial Rounded MT Bold', sans-serif;
                                 font-size: 13px;">
                         <b>Mello AI:</b><br>{content}
                     </div>
                </div>
                """

        # Append loading loader bubble if generating response
        if self.loading_timer.isActive():
            frames = [
                "✦ ✧ ✧ ✧",
                "✧ ✦ ✧ ✧",
                "✧ ✧ ✦ ✧",
                "✧ ✧ ✧ ✦"
            ]
            frame = frames[self.loading_index % len(frames)]
            html += f"""
            <div style="margin: 10px 0; text-align: left;">
                 <div style="background-color: {theme_palette["bubble_ai"]}; 
                             color: {theme_palette["bubble_ai_text"]}; 
                             border: 1px solid {theme_palette["card_border"]};
                             border-radius: 12px; 
                             padding: 10px 14px; 
                             display: inline-block; 
                             max-width: 85%;
                             font-family: 'SF Pro Rounded', 'Nunito', 'Quicksand', 'Arial Rounded MT Bold', sans-serif;
                             font-size: 13px;">
                     <b>Mello AI:</b><br>
                     <span style="color: {theme_palette["accent"]}; font-weight: bold; font-family: monospace; font-size: 14px; letter-spacing: 2px;">{frame}</span>
                 </div>
            </div>
            """

        # Fallback if empty
        if not html:
            html = "<div style='color: #565f89; text-align: center; margin-top: 100px;'>No conversation yet. Click Capture to start.</div>"

        self.ai_box.setHtml(html)
        
        # Scroll to the bottom of the conversation thread
        scroll = self.ai_box.verticalScrollBar()
        QTimer.singleShot(20, lambda: scroll.setValue(scroll.maximum()))

    def get_chat_text(self):
        """Converts chat history array to plain text string for storage."""
        text = ""
        for msg in self.chat_history:
            role = msg["role"]
            content = msg["content"]
            if role == "system":
                continue
            name = "You" if role == "user" else "Mello AI"
            text += f"{name}: {content}\n\n"
        return text.strip()

    # ==============================================================================
    # History Log Actions
    # ==============================================================================
    def refresh_history(self):
        self.history_list.clear()
        entries = self.workflow.history.load()
        for idx, entry in enumerate(entries):
            timestamp = entry.get("timestamp", "No Date")
            ocr_text = entry.get("ocr", "")[:35].replace("\n", " ").strip()
            self.history_list.addItem(f"{idx + 1}. [{timestamp}] {ocr_text}...")

    def on_history_item_clicked(self):
        idx = self.history_list.currentRow()
        entries = self.workflow.history.load()
        if 0 <= idx < len(entries):
            entry = entries[idx]
            self.hist_ocr_box.setPlainText(entry.get("ocr", ""))
            self.hist_ai_box.setPlainText(entry.get("ai", ""))

    def load_history_to_workspace(self):
        idx = self.history_list.currentRow()
        entries = self.workflow.history.load()
        if 0 <= idx < len(entries):
            entry = entries[idx]
            ocr_text = entry.get("ocr", "")
            ai_conversation = entry.get("ai", "")
            
            # Setup workspace variables
            self.ocr_box.setPlainText(ocr_text)
            
            # Reconstruct chat_history list from text log
            self.chat_history = []
            self.chat_history.append({"role": "system", "content": SYSTEM_PROMPT})
            
            # Parse text back to structured chat if possible
            turns = ai_conversation.split("\n\n")
            has_messages = False
            for turn in turns:
                if turn.startswith("You: "):
                    self.chat_history.append({"role": "user", "content": turn[5:]})
                    has_messages = True
                elif turn.startswith("Mello AI: "):
                    self.chat_history.append({"role": "assistant", "content": turn[10:]})
                    has_messages = True
            
            # Fallback if parsing failed
            if not has_messages:
                self.chat_history.append({"role": "user", "content": f"[Loaded Text]\n{ocr_text}"})
                self.chat_history.append({"role": "assistant", "content": ai_conversation})

            self.update_chat_display()

            # Enable input fields
            self.followup_input.setEnabled(True)
            self.followup_send_btn.setEnabled(True)

            # Switch view back to workspace
            self.sidebar_buttons[0].click()
            self.statusBar().showMessage("History loaded into workspace.", 3000)

    def clear_history(self):
        ret = QMessageBox.question(
            self,
            "Clear Scan History",
            "Are you sure you want to delete all historical logs? This action is permanent.",
            QMessageBox.Yes | QMessageBox.No
        )
        if ret == QMessageBox.Yes:
            self.workflow.history.clear()
            self.hist_ocr_box.clear()
            self.hist_ai_box.clear()
            self.refresh_history()
            self.statusBar().showMessage("History cleared.", 3000)

    # ==============================================================================
    # UI Control States & Helpers
    # ==============================================================================
    def set_ui_enabled(self, enabled: bool):
        self.capture_btn.setEnabled(enabled)
        self.capture_type_box.setEnabled(enabled)
        self.mode_box.setEnabled(enabled)
        if hasattr(self, 'model_box'):
            self.model_box.setEnabled(enabled)
        self.auto_gen_checkbox.setEnabled(enabled)
        self.clear_btn.setEnabled(enabled)
        self.ocr_box.setReadOnly(not enabled)
        
        # Follow-up inputs
        has_chat = len(self.chat_history) > 1
        self.followup_input.setEnabled(enabled and has_chat)
        self.followup_send_btn.setEnabled(enabled and has_chat)

        if enabled:
            self.on_ocr_text_changed()
        else:
            self.send_btn.setEnabled(False)

    def on_ocr_text_changed(self):
        if self.ocr_thread is None and self.ai_thread is None:
            has_text = bool(self.ocr_box.toPlainText().strip())
            self.send_btn.setEnabled(has_text)

    def copy_ocr_text(self):
        text = self.ocr_box.toPlainText()
        if text.strip():
            ClipboardManager.copy(text)
            self.statusBar().showMessage("OCR text copied!", 2000)

    def copy_ai_response(self):
        # We only copy the last assistant message
        if self.chat_history:
            last_msg = self.chat_history[-1]
            if last_msg["role"] == "assistant":
                ClipboardManager.copy(last_msg["content"])
                self.statusBar().showMessage("Last AI response copied!", 2000)
                return
        
        # Fallback to copy the entire chat text
        chat_text = self.get_chat_text()
        if chat_text:
            ClipboardManager.copy(chat_text)
            self.statusBar().showMessage("Entire chat log copied!", 2000)

    def clear_all(self):
        self.chat_history = []
        self.ocr_box.clear()
        self.ai_box.setHtml("<div style='color: #565f89; text-align: center; margin-top: 100px;'>No conversation yet. Click Capture to start.</div>")
        self.followup_input.clear()
        self.followup_input.setEnabled(False)
        self.followup_send_btn.setEnabled(False)
        self.statusBar().showMessage("Ready")

    def closeEvent(self, event):
        # Terminate any running background threads cleanly before exiting
        if self.ocr_thread and self.ocr_thread.isRunning():
            self.ocr_thread.terminate()
            self.ocr_thread.wait()
        if self.ai_thread and self.ai_thread.isRunning():
            self.ai_thread.terminate()
            self.ai_thread.wait()
            
        # Clean up markers
        for marker in self.markers.values():
            marker.close()
        if self.stop_bar:
            self.stop_bar.close()
            
        event.accept()
        from PySide6.QtWidgets import QApplication
        QApplication.quit()

    def on_mcq_auto_toggled(self, checked):
        self.auto_toolbar_widget.setVisible(checked)
        if not checked:
            # Clean up and close all markers
            for marker in self.markers.values():
                marker.close()
            self.markers = {}
            self.marker_coords = {}
            if self.stop_bar:
                self.stop_bar.close()
                self.stop_bar = None
            self.automation_active = False
            self.start_auto_btn.setEnabled(False)

    # ==============================================================================
    # MCQ Automation Operations
    # ==============================================================================
    def set_auto_question_area(self):
        self.setting_question_area = True
        self.statusBar().showMessage("MCQ: Select the question screen region...")
        self.hide()
        QTimer.singleShot(400, self.do_area_capture)

    def setup_automation_markers(self):
        # Clear existing markers
        for marker in self.markers.values():
            marker.close()
        self.markers = {}
        
        count = int(self.num_options_combo.currentText())
        screen = QApplication.primaryScreen().geometry()
        
        # Position floating markers
        for i in range(count):
            label = chr(65 + i) # A, B, C, D...
            marker = DragMarker(label, self)
            marker.move(screen.width() // 2 - 200 + i * 55, screen.height() // 2 - 100)
            marker.show()
            self.markers[label] = marker
            
        # Add NEXT marker
        next_marker = DragMarker("NEXT", self)
        next_marker.move(screen.width() // 2 - 200 + count * 55, screen.height() // 2 - 100)
        next_marker.show()
        self.markers["NEXT"] = next_marker
        
        self.check_start_automator_ready()
        
        QMessageBox.information(
            self,
            "Draggable Markers Placed",
            "Option markers A, B, C, D... and NEXT have been placed in the center of your screen.\n\n"
            "1. Drag each marker over its corresponding button/checkbox on your screen.\n"
            "2. Drag the NEXT marker over the 'Next Question' button.\n"
            "3. Click 'Start MCQ Automator' once everything is set."
        )

    def check_start_automator_ready(self):
        ready = (self.auto_capture_rect is not None) and (len(self.markers) > 0)
        self.start_auto_btn.setEnabled(ready)

    def start_mcq_automation(self):
        # Save marker center positions (logical coordinates)
        self.marker_coords = {}
        for label, marker in self.markers.items():
            self.marker_coords[label] = marker.geometry().center()
            marker.hide() # Hide markers so they don't intercept/block simulated clicks
            
        self.automation_active = True
        self.statusBar().showMessage("MCQ Automator Started")
        
        # Show floating Stop Panel
        self.stop_bar = AutomationStopBar()
        self.stop_bar.stop_clicked.connect(self.stop_mcq_automation)
        self.stop_bar.show()
        
        # Start the loop
        QTimer.singleShot(500, self.auto_step_capture)

    def stop_mcq_automation(self):
        self.automation_active = False
        self.statusBar().showMessage("MCQ Automator Stopped")
        
        if self.stop_bar:
            self.stop_bar.close()
            self.stop_bar = None
            
        for marker in self.markers.values():
            marker.show()
            
        self.show()

    def auto_step_capture(self):
        if not self.automation_active:
            return
            
        self.hide()
        QTimer.singleShot(400, self.auto_do_capture)

    def auto_do_capture(self):
        if not self.automation_active:
            return
            
        left, top, width, height = self.auto_capture_rect
        self.statusBar().showMessage("Running OCR (Automated)...")
        
        self.ocr_thread = OCRWorker(self.workflow, left, top, width, height)
        self.ocr_thread.finished.connect(self.auto_on_ocr_finished)
        self.ocr_thread.start()

    def auto_on_ocr_finished(self, result):
        self.ocr_thread.deleteLater()
        self.ocr_thread = None
        
        if not self.automation_active:
            return
            
        self.show()
        
        if not result["success"]:
            # If OCR failed, wait 3 seconds and retry (might be loading screen)
            self.statusBar().showMessage("OCR failed to find text. Retrying in 3 seconds...")
            QTimer.singleShot(3000, self.auto_step_capture)
            return
            
        ocr_text = result["ocr_text"]
        self.ocr_box.setPlainText(ocr_text)
        
        # Format MCQ question request for AI
        from core.ai.prompts import SYSTEM_PROMPT
        self.chat_history = []
        self.chat_history.append({"role": "system", "content": SYSTEM_PROMPT})
        
        prompt_instr = (
            "Answer the following multiple-choice question.\n"
            "IMPORTANT: You MUST start your response with the text 'ANSWER: [A/B/C/D]' on the very first line.\n\n"
            f"Question:\n{ocr_text}\n\n"
            "Provide:\n1. Correct option\n2. Explanation"
        )
        self.chat_history.append({"role": "user", "content": prompt_instr})
        self.update_chat_display()
        
        model = self.model_box.currentText()
        self.statusBar().showMessage(f"Querying AI using {model} (Automated)...")
        
        self.ai_thread = AIWorker(self.workflow, self.chat_history, "mcq")
        self.ai_thread.finished.connect(self.auto_on_ai_finished)
        self.ai_thread.start()

    def auto_on_ai_finished(self, result):
        if self.ai_thread is not None:
            self.ai_thread = None
        
        if not self.automation_active:
            return
            
        if not result["success"]:
            self.statusBar().showMessage("AI generation failed. Stopped.")
            self.stop_mcq_automation()
            QMessageBox.critical(self, "AI Error", "Automated AI generation failed. Stopped.")
            return
            
        ai_response = result["ai_response"]
        self.chat_history.append({"role": "assistant", "content": ai_response})
        self.update_chat_display()
        
        # Save log to history
        self.workflow.history.save(self.ocr_box.toPlainText(), self.get_chat_text())
        
        # Parse option letter
        option = self.parse_mcq_option(ai_response)
        if option and option in self.marker_coords:
            self.statusBar().showMessage(f"AI Answer: {option}. Clicking option...")
            pos = self.marker_coords[option]
            self.simulate_click(pos.x(), pos.y())
            
            # Wait 1.5s, then click next question
            QTimer.singleShot(1500, self.auto_click_next)
        else:
            self.stop_mcq_automation()
            if not option:
                self.statusBar().showMessage("Could not parse a valid option (A-D) from AI response. Stopped.")
                QMessageBox.warning(
                    self, 
                    "Automation Paused", 
                    "Could not parse a valid option letter (A, B, C, or D) from the AI response.\n\n"
                    f"AI Raw Response:\n{ai_response}"
                )
            else:
                self.statusBar().showMessage(f"Option '{option}' marker not set. Stopped.")
                QMessageBox.warning(
                    self, 
                    "Automation Paused", 
                    f"AI selected option '{option}', but the marker for '{option}' has not been set on the screen.\n\n"
                    "Please set the markers for all options and try again."
                )

    def parse_mcq_option(self, text):
        import re
        cleaned = text.strip().upper()
        
        # 1. Search for ANSWER: A/B/C/D, optionally wrapped in brackets or asterisks
        match = re.search(r"ANSWER:\s*\*?\[?([A-D])\]?\*?", cleaned)
        if match:
            return match.group(1)
            
        # 2. Search for CORRECT OPTION: A/B/C/D or OPTION: A/B/C/D
        match = re.search(r"(?:CORRECT\s+)?OPTION:\s*\*?\[?([A-D])\]?\*?", cleaned)
        if match:
            return match.group(1)
            
        # 3. Search for bold letter like **A** or **B** or (A) or (B) or [A] or [B]
        match = re.search(r"\*\*([A-D])\*\*", cleaned)
        if match:
            return match.group(1)
        match = re.search(r"\(([A-D])\)", cleaned)
        if match:
            return match.group(1)
        match = re.search(r"\[([A-D])\]", cleaned)
        if match:
            return match.group(1)

        # 4. Search for a line starting with an option letter like A., B. or A)
        match = re.search(r"^(?:✦\s*)?([A-D])[\.\)]", cleaned, re.MULTILINE)
        if match:
            return match.group(1)
            
        # 5. Fallback to any isolated A, B, C, D word boundary
        match = re.search(r"\b([A-D])\b", cleaned)
        if match:
            return match.group(1)
            
        return None

    def auto_click_next(self):
        if not self.automation_active:
            return
            
        if "NEXT" in self.marker_coords:
            self.statusBar().showMessage("Clicking NEXT button...")
            pos = self.marker_coords["NEXT"]
            self.simulate_click(pos.x(), pos.y())
            
            # Wait 2.5s to load next question, then capture
            QTimer.singleShot(2500, self.auto_step_capture)
        else:
            self.statusBar().showMessage("NEXT marker not set. Stopped.")
            self.stop_mcq_automation()

    def simulate_click(self, x_logical, y_logical):
        import ctypes
        import time
        
        dpr = self.devicePixelRatio()
        x_physical = int(x_logical * dpr)
        y_physical = int(y_logical * dpr)
        
        # Save current cursor position
        class POINT(ctypes.Structure):
            _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
        orig_pos = POINT()
        ctypes.windll.user32.GetCursorPos(ctypes.byref(orig_pos))
        
        # Move mouse and click
        ctypes.windll.user32.SetCursorPos(x_physical, y_physical)
        # MOUSEEVENTF_LEFTDOWN = 0x0002
        # MOUSEEVENTF_LEFTUP = 0x0004
        ctypes.windll.user32.mouse_event(0x0002, 0, 0, 0, 0)
        time.sleep(0.08)
        ctypes.windll.user32.mouse_event(0x0004, 0, 0, 0, 0)
        
        # Restore cursor position
        time.sleep(0.1)
        ctypes.windll.user32.SetCursorPos(orig_pos.x, orig_pos.y)