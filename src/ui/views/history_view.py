import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QFileDialog
)
from PySide6.QtCore import Qt
from src.services.entry_service import EntryService
from src.services.people_service import PeopleService
from src.ui.dialogs.view_entry_dialog import ViewEntryDialog
from src.ui.dialogs.entry_dialog import EntryEditDialog
from src.ui.components.confirm_dialog import ConfirmDialog
from src.utils.excel_exporter import ExcelExporter
from src.utils.helpers import format_date

class HistoryView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # Filters Bar
        filters_bar = QHBoxLayout()
        filters_bar.setSpacing(12)

        # Search Text
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search history by date, notes, or person...")
        self.search_input.textChanged.connect(self._apply_filters)
        filters_bar.addWidget(self.search_input, stretch=2)

        # Person Filter ComboBox
        self.person_combo = QComboBox()
        self.person_combo.currentIndexChanged.connect(self._apply_filters)
        filters_bar.addWidget(self.person_combo, stretch=1)

        # Month Filter ComboBox
        self.month_combo = QComboBox()
        self.month_combo.addItem("All Months", 0)
        months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
        for idx, m in enumerate(months, 1):
            self.month_combo.addItem(m, idx)
        self.month_combo.currentIndexChanged.connect(self._apply_filters)
        filters_bar.addWidget(self.month_combo, stretch=1)

        # Export Excel Button
        export_btn = QPushButton("📥  Export Excel")
        export_btn.setObjectName("btn_secondary")
        export_btn.setCursor(Qt.PointingHandCursor)
        export_btn.clicked.connect(self._on_export_excel)
        filters_bar.addWidget(export_btn)

        layout.addLayout(filters_bar)

        # History Table
        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Date", "Tiffins", "Food Bill", "Chhas", "Total Expense", "Per Person Share", "Actions"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(7, QHeaderView.Fixed)
        self.table.setColumnWidth(7, 210)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)

        layout.addWidget(self.table)

        self.all_entries = []

    def refresh_data(self):
        # Refresh person filter list
        self.person_combo.blockSignals(True)
        self.person_combo.clear()
        self.person_combo.addItem("All People", None)
        people = PeopleService.get_all_people(include_disabled=True)
        for p in people:
            self.person_combo.addItem(p.name, p.id)
        self.person_combo.blockSignals(False)

        self.all_entries = EntryService.get_entries()
        self._apply_filters()

    def _apply_filters(self):
        query = self.search_input.text().strip().lower()
        selected_person_id = self.person_combo.currentData()
        selected_month = self.month_combo.currentData()

        filtered = []
        for e in self.all_entries:
            # Person filter check
            if selected_person_id is not None:
                pids = {p.person_id for p in e.participants}
                if selected_person_id not in pids:
                    continue

            # Month filter check
            if selected_month and e.entry_date.month != selected_month:
                continue

            # Query text check
            if query:
                date_str = format_date(e.entry_date).lower()
                notes_str = (e.notes or "").lower()
                part_names = " ".join([p.person.name.lower() for p in e.participants if p.person])
                if query not in date_str and query not in notes_str and query not in part_names:
                    continue

            filtered.append(e)

        self.table.setRowCount(0)
        for row_idx, e in enumerate(filtered):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(f"#{e.id}"))
            self.table.setItem(row_idx, 1, QTableWidgetItem(format_date(e.entry_date)))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(e.num_tiffins)))
            self.table.setItem(row_idx, 3, QTableWidgetItem(f"₹{e.total_food_bill:.2f}"))
            self.table.setItem(row_idx, 4, QTableWidgetItem(f"₹{e.chhas_amount:.2f}"))

            tot_bill = e.total_food_bill + e.chhas_amount
            tot_item = QTableWidgetItem(f"₹{tot_bill:.2f}")
            tot_item.setForeground(Qt.cyan)
            self.table.setItem(row_idx, 5, tot_item)

            share_item = QTableWidgetItem(f"₹{e.total_per_person:.2f}")
            share_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 6, share_item)

            # Action buttons cell
            actions_widget = QWidget()
            act_layout = QHBoxLayout(actions_widget)
            act_layout.setContentsMargins(4, 2, 4, 2)
            act_layout.setSpacing(4)

            view_btn = QPushButton("View")
            view_btn.setStyleSheet("padding: 4px 6px; font-size: 11px;")
            view_btn.setCursor(Qt.PointingHandCursor)
            view_btn.clicked.connect(lambda _, eid=e.id: self._on_view_entry(eid))
            act_layout.addWidget(view_btn)

            edit_btn = QPushButton("Edit")
            edit_btn.setObjectName("btn_secondary")
            edit_btn.setStyleSheet("padding: 4px 6px; font-size: 11px;")
            edit_btn.setCursor(Qt.PointingHandCursor)
            edit_btn.clicked.connect(lambda _, eid=e.id: self._on_edit_entry(eid))
            act_layout.addWidget(edit_btn)

            del_btn = QPushButton("Delete")
            del_btn.setObjectName("btn_danger")
            del_btn.setStyleSheet("padding: 4px 6px; font-size: 11px;")
            del_btn.setCursor(Qt.PointingHandCursor)
            del_btn.clicked.connect(lambda _, eid=e.id: self._on_delete_entry(eid))
            act_layout.addWidget(del_btn)

            self.table.setCellWidget(row_idx, 7, actions_widget)

    def _on_view_entry(self, entry_id: int):
        dlg = ViewEntryDialog(entry_id, parent=self)
        dlg.exec()

    def _on_edit_entry(self, entry_id: int):
        dlg = EntryEditDialog(entry_id, parent=self)
        if dlg.exec() == EntryEditDialog.Accepted:
            self.refresh_data()

    def _on_delete_entry(self, entry_id: int):
        confirm = ConfirmDialog(
            "Delete Entry",
            f"Are you sure you want to delete daily entry #{entry_id}?",
            is_danger=True,
            parent=self
        )
        if confirm.exec() == ConfirmDialog.Accepted:
            success, msg = EntryService.delete_entry(entry_id)
            if success:
                QMessageBox.information(self, "Success", msg)
                self.refresh_data()
            else:
                QMessageBox.warning(self, "Error", msg)

    def _on_export_excel(self):
        if not self.all_entries:
            QMessageBox.warning(self, "Export Warning", "No history data available to export.")
            return

        path, _ = QFileDialog.getSaveFileName(self, "Save Entry History Excel", "Tiffin_Hisab_History.xlsx", "Excel Files (*.xlsx)")
        if path:
            try:
                ExcelExporter.export_history_to_excel(self.all_entries, path)
                QMessageBox.information(self, "Export Complete", f"Successfully exported history to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", f"Failed to export Excel: {str(e)}")
