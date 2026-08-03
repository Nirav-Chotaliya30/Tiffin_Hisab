from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox
)
from PySide6.QtCore import Qt
from src.services.people_service import PeopleService
from src.ui.dialogs.person_dialog import PersonDialog
from src.ui.components.confirm_dialog import ConfirmDialog

class PeopleView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # Header Bar: Search & Add Button
        top_bar = QHBoxLayout()
        top_bar.setSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Search person by name or phone...")
        self.search_input.textChanged.connect(self._filter_table)
        top_bar.addWidget(self.search_input)

        add_btn = QPushButton("👥  + Add Person")
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.clicked.connect(self._on_add_person)
        top_bar.addWidget(add_btn)

        layout.addLayout(top_bar)

        # People Table
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Phone", "Status", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed)
        self.table.setColumnWidth(4, 220)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)

        layout.addWidget(self.table)

        self.all_people = []

    def refresh_data(self):
        self.all_people = PeopleService.get_all_people(include_disabled=True)
        self._filter_table()

    def _filter_table(self):
        query = self.search_input.text().strip().lower()
        filtered = [
            p for p in self.all_people
            if query in p.name.lower() or (p.phone and query in p.phone.lower())
        ]

        self.table.setRowCount(0)
        for row_idx, p in enumerate(filtered):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(f"#{p.id}"))
            self.table.setItem(row_idx, 1, QTableWidgetItem(p.name))
            self.table.setItem(row_idx, 2, QTableWidgetItem(p.phone or "-"))

            status_str = "Active" if p.is_active else "Disabled"
            status_item = QTableWidgetItem(status_str)
            status_item.setForeground(Qt.green if p.is_active else Qt.gray)
            status_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 3, status_item)

            # Action Buttons Cell
            actions_widget = QWidget()
            act_layout = QHBoxLayout(actions_widget)
            act_layout.setContentsMargins(4, 2, 4, 2)
            act_layout.setSpacing(6)

            # Edit Button
            edit_btn = QPushButton("Edit")
            edit_btn.setCursor(Qt.PointingHandCursor)
            edit_btn.setStyleSheet("padding: 4px 8px; font-size: 11px;")
            edit_btn.clicked.connect(lambda _, pid=p.id: self._on_edit_person(pid))
            act_layout.addWidget(edit_btn)

            # Toggle Status Button
            toggle_str = "Disable" if p.is_active else "Enable"
            toggle_btn = QPushButton(toggle_str)
            toggle_btn.setObjectName("btn_secondary")
            toggle_btn.setCursor(Qt.PointingHandCursor)
            toggle_btn.setStyleSheet("padding: 4px 8px; font-size: 11px;")
            toggle_btn.clicked.connect(lambda _, pid=p.id: self._on_toggle_person(pid))
            act_layout.addWidget(toggle_btn)

            # Delete Button
            del_btn = QPushButton("Delete")
            del_btn.setObjectName("btn_danger")
            del_btn.setCursor(Qt.PointingHandCursor)
            del_btn.setStyleSheet("padding: 4px 8px; font-size: 11px;")
            del_btn.clicked.connect(lambda _, pid=p.id: self._on_delete_person(pid))
            act_layout.addWidget(del_btn)

            self.table.setCellWidget(row_idx, 4, actions_widget)

    def _on_add_person(self):
        dlg = PersonDialog(parent=self)
        if dlg.exec() == PersonDialog.Accepted:
            self.refresh_data()

    def _on_edit_person(self, person_id: int):
        dlg = PersonDialog(person_id=person_id, parent=self)
        if dlg.exec() == PersonDialog.Accepted:
            self.refresh_data()

    def _on_toggle_person(self, person_id: int):
        success, msg = PeopleService.toggle_person_active(person_id)
        if success:
            self.refresh_data()

    def _on_delete_person(self, person_id: int):
        p = PeopleService.get_person_by_id(person_id)
        if not p:
            return

        confirm = ConfirmDialog(
            "Confirm Delete",
            f"Are you sure you want to delete '{p.name}'?",
            is_danger=True,
            parent=self
        )
        if confirm.exec() == ConfirmDialog.Accepted:
            success, msg = PeopleService.delete_person(person_id)
            if success:
                QMessageBox.information(self, "Success", msg)
                self.refresh_data()
            else:
                QMessageBox.warning(self, "Cannot Delete Person", msg)
