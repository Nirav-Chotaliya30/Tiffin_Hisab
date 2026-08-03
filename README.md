# 🍱 Tiffin Hisab - Native Windows Desktop Application

A complete, high-performance native Windows Desktop Application to manage and split daily shared tiffin expenses among friends. Built using **Python 3.12**, **PySide6 (Qt for Python)**, **SQLite with SQLAlchemy ORM**, **Pandas**, **ReportLab**, **PyInstaller**, and **Inno Setup**.

---

## 📸 Application Screenshots

### 📊 Dashboard Overview
![Dashboard](screenshots/Dashboard.png)

### 🍱 Add Daily Entry & Live Share Breakdown
![Add Daily Entry](screenshots/Daily_Entry.png)

### 📅 Monthly Expense Report
![Monthly Report](screenshots/Monthly_Report.png)

---

## 🌟 Key Features & Requirements

- ❌ **No Browsers / No Web Frameworks / No Terminals**: Runs as a native Windows desktop program with no console window.
- 🔒 **100% Offline & Local**: SQLite database stored locally in `%LOCALAPPDATA%\TiffinHisab\tiffin_hisab.db`.
- 🍱 **Automated Expense Calculations**:
  - `Food Share = Total Food Bill ÷ Number of Participants`
  - `Chhas Share = Chhas ÷ Number of Participants`
  - `Total Per Person = Food Share + Chhas Share`
- 🎨 **Modern Dark Mode UI**: Built with PySide6 Qt widgets, smooth layout transitions, custom status bar, and dialog windows.
- 📄 **PDF & Excel Exports**: Export history, monthly reports, person ledgers, and settlement statements to `.pdf` (ReportLab) or `.xlsx` (Pandas + OpenPyXL).
- 💾 **Backup & Restore**: Easily backup and restore your SQLite database file.
- 📦 **Windows Installer**: Compiled installer script (`installer.iss`) for `TiffinHisabSetup.exe` with Desktop & Start Menu shortcuts.

---

## 🛠️ Tech Stack

- **Backend**: Python 3.12+
- **Desktop UI**: PySide6 (Qt for Python)
- **Database**: SQLite with SQLAlchemy ORM
- **Report & Data Processing**: Pandas, OpenPyXL
- **PDF Generation**: ReportLab
- **Packaging**: PyInstaller (`.spec` configuration with `noconsole=True`)
- **Installer**: Inno Setup 6 (`TiffinHisabSetup.exe`)

---

## 📂 Project Architecture (MVC)

```
Tiffin_Hisab/
├── assets/
│   ├── app_icon.ico
│   ├── app_icon.png
│   └── generate_icons.py
├── installer/
│   └── installer.iss
├── screenshots/
│   ├── Dashboard.png
│   ├── Daily_Entry.png
│   └── Monthly_Report.png
├── src/
│   ├── database/
│   │   └── connection.py
│   ├── models/
│   │   ├── base.py
│   │   ├── person.py
│   │   ├── entry.py
│   │   ├── entry_participant.py
│   │   ├── payment.py
│   │   └── settings.py
│   ├── services/
│   │   ├── people_service.py
│   │   ├── entry_service.py
│   │   ├── settlement_service.py
│   │   ├── report_service.py
│   │   ├── backup_service.py
│   │   └── settings_service.py
│   ├── ui/
│   │   ├── theme.py
│   │   ├── components/ (Sidebar, HeaderBar, CustomTable, MetricCard)
│   │   ├── dialogs/ (PersonDialog, EntryDialog, PaymentDialog, ViewEntryDialog)
│   │   ├── views/ (Dashboard, People, Add Entry, History, Summary, Monthly Report, Settlement, Settings, Backup)
│   │   └── main_window.py
│   └── utils/
│       ├── helpers.py
│       ├── excel_exporter.py
│       └── pdf_exporter.py
├── main.py
├── build_app.py
├── TiffinHisab.spec
├── requirements.txt
└── README.md
```

---

## 🚀 How to Run Locally

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Launch Desktop Application
```bash
python main.py
```

---

## 🏗️ How to Build Executable & Installer

### 1. Automated Build Script
Run the automated build script:
```bash
python build_app.py
```

This will:
1. Generate multi-size app icons in `assets/`.
2. Build standalone executable directory `dist/TiffinHisab/TiffinHisab.exe`.
3. (If Inno Setup compiler is present) Compile `installer_output/TiffinHisabSetup.exe`.

### 2. Manual PyInstaller Build
```bash
pyinstaller --noconfirm TiffinHisab.spec
```

### 3. Manual Inno Setup Compilation
Open `installer/installer.iss` in Inno Setup Compiler 6 and click **Compile**, or run:
```cmd
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer/installer.iss
```

---

## ⌨️ Keyboard Shortcuts

- `F5`: Refresh active view data
- `Ctrl + N`: Jump to Add Daily Entry form
- `Ctrl + F`: Jump to History Search view
- `Ctrl + P`: Jump to Manage People view
