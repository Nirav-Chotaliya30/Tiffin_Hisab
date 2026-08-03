from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QCheckBox, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt
from src.services.people_service import PeopleService

class PersonDialog(QDialog):
    def __init__(self, person_id: int = None, parent=None):
        super().__init__(parent)
        self.person_id = person_id
        self.setWindowTitle("Edit Person" if person_id else "Add New Person")
        self.setFixedWidth(380)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Name Field
        layout.addWidget(QLabel("Person Name *"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter person's name (e.g. Nirav)")
        layout.addWidget(self.name_input)

        # Phone Field
        layout.addWidget(QLabel("Phone Number (Optional)"))
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Enter contact number")
        layout.addWidget(self.phone_input)

        # Active Checkbox
        self.active_cb = QCheckBox("Active Status")
        self.active_cb.setChecked(True)
        layout.addWidget(self.active_cb)

        # Populate if editing
        if self.person_id:
            person = PeopleService.get_person_by_id(self.person_id)
            if person:
                self.name_input.setText(person.name)
                self.phone_input.setText(person.phone or "")
                self.active_cb.setChecked(person.is_active)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("btn_secondary")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)

        self.save_btn = QPushButton("Save Person")
        self.save_btn.clicked.connect(self._on_save)
        btn_layout.addWidget(self.save_btn)

        layout.addLayout(btn_layout)

    def _on_save(self):
        name = self.name_input.text().strip()
        phone = self.phone_input.text().strip()
        is_active = self.active_cb.isChecked()

        if not name:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid person name.")
            return

        if self.person_id:
            success, msg = PeopleService.update_person(self.person_id, name, phone, is_active)
        else:
            success, msg, _ = PeopleService.create_person(name, phone)

        if success:
            self.accept()
        else:
            QMessageBox.warning(self, "Error", msg)
