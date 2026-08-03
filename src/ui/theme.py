"""
Dark theme design system for Tiffin Hisab.
Colors:
- Background: #0F172A (Slate 900)
- Surface / Cards: #1E293B (Slate 800)
- Input Background: #0B1120 (Slate 950)
- Surface Border: #334155 (Slate 700)
- Primary Accent: #2563EB (Blue 600) / #3B82F6 (Blue 500)
- Secondary Accent: #06B6D4 (Cyan 500)
- Success: #10B981 (Emerald 500)
- Warning: #F59E0B (Amber 500)
- Danger: #EF4444 (Red 500)
- Text Primary: #F8FAFC (Slate 50)
- Text Secondary: #E2E8F0 (Slate 200)
- Text Muted: #94A3B8 (Slate 400)
"""

DARK_STYLESHEET = """
QMainWindow, QDialog {
    background-color: #0F172A;
    color: #F8FAFC;
    font-family: 'Segoe UI', 'Inter', -apple-system, sans-serif;
}

QWidget {
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
    color: #F8FAFC;
}

QLabel {
    color: #F8FAFC;
}

/* Scrollbars */
QScrollBar:vertical {
    border: none;
    background: #0F172A;
    width: 8px;
    margin: 0px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #334155;
    min-height: 20px;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #475569;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    border: none;
    background: #0F172A;
    height: 8px;
    margin: 0px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal {
    background: #334155;
    min-width: 20px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal:hover {
    background: #475569;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

/* Inputs & Controls */
QLineEdit, QSpinBox, QDoubleSpinBox, QDateEdit, QComboBox {
    background-color: #0B1120;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 10px 14px;
    color: #F8FAFC;
    font-size: 14px;
    font-weight: 500;
    selection-background-color: #2563EB;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus, QComboBox:focus {
    border: 2px solid #3B82F6;
    background-color: #162032;
}

QLineEdit::placeholder {
    color: #64748B;
}

QSpinBox::up-button, QSpinBox::down-button, 
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button, 
QDateEdit::up-button, QDateEdit::down-button {
    background-color: #1E293B;
    border: none;
    width: 22px;
    border-radius: 4px;
    margin: 2px;
}
QSpinBox::up-button:hover, QSpinBox::down-button:hover, 
QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover, 
QDateEdit::up-button:hover, QDateEdit::down-button:hover {
    background-color: #334155;
}

QComboBox::drop-down {
    border: none;
    width: 26px;
}
QComboBox QAbstractItemView {
    background-color: #1E293B;
    border: 1px solid #334155;
    selection-background-color: #2563EB;
    color: #F8FAFC;
    padding: 6px;
    border-radius: 6px;
}

/* Buttons */
QPushButton {
    background-color: #2563EB;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    font-size: 13px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #1D4ED8;
}
QPushButton:pressed {
    background-color: #1E40AF;
}
QPushButton:disabled {
    background-color: #334155;
    color: #64748B;
}

QPushButton#btn_secondary {
    background-color: #334155;
    color: #F8FAFC;
}
QPushButton#btn_secondary:hover {
    background-color: #475569;
}

QPushButton#btn_success {
    background-color: #10B981;
    color: #FFFFFF;
}
QPushButton#btn_success:hover {
    background-color: #059669;
}

QPushButton#btn_danger {
    background-color: #EF4444;
    color: #FFFFFF;
}
QPushButton#btn_danger:hover {
    background-color: #DC2626;
}

/* Table Widget */
QTableWidget {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 8px;
    gridline-color: #2D3748;
    selection-background-color: #1E40AF;
    selection-color: #FFFFFF;
}
QTableWidget::item {
    padding: 10px 14px;
    border-bottom: 1px solid #334155;
    color: #F8FAFC;
    font-size: 13px;
}
QTableWidget::item:alternate {
    background-color: #151D2A;
}
QHeaderView::section {
    background-color: #0B1120;
    color: #38BDF8;
    padding: 12px 14px;
    border: none;
    border-bottom: 2px solid #334155;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

/* Group Boxes & Cards */
QGroupBox {
    border: 1px solid #334155;
    border-radius: 8px;
    margin-top: 14px;
    padding-top: 16px;
    font-weight: bold;
    color: #38BDF8;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 8px;
    background-color: #0F172A;
}

/* Checkboxes */
QCheckBox {
    spacing: 10px;
    color: #F8FAFC;
    font-size: 13px;
    font-weight: 500;
    padding: 6px 10px;
    border-radius: 6px;
}
QCheckBox:hover {
    background-color: #1E293B;
}
QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border-radius: 5px;
    border: 2px solid #475569;
    background-color: #0B1120;
}
QCheckBox::indicator:checked {
    background-color: #2563EB;
    border-color: #3B82F6;
}

/* Status Bar */
QStatusBar {
    background-color: #0B1120;
    color: #94A3B8;
    border-top: 1px solid #1E293B;
}
"""
