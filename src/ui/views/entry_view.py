from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QDateEdit, QSpinBox, QDoubleSpinBox, QLineEdit, QCheckBox, QScrollArea, QPushButton, QFrame, QMessageBox
)
from PySide6.QtCore import Qt, QDate, Signal
from src.services.people_service import PeopleService
from src.services.entry_service import EntryService

class AddEntryView(QWidget):
    entry_saved = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(24)

        # Left Column: Input Form Frame
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: #1E293B;
                border: 1px solid #334155;
                border-radius: 12px;
            }
        """)
        form_layout = QVBoxLayout(form_frame)
        form_layout.setContentsMargins(24, 24, 24, 24)
        form_layout.setSpacing(16)

        # Form Header
        form_title = QLabel("🍱 Add Daily Tiffin Entry")
        form_title.setStyleSheet("font-size: 20px; font-weight: 800; color: #F8FAFC; border: none; background: transparent;")
        form_layout.addWidget(form_title)

        # Divider
        div1 = QFrame()
        div1.setFrameShape(QFrame.HLine)
        div1.setStyleSheet("background-color: #334155; max-height: 1px; border: none;")
        form_layout.addWidget(div1)

        # Row 1: Date & Tiffins Count
        row1 = QHBoxLayout()
        row1.setSpacing(16)

        # Date Picker Field
        v1 = QVBoxLayout()
        v1.setSpacing(6)
        lbl_date = QLabel("Date *")
        lbl_date.setStyleSheet("color: #E2E8F0; font-size: 13px; font-weight: 700; border: none; background: transparent;")
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setDisplayFormat("dd/MM/yyyy")
        self.date_input.setMinimumHeight(42)
        v1.addWidget(lbl_date)
        v1.addWidget(self.date_input)
        row1.addLayout(v1)

        # Number of Tiffins Field
        v2 = QVBoxLayout()
        v2.setSpacing(6)
        lbl_tiffins = QLabel("Number of Tiffins *")
        lbl_tiffins.setStyleSheet("color: #E2E8F0; font-size: 13px; font-weight: 700; border: none; background: transparent;")
        self.tiffins_input = QSpinBox()
        self.tiffins_input.setRange(1, 100)
        self.tiffins_input.setValue(2)
        self.tiffins_input.setMinimumHeight(42)
        self.tiffins_input.valueChanged.connect(self._recalculate)
        v2.addWidget(lbl_tiffins)
        v2.addWidget(self.tiffins_input)
        row1.addLayout(v2)

        form_layout.addLayout(row1)

        # Row 2: Food Bill & Chhas Bill
        row2 = QHBoxLayout()
        row2.setSpacing(16)

        # Food Bill Field
        v3 = QVBoxLayout()
        v3.setSpacing(6)
        lbl_food = QLabel("Total Food Bill (₹) *")
        lbl_food.setStyleSheet("color: #E2E8F0; font-size: 13px; font-weight: 700; border: none; background: transparent;")
        self.food_input = QDoubleSpinBox()
        self.food_input.setRange(0.0, 100000.0)
        self.food_input.setSingleStep(10.0)
        self.food_input.setPrefix("₹ ")
        self.food_input.setValue(160.0)
        self.food_input.setMinimumHeight(42)
        self.food_input.valueChanged.connect(self._recalculate)
        v3.addWidget(lbl_food)
        v3.addWidget(self.food_input)
        row2.addLayout(v3)

        # Chhas Bill Field
        v4 = QVBoxLayout()
        v4.setSpacing(6)
        lbl_chhas = QLabel("Chhas Amount (₹)")
        lbl_chhas.setStyleSheet("color: #E2E8F0; font-size: 13px; font-weight: 700; border: none; background: transparent;")
        self.chhas_input = QDoubleSpinBox()
        self.chhas_input.setRange(0.0, 10000.0)
        self.chhas_input.setSingleStep(5.0)
        self.chhas_input.setPrefix("₹ ")
        self.chhas_input.setValue(40.0)
        self.chhas_input.setMinimumHeight(42)
        self.chhas_input.valueChanged.connect(self._recalculate)
        v4.addWidget(lbl_chhas)
        v4.addWidget(self.chhas_input)
        row2.addLayout(v4)

        form_layout.addLayout(row2)

        # Row 3: Participants Header with Select All button
        part_header = QHBoxLayout()
        lbl_part = QLabel("Select Participants *")
        lbl_part.setStyleSheet("color: #E2E8F0; font-size: 13px; font-weight: 700; border: none; background: transparent;")
        part_header.addWidget(lbl_part)
        part_header.addStretch()

        self.select_all_btn = QPushButton("Select All / Clear")
        self.select_all_btn.setObjectName("btn_secondary")
        self.select_all_btn.setStyleSheet("padding: 6px 12px; font-size: 12px;")
        self.select_all_btn.setCursor(Qt.PointingHandCursor)
        self.select_all_btn.clicked.connect(self._toggle_select_all)
        part_header.addWidget(self.select_all_btn)

        form_layout.addLayout(part_header)

        # Participants Checkbox Container
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(140)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: #0B1120;
                border: 1px solid #334155;
                border-radius: 8px;
            }
        """)
        
        self.scroll_content = QWidget()
        self.scroll_content.setStyleSheet("background-color: #0B1120;")
        self.participants_layout = QVBoxLayout(self.scroll_content)
        self.participants_layout.setContentsMargins(12, 12, 12, 12)
        self.participants_layout.setSpacing(10)

        scroll.setWidget(self.scroll_content)
        form_layout.addWidget(scroll)

        # Notes Field
        v_notes = QVBoxLayout()
        v_notes.setSpacing(6)
        lbl_notes = QLabel("Notes (Optional)")
        lbl_notes.setStyleSheet("color: #E2E8F0; font-size: 13px; font-weight: 700; border: none; background: transparent;")
        self.notes_input = QLineEdit()
        self.notes_input.setPlaceholderText("e.g. Special lunch / Guest included")
        self.notes_input.setMinimumHeight(42)
        v_notes.addWidget(lbl_notes)
        v_notes.addWidget(self.notes_input)
        form_layout.addLayout(v_notes)

        # Save Button
        self.save_btn = QPushButton("💾  Save Entry")
        self.save_btn.setCursor(Qt.PointingHandCursor)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: #FFFFFF;
                font-size: 15px;
                font-weight: 700;
                padding: 12px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)
        self.save_btn.clicked.connect(self._on_save_entry)
        form_layout.addWidget(self.save_btn)

        main_layout.addWidget(form_frame, stretch=3)

        # Right Column: Automatic Live Calculation Card
        calc_frame = QFrame()
        calc_frame.setStyleSheet("""
            QFrame {
                background-color: #1E293B;
                border: 1px solid #2563EB;
                border-left: 5px solid #3B82F6;
                border-radius: 12px;
            }
        """)
        calc_layout = QVBoxLayout(calc_frame)
        calc_layout.setContentsMargins(24, 24, 24, 24)
        calc_layout.setSpacing(18)

        c_title = QLabel("⚡ Automatic Share Breakdown")
        c_title.setStyleSheet("font-size: 18px; font-weight: 800; color: #38BDF8; border: none; background: transparent;")
        calc_layout.addWidget(c_title)

        div2 = QFrame()
        div2.setFrameShape(QFrame.HLine)
        div2.setStyleSheet("background-color: #334155; max-height: 1px; border: none;")
        calc_layout.addWidget(div2)

        # Metric breakdown cards
        self.lbl_count = QLabel("Selected Participants: <b>0</b>")
        self.lbl_food_share = QLabel("Food Share: <b>₹0.00</b> / person")
        self.lbl_chhas_share = QLabel("Chhas Share: <b>₹0.00</b> / person")

        for lbl in (self.lbl_count, self.lbl_food_share, self.lbl_chhas_share):
            lbl.setStyleSheet("""
                background-color: #0B1120;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 14px;
                color: #CBD5E1;
            """)
            calc_layout.addWidget(lbl)

        # Total Per Person Highlight Box
        total_box = QFrame()
        total_box.setStyleSheet("""
            QFrame {
                background-color: #064E3B;
                border: 2px solid #10B981;
                border-radius: 10px;
                padding: 16px;
            }
        """)
        tb_layout = QVBoxLayout(total_box)
        tb_layout.setContentsMargins(12, 12, 12, 12)
        tb_layout.setAlignment(Qt.AlignCenter)
        
        t_caption = QLabel("TOTAL PER PERSON")
        t_caption.setStyleSheet("color: #6EE7B7; font-size: 12px; font-weight: 800; border: none; background: transparent;")
        t_caption.setAlignment(Qt.AlignCenter)
        
        self.lbl_grand_total = QLabel("₹0.00")
        self.lbl_grand_total.setStyleSheet("color: #FFFFFF; font-size: 34px; font-weight: 900; border: none; background: transparent;")
        self.lbl_grand_total.setAlignment(Qt.AlignCenter)

        tb_layout.addWidget(t_caption)
        tb_layout.addWidget(self.lbl_grand_total)
        calc_layout.addWidget(total_box)

        calc_layout.addStretch()

        info_note = QLabel("ℹ️ <b>Formulas:</b><br>• Food Share = Total Food Bill ÷ Participants<br>• Chhas Share = Chhas Amount ÷ Participants<br>• Total Per Person = Food Share + Chhas Share")
        info_note.setStyleSheet("color: #94A3B8; font-size: 12px; border: none; background: transparent;")
        calc_layout.addWidget(info_note)

        main_layout.addWidget(calc_frame, stretch=2)

        self.checkboxes = []

    def refresh_data(self):
        # Re-populate active people checkboxes
        people = PeopleService.get_all_people(include_disabled=False)

        # Clear existing checkboxes
        for cb in self.checkboxes:
            self.participants_layout.removeWidget(cb)
            cb.deleteLater()
        self.checkboxes.clear()

        for p in people:
            cb = QCheckBox(f"{p.name}  ({p.phone})" if p.phone else p.name)
            cb.setProperty("person_id", p.id)
            cb.setCursor(Qt.PointingHandCursor)
            cb.setChecked(True) # Default check active people
            cb.setStyleSheet("""
                QCheckBox {
                    color: #F8FAFC;
                    font-size: 14px;
                    font-weight: 600;
                    padding: 8px 12px;
                    background-color: #162032;
                    border: 1px solid #334155;
                    border-radius: 6px;
                }
                QCheckBox:hover {
                    background-color: #1E293B;
                    border-color: #3B82F6;
                }
            """)
            cb.stateChanged.connect(self._recalculate)
            self.checkboxes.append(cb)
            self.participants_layout.addWidget(cb)

        self.date_input.setDate(QDate.currentDate())
        self._recalculate()

    def _toggle_select_all(self):
        all_checked = all(cb.isChecked() for cb in self.checkboxes)
        new_state = not all_checked
        for cb in self.checkboxes:
            cb.setChecked(new_state)
        self._recalculate()

    def _recalculate(self):
        selected_count = sum(1 for cb in self.checkboxes if cb.isChecked())
        food_bill = self.food_input.value()
        chhas = self.chhas_input.value()

        calc = EntryService.calculate_shares(food_bill, chhas, selected_count)

        self.lbl_count.setText(f"Selected Participants: <b style='color:#38BDF8;'>{selected_count}</b>")
        self.lbl_food_share.setText(f"Food Share: <b style='color:#F8FAFC;'>₹{calc['food_share']:.2f}</b> / person")
        self.lbl_chhas_share.setText(f"Chhas Share: <b style='color:#F8FAFC;'>₹{calc['chhas_share']:.2f}</b> / person")
        self.lbl_grand_total.setText(f"₹{calc['total_per_person']:.2f}")

    def _on_save_entry(self):
        selected_pids = [cb.property("person_id") for cb in self.checkboxes if cb.isChecked()]
        if not selected_pids:
            QMessageBox.warning(self, "Validation Error", "Please select at least one participant.")
            return

        entry_date = self.date_input.date().toPython()
        tiffins = self.tiffins_input.value()
        food_bill = self.food_input.value()
        chhas = self.chhas_input.value()
        notes = self.notes_input.text().strip()

        success, msg, _ = EntryService.create_entry(
            entry_date, tiffins, food_bill, chhas, selected_pids, notes
        )

        if success:
            QMessageBox.information(self, "Entry Saved", msg)
            self.notes_input.clear()
            self.entry_saved.emit()
        else:
            QMessageBox.warning(self, "Error", msg)
