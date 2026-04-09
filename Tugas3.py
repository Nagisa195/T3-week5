"""NAMA: Kanda Rifqi Alfaz"""
"""NIM: F1D02310064"""
"""KELAS: D"""

import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QTableWidget, QTableWidgetItem,
                             QVBoxLayout, QHBoxLayout, QWidget, QToolBar, QHeaderView,
                             QDialog, QFormLayout, QLineEdit, QComboBox, QDateEdit,
                             QPushButton, QMessageBox, QLabel, QStatusBar)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor, QAction, QIcon

STYLESHEET = """
QMainWindow { background-color: #f5f6fa; }
QTableWidget {
    background-color: white;
    alternate-background-color: #f8f9fa;
    selection-background-color: #dcdde1;
    border: 1px solid #dcdde1;
    border-radius: 5px;
}
QHeaderView::section {
    background-color: #2f3640;
    color: white;
    padding: 5px;
    border: none;
}
QToolBar {
    background-color: #353b48;
    border: none;
    padding: 5px;
    spacing: 10px;
}
QPushButton#AddBtn { background-color: #44bd32; color: white; border-radius: 4px; padding: 5px 10px; }
QPushButton#EditBtn { background-color: #0097e6; color: white; border-radius: 4px; padding: 5px 10px; }
QPushButton#DelBtn { background-color: #e84118; color: white; border-radius: 4px; padding: 5px 10px; }
"""

class TaskDialog(QDialog):
    """Dialog Kustom untuk Tambah/Edit Task"""
    def __init__(self, parent=None, task_data=None):
        super().__init__(parent)
        self.setWindowTitle("Tambah Task" if not task_data else "Edit Task")
        self.setFixedWidth(300)
        
        layout = QFormLayout(self)
        
        self.judul_input = QLineEdit()
        self.prioritas_input = QComboBox()
        self.prioritas_input.addItems(["High", "Medium", "Low"])
        
        self.status_input = QComboBox()
        self.status_input.addItems(["Todo", "In Progress", "Done"])
        
        self.date_input = QDateEdit(calendarPopup=True)
        self.date_input.setDate(QDate.currentDate())
        
        if task_data:
            self.judul_input.setText(task_data['judul'])
            self.prioritas_input.setCurrentText(task_data['prioritas'])
            self.status_input.setCurrentText(task_data['status'])
            self.date_input.setDate(QDate.fromString(task_data['date'], "yyyy-MM-dd"))

        layout.addRow("Judul Task:", self.judul_input)
        layout.addRow("Prioritas:", self.prioritas_input)
        layout.addRow("Status:", self.status_input)
        layout.addRow("Due Date:", self.date_input)
        
        self.btn_save = QPushButton("Simpan")
        self.btn_save.clicked.connect(self.accept)
        layout.addRow(self.btn_save)

    def get_data(self):
        return {
            "judul": self.judul_input.text(),
            "prioritas": self.prioritas_input.currentText(),
            "status": self.status_input.currentText(),
            "date": self.date_input.date().toString("yyyy-MM-dd")
        }

class TaskManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Task Manager")
        self.resize(900, 500)
        self.setStyleSheet(STYLESHEET)
        
        self.setup_ui()
        self.update_summary()

    def setup_ui(self):
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)
        
        self.btn_add = QPushButton("+ Add Task")
        self.btn_add.setObjectName("AddBtn")
        self.btn_add.clicked.connect(self.add_task)
        toolbar.addWidget(self.btn_add)
        
        self.btn_edit = QPushButton("✎ Edit")
        self.btn_edit.setObjectName("EditBtn")
        self.btn_edit.clicked.connect(self.edit_task)
        toolbar.addWidget(self.btn_edit)
        
        self.btn_del = QPushButton("🗑 Delete")
        self.btn_del.setObjectName("DelBtn")
        self.btn_del.clicked.connect(self.delete_task)
        toolbar.addWidget(self.btn_del)
        
        toolbar.addSeparator()
        
        toolbar.addWidget(QLabel(" Filter: "))
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["Semua", "Todo", "In Progress", "Done"])
        self.filter_combo.currentTextChanged.connect(self.filter_tasks)
        toolbar.addWidget(self.filter_combo)
        
        toolbar.addWidget(QLabel("  🔍 "))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Cari task...")
        self.search_input.textChanged.connect(self.filter_tasks)
        toolbar.addWidget(self.search_input)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["No", "Judul Task", "Prioritas", "Status", "Due Date"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        self.setCentralWidget(self.table)
        
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

    def add_task(self):
        dialog = TaskDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            self.insert_table_row(data)
            self.update_summary()

    def insert_table_row(self, data):
        row = self.table.rowCount()
        self.table.insertRow(row)
        
        self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.table.setItem(row, 1, QTableWidgetItem(data['judul']))
        self.table.setItem(row, 2, QTableWidgetItem(data['prioritas']))
        self.table.setItem(row, 3, QTableWidgetItem(data['status']))
        self.table.setItem(row, 4, QTableWidgetItem(data['date']))
        
        self.apply_row_color(row, data['prioritas'])

    def apply_row_color(self, row, prioritas):
        colors = {
            "High": QColor("#fab1a0"), 
            "Medium": QColor("#ffeaa7"), 
            "Low": QColor("#55efc4")
        }
        color = colors.get(prioritas, QColor("white"))
        for col in range(self.table.columnCount()):
            self.table.item(row, col).setBackground(color)

    def edit_task(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            return QMessageBox.warning(self, "Peringatan", "Pilih task yang ingin diedit!")
        
        task_data = {
            "judul": self.table.item(current_row, 1).text(),
            "prioritas": self.table.item(current_row, 2).text(),
            "status": self.table.item(current_row, 3).text(),
            "date": self.table.item(current_row, 4).text()
        }
        
        dialog = TaskDialog(self, task_data)
        if dialog.exec():
            new_data = dialog.get_data()
            self.table.item(current_row, 1).setText(new_data['judul'])
            self.table.item(current_row, 2).setText(new_data['prioritas'])
            self.table.item(current_row, 3).setText(new_data['status'])
            self.table.item(current_row, 4).setText(new_data['date'])
            self.apply_row_color(current_row, new_data['prioritas'])
            self.update_summary()

    def delete_task(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            return QMessageBox.warning(self, "Peringatan", "Pilih task yang ingin dihapus!")
            
        confirm = QMessageBox.question(self, "Konfirmasi", "Hapus task ini?", 
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if confirm == QMessageBox.StandardButton.Yes:
            self.table.removeRow(current_row)
            self.update_summary()

    def filter_tasks(self):
        filter_text = self.filter_combo.currentText()
        search_text = self.search_input.text().lower()
        
        for row in range(self.table.rowCount()):
            status = self.table.item(row, 3).text()
            judul = self.table.item(row, 1).text().lower()
            
            match_filter = (filter_text == "Semua" or filter_text == status)
            match_search = (search_text in judul)
            
            self.table.setRowHidden(row, not (match_filter and match_search))

    def update_summary(self):
        total = self.table.rowCount()
        done = 0
        in_progress = 0
        todo = 0
        
        for row in range(total):
            status = self.table.item(row, 3).text()
            if status == "Done": done += 1
            elif status == "In Progress": in_progress += 1
            else: todo += 1
            
        summary = f"Total: {total} tasks | Done: {done} | In Progress: {in_progress} | Todo: {todo}"
        self.status_bar.showMessage(summary)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TaskManager()
    window.show()
    sys.exit(app.exec())