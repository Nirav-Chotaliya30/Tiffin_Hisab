import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget, QStatusBar, QLabel
)
from PySide6.QtCore import Qt, QKeyCombination
from PySide6.QtGui import QIcon, QShortcut, QKeySequence

from src.ui.theme import DARK_STYLESHEET
from src.ui.components.sidebar import Sidebar
from src.ui.components.header_bar import HeaderBar

from src.ui.views import (
    DashboardView, PeopleView, AddEntryView, HistoryView,
    PersonSummaryView, MonthlyReportView, SettlementView,
    SettingsView, BackupView
)
from src.database.connection import get_default_db_path, init_db
from src.services.people_service import PeopleService

class MainWindow(QMainWindow):
    PAGE_TITLES = [
        "Dashboard Overview",
        "Manage People & Friends",
        "Add Daily Tiffin Entry",
        "Tiffin Entry History",
        "Person Expense Ledger",
        "Monthly Expense Report",
        "Settlement & Payments",
        "Application Settings",
        "Database Backup & Restore"
    ]

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tiffin Hisab - Desktop Expense Manager")
        self.resize(1200, 760)
        self.setMinimumSize(960, 600)

        # Set Window Icon
        icon_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "app_icon.png"))
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # Main Layout Container
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. Left Sidebar Navigation
        self.sidebar = Sidebar(self)
        main_layout.addWidget(self.sidebar)

        # 2. Right Main Section Container
        right_container = QWidget()
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # Top Header Bar
        self.header_bar = HeaderBar(self)
        right_layout.addWidget(self.header_bar)

        # Stacked Views Widget
        self.stacked_widget = QStackedWidget()

        self.view_dashboard = DashboardView()
        self.view_people = PeopleView()
        self.view_add_entry = AddEntryView()
        self.view_history = HistoryView()
        self.view_person_summary = PersonSummaryView()
        self.view_monthly_report = MonthlyReportView()
        self.view_settlement = SettlementView()
        self.view_settings = SettingsView()
        self.view_backup = BackupView()

        self.views = [
            self.view_dashboard,
            self.view_people,
            self.view_add_entry,
            self.view_history,
            self.view_person_summary,
            self.view_monthly_report,
            self.view_settlement,
            self.view_settings,
            self.view_backup
        ]

        for v in self.views:
            self.stacked_widget.addWidget(v)

        right_layout.addWidget(self.stacked_widget)
        main_layout.addWidget(right_container)

        # 3. Status Bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self.lbl_status_msg = QLabel("Ready")
        self.lbl_db_status = QLabel("🟢 Local DB Active")
        self.lbl_active_people = QLabel("Active Friends: 0")

        self.status_bar.addWidget(self.lbl_status_msg, stretch=1)
        self.status_bar.addPermanentWidget(self.lbl_active_people)
        self.status_bar.addPermanentWidget(self.lbl_db_status)

        # Connect Signals
        self.sidebar.page_changed.connect(self.switch_page)
        self.header_bar.refresh_requested.connect(self.refresh_current_view)
        self.view_dashboard.navigate_requested.connect(self.switch_page)
        self.view_add_entry.entry_saved.connect(self._on_entry_saved)

        # Keyboard Shortcuts
        self._setup_shortcuts()

        # Initialize DB & Seed data if empty
        init_db()
        self._seed_default_data_if_empty()

        # Load initial page
        self.switch_page(0)

    def _setup_shortcuts(self):
        # F5 - Refresh
        shortcut_refresh = QShortcut(QKeySequence("F5"), self)
        shortcut_refresh.activated.connect(self.refresh_current_view)

        # Ctrl+N - New Entry
        shortcut_new = QShortcut(QKeySequence("Ctrl+N"), self)
        shortcut_new.activated.connect(lambda: self.switch_page(2))

        # Ctrl+F - History Search
        shortcut_history = QShortcut(QKeySequence("Ctrl+F"), self)
        shortcut_history.activated.connect(lambda: self.switch_page(3))

        # Ctrl+P - Manage People
        shortcut_people = QShortcut(QKeySequence("Ctrl+P"), self)
        shortcut_people.activated.connect(lambda: self.switch_page(1))

    def switch_page(self, index: int):
        if 0 <= index < len(self.views):
            self.stacked_widget.setCurrentIndex(index)
            self.sidebar.set_active_page(index)
            self.header_bar.set_title(self.PAGE_TITLES[index])
            self.refresh_current_view()

    def refresh_current_view(self):
        curr_view = self.stacked_widget.currentWidget()
        if hasattr(curr_view, "refresh_data"):
            curr_view.refresh_data()

        # Update status bar info
        active_count = len(PeopleService.get_all_people(include_disabled=False))
        self.lbl_active_people.setText(f"Active Friends: {active_count}")
        self.lbl_status_msg.setText("Refreshed successfully")

    def _on_entry_saved(self):
        # Automatically switch to History view after saving an entry
        self.switch_page(3)

    def _seed_default_data_if_empty(self):
        # If no people exist, seed example default people: Nirav, Bhavesh, Laksh, Jenish
        existing = PeopleService.get_all_people(include_disabled=True)
        if not existing:
            default_names = ["Nirav", "Bhavesh", "Laksh", "Jenish"]
            for name in default_names:
                PeopleService.create_person(name)
