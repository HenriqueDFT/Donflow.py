import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser
import re
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from PIL import Image, ImageTk
import os
import numpy as np

# Pasta das imagens, independente do diretório de onde o programa é aberto
IMAGENS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'imagens')

# --- Configuração Global da Fonte para Matplotlib (Times New Roman) ---
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif', 'Liberation Serif', 'serif']
plt.rcParams['font.weight'] = 'bold'
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['figure.titlesize'] = 18
plt.rcParams['mathtext.fontset'] = 'cm'
plt.rcParams['mathtext.bf'] = 'Times New Roman:bold'

# Configurações adicionais para tudo em negrito - CORRIGIDAS
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.labelweight'] = 'bold'

class PlotWindow(tk.Toplevel):
    def __init__(self, master, fig, ax_bands, ax_dos, bands_data, dos_data, k_points_high_symmetry_values, k_points_high_symmetry_labels, fermi_level, y_limits, bands_label):
        super().__init__(master)
        self.master = master
        self.title("Gráfico de Estrutura de Bandas e DOS")
        self.geometry("1200x800")
        self.configure(bg="#F0F0F0")

        self.fig = fig
        self.ax_bands = ax_bands
        self.ax_dos = ax_dos
        self.bands_data = bands_data
        self.dos_data = dos_data
        self.k_points_high_symmetry_values = k_points_high_symmetry_values
        self.k_points_high_symmetry_labels = k_points_high_symmetry_labels
        self.fermi_level = fermi_level
        self.y_limits = y_limits
        self.bands_label = bands_label  # Adicionar o label das bandas

        # Cores padrão para os gráficos
        self.bands_current_color = '#8A2BE2'
        self.dos_current_colors = ['#DA70D6', '#4CAF50', '#FFC107', '#2196F3', '#FF5722']
        self.dos_line_styles = ['-']  # Definido aqui

        # Inicializar cores para cada DOS se não existirem
        for i, dos_info in enumerate(self.dos_data):
            if 'color' not in dos_info:
                dos_info['color'] = self.dos_current_colors[i % len(self.dos_current_colors)]

        self.canvas = FigureCanvasTkAgg(fig, master=self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        toolbar = NavigationToolbar2Tk(self.canvas, self)
        toolbar.update()
        self.canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        control_frame = tk.Frame(self, bg="#E0E0E0", bd=2, relief=tk.RAISED)
        control_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=10, padx=10)

        tk.Button(control_frame, text="Salvar Gráfico", command=self.save_plot, font=("Times New Roman", 12, "bold"), bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=15, pady=5)

        bands_color_frame = tk.LabelFrame(control_frame, text="Cor das Bandas", font=("Times New Roman", 10, "bold"), bg="#E0E0E0")
        bands_color_frame.pack(side=tk.LEFT, padx=10, pady=5)
        self.bands_color_button = tk.Button(bands_color_frame, text="Escolher", command=self.choose_bands_color, font=("Times New Roman", 9))
        self.bands_color_button.pack(side=tk.LEFT, padx=5)
        self.bands_color_display = tk.Label(bands_color_frame, text="", bg=self.bands_current_color, width=3, relief=tk.SUNKEN, bd=1)
        self.bands_color_display.pack(side=tk.LEFT, padx=5)
        self.update_color_display(self.bands_color_display, self.bands_current_color)

        # Controles para múltiplos DOS
        dos_color_frame = tk.LabelFrame(control_frame, text="Cor dos DOS", font=("Times New Roman", 10, "bold"), bg="#E0E0E0")
        dos_color_frame.pack(side=tk.LEFT, padx=10, pady=5)
        
        self.dos_color_buttons = []
        self.dos_color_displays = []
        
        for i, dos_info in enumerate(self.dos_data):
            dos_sub_frame = tk.Frame(dos_color_frame, bg="#E0E0E0")
            dos_sub_frame.pack(side=tk.LEFT, padx=5)
            
            # Garante que o rótulo não seja muito longo
            label_text = dos_info['label']
            if len(label_text) > 15:
                label_text = label_text[:12] + "..."
                
            label = tk.Label(dos_sub_frame, text=f"{label_text}:", font=("Times New Roman", 9), bg="#E0E0E0")
            label.pack(side=tk.LEFT, padx=2)
            
            color = self.dos_current_colors[i % len(self.dos_current_colors)]
            dos_info['color'] = color
            
            btn = tk.Button(dos_sub_frame, text="Escolher", command=lambda i=i: self.choose_dos_color(i), font=("Times New Roman", 9))
            btn.pack(side=tk.LEFT, padx=2)
            self.dos_color_buttons.append(btn)
            
            display = tk.Label(dos_sub_frame, text="", bg=color, width=3, relief=tk.SUNKEN, bd=1)
            display.pack(side=tk.LEFT, padx=2)
            self.dos_color_displays.append(display)
            
        self.replot_dos()

    def update_color_display(self, label_widget, color_hex):
        label_widget.config(bg=color_hex)

    def choose_bands_color(self):
        color_code = colorchooser.askcolor(title="Escolha a Cor das Bandas")[1]
        if color_code:
            self.bands_current_color = color_code
            self.update_color_display(self.bands_color_display, self.bands_current_color)
            self.replot_bands()

    def choose_dos_color(self, index):
        if index < len(self.dos_data):
            color_code = colorchooser.askcolor(title=f"Escolha a Cor para {self.dos_data[index]['label']}")[1]
            if color_code:
                self.dos_data[index]['color'] = color_code
                self.update_color_display(self.dos_color_displays[index], color_code)
                self.replot_dos()

    def replot_bands(self):
        self.ax_bands.clear()
        self.master.plot_bands(self.ax_bands, self.bands_data, self.k_points_high_symmetry_values, self.k_points_high_symmetry_labels, self.fermi_level, self.bands_current_color, self.bands_label)
        self.ax_bands.set_ylim(self.y_limits)
        self.fig.tight_layout(rect=[0, 0.05, 1, 0.96])
        self.canvas.draw_idle()

    def replot_dos(self):
        self.ax_dos.clear()
        
        # Usar self.dos_line_styles que foi definido no __init__
        for i, dos_info in enumerate(self.dos_data):
            self.ax_dos.plot(dos_info['densities'], dos_info['energies'],
                            color=dos_info['color'],
                            linestyle=self.dos_line_styles[i % len(self.dos_line_styles)],
                            linewidth=1.5,
                            label=dos_info['label'].replace('.dat', ''))
        
        self.ax_dos.set_ylim(self.y_limits)
        self.ax_dos.set_xlabel("DOS", fontsize=12, fontweight='bold')
        self.ax_dos.axhline(0, color='red', linestyle='--', linewidth=1.5)
        
        # Configurar legendas em negrito
        legend = self.ax_dos.legend(loc='upper right', fontsize=10)
        if legend:
            for text in legend.get_texts():
                text.set_fontweight('bold')
                
        self.fig.tight_layout(rect=[0, 0.05, 1, 0.96])
        self.canvas.draw_idle()
    
    def save_plot(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filepath:
            try:
                self.fig.savefig(filepath, bbox_inches='tight', dpi=300)
                messagebox.showinfo("Sucesso", f"Gráfico salvo em:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Erro ao Salvar", f"Ocorreu um erro ao salvar o gráfico:\n{e}")

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Leitor e Plotador de Estrutura de Bandas e DOS")
        self.geometry("800x600")
        self.configure(bg="#F0F0F0")

        self.bands_file = None
        self.bands_dat_file = None
        self.dos_dat_files = []
        self.fermi_level = None
        self.k_points_high_symmetry_values = []
        self.k_points_high_symmetry_labels = []
        self.k_points_original_labels = []
        self.plot_y_limits = None
        
        self.tk_font_default = ("Times New Roman", 10)
        self.tk_font_bold = ("Times New Roman", 10, "bold")
        self.tk_font_button = ("Times New Roman", 10)
        self.tk_font_title = ("Times New Roman", 14, "bold")

        self.setup_ui()

    def setup_ui(self):
        self.load_logos()

        file_selection_frame = tk.Frame(self, bg="#F0F0F0")
        file_selection_frame.pack(pady=50)

        tk.Button(file_selection_frame, text="Selecionar arquivo .bands", command=self.selecionar_bands, font=self.tk_font_button).grid(row=0, column=0, padx=5, pady=5)
        self.label_bands_info = tk.Label(file_selection_frame, text="Nenhum arquivo .bands selecionado", wraplength=250, font=self.tk_font_default, bg="#F0F0F0")
        self.label_bands_info.grid(row=0, column=1, padx=5, pady=5)

        tk.Button(file_selection_frame, text="Selecionar arquivo bands.dat", command=self.selecionar_bands_dat, font=self.tk_font_button).grid(row=1, column=0, padx=5, pady=5)
        self.label_bands_dat_info = tk.Label(file_selection_frame, text="Nenhum arquivo bands.dat selecionado", wraplength=250, font=self.tk_font_default, bg="#F0F0F0")
        self.label_bands_dat_info.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Button(file_selection_frame, text="Selecionar pasta com arquivos DOS", command=self.selecionar_dos_dat, font=self.tk_font_button).grid(row=2, column=0, padx=5, pady=5)
        self.label_dos_dat_info = tk.Label(file_selection_frame, text="Nenhuma pasta selecionada", wraplength=250, font=self.tk_font_default, bg="#F0F0F0")
        self.label_dos_dat_info.grid(row=2, column=1, padx=5, pady=5)

        energy_interval_frame = tk.LabelFrame(self, text="Intervalo de Energia (eV)", font=self.tk_font_bold, bg="#F0F0F0")
        energy_interval_frame.pack(pady=10, padx=20, fill=tk.X)
        tk.Label(energy_interval_frame, text="Mínimo:", font=self.tk_font_default, bg="#F0F0F0").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.min_energy_entry = tk.Entry(energy_interval_frame, width=10, font=self.tk_font_default)
        self.min_energy_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")
        self.min_energy_entry.insert(0, "-5")
        tk.Label(energy_interval_frame, text="Máximo:", font=self.tk_font_default, bg="#F0F0F0").grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.max_energy_entry = tk.Entry(energy_interval_frame, width=10, font=self.tk_font_default)
        self.max_energy_entry.grid(row=0, column=3, padx=5, pady=2, sticky="ew")
        self.max_energy_entry.insert(0, "5")
        energy_interval_frame.grid_columnconfigure(1, weight=1)
        energy_interval_frame.grid_columnconfigure(3, weight=1)

        tk.Button(self, text="Gerar Gráfico", command=self.gerar_grafico, font=self.tk_font_title, bg="#4CAF50", fg="white").pack(pady=20)
        tk.Button(self, text="Sobre", command=self.show_about_info, font=self.tk_font_button, bg="#D3D3D3", fg="#333").place(relx=0.02, rely=0.98, anchor=tk.SW)

    def load_logos(self):
        try:
            img1 = Image.open(os.path.join(IMAGENS_DIR, 'gnc.png')).resize((100, 100), Image.LANCZOS)
            self.logo1_tk = ImageTk.PhotoImage(img1)
            tk.Label(self, image=self.logo1_tk, bg="#F0F0F0").place(relx=0.5, rely=0.02, anchor=tk.N)
            img2 = Image.open(os.path.join(IMAGENS_DIR, 'ufpi.png')).resize((80, 80), Image.LANCZOS)
            self.logo2_tk = ImageTk.PhotoImage(img2)
            tk.Label(self, image=self.logo2_tk, bg="#F0F0F0").place(relx=0.98, rely=0.98, anchor=tk.SE)
        except FileNotFoundError:
            messagebox.showwarning("Logos Ausentes", "Certifique-se de que os arquivos de logo (gnc.png, ufpi.png) estão na pasta scripts/imagens.")
            placeholder_img = Image.new('RGBA', (1, 1), (0, 0, 0, 0))
            self.logo1_tk = ImageTk.PhotoImage(placeholder_img)
            self.logo2_tk = ImageTk.PhotoImage(placeholder_img)

    def show_about_info(self):
        about_window = tk.Toplevel(self)
        about_window.title("Sobre o Programa")
        about_window.geometry("600x600")
        about_window.configure(bg="#F0F0F0")
        about_font_text = ("Times New Roman", 10)
        about_font_email = ("Times New Roman", 10, "underline")
        text_content = """O programa "BANDOS-PLOT" foi desenvolvido em Python com o objetivo
de gerar gráficos de bandas eletrônicas e densidade de estados (DOS), já contendo os pontos de alta
simetria devidamente marcados. Essa ferramenta visa facilitar a visualização e impressão dos resultados
obtidos em cálculos de Estrutura de Bandas por Teoria do Funcional da Densidade (DFT).
Este software foi criado por Henrique Lago, físico formado pela Universidade Federal do Piauí (UFPI),
durante sua Iniciação Científica Voluntária, sob orientação do Professor Dr. Ramon Sampaio Ferreira.
O desenvolvimento ocorreu no âmbito do Grupo de Nanofísica Computacional (GNC) da UFPI.
Conheça mais sobre o grupo escaneando o QR Code abaixo:
"""
        tk.Label(about_window, text=text_content, font=about_font_text, wraplength=550, justify=tk.LEFT, bg="#F0F0F0").pack(padx=20, pady=10)
        try:
            img_qrcode = Image.open(os.path.join(IMAGENS_DIR, 'qr.png'))
            img_qrcode = img_qrcode.resize((200, 200), Image.LANCZOS)
            self.qrcode_tk = ImageTk.PhotoImage(img_qrcode)
            tk.Label(about_window, image=self.qrcode_tk, bg="#F0F0F0").pack(pady=5)
        except FileNotFoundError:
            tk.Label(about_window, text="[Arquivo qr.png não encontrado]", font=about_font_text, fg="red", bg="#F0F0F0").pack(pady=5)
            messagebox.showwarning("QR Code Ausente", "O arquivo 'qr.png' não foi encontrado na pasta scripts/imagens.")
        tk.Label(about_window, text="e-mail: henrique.liberato@ufpi.edu.br", font=about_font_email, bg="#F0F0F0").pack(pady=10)

    def selecionar_bands(self):
        filepath = filedialog.askopenfilename(filetypes=[("Arquivo .bands", "*.bands")])
        if not filepath: return
        self.bands_file = filepath
        self.label_bands_info.config(text=f"Arquivo .bands selecionado:\n{os.path.basename(filepath)}")
        try:
            self.fermi_level, self.k_points_high_symmetry_values, self.k_points_high_symmetry_labels, self.k_points_original_labels = self.extrair_fermi_e_k(filepath)
            k_labels_str = ", ".join(self.k_points_original_labels)
            messagebox.showinfo("Informação", f"Nível de Fermi: {self.fermi_level:.4f}\nPontos k de alta simetria: {self.k_points_high_symmetry_values}\nRótulos: {k_labels_str}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao processar o arquivo .bands:\n{e}")
            self.bands_file = None
            self.fermi_level = None
            self.k_points_high_symmetry_values = []
            self.k_points_high_symmetry_labels = []
            self.k_points_original_labels = []

    def selecionar_bands_dat(self):
        filepath = filedialog.askopenfilename(filetypes=[("Arquivo de Dados (.dat)", "*.dat")])
        if not filepath: return
        self.bands_dat_file = filepath
        self.label_bands_dat_info.config(text=f"Arquivo bands.dat selecionado:\n{os.path.basename(filepath)}")

    def selecionar_dos_dat(self):
        dir_path = filedialog.askdirectory()
        if not dir_path: return
        
        self.dos_dat_files = []
        # Terminações de arquivo DOS aceitas
        dos_extensions = ['dos.dat', 'pdos.dat', 'PDOS.dat', 'DOS.dat', '.dos', '.pdos', '.PDOS', '.DOS']
        
        for f in os.listdir(dir_path):
            # Verifica se o arquivo termina com alguma das extensões DOS
            if any(f.endswith(ext) for ext in dos_extensions):
                self.dos_dat_files.append(os.path.join(dir_path, f))

        if not self.dos_dat_files:
            messagebox.showwarning("Arquivos Não Encontrados", 
                                  "Nenhum arquivo DOS foi encontrado na pasta selecionada.\n\n"
                                  "Extensões aceitas:\n"
                                  "• dos.dat\n• pdos.dat\n• PDOS.dat\n• DOS.dat\n"
                                  "• .dos\n• .pdos\n• .PDOS\n• .DOS")
            self.label_dos_dat_info.config(text="Nenhum arquivo DOS selecionado")
            return

        # Mostrar apenas alguns nomes para não sobrecarregar a interface
        file_names = ", ".join([os.path.basename(p) for p in self.dos_dat_files[:3]])
        if len(self.dos_dat_files) > 3:
            file_names += f" ... (+{len(self.dos_dat_files)-3} mais)"
        
        self.label_dos_dat_info.config(text=f"{len(self.dos_dat_files)} arquivos DOS encontrados:\n{file_names}")

    def extrair_fermi_e_k(self, filepath):
        with open(filepath, 'r') as f:
            linhas = f.readlines()
        fermi_level = None
        if linhas:
            first_line = linhas[0].strip()
            match = re.search(r"[-+]?\d*\.\d+|\d+", first_line)
            if match:
                fermi_level = float(match.group(0))
            else:
                raise ValueError("Não foi possível extrair o nível de Fermi da primeira linha. Nenhuma número encontrado.")
        else:
            raise ValueError("O arquivo .bands está vazio, não foi possível extrair o nível de Fermi.")
        num_k_points_expected = 0
        k_points_raw_data = []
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
            raise ValueError("Não foi possível determinar o número de pontos de auto-simetria ou o número é inválido (<= 0).")
        start_reading_idx = found_num_points_line_idx + 1
        end_reading_idx = start_reading_idx + num_k_points_expected
        if end_reading_idx > len(linhas):
            raise ValueError(f"O arquivo .bands indica {num_k_points_expected} pontos de auto-simetria, mas não há linhas suficientes após o número. Faltam {end_reading_idx - len(linhas)} linhas.")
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
                    messagebox.showwarning("Erro de Leitura", f"Linha do ponto k mal formatada ignorada: '{line}'")
                    continue
            else:
                messagebox.showwarning("Erro de Leitura", f"Linha do ponto k incompleta ignorada: '{line}'")
                continue
        if len(k_points_raw_data) != num_k_points_expected:
            raise ValueError(f"O número de pontos de auto-simetria esperados ({num_k_points_expected}) não corresponde ao número de pontos lidos ({len(k_points_raw_data)}).")
        k_point_values = [p['value'] for p in k_points_raw_data]
        k_point_labels_with_symbols = self.map_k_point_symbols(k_points_raw_data)
        return fermi_level, k_point_values, k_point_labels_with_symbols, original_labels_for_display

    def map_k_point_symbols(self, k_points_raw_data):
        symbol_map = {
            'Gamma': r"$\mathbf{\Gamma}$",
            'Delta': r"$\mathbf{\Delta}$", 
            'Lambda': r"$\mathbf{\Lambda}$",
            'Sigma': r"$\mathbf{\Sigma}$",
            'A': r"$\mathbf{A}$", 'B': r"$\mathbf{B}$", 'C': r"$\mathbf{C}$", 'D': r"$\mathbf{D}$",
            'E': r"$\mathbf{E}$", 'F': r"$\mathbf{F}$", 'G': r"$\mathbf{G}$", 'H': r"$\mathbf{H}$",
            'I': r"$\mathbf{I}$", 'J': r"$\mathbf{J}$", 'K': r"$\mathbf{K}$", 'L': r"$\mathbf{L}$",
            'M': r"$\mathbf{M}$", 'N': r"$\mathbf{N}$", 'O': r"$\mathbf{O}$", 'P': r"$\mathbf{P}$",
            'Q': r"$\mathbf{Q}$", 'R': r"$\mathbf{R}$", 'S': r"$\mathbf{S}$", 'T': r"$\mathbf{T}$",
            'U': r"$\mathbf{U}$", 'V': r"$\mathbf{V}$", 'W': r"$\mathbf{W}$", 'X': r"$\mathbf{X}$",
            'Y': r"$\mathbf{Y}$", 'Z': r"$\mathbf{Z}$",
        }
        mapped_labels = []
        for point_data in k_points_raw_data:
            original_label = point_data['label']
            mapped_label = symbol_map.get(original_label, original_label)
            if original_label not in symbol_map and len(original_label) == 1 and original_label.isalpha():
                mapped_label = r"$\mathbf{" + original_label.upper() + "}$"
            mapped_labels.append(mapped_label)
        return mapped_labels

    def ler_bands_dat(self, filepath):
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

    def ler_dos_dat(self, filepath, fermi_level):
        energies, densities = [], []
        with open(filepath, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'): continue
                parts = line.split()
                if len(parts) >= 2:
                    try:
                        energies.append(float(parts[0]) - fermi_level)
                        densities.append(float(parts[1]))
                    except ValueError:
                        continue
        return energies, densities

    def gerar_grafico(self):
        # Verificação mais específica
        error_messages = []
        if not self.bands_file:
            error_messages.append("Arquivo .bands não selecionado")
        if not self.bands_dat_file:
            error_messages.append("Arquivo bands.dat não selecionado")
        if not self.dos_dat_files:
            error_messages.append("Nenhum arquivo DOS selecionado")
        if self.fermi_level is None:
            error_messages.append("Nível de Fermi não determinado")
        if not self.k_points_high_symmetry_values:
            error_messages.append("Pontos k de alta simetria não identificados")
        
        if error_messages:
            messagebox.showwarning("Arquivos Ausentes", "Por favor, corrija os seguintes problemas:\n\n• " + "\n• ".join(error_messages))
            return

        try:
            bands_data = self.ler_bands_dat(self.bands_dat_file)
            if not bands_data:
                messagebox.showwarning("Dados Incompletos", "O arquivo bands.dat não contém dados válidos para plotar.")
                return

            # Obter nome do arquivo para legenda
            bands_label = os.path.basename(self.bands_dat_file)

            dos_data = []
            all_energies_dos = []
            for filepath in self.dos_dat_files:
                dos_energies, dos_densities = self.ler_dos_dat(filepath, self.fermi_level)
                if dos_energies and dos_densities:
                    dos_data.append({
                        'filepath': filepath,
                        'label': os.path.basename(filepath),
                        'energies': dos_energies,
                        'densities': dos_densities
                    })
                    all_energies_dos.extend(dos_energies)
            
            if not dos_data:
                messagebox.showwarning("Dados Incompletos", "Nenhum arquivo DOS selecionado contém dados válidos para plotar.")
                return

            min_energy, max_energy = self.get_energy_range()
            if min_energy is not None and max_energy is not None and min_energy >= max_energy:
                messagebox.showwarning("Intervalo Inválido", "O valor mínimo de energia deve ser menor que o valor máximo.")
                return

            fig, (ax_bands, ax_dos) = plt.subplots(1, 2, figsize=(14, 8), gridspec_kw={'width_ratios': [3, 1]}, sharey=True)
            fig.suptitle("Estrutura de Bandas e Densidade de Estados (DOS)", fontsize=18, fontweight='bold')
            
            initial_bands_color = '#8A2BE2'
            self.plot_bands(ax_bands, bands_data, self.k_points_high_symmetry_values, self.k_points_high_symmetry_labels, self.fermi_level, initial_bands_color, bands_label)
            self.plot_dos(ax_dos, dos_data)

            if min_energy is not None and max_energy is not None:
                self.plot_y_limits = (min_energy, max_energy)
            else:
                all_bands_energies = [p[1] for band in bands_data for p in band]
                all_energies = all_bands_energies + all_energies_dos
                self.plot_y_limits = (min(all_energies) - 0.5, max(all_energies) + 0.5) if all_energies else (-5, 5)

            ax_bands.set_ylim(self.plot_y_limits)
            ax_dos.set_ylim(self.plot_y_limits)
            plt.tight_layout(rect=[0, 0.05, 1, 0.96])
            
            PlotWindow(self, fig, ax_bands, ax_dos, bands_data, dos_data, self.k_points_high_symmetry_values, self.k_points_high_symmetry_labels, self.fermi_level, self.plot_y_limits, bands_label)
            
        except Exception as e:
            messagebox.showerror("Erro ao Gerar Gráfico", f"Ocorreu um erro ao gerar o gráfico:\n{e}")
            if hasattr(self, 'fig') and self.fig:
                plt.close(self.fig)

    def get_energy_range(self):
        try:
            min_e = float(self.min_energy_entry.get()) if self.min_energy_entry.get() else None
            max_e = float(self.max_energy_entry.get()) if self.max_energy_entry.get() else None
            return min_e, max_e
        except ValueError:
            messagebox.showwarning("Entrada Inválida", "Por favor, insira valores numéricos válidos para o intervalo de energia.")
            return None, None

    def plot_bands(self, ax, bands_data, k_points_high_symmetry_values, k_point_labels_with_symbols, fermi_level, plot_color, bands_label):
        ax.set_title("Estrutura de Bandas", fontsize=16, fontweight='bold')
        ax.set_ylabel("Energia (eV)", fontsize=12, fontweight='bold')
        ax.set_xlabel("pontos-k", fontsize=12, fontweight='bold')
        ax.axhline(0, color='red', linestyle='--', linewidth=1.5, label="Nível de Fermi ($E_F=0$)")
        
        # Plot das bandas com legenda
        for i, band in enumerate(bands_data):
            if i == 0:  # Apenas o primeiro band tem legenda para evitar repetição
                ax.plot([p[0] for p in band], [p[1] for p in band], color=plot_color, linewidth=1.5, label=bands_label)
            else:
                ax.plot([p[0] for p in band], [p[1] for p in band], color=plot_color, linewidth=1.5)
        
        for k_coord in k_points_high_symmetry_values:
            ax.axvline(x=k_coord, color='black', linestyle=':', linewidth=1.0, zorder=0)
        
        ax.set_xticks(k_points_high_symmetry_values)
        ax.set_xticklabels(k_point_labels_with_symbols, fontsize=12, fontweight='bold')
        ax.set_xlim(k_points_high_symmetry_values[0], k_points_high_symmetry_values[-1])
        
        # Configurar ticks do eixo y em negrito manualmente
        for tick in ax.get_yticklabels():
            tick.set_fontweight('bold')
            
        ax.grid(False)
        
        # Configurar legenda em negrito
        legend = ax.legend(loc='lower left', fontsize=10, frameon=True, edgecolor='black')
        if legend:
            for text in legend.get_texts():
                text.set_fontweight('bold')

    def plot_dos(self, ax, dos_data):
        ax.set_title("Densidade de Estados (DOS)", fontsize=16, fontweight='bold')
        ax.set_xlabel("DOS", fontsize=12, fontweight='bold')
        ax.axhline(0, color='red', linestyle='--', linewidth=1.5)
        
        dos_max_global = 0
        dos_line_styles = ['-']  # Variável local
        
        for i, dos_info in enumerate(dos_data):
            densities = np.array(dos_info['densities'])
            
            # Verificar se há valores negativos e usar valor absoluto para normalização
            if densities.size > 0:
                max_density = np.abs(densities).max()
                if max_density > 0:
                    normalized_densities = densities / max_density
                else:
                    normalized_densities = densities
            else:
                normalized_densities = densities
            
            ax.plot(normalized_densities, dos_info['energies'], 
                    color=dos_info.get('color', '#DA70D6'),
                    linestyle=dos_line_styles[i % len(dos_line_styles)],
                    linewidth=1.5,
                    label=dos_info['label'].replace('.dat', ''))
            
            current_max = np.abs(normalized_densities).max() if normalized_densities.size > 0 else 0
            dos_max_global = max(dos_max_global, current_max)

        ax.set_xlim(-dos_max_global * 1.1, dos_max_global * 1.1)
        ax.tick_params(axis='x', labelbottom=False)
        ax.tick_params(axis='y', labelleft=False)
        
        # Configurar ticks em negrito manualmente
        for tick in ax.get_xticklabels():
            tick.set_fontweight('bold')
        for tick in ax.get_yticklabels():
            tick.set_fontweight('bold')
            
        ax.grid(False)
        
        # Configurar legenda em negrito
        legend = ax.legend(loc='upper right', fontsize=10, frameon=True, edgecolor='black')
        if legend:
            for text in legend.get_texts():
                text.set_fontweight('bold')

if __name__ == "__main__":
    app = App()
    app.mainloop()
