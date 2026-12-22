import sys
import pandas as pd
import re
import os
import random
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget, 
                             QPushButton, QFileDialog, QCheckBox, QHBoxLayout, 
                             QLabel, QLineEdit, QFormLayout, QMessageBox, QColorDialog,
                             QListWidget, QListWidgetItem, QFrame, QProgressDialog,
                             QTabWidget, QGroupBox, QComboBox, QDoubleSpinBox,
                             QSplitter, QScrollArea, QGridLayout) 
from PyQt5.QtGui import QColor, QIcon, QPixmap
from PyQt5.QtCore import QSize, Qt, QTimer

# Importações do Matplotlib
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

# Pasta das imagens, independente do diretório de onde o programa é aberto
IMAGENS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'imagens')
from matplotlib.gridspec import GridSpec

# Configurações do Matplotlib
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif', 'Liberation Serif', 'serif']
plt.rcParams['font.weight'] = 'normal'
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['xtick.labelsize'] = 12
plt.rcParams['ytick.labelsize'] = 12
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['figure.titlesize'] = 18
plt.rcParams['mathtext.fontset'] = 'cm'

# --- FUNÇÕES DE PROCESSAMENTO DE DADOS ---
def extract_fermi_and_kpoints(filepath):
    """Extrai Fermi e pontos k do arquivo .bands"""
    with open(filepath, 'r') as f:
        linhas = f.readlines()

    fermi_level = None
    if linhas:
        first_line = linhas[0].strip()
        match = re.search(r"[-+]?\d*\.\d+|\d+", first_line)
        if match:
            fermi_level = float(match.group(0))
        else:
            raise ValueError("Não foi possível extrair o nível de Fermi da primeira linha.")

    num_k_points_expected = 0
    k_points_raw_data = []

    # Encontrar o número de pontos de alta simetria
    found_num_points_line_idx = -1
    for i in range(len(linhas) - 1, -1, -1):
        line = linhas[i].strip()
        if re.fullmatch(r"[-+]?\d+", line):
            try:
                num_k_points_expected = int(line)
                found_num_points_line_idx = i
                break
            except ValueError:
                continue

    if num_k_points_expected <= 0 or found_num_points_line_idx == -1:
        raise ValueError("Não foi possível determinar o número de pontos de alta simetria.")

    # Ler as linhas dos pontos de alta simetria
    start_reading_idx = found_num_points_line_idx + 1
    end_reading_idx = start_reading_idx + num_k_points_expected

    if end_reading_idx > len(linhas):
        raise ValueError(f"O arquivo .bands indica {num_k_points_expected} pontos de alta simetria, mas não há linhas suficientes.")

    original_labels_for_display = []

    for i in range(start_reading_idx, end_reading_idx):
        line = linhas[i].strip()
        parts = line.split(maxsplit=1)

        if len(parts) >= 2:
            try:
                value = float(parts[0])
                label = parts[1].strip().replace("'", "")
                k_points_raw_data.append({'value': value, 'label': label})
                original_labels_for_display.append(label)
            except ValueError:
                continue
        else:
            continue

    if len(k_points_raw_data) != num_k_points_expected:
        raise ValueError(f"O número de pontos de alta simetria esperados ({num_k_points_expected}) não corresponde ao número de pontos lidos ({len(k_points_raw_data)}).")

    k_point_values = [p['value'] for p in k_points_raw_data]
    k_point_labels_with_symbols = map_k_point_symbols(k_points_raw_data)

    return fermi_level, k_point_values, k_point_labels_with_symbols, original_labels_for_display

def map_k_point_symbols(k_points_raw_data):
    """Mapeia rótulos para símbolos LaTeX"""
    symbol_map = {
        'Gamma': r"$\mathbf{\Gamma}$",
        'Delta': r"$\mathbf{\Delta}$",
        'Theta': r"$\mathbf{\Theta}$",
        'Lambda': r"$\mathbf{\Lambda}$",
        'Xi': r"$\mathbf{\Xi}$",
        'Pi': r"$\mathbf{\Pi}$",
        'Sigma': r"$\mathbf{\Sigma}$",
        'Phi': r"$\mathbf{\Phi}$",
        'Psi': r"$\mathbf{\Psi}$",
        'Omega': r"$\mathbf{\Omega}$",
        'alpha': r"$\mathbf{\alpha}$",
        'beta': r"$\mathbf{\beta}$",
        'gamma': r"$\mathbf{\gamma}$",
        'delta': r"$\mathbf{\delta}$",
        'epsilon': r"$\mathbf{\epsilon}$",
        'zeta': r"$\mathbf{\zeta}$",
        'eta': r"$\mathbf{\eta}$",
        'theta': r"$\mathbf{\theta}$",
        'iota': r"$\mathbf{\iota}$",
        'kappa': r"$\mathbf{\kappa}$",
        'lambda': r"$\mathbf{\lambda}$",
        'mu': r"$\mathbf{\mu}$",
        'nu': r"$\mathbf{\nu}$",
        'xi': r"$\mathbf{\xi}$",
        'pi': r"$\mathbf{\pi}$",
        'rho': r"$\mathbf{\rho}$",
        'sigma': r"$\mathbf{\sigma}$",
        'tau': r"$\mathbf{\tau}$",
        'upsilon': r"$\mathbf{\upsilon}$",
        'phi': r"$\mathbf{\phi}$",
        'chi': r"$\mathbf{\chi}$",
        'psi': r"$\mathbf{\psi}$",
        'omega': r"$\mathbf{\omega}$",
    }

    mapped_labels = []
    for point_data in k_points_raw_data:
        original_label = point_data['label']
        cleaned_label = original_label.replace("'", "").strip()
        
        mapped_label = symbol_map.get(cleaned_label, original_label)
        
        if (mapped_label == original_label and 
            len(cleaned_label) == 1 and 
            cleaned_label.isalpha()):
            if cleaned_label.isupper():
                mapped_label = r"$\mathbf{" + cleaned_label + "}$"
            else:
                mapped_label = r"$\mathbf{" + cleaned_label.upper() + "}$"

        mapped_labels.append(mapped_label)

    return mapped_labels

def load_bands_dat(filepath):
    """Lê arquivo bands.dat"""
    bands_data, current_band = [], []
    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith(('#', '-', 'k', 'K')):
                if current_band:
                    bands_data.append(current_band)
                current_band = []
                continue
            parts = line.split()
            if len(parts) >= 2:
                try:
                    current_band.append((float(parts[0]), float(parts[1])))
                except ValueError:
                    continue
        if current_band:
            bands_data.append(current_band)
    return bands_data

# --- CLASSE DA TELA DE INTRODUÇÃO ---
class SplashScreen(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setFixedSize(700, 700)
        self.setWindowFlags(Qt.WindowStaysOnTopHint)
        self.setStyleSheet("""
            QWidget {
                background-color: #f0f0f0;
                border: none;
                border-radius: 10px;
                color: #333;
                font-family: "Segoe UI", "Helvetica Neue", "Arial", sans-serif;
            }
            QLabel { border: none; }
            QPushButton {
                background-color: #007bff;
                color: white;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0056b3; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Logos
        top_layout = QHBoxLayout()
        gnc_logo = QLabel()
        ufpi_logo = QLabel()
        try:
            gnc_logo.setPixmap(QPixmap(os.path.join(IMAGENS_DIR, 'gnc.png')).scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            ufpi_logo.setPixmap(QPixmap(os.path.join(IMAGENS_DIR, 'ufpi.png')).scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        except FileNotFoundError:
            gnc_logo.setText("GNC Logo")
            ufpi_logo.setText("UFPI Logo")
            gnc_logo.setAlignment(Qt.AlignCenter)
            ufpi_logo.setAlignment(Qt.AlignCenter)

        top_layout.addWidget(gnc_logo)
        top_layout.addStretch()
        top_layout.addWidget(ufpi_logo)
        layout.addLayout(top_layout)

        # Descrição
        description_text = """
        <h2 style="text-align: center; color: #007bff;">Visualizador de Estrutura de Bandas</h2>
        <p style="text-align: justify; line-height: 1.5;">Software para análise e visualização de Estrutura de Bandas com múltiplos plots e personalização avançada.</p>
        <p style="text-align: justify; font-size: 13px; line-height: 1.5;">Desenvolvido por Henrique Lago, físico formado pela Universidade Federal do Piauí (UFPI), durante sua Iniciação Científica Voluntária, sob orientação do Professor Dr. Ramon Sampaio Ferreira. Desenvolvido no âmbito do Grupo de Nanofísica Computacional (GNC) da UFPI.</p>
        """
        description_label = QLabel(description_text)
        description_label.setWordWrap(True)
        layout.addWidget(description_label)

        # QR Code
        qr_layout = QHBoxLayout()
        qr_label = QLabel()
        try:
            qr_label.setPixmap(QPixmap(os.path.join(IMAGENS_DIR, 'qr.png')).scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        except FileNotFoundError:
            qr_label.setText("QR Code")
            qr_label.setAlignment(Qt.AlignCenter)

        qr_layout.addStretch()
        qr_layout.addWidget(qr_label)
        qr_layout.addStretch()
        layout.addLayout(qr_layout)

        email_label = QLabel("Para colaborações: <a href='mailto:henrique.liberato@ufpi.edu.br'>henrique.liberato@ufpi.edu.br</a>")
        email_label.setAlignment(Qt.AlignCenter)
        email_label.setOpenExternalLinks(True)
        layout.addWidget(email_label)

        # Botões
        button_layout = QHBoxLayout()
        self.tutorial_button = QPushButton("Tutorial")
        self.tutorial_button.clicked.connect(self.show_tutorial)
        self.continue_button = QPushButton("Seguir")
        self.continue_button.clicked.connect(self.close_and_open_main)

        button_layout.addStretch()
        button_layout.addWidget(self.tutorial_button)
        button_layout.addSpacing(20)
        button_layout.addWidget(self.continue_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)

    def close_and_open_main(self):
        self.close()
        self.main_window.show()

    def show_tutorial(self):
        tutorial_text = """
        <h3><b>Guia de Uso do Visualizador de Bandas</b></h3>
        
        <p><b>Funcionalidades Principais:</b></p>
        <ul>
            <li><b>Plotagem de Bandas:</b> Múltiplos sistemas de bandas</li>
            <li><b>Personalização Avançada:</b> Cores, estilos, espessuras, escalas</li>
        </ul>

        <p><b>Como usar:</b></p>
        <ol>
            <li><b>Carregue arquivos:</b> Use o botão "Carregar Arquivos de Bandas"</li>
            <li><b>Selecione um sistema:</b> Clique na lista para personalizar</li>
            <li><b>Ajuste as configurações:</b> Use os controles para modificar aparência</li>
            <li><b>Exporte:</b> Salve em alta qualidade (PNG/PDF/SVG)</li>
        </ol>
        """
        QMessageBox.information(self, "Tutorial de Uso", tutorial_text)

# --- CLASSE PRINCIPAL ---
class AdvancedBandosVisualizer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Visualizador de Estrutura de Bandas")
        self.setGeometry(100, 100, 1600, 1000)
        
        # Dados para Bandas múltiplas
        self.loaded_bands = {}
        self.selected_bands_filepath = None
        
        # Configurações de plot
        self.plot_config = {
            'line_width': 1.5,
            'line_style': '-',
            'marker_size': 0,
            'alpha': 1.0,
            'grid_visible': True,
            'legend_visible': True,
            'fermi_visible': True
        }
        
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        # Painel esquerdo com abas
        left_panel = QTabWidget()
        left_panel.setMaximumWidth(450)
        main_layout.addWidget(left_panel, 1)

        # Aba: Apenas Bandas
        bands_tab = QWidget()
        bands_layout = QVBoxLayout(bands_tab)
        
        # Carregamento de Bandas
        bands_group = QGroupBox("Carregamento de Bandas")
        bands_files_layout = QVBoxLayout(bands_group)
        
        self.load_bands_only_btn = QPushButton("Carregar Arquivos de Bandas")
        self.load_bands_only_btn.clicked.connect(self.load_bands_only_files)
        bands_files_layout.addWidget(self.load_bands_only_btn)
        
        bands_layout.addWidget(bands_group)

        # Lista de curvas de bandas
        bands_layout.addWidget(QLabel("Sistemas de Bandas Carregados"))
        self.bands_list = QListWidget()
        self.bands_list.setSelectionMode(QListWidget.SingleSelection)
        self.bands_list.itemSelectionChanged.connect(self.handle_bands_selection)
        bands_layout.addWidget(self.bands_list)

        # Controles de curva de bandas
        bands_buttons = QHBoxLayout()
        self.bands_hide_show_btn = QPushButton("Ocultar/Mostrar")
        self.bands_hide_show_btn.clicked.connect(self.toggle_bands_visibility)
        bands_buttons.addWidget(self.bands_hide_show_btn)
        
        self.bands_remove_btn = QPushButton("Remover")
        self.bands_remove_btn.clicked.connect(self.remove_selected_bands)
        bands_buttons.addWidget(self.bands_remove_btn)
        
        self.bands_clear_btn = QPushButton("Limpar Todas")
        self.bands_clear_btn.clicked.connect(self.clear_all_bands)
        bands_buttons.addWidget(self.bands_clear_btn)
        
        bands_layout.addLayout(bands_buttons)

        # Personalização avançada para bandas
        self.bands_custom_frame = QFrame()
        self.bands_custom_frame.setFrameShape(QFrame.StyledPanel)
        bands_custom_layout = QFormLayout(self.bands_custom_frame)
        
        self.bands_label_input = QLineEdit()
        self.bands_label_input.editingFinished.connect(self.update_bands_label)
        bands_custom_layout.addRow("Legenda:", self.bands_label_input)
        
        self.bands_color_btn = QPushButton("Alterar Cor")
        self.bands_color_btn.clicked.connect(self.select_bands_color)
        bands_custom_layout.addRow("Cor:", self.bands_color_btn)
        
        self.bands_line_width = QDoubleSpinBox()
        self.bands_line_width.setRange(0.5, 5.0)
        self.bands_line_width.setValue(1.5)
        self.bands_line_width.valueChanged.connect(self.update_bands_style)
        bands_custom_layout.addRow("Espessura:", self.bands_line_width)
        
        self.bands_line_style = QComboBox()
        self.bands_line_style.addItems(['-', '--', '-.', ':', 'None'])
        self.bands_line_style.currentTextChanged.connect(self.update_bands_style)
        bands_custom_layout.addRow("Estilo:", self.bands_line_style)
        
        self.bands_alpha = QDoubleSpinBox()
        self.bands_alpha.setRange(0.1, 1.0)
        self.bands_alpha.setValue(1.0)
        self.bands_alpha.setSingleStep(0.1)
        self.bands_alpha.valueChanged.connect(self.update_bands_style)
        bands_custom_layout.addRow("Transparência:", self.bands_alpha)
        
        self.bands_visibility_cb = QCheckBox("Curva Visível")
        self.bands_visibility_cb.setChecked(True)
        self.bands_visibility_cb.stateChanged.connect(self.toggle_bands_visibility)
        bands_custom_layout.addRow("Visibilidade:", self.bands_visibility_cb)
        
        self.bands_custom_frame.hide()
        bands_layout.addWidget(self.bands_custom_frame)

        # Controles de energia para bandas
        bands_energy_group = QGroupBox("Intervalo de Energia (eV)")
        bands_energy_layout = QFormLayout(bands_energy_group)
        
        self.bands_min_energy_input = QLineEdit()
        self.bands_min_energy_input.setText("-5")
        bands_energy_layout.addRow("Mínimo:", self.bands_min_energy_input)
        
        self.bands_max_energy_input = QLineEdit()
        self.bands_max_energy_input.setText("5")
        bands_energy_layout.addRow("Máximo:", self.bands_max_energy_input)
        
        bands_layout.addWidget(bands_energy_group)

        # Configurações de estilo
        style_group = QGroupBox("Estilo do Gráfico")
        style_layout = QFormLayout(style_group)
        
        self.grid_cb = QCheckBox("Mostrar grade")
        self.grid_cb.setChecked(True)
        style_layout.addRow("Grade:", self.grid_cb)
        
        self.legend_cb = QCheckBox("Mostrar legenda")
        self.legend_cb.setChecked(True)
        style_layout.addRow("Legenda:", self.legend_cb)
        
        bands_layout.addWidget(style_group)

        # Botão para plotar bandas
        self.plot_bands_btn = QPushButton("Plotar Bandas")
        self.plot_bands_btn.clicked.connect(self.plot_bands_only)
        self.plot_bands_btn.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; padding: 10px;")
        bands_layout.addWidget(self.plot_bands_btn)

        bands_layout.addStretch()
        left_panel.addTab(bands_tab, "Bandas")

        # Painel direito com gráfico
        right_panel = QVBoxLayout()
        main_layout.addLayout(right_panel, 3)
        
        # Área de gráfico com rolagem
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        graph_widget = QWidget()
        self.graph_layout = QVBoxLayout(graph_widget)
        
        self.figure = Figure(figsize=(12, 8))
        self.canvas = FigureCanvas(self.figure)
        self.graph_layout.addWidget(self.canvas)
        
        scroll.setWidget(graph_widget)
        right_panel.addWidget(scroll)
        
        # Botões de exportação
        export_layout = QHBoxLayout()
        self.export_png_btn = QPushButton("Exportar PNG")
        self.export_png_btn.clicked.connect(lambda: self.export_plot('png'))
        export_layout.addWidget(self.export_png_btn)
        
        self.export_pdf_btn = QPushButton("Exportar PDF")
        self.export_pdf_btn.clicked.connect(lambda: self.export_plot('pdf'))
        export_layout.addWidget(self.export_pdf_btn)
        
        self.export_svg_btn = QPushButton("Exportar SVG")
        self.export_svg_btn.clicked.connect(lambda: self.export_plot('svg'))
        export_layout.addWidget(self.export_svg_btn)
        
        right_panel.addLayout(export_layout)

        self.update_plot()

    # --- MÉTODOS PARA APENAS BANDAS ---
    def load_bands_only_files(self):
        file_paths = QFileDialog.getOpenFileNames(self, "Selecionar arquivos de Bandas", "", "Arquivos de bandas (*.bands)")[0]
        for file_path in file_paths:
            self.load_single_bands_file(file_path)
        self.plot_bands_only()

    def load_single_bands_file(self, file_path):
        if file_path in self.loaded_bands:
            return

        try:
            fermi_level, k_points_high_symmetry_values, k_points_high_symmetry_labels, _ = extract_fermi_and_kpoints(file_path)
            
            # Procurar por arquivo bands.dat correspondente
            directory = os.path.dirname(file_path)
            base_name = os.path.splitext(os.path.basename(file_path))[0]
            bands_dat_path = os.path.join(directory, "bands.dat")
            
            if not os.path.exists(bands_dat_path):
                # Tentar encontrar por nome similar
                for f in os.listdir(directory):
                    if "bands" in f.lower() and f.endswith(".dat"):
                        bands_dat_path = os.path.join(directory, f)
                        break
            
            if os.path.exists(bands_dat_path):
                bands_data = load_bands_dat(bands_dat_path)
                
                label = os.path.basename(file_path).replace('.bands', '')
                color = "#%06x" % random.randint(0, 0xFFFFFF)
                
                self.loaded_bands[file_path] = {
                    'bands_data': bands_data,
                    'fermi_level': fermi_level,
                    'k_points_values': k_points_high_symmetry_values,
                    'k_points_labels': k_points_high_symmetry_labels,
                    'color': color, 
                    'label': label,
                    'visible': True,
                    'line_width': 1.5,
                    'line_style': '-',
                    'alpha': 1.0
                }
                
                item = QListWidgetItem(label)
                item.setData(Qt.UserRole, file_path)
                self.bands_list.addItem(item)
            else:
                QMessageBox.warning(self, "Arquivo não encontrado", f"Não foi possível encontrar o arquivo bands.dat correspondente para {os.path.basename(file_path)}")
                
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao carregar arquivo de bandas: {e}")

    def handle_bands_selection(self):
        selected = self.bands_list.selectedItems()
        if selected:
            self.selected_bands_filepath = selected[0].data(Qt.UserRole)
            self.bands_custom_frame.show()
            self.update_bands_custom_panel()
        else:
            self.selected_bands_filepath = None
            self.bands_custom_frame.hide()

    def update_bands_custom_panel(self):
        if self.selected_bands_filepath in self.loaded_bands:
            data = self.loaded_bands[self.selected_bands_filepath]
            self.bands_label_input.setText(data['label'])
            self.bands_color_btn.setStyleSheet(f"background-color: {data['color']};")
            self.bands_visibility_cb.setChecked(data['visible'])
            self.bands_line_width.setValue(data['line_width'])
            self.bands_line_style.setCurrentText(data['line_style'])
            self.bands_alpha.setValue(data['alpha'])

    def update_bands_label(self):
        if self.selected_bands_filepath in self.loaded_bands:
            new_label = self.bands_label_input.text()
            self.loaded_bands[self.selected_bands_filepath]['label'] = new_label
            
            # Atualizar item na lista
            for i in range(self.bands_list.count()):
                item = self.bands_list.item(i)
                if item.data(Qt.UserRole) == self.selected_bands_filepath:
                    item.setText(new_label)
                    break
            
            self.plot_bands_only()

    def update_bands_style(self):
        if self.selected_bands_filepath in self.loaded_bands:
            data = self.loaded_bands[self.selected_bands_filepath]
            data['line_width'] = self.bands_line_width.value()
            data['line_style'] = self.bands_line_style.currentText()
            data['alpha'] = self.bands_alpha.value()
            self.plot_bands_only()

    def select_bands_color(self):
        if self.selected_bands_filepath in self.loaded_bands:
            current_color = self.loaded_bands[self.selected_bands_filepath]['color']
            color = QColorDialog.getColor(QColor(current_color), self, "Selecionar cor")
            if color.isValid():
                new_color = color.name()
                self.loaded_bands[self.selected_bands_filepath]['color'] = new_color
                self.bands_color_btn.setStyleSheet(f"background-color: {new_color};")
                self.plot_bands_only()

    def toggle_bands_visibility(self):
        if self.selected_bands_filepath in self.loaded_bands:
            visible = self.bands_visibility_cb.isChecked()
            self.loaded_bands[self.selected_bands_filepath]['visible'] = visible
            self.plot_bands_only()

    def remove_selected_bands(self):
        selected = self.bands_list.selectedItems()
        if not selected:
            return
        
        filepath = selected[0].data(Qt.UserRole)
        if filepath in self.loaded_bands:
            del self.loaded_bands[filepath]
            self.bands_list.takeItem(self.bands_list.row(selected[0]))
            self.bands_custom_frame.hide()
            self.selected_bands_filepath = None
            self.plot_bands_only()

    def clear_all_bands(self):
        self.loaded_bands.clear()
        self.bands_list.clear()
        self.bands_custom_frame.hide()
        self.selected_bands_filepath = None
        self.plot_bands_only()

    def plot_bands_only(self):
        if not self.loaded_bands:
            self.figure.clear()
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, 'Nenhum dado de bandas carregado.\nUse a aba "Bandas" para carregar arquivos.', 
                   ha='center', va='center', transform=ax.transAxes, fontsize=12)
            self.canvas.draw()
            return

        # Obter limites de energia
        try:
            min_energy = float(self.bands_min_energy_input.text())
            max_energy = float(self.bands_max_energy_input.text())
            if min_energy >= max_energy:
                raise ValueError("Mínimo deve ser menor que máximo")
        except:
            min_energy, max_energy = -5, 5

        # Plotar múltiplos sistemas de bandas
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        for filepath, data in self.loaded_bands.items():
            if not data['visible']:
                continue
                
            bands_data = data['bands_data']
            k_points_values = data['k_points_values']
            k_points_labels = data['k_points_labels']
            
            for band in bands_data:
                ax.plot([p[0] for p in band], [p[1] for p in band], 
                       color=data['color'],
                       linewidth=data['line_width'],
                       linestyle=data['line_style'],
                       alpha=data['alpha'])
            
            # Adicionar linhas verticais para pontos k de alta simetria
            for k_coord in k_points_values:
                ax.axvline(x=k_coord, color='black', linestyle=':', linewidth=0.5, alpha=0.7)
            
            # Configurar eixos usando o primeiro sistema como referência
            if filepath == list(self.loaded_bands.keys())[0]:
                ax.set_xticks(k_points_values)
                ax.set_xticklabels(k_points_labels, fontsize=10, fontweight='bold')
                ax.set_xlim(k_points_values[0], k_points_values[-1])
        
        ax.set_ylabel('Energia (eV)', fontsize=12)
        ax.set_xlabel('Pontos k', fontsize=12)
        ax.set_title('Estrutura de Bandas', fontsize=14, fontweight='bold')
        ax.axhline(0, color='red', linestyle='--', linewidth=1.5, label='Nível de Fermi ($E_F=0$)')
        ax.set_ylim(min_energy, max_energy)
        
        if self.legend_cb.isChecked():
            # Criar legenda com os sistemas
            legend_handles = []
            for data in self.loaded_bands.values():
                if data['visible']:
                    handle = plt.Line2D([0], [0], color=data['color'], linewidth=data['line_width'], 
                                      linestyle=data['line_style'], alpha=data['alpha'], label=data['label'])
                    legend_handles.append(handle)
            ax.legend(handles=legend_handles, loc='best')
            
        if self.grid_cb.isChecked():
            ax.grid(True, linestyle=':', alpha=0.6)
        else:
            ax.grid(False)
        
        self.figure.tight_layout()
        self.canvas.draw()

    def update_plot(self):
        # Função genérica para atualizar o plot - não usada nas novas abas
        pass

    def export_plot(self, format):
        if self.figure.axes:
            file_name = QFileDialog.getSaveFileName(self, f"Salvar Gráfico", "", f"Arquivos {format.upper()} (*.{format})")[0]
            if file_name:
                try:
                    self.figure.savefig(file_name, format=format, bbox_inches='tight', dpi=300)
                    QMessageBox.information(self, "Sucesso", f"Gráfico salvo como: {file_name}")
                except Exception as e:
                    QMessageBox.critical(self, "Erro", f"Erro ao salvar: {e}")

# --- EXECUÇÃO PRINCIPAL ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = AdvancedBandosVisualizer()
    splash = SplashScreen(main_window)
    splash.show()
    sys.exit(app.exec_())
