import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import os
import re
from datetime import datetime
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors

# ----------------------------------------------------------------------
# 1. BANCO DE DADOS: ELÉTRONS DE VALÊNCIA (Tabela Periódica Completa)
# ----------------------------------------------------------------------

# Dicionário de elétrons de valência para TODOS os elementos da Tabela Periódica
VALENCE_ELECTRONS = {
    # Período 1
    'H': 1, 'He': 2,
    
    # Período 2
    'Li': 1, 'Be': 2, 'B': 3, 'C': 4, 'N': 5, 'O': 6, 'F': 7, 'Ne': 8,
    
    # Período 3
    'Na': 1, 'Mg': 2, 'Al': 3, 'Si': 4, 'P': 5, 'S': 6, 'Cl': 7, 'Ar': 8,
    
    # Período 4 (Incluindo Metais de Transição)
    'K': 1, 'Ca': 2, 'Sc': 3, 'Ti': 4, 'V': 5, 'Cr': 6, 'Mn': 7, 
    'Fe': 8, 'Co': 9, 'Ni': 10, 'Cu': 11, 'Zn': 12,
    'Ga': 3, 'Ge': 4, 'As': 5, 'Se': 6, 'Br': 7, 'Kr': 8,
    
    # Período 5
    'Rb': 1, 'Sr': 2, 'Y': 3, 'Zr': 4, 'Nb': 5, 'Mo': 6, 'Tc': 7, 
    'Ru': 8, 'Rh': 9, 'Pd': 10, 'Ag': 11, 'Cd': 12,
    'In': 3, 'Sn': 4, 'Sb': 5, 'Te': 6, 'I': 7, 'Xe': 8,
    
    # Período 6 (Incluindo Lantanídeos)
    'Cs': 1, 'Ba': 2, 
    'La': 3, 'Ce': 4, 'Pr': 3, 'Nd': 3, 'Pm': 3, 'Sm': 3, 'Eu': 2, 'Gd': 3, 
    'Tb': 4, 'Dy': 3, 'Ho': 3, 'Er': 3, 'Tm': 3, 'Yb': 2, 'Lu': 3,
    
    # Resto do Período 6
    'Hf': 4, 'Ta': 5, 'W': 6, 'Re': 7, 'Os': 8, 'Ir': 9, 'Pt': 10, 
    'Au': 11, 'Hg': 12,
    'Tl': 3, 'Pb': 4, 'Bi': 5, 'Po': 6, 'At': 7, 'Rn': 8,
    
    # Período 7 (Incluindo Actinídeos)
    'Fr': 1, 'Ra': 2, 
    'Ac': 3, 'Th': 4, 'Pa': 5, 'U': 6, 'Np': 7, 'Pu': 4, 'Am': 3, 'Cm': 3, 
    'Bk': 4, 'Cf': 3, 'Es': 3, 'Fm': 3, 'Md': 2, 'No': 2, 'Lr': 3,

    # Elementos Superpesados
    'Rf': 4, 'Db': 5, 'Sg': 6, 'Bh': 7, 'Hs': 8, 'Mt': 9, 'Ds': 10, 'Rg': 11, 
    'Cn': 12, 'Nh': 3, 'Fl': 4, 'Mc': 5, 'Lv': 6, 'Ts': 7, 'Og': 8
}


# ----------------------------------------------------------------------
# 2. MÓDULO DE ANÁLISE (LÓGICA DE NEGÓCIO)
# ----------------------------------------------------------------------

class ChargeAnalyzer:
    """
    Contém a lógica para ler o arquivo .out, identificar camadas e 
    calcular as cargas líquidas de Mulliken, Hirshfeld e Voronoi.
    """
    def __init__(self, filepath, system_type):
        self.filepath = filepath
        self.system_type = system_type
        self.species_map = {} 
        self.atoms = []  
        self.layer_results = {} 
        self.total_net_charge_system = 0.0
        self.electric_field = "0.000000 0.000000 0.000000"  # Campo elétrico padrão

    def run_analysis(self):
        """Orquestra os passos de análise e retorna os resultados."""
        try:
            with open(self.filepath, 'r') as f:
                content = f.readlines()
        except FileNotFoundError:
            raise FileNotFoundError(f"Arquivo não encontrado: {self.filepath}")

        # Passo 0: Extrair campo elétrico
        self._extract_electric_field(content)

        # Passo 1: Mapear Espécies e Coordenadas
        self._parse_atomic_info(content)
        
        # Passo 2: Identificar Camadas (Layer Identification)
        self._identify_layers()
        
        # Passo 3: Extrair e Calcular Cargas de Mulliken, Hirshfeld e Voronoi
        self._calculate_mulliken_charges(content)
        self._calculate_hirshfeld_charges(content)
        self._calculate_voronoi_charges(content)
        
        return self._format_results()

    def _extract_electric_field(self, content):
        """Extrai o campo elétrico do arquivo .out"""
        in_electric_field_block = False
        for line in content:
            if "%block ExternalElectricField" in line:
                in_electric_field_block = True
                continue
            if "%endblock ExternalElectricField" in line:
                in_electric_field_block = False
                break
            if in_electric_field_block and line.strip():
                # Formato: 0.000000 0.000000 0.000000 V/Ang
                parts = line.split()
                if len(parts) >= 3:
                    self.electric_field = f"{parts[0]} {parts[1]} {parts[2]}"
                break

    def _parse_atomic_info(self, content):
        """Lê os blocos ChemicalSpeciesLabel e AtomicCoordinatesAndAtomicSpecies."""
        
        in_species_block = False
        for line in content:
            if "%block ChemicalSpeciesLabel" in line:
                in_species_block = True
                continue
            if "%endblock ChemicalSpeciesLabel" in line:
                in_species_block = False
                break
            if in_species_block and line.strip():
                parts = line.split()
                if len(parts) >= 3 and parts[0].isdigit():
                    species_idx = int(parts[0])
                    symbol = parts[2].upper().strip()
                    self.species_map[species_idx] = symbol

        in_coord_block = False
        atom_index = 0
        for line in content:
            if "%block AtomicCoordinatesAndAtomicSpecies" in line:
                in_coord_block = True
                continue
            if "%endblock AtomicCoordinatesAndAtomicSpecies" in line:
                in_coord_block = False
                break
            if in_coord_block and line.strip():
                try:
                    parts = line.split()
                    x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
                    species_idx = int(parts[3])
                    
                    atom_index += 1
                    symbol = self.species_map.get(species_idx, 'UNK') 

                    self.atoms.append({
                        'index': atom_index,
                        'symbol': symbol,
                        'x': x,
                        'y': y,
                        'z': z,
                        'species_idx': species_idx,
                        'layer': None,
                        'q_mulliken': None,
                        'q_hirshfeld': None,
                        'q_voronoi': None,
                        'q_net_mulliken': None  # Apenas para Mulliken
                    })
                except (ValueError, IndexError):
                    continue 

    def _identify_layers(self):
        """Agrupa átomos pela coordenada Z (para sistemas em camadas)."""
        if not self.atoms:
            return

        if self.system_type in ["nanotubo", "multiplos nanotubos"]:
            for atom in self.atoms:
                atom['layer'] = 1 
            return

        z_coords = sorted(list(set(atom['z'] for atom in self.atoms)))
        z_groups = []
        TOLERANCE = 0.5  # Tolerância em Angstroms
        
        if z_coords:
            z_groups.append(z_coords[0])
            for z in z_coords[1:]:
                is_grouped = False
                for group_z in z_groups:
                    if abs(z - group_z) < TOLERANCE:
                        is_grouped = True
                        break
                if not is_grouped:
                    z_groups.append(z)
        
        layer_map = {}
        sorted_z_groups = sorted(z_groups)
        for i, z_ref in enumerate(sorted_z_groups):
            layer_map[z_ref] = i + 1

        for atom in self.atoms:
            closest_z = min(z_groups, key=lambda z_g: abs(atom['z'] - z_g))
            atom['layer'] = layer_map[closest_z]

    def _calculate_mulliken_charges(self, content):
        """Busca o bloco de Mulliken e calcula as cargas líquidas."""
        
        mulliken_block_start = -1
        mulliken_block_end = -1
        
        start_pattern = re.compile(r"mulliken: Atomic and Orbital Populations:")
        end_pattern = re.compile(r"mulliken: Qtot\s*=\s*(\-?\d+\.\d+)") 

        content_reversed = content[::-1]
        
        for i, line in enumerate(content_reversed):
            match = end_pattern.search(line)
            if match:
                mulliken_block_end = len(content) - 1 - i
                self.total_net_charge_system = float(match.group(1))
                break
        
        if mulliken_block_end != -1:
            for i in range(mulliken_block_end, -1, -1):
                if start_pattern.search(content[i]):
                    mulliken_block_start = i
                    break

        if mulliken_block_start == -1:
            raise ValueError("Não foi possível encontrar o bloco 'mulliken: Atomic and Orbital Populations:' no arquivo.")

        current_species = None
        
        for line in content[mulliken_block_start:mulliken_block_end]:
            line = line.strip()

            if line.startswith("Species:"):
                match = re.search(r"Species:\s*(\w+)", line)
                if match:
                    current_species = match.group(1).upper()
                continue
            
            match = re.match(r"^\s*(\d+)\s+(\-?\d+\.\d+)", line)
            
            if match and current_species:
                atom_index = int(match.group(1))
                q_mulliken = float(match.group(2))
                
                try:
                    atom = next(a for a in self.atoms if a['index'] == atom_index)
                except StopIteration:
                    continue 
                
                if atom['symbol'] == current_species:
                    atom['q_mulliken'] = q_mulliken
                    
                    valence = VALENCE_ELECTRONS.get(current_species, None)
                    if valence is not None:
                        atom['q_net_mulliken'] = valence - q_mulliken
                    else:
                        atom['q_net_mulliken'] = 'ERR_VAL'

    def _calculate_hirshfeld_charges(self, content):
        """Busca o bloco de Hirshfeld e extrai as cargas."""
        hirshfeld_block_start = -1
        
        start_pattern = re.compile(r"Hirshfeld Net Atomic Populations:")
        
        # Buscar o início do bloco Hirshfeld
        for i in range(len(content)):
            if start_pattern.search(content[i]):
                hirshfeld_block_start = i
                break
        
        if hirshfeld_block_start == -1:
            print("Aviso: Bloco 'Hirshfeld Net Atomic Populations:' não encontrado.")
            return

        # Processar linhas a partir do início do bloco
        # Pular as 2 primeiras linhas após o cabeçalho (linha do cabeçalho e linha separadora)
        line_index = hirshfeld_block_start + 2
        
        while line_index < len(content):
            line = content[line_index].strip()
            
            # Se encontrar linha vazia, encerra o bloco
            if not line:
                break
                
            # Tentar parsear a linha: Atom #    Qatom  Species
            match = re.match(r"^\s*(\d+)\s+(\-?\d+\.\d+)\s+(\w+)", line)
            if match:
                atom_index = int(match.group(1))
                q_hirshfeld = float(match.group(2))
                symbol = match.group(3).upper()
                
                # Buscar pelo índice apenas
                try:
                    atom = next(a for a in self.atoms if a['index'] == atom_index)
                    atom['q_hirshfeld'] = q_hirshfeld
                except StopIteration:
                    print(f"Aviso: Átomo com índice {atom_index} não encontrado para Hirshfeld.")
            
            line_index += 1

    def _calculate_voronoi_charges(self, content):
        """Busca o bloco de Voronoi e extrai as cargas."""
        voronoi_block_start = -1
        
        start_pattern = re.compile(r"Voronoi Net Atomic Populations:")
        
        # Buscar o início do bloco Voronoi
        for i in range(len(content)):
            if start_pattern.search(content[i]):
                voronoi_block_start = i
                break
        
        if voronoi_block_start == -1:
            print("Aviso: Bloco 'Voronoi Net Atomic Populations:' não encontrado.")
            return

        # Processar linhas a partir do início do bloco
        # Pular as 2 primeiras linhas após o cabeçalho (linha do cabeçalho e linha separadora)
        line_index = voronoi_block_start + 2
        
        while line_index < len(content):
            line = content[line_index].strip()
            
            # Se encontrar linha vazia, encerra o bloco
            if not line:
                break
                
            # Tentar parsear a linha: Atom #    Qatom  Species
            match = re.match(r"^\s*(\d+)\s+(\-?\d+\.\d+)\s+(\w+)", line)
            if match:
                atom_index = int(match.group(1))
                q_voronoi = float(match.group(2))
                symbol = match.group(3).upper()
                
                # Buscar pelo índice apenas
                try:
                    atom = next(a for a in self.atoms if a['index'] == atom_index)
                    atom['q_voronoi'] = q_voronoi
                except StopIteration:
                    print(f"Aviso: Átomo com índice {atom_index} não encontrado para Voronoi.")
            
            line_index += 1

    def _format_results(self):
        """Retorna os resultados em um formato pronto para exibição na GUI."""
        
        system_summary = {
            'type': self.system_type.capitalize(),
            'layers': len(self.layer_results),
            'total_atoms': len(self.atoms),
            'filepath': os.path.basename(self.filepath),
            'folder': os.path.basename(os.path.dirname(self.filepath)),
            'qtot_mulliken': f"{self.total_net_charge_system:.4f}",
            'electric_field': self.electric_field,
            'electric_field_numeric': self._parse_electric_field_numeric(self.electric_field)
        }

        # Inicializar resultados por camada para todos os métodos
        self.layer_results = {}
        for atom in self.atoms:
            layer = atom['layer']
            if layer not in self.layer_results:
                self.layer_results[layer] = {
                    'elements': set(), 
                    'atom_count': 0,
                    'total_net_charge_mulliken': 0.0,
                    'total_charge_hirshfeld': 0.0,
                    'total_charge_voronoi': 0.0
                }
            
            self.layer_results[layer]['elements'].add(atom['symbol'])
            self.layer_results[layer]['atom_count'] += 1
            
            if isinstance(atom['q_net_mulliken'], (int, float)):
                self.layer_results[layer]['total_net_charge_mulliken'] += atom['q_net_mulliken']
            if isinstance(atom['q_hirshfeld'], (int, float)):
                self.layer_results[layer]['total_charge_hirshfeld'] += atom['q_hirshfeld']
            if isinstance(atom['q_voronoi'], (int, float)):
                self.layer_results[layer]['total_charge_voronoi'] += atom['q_voronoi']

        layer_data = []
        for layer_idx, data in sorted(self.layer_results.items()):
            elements = sorted(list(data['elements']))
            composition = "-".join(elements) if len(elements) > 1 else elements[0]
            
            layer_data.append({
                'Layer': layer_idx,
                'Composition': composition,
                'Atoms': data['atom_count'],
                'Net_Charge_Mulliken': f"{data['total_net_charge_mulliken']:.4f}",
                'Charge_Hirshfeld': f"{data['total_charge_hirshfeld']:.4f}" if data['total_charge_hirshfeld'] != 0.0 else 'N/A',
                'Charge_Voronoi': f"{data['total_charge_voronoi']:.4f}" if data['total_charge_voronoi'] != 0.0 else 'N/A'
            })

        atom_data = []
        for atom in self.atoms:
            valence = VALENCE_ELECTRONS.get(atom['symbol'], 'N/A')
            q_mulliken = f"{atom['q_mulliken']:.4f}" if atom['q_mulliken'] is not None else 'N/A'
            q_hirshfeld = f"{atom['q_hirshfeld']:.4f}" if atom['q_hirshfeld'] is not None else 'N/A'
            q_voronoi = f"{atom['q_voronoi']:.4f}" if atom['q_voronoi'] is not None else 'N/A'
            
            q_net_mulliken = f"{atom['q_net_mulliken']:.4f}" if isinstance(atom['q_net_mulliken'], (int, float)) else atom['q_net_mulliken']
            
            atom_data.append({
                'Index': atom['index'],
                'Layer': atom['layer'],
                'Symbol': atom['symbol'],
                'Valence_e': valence,
                'Q_Mulliken': q_mulliken,
                'Q_Hirshfeld': q_hirshfeld,
                'Q_Voronoi': q_voronoi,
                'Q_Net_Mulliken': q_net_mulliken
            })
            
        return system_summary, layer_data, atom_data

    def _parse_electric_field_numeric(self, field_str):
        """Converte string do campo elétrico para valor numérico para ordenação."""
        try:
            parts = field_str.split()
            if len(parts) >= 3:
                # Considera a magnitude do campo elétrico para ordenação
                x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
                return (x**2 + y**2 + z**2) ** 0.5
        except:
            pass
        return 0.0


# ----------------------------------------------------------------------
# 3. INTERFACE GRÁFICA (GUI) - VERSÃO MULTICÁLCULO
# ----------------------------------------------------------------------

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DFT Charge Analyzer - Análise MultiCálculo")
        self.geometry("1200x900")
        
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TFrame', background='#f0f0f0')
        style.configure('TLabel', background='#f0f0f0')
        style.configure('Treeview.Heading', font=('Helvetica', 9, 'bold'))
        style.configure('Accent.TButton', background='#4CAF50', foreground='black', font=('Helvetica', 10, 'bold'))
        style.configure('Export.TButton', background='#2196F3', foreground='white', font=('Helvetica', 10, 'bold'))

        self.filepath = ""
        self.master_folder = ""
        self.system_type_var = tk.StringVar(self)
        self.system_type_var.set("bicamada")
        self.all_results = []  # Armazena resultados de múltiplos cálculos
        self.current_catalog_index = -1  # Índice do cálculo atual no catálogo
        
        self._create_widgets()
        
    def _create_widgets(self):
        # -------------------- Frame de Controle --------------------
        control_frame = ttk.Frame(self, padding="10")
        control_frame.pack(fill='x')

        # 1. Modo de Análise
        ttk.Label(control_frame, text="Modo de Análise:", font=('Helvetica', 10, 'bold')).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.analysis_mode = tk.StringVar(value="single")
        ttk.Radiobutton(control_frame, text="Arquivo Único", variable=self.analysis_mode, 
                       value="single", command=self._toggle_analysis_mode).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        ttk.Radiobutton(control_frame, text="Pasta Mestre (MultiCálculo)", variable=self.analysis_mode, 
                       value="multi", command=self._toggle_analysis_mode).grid(row=0, column=2, padx=5, pady=5, sticky='w')

        # 2. Seleção de Arquivo (Modo Único)
        self.single_file_frame = ttk.Frame(control_frame)
        self.single_file_frame.grid(row=1, column=0, columnspan=3, padx=5, pady=5, sticky='w')
        
        ttk.Label(self.single_file_frame, text="Arquivo .out:", font=('Helvetica', 10, 'bold')).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.file_label = ttk.Label(self.single_file_frame, text="Nenhum arquivo selecionado.", width=50, anchor='w')
        self.file_label.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        ttk.Button(self.single_file_frame, text="Selecionar Arquivo", command=self._select_file).grid(row=0, column=2, padx=5, pady=5)

        # 3. Seleção de Pasta Mestre (Modo Multi)
        self.multi_folder_frame = ttk.Frame(control_frame)
        self.multi_folder_frame.grid(row=2, column=0, columnspan=3, padx=5, pady=5, sticky='w')
        
        ttk.Label(self.multi_folder_frame, text="Pasta Mestre:", font=('Helvetica', 10, 'bold')).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.folder_label = ttk.Label(self.multi_folder_frame, text="Nenhuma pasta selecionada.", width=50, anchor='w')
        self.folder_label.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        ttk.Button(self.multi_folder_frame, text="Selecionar Pasta", command=self._select_master_folder).grid(row=0, column=2, padx=5, pady=5)

        # 4. Seleção do Sistema
        ttk.Label(control_frame, text="Tipo de Sistema:", font=('Helvetica', 10, 'bold')).grid(row=3, column=0, padx=5, pady=5, sticky='w')
        system_options = ["monocamada", "bicamada", "multicamada", "nanotubo", "multiplos nanotubos"]
        ttk.OptionMenu(control_frame, self.system_type_var, self.system_type_var.get(), *system_options).grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # 5. Botões de Ação
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=3, column=2, columnspan=2, padx=5, pady=5, sticky='e')
        
        ttk.Button(button_frame, text="EXECUTAR ANÁLISE", command=self._execute_analysis, style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="EXPORTAR RESULTADOS", command=self._export_results, style='Export.TButton').pack(side='left', padx=5)

        # -------------------- Notebook (Abas de Resultado) --------------------
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(pady=10, padx=10, expand=True, fill='both')

        # Aba 1: Resumo do Sistema e Resultados por Camada
        self.tab_layer = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_layer, text="Cargas por Camada")
        self._create_layer_results_tab(self.tab_layer)

        # Aba 2: Resultados por Átomo
        self.tab_atom = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_atom, text="Cargas por Átomo")
        self._create_atom_results_tab(self.tab_atom)

        # Aba 3: Catálogo MultiCálculo
        self.tab_catalog = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_catalog, text="Catálogo MultiCálculo")
        self._create_catalog_tab(self.tab_catalog)

        # Inicializar modo
        self._toggle_analysis_mode()

    def _toggle_analysis_mode(self):
        """Alterna entre modos de análise único e múltiplo."""
        if self.analysis_mode.get() == "single":
            self.single_file_frame.grid()
            self.multi_folder_frame.grid_remove()
        else:
            self.single_file_frame.grid_remove()
            self.multi_folder_frame.grid()

    def _create_layer_results_tab(self, tab):
        """Cria os widgets para a aba de resultados por camada."""
        # Frame de navegação para modo multi
        self.nav_frame_layer = ttk.Frame(tab)
        self.nav_frame_layer.pack(fill='x', pady=(0, 10))
        
        self.nav_label_layer = ttk.Label(self.nav_frame_layer, text="", font=('Helvetica', 10, 'bold'))
        self.nav_label_layer.pack(side='left')
        
        self.nav_buttons_frame_layer = ttk.Frame(self.nav_frame_layer)
        self.nav_buttons_frame_layer.pack(side='right')
        
        self.prev_btn_layer = ttk.Button(self.nav_buttons_frame_layer, text="← Anterior", 
                                       command=self._previous_calculation_layer)
        self.prev_btn_layer.pack(side='left', padx=5)
        
        self.next_btn_layer = ttk.Button(self.nav_buttons_frame_layer, text="Próximo →", 
                                       command=self._next_calculation_layer)
        self.next_btn_layer.pack(side='left', padx=5)

        ttk.Label(tab, text="Resumo do Sistema", font=('Helvetica', 12, 'bold')).pack(pady=(0, 5), anchor='w')
        self.summary_text = tk.Text(tab, height=6, state='disabled', wrap='word', bg='#e0e0e0', font=('Courier', 10))
        self.summary_text.pack(fill='x', pady=(0, 10))

        ttk.Label(tab, text="Cargas por Camada", font=('Helvetica', 12, 'bold')).pack(pady=(10, 5), anchor='w')
        
        columns = ('Layer', 'Composition', 'Atoms', 'Net_Charge_Mulliken', 'Charge_Hirshfeld', 'Charge_Voronoi')
        self.tree_layer = ttk.Treeview(tab, columns=columns, show='headings')
        
        vsb = ttk.Scrollbar(tab, orient="vertical", command=self.tree_layer.yview)
        vsb.pack(side='right', fill='y')
        self.tree_layer.configure(yscrollcommand=vsb.set)
        
        self.tree_layer.pack(fill='both', expand=True)

        for col, text in zip(columns, ['Camada', 'Composição', 'Nº de Átomos', 'Carga Mulliken (ΔQ)', 'Carga Hirshfeld', 'Carga Voronoi']):
            self.tree_layer.heading(col, text=text, anchor='center')
            self.tree_layer.column(col, width=120, anchor='center')

    def _create_atom_results_tab(self, tab):
        """Cria os widgets para a aba de resultados por átomo."""
        # Frame de navegação para modo multi
        self.nav_frame_atom = ttk.Frame(tab)
        self.nav_frame_atom.pack(fill='x', pady=(0, 10))
        
        self.nav_label_atom = ttk.Label(self.nav_frame_atom, text="", font=('Helvetica', 10, 'bold'))
        self.nav_label_atom.pack(side='left')
        
        self.nav_buttons_frame_atom = ttk.Frame(self.nav_frame_atom)
        self.nav_buttons_frame_atom.pack(side='right')
        
        self.prev_btn_atom = ttk.Button(self.nav_buttons_frame_atom, text="← Anterior", 
                                      command=self._previous_calculation_atom)
        self.prev_btn_atom.pack(side='left', padx=5)
        
        self.next_btn_atom = ttk.Button(self.nav_buttons_frame_atom, text="Próximo →", 
                                      command=self._next_calculation_atom)
        self.next_btn_atom.pack(side='left', padx=5)

        ttk.Label(tab, text="Detalhes das Populações Atômicas por Átomo", font=('Helvetica', 12, 'bold')).pack(pady=(0, 5), anchor='w')
        
        columns = ('Index', 'Layer', 'Symbol', 'Valence_e', 'Q_Mulliken', 'Q_Hirshfeld', 'Q_Voronoi', 'Q_Net_Mulliken')
        self.tree_atom = ttk.Treeview(tab, columns=columns, show='headings')
        
        vsb = ttk.Scrollbar(tab, orient="vertical", command=self.tree_atom.yview)
        vsb.pack(side='right', fill='y')
        self.tree_atom.configure(yscrollcommand=vsb.set)
        
        hsb = ttk.Scrollbar(tab, orient="horizontal", command=self.tree_atom.xview)
        hsb.pack(side='bottom', fill='x')
        self.tree_atom.configure(xscrollcommand=hsb.set)
        
        self.tree_atom.pack(fill='both', expand=True)

        for col, text in zip(columns, ['Índice', 'Camada', 'Símbolo', 'e- Valência', 'Q Mulliken', 'Q Hirshfeld', 'Q Voronoi', 'ΔQ Mulliken']):
            self.tree_atom.heading(col, text=text, anchor='center')
            self.tree_atom.column(col, width=90, anchor='center')

    def _create_catalog_tab(self, tab):
        """Cria os widgets para a aba de catálogo multicálculo."""
        ttk.Label(tab, text="Catálogo de Cálculos - Resumo por Campo Elétrico", font=('Helvetica', 12, 'bold')).pack(pady=(0, 5), anchor='w')
        
        # Frame de instruções
        instruction_frame = ttk.Frame(tab)
        instruction_frame.pack(fill='x', pady=(0, 10))
        ttk.Label(instruction_frame, text="Duplo-clique em qualquer cálculo para ver os detalhes completos", 
                 font=('Helvetica', 9, 'italic'), foreground='blue').pack()
        
        columns = ('Folder', 'ElectricField', 'SystemType', 'Layers', 'TotalAtoms', 'Qtot_Mulliken')
        self.tree_catalog = ttk.Treeview(tab, columns=columns, show='headings')
        
        # Vincular evento de duplo-clique
        self.tree_catalog.bind('<Double-1>', self._on_catalog_double_click)
        
        vsb = ttk.Scrollbar(tab, orient="vertical", command=self.tree_catalog.yview)
        vsb.pack(side='right', fill='y')
        self.tree_catalog.configure(yscrollcommand=vsb.set)
        
        self.tree_catalog.pack(fill='both', expand=True)

        for col, text in zip(columns, ['Pasta', 'Campo Elétrico (V/Ang)', 'Tipo Sistema', 'Camadas', 'Total Átomos', 'Qtot Mulliken']):
            self.tree_catalog.heading(col, text=text, anchor='center')
            self.tree_catalog.column(col, width=150, anchor='center')

    def _select_file(self):
        """Abre a caixa de diálogo para selecionar o arquivo .out."""
        filepath = filedialog.askopenfilename(
            defaultextension=".out",
            filetypes=[("Arquivos de Saída DFT", "*.out"), ("Todos os Arquivos", "*.*")]
        )
        if filepath:
            self.filepath = filepath
            self.file_label.config(text=os.path.basename(filepath))
            
    def _select_master_folder(self):
        """Abre a caixa de diálogo para selecionar a pasta mestre."""
        folderpath = filedialog.askdirectory(title="Selecione a Pasta Mestre")
        if folderpath:
            self.master_folder = folderpath
            self.folder_label.config(text=os.path.basename(folderpath))
            
    def _clear_results(self):
        """Limpa as tabelas e o resumo antes de uma nova execução."""
        self.summary_text.config(state='normal')
        self.summary_text.delete('1.0', tk.END)
        self.summary_text.config(state='disabled')
        
        for item in self.tree_layer.get_children():
            self.tree_layer.delete(item)
        for item in self.tree_atom.get_children():
            self.tree_atom.delete(item)
        for item in self.tree_catalog.get_children():
            self.tree_catalog.delete(item)
            
        self.all_results = []
        self.current_catalog_index = -1
        
    def _execute_analysis(self):
        """Inicia a análise e atualiza a GUI com os resultados."""
        self._clear_results()
        
        system_type = self.system_type_var.get()
        
        if self.analysis_mode.get() == "single":
            self._analyze_single_file(system_type)
        else:
            self._analyze_master_folder(system_type)

    def _analyze_single_file(self, system_type):
        """Analisa um único arquivo."""
        if not self.filepath:
            messagebox.showerror("Erro", "Por favor, selecione um arquivo .out primeiro.")
            return

        self.file_label.config(text=f"Analisando {os.path.basename(self.filepath)}...")
        self.update_idletasks()
        
        analyzer = ChargeAnalyzer(self.filepath, system_type)
        
        try:
            summary, layer_data, atom_data = analyzer.run_analysis()
            self._display_single_results(summary, layer_data, atom_data)
            self.file_label.config(text=os.path.basename(self.filepath) + " - CONCLUÍDO")
            messagebox.showinfo("Sucesso", "Análise de Cargas concluída com sucesso!")
            self.notebook.select(self.tab_layer)
            
        except Exception as e:
            self.file_label.config(text=os.path.basename(self.filepath) + " - ERRO!")
            messagebox.showerror("Erro", f"Ocorreu um erro: {e}")

    def _analyze_master_folder(self, system_type):
        """Analisa todos os arquivos .out na pasta mestre e subpastas."""
        if not self.master_folder:
            messagebox.showerror("Erro", "Por favor, selecione uma pasta mestre primeiro.")
            return

        self.folder_label.config(text=f"Analisando pasta {os.path.basename(self.master_folder)}...")
        self.update_idletasks()

        # Encontrar todos os arquivos .out
        out_files = []
        for root, dirs, files in os.walk(self.master_folder):
            for file in files:
                if file.endswith('.out'):
                    out_files.append(os.path.join(root, file))

        if not out_files:
            messagebox.showwarning("Aviso", "Nenhum arquivo .out encontrado na pasta selecionada.")
            return

        total_files = len(out_files)
        successful_analyses = 0

        for i, filepath in enumerate(out_files):
            try:
                analyzer = ChargeAnalyzer(filepath, system_type)
                summary, layer_data, atom_data = analyzer.run_analysis()
                
                # Armazenar resultados para catálogo
                self.all_results.append({
                    'folder': summary['folder'],
                    'filepath': filepath,
                    'summary': summary,
                    'layer_data': layer_data,
                    'atom_data': atom_data
                })
                
                successful_analyses += 1
                
            except Exception as e:
                print(f"Erro ao analisar {filepath}: {e}")

        # Ordenar resultados por campo elétrico
        self.all_results.sort(key=lambda x: x['summary']['electric_field_numeric'])
        
        self._display_catalog_results()
        
        # Mostrar primeiro cálculo automaticamente
        if self.all_results:
            self.current_catalog_index = 0
            self._display_catalog_calculation(0)
        
        self.folder_label.config(text=f"{os.path.basename(self.master_folder)} - {successful_analyses}/{total_files} análises concluídas")
        messagebox.showinfo("Sucesso", f"Análise em lote concluída!\n{successful_analyses} de {total_files} arquivos processados com sucesso.")
        self.notebook.select(self.tab_layer)

    def _display_single_results(self, summary, layer_data, atom_data):
        """Exibe resultados de um único arquivo."""
        # Esconder navegação no modo único
        self.nav_frame_layer.pack_forget()
        self.nav_frame_atom.pack_forget()
        
        self._update_display_results(summary, layer_data, atom_data)

    def _display_catalog_results(self):
        """Exibe resultados do catálogo multicálculo."""
        for i, result in enumerate(self.all_results):
            summary = result['summary']
            self.tree_catalog.insert('', tk.END, values=(
                summary['folder'],
                summary['electric_field'],
                summary['type'],
                summary['layers'],
                summary['total_atoms'],
                summary['qtot_mulliken']
            ), tags=(str(i),))

    def _display_catalog_calculation(self, index):
        """Exibe um cálculo específico do catálogo nas abas detalhadas."""
        if 0 <= index < len(self.all_results):
            result = self.all_results[index]
            summary = result['summary']
            layer_data = result['layer_data']
            atom_data = result['atom_data']
            
            # Mostrar navegação
            self.nav_frame_layer.pack(fill='x', pady=(0, 10))
            self.nav_frame_atom.pack(fill='x', pady=(0, 10))
            
            # Atualizar labels de navegação
            total = len(self.all_results)
            self.nav_label_layer.config(text=f"Cálculo {index + 1} de {total} - Campo: {summary['electric_field']} V/Ang")
            self.nav_label_atom.config(text=f"Cálculo {index + 1} de {total} - Campo: {summary['electric_field']} V/Ang")
            
            # Atualizar botões de navegação
            self.prev_btn_layer.config(state='normal' if index > 0 else 'disabled')
            self.next_btn_layer.config(state='normal' if index < total - 1 else 'disabled')
            self.prev_btn_atom.config(state='normal' if index > 0 else 'disabled')
            self.next_btn_atom.config(state='normal' if index < total - 1 else 'disabled')
            
            self._update_display_results(summary, layer_data, atom_data)

    def _update_display_results(self, summary, layer_data, atom_data):
        """Atualiza a exibição dos resultados nas abas detalhadas."""
        # Limpar resultados anteriores
        for item in self.tree_layer.get_children():
            self.tree_layer.delete(item)
        for item in self.tree_atom.get_children():
            self.tree_atom.delete(item)
        
        # Atualizar resumo
        summary_text = (
            f"Arquivo: {summary['filepath']}\n"
            f"Pasta: {summary['folder']}\n"
            f"Campo Elétrico: {summary['electric_field']} V/Ang\n"
            f"Tipo de Sistema: {summary['type']}\n"
            f"Camadas Identificadas: {summary['layers']}\n"
            f"Total de Átomos: {summary['total_atoms']}\n"
            f"Qtot Mulliken: {summary['qtot_mulliken']}\n"
        )

        self.summary_text.config(state='normal')
        self.summary_text.delete('1.0', tk.END)
        self.summary_text.insert(tk.END, summary_text)
        self.summary_text.config(state='disabled')

        # Atualizar tabela de camadas
        for row in layer_data:
            self.tree_layer.insert('', tk.END, values=(
                row['Layer'], row['Composition'], row['Atoms'], 
                row['Net_Charge_Mulliken'], row['Charge_Hirshfeld'], row['Charge_Voronoi']
            ))

        # Atualizar tabela de átomos
        for row in atom_data:
            self.tree_atom.insert('', tk.END, values=(
                row['Index'], row['Layer'], row['Symbol'], row['Valence_e'],
                row['Q_Mulliken'], row['Q_Hirshfeld'], row['Q_Voronoi'], row['Q_Net_Mulliken']
            ))

    def _on_catalog_double_click(self, event):
        """Evento de duplo-clique no catálogo para ver detalhes."""
        item = self.tree_catalog.selection()[0]
        index = int(self.tree_catalog.item(item, 'tags')[0])
        self.current_catalog_index = index
        self._display_catalog_calculation(index)
        self.notebook.select(self.tab_layer)

    def _previous_calculation_layer(self):
        """Navega para o cálculo anterior na aba de camadas."""
        if self.current_catalog_index > 0:
            self.current_catalog_index -= 1
            self._display_catalog_calculation(self.current_catalog_index)

    def _next_calculation_layer(self):
        """Navega para o próximo cálculo na aba de camadas."""
        if self.current_catalog_index < len(self.all_results) - 1:
            self.current_catalog_index += 1
            self._display_catalog_calculation(self.current_catalog_index)

    def _previous_calculation_atom(self):
        """Navega para o cálculo anterior na aba de átomos."""
        if self.current_catalog_index > 0:
            self.current_catalog_index -= 1
            self._display_catalog_calculation(self.current_catalog_index)

    def _next_calculation_atom(self):
        """Navega para o próximo cálculo na aba de átomos."""
        if self.current_catalog_index < len(self.all_results) - 1:
            self.current_catalog_index += 1
            self._display_catalog_calculation(self.current_catalog_index)

    def _export_results(self):
        """Exporta os resultados para Excel, PDF ou CSV."""
        if not self.all_results and self.analysis_mode.get() == "multi":
            messagebox.showwarning("Aviso", "Nenhum resultado para exportar. Execute a análise primeiro.")
            return

        # Diálogo de seleção de formato
        export_window = tk.Toplevel(self)
        export_window.title("Exportar Resultados")
        export_window.geometry("300x200")
        export_window.transient(self)
        export_window.grab_set()

        ttk.Label(export_window, text="Selecione o formato de exportação:", font=('Helvetica', 10, 'bold')).pack(pady=20)

        def export_excel():
            self._export_to_excel()
            export_window.destroy()

        def export_pdf():
            self._export_to_pdf()
            export_window.destroy()

        def export_csv():
            self._export_to_csv()
            export_window.destroy()

        button_frame = ttk.Frame(export_window)
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="Excel (.xlsx)", command=export_excel, width=15).pack(pady=5)
        ttk.Button(button_frame, text="PDF (.pdf)", command=export_pdf, width=15).pack(pady=5)
        ttk.Button(button_frame, text="CSV (.csv)", command=export_csv, width=15).pack(pady=5)

    def _export_to_excel(self):
        """Exporta resultados para Excel."""
        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        if not filename:
            return

        try:
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                # Planilha de catálogo
                catalog_data = []
                for result in self.all_results:
                    summary = result['summary']
                    catalog_data.append({
                        'Pasta': summary['folder'],
                        'Campo_Elétrico_V/Ang': summary['electric_field'],
                        'Tipo_Sistema': summary['type'],
                        'Camadas': summary['layers'],
                        'Total_Átomos': summary['total_atoms'],
                        'Qtot_Mulliken': summary['qtot_mulliken']
                    })
                
                if catalog_data:
                    df_catalog = pd.DataFrame(catalog_data)
                    df_catalog.to_excel(writer, sheet_name='Catálogo', index=False)

                # Planilhas individuais para cada cálculo
                for i, result in enumerate(self.all_results):
                    summary = result['summary']
                    sheet_name = f"{summary['electric_field'].replace(' ', '_')}_{i+1}"[:31]
                    
                    # Dados das camadas
                    layer_df = pd.DataFrame(result['layer_data'])
                    layer_df.to_excel(writer, sheet_name=f"{sheet_name}_Camadas", index=False)
                    
                    # Dados dos átomos
                    atom_df = pd.DataFrame(result['atom_data'])
                    atom_df.to_excel(writer, sheet_name=f"{sheet_name}_Átomos", index=False)

            messagebox.showinfo("Sucesso", f"Resultados exportados para:\n{filename}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar para Excel: {e}")

    def _export_to_pdf(self):
        """Exporta resultados para PDF."""
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if not filename:
            return

        try:
            c = canvas.Canvas(filename, pagesize=A4)
            width, height = A4

            # Título
            c.setFont("Helvetica-Bold", 16)
            c.drawString(100, height - 50, "Relatório de Análise de Cargas DFT - MultiCálculo")
            c.setFont("Helvetica", 10)
            c.drawString(100, height - 70, f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

            y_position = height - 100
            for i, result in enumerate(self.all_results):
                if y_position < 100:
                    c.showPage()
                    y_position = height - 50

                summary = result['summary']
                
                # Informações do cálculo
                c.setFont("Helvetica-Bold", 12)
                c.drawString(50, y_position, f"Cálculo {i+1}: {summary['folder']}")
                y_position -= 20
                
                c.setFont("Helvetica", 10)
                info_lines = [
                    f"Campo Elétrico: {summary['electric_field']} V/Ang",
                    f"Tipo de Sistema: {summary['type']}",
                    f"Camadas: {summary['layers']}",
                    f"Total de Átomos: {summary['total_atoms']}",
                    f"Qtot Mulliken: {summary['qtot_mulliken']}"
                ]
                
                for line in info_lines:
                    c.drawString(70, y_position, line)
                    y_position -= 15
                
                y_position -= 10

            c.save()
            messagebox.showinfo("Sucesso", f"PDF exportado para:\n{filename}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar para PDF: {e}")

    def _export_to_csv(self):
        """Exporta catálogo para CSV."""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not filename:
            return

        try:
            catalog_data = []
            for result in self.all_results:
                summary = result['summary']
                catalog_data.append({
                    'Pasta': summary['folder'],
                    'Campo_Elétrico_V/Ang': summary['electric_field'],
                    'Tipo_Sistema': summary['type'],
                    'Camadas': summary['layers'],
                    'Total_Átomos': summary['total_atoms'],
                    'Qtot_Mulliken': summary['qtot_mulliken']
                })
            
            if catalog_data:
                df = pd.DataFrame(catalog_data)
                df.to_csv(filename, index=False, encoding='utf-8')
                messagebox.showinfo("Sucesso", f"Catálogo exportado para:\n{filename}")
            else:
                messagebox.showwarning("Aviso", "Nenhum dado para exportar.")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar para CSV: {e}")


if __name__ == "__main__":
    app = App()
    app.mainloop()
