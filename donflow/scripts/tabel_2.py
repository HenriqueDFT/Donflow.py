import os
import re
import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, colorchooser
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import seaborn as sns
from datetime import datetime


# --- FUNÇÕES DE CÁLCULO DE PROPRIEDADES ---

def calculate_layer_distance_python(file_path):
    """Calcula a distância EXATA entre camadas a partir de um arquivo .xyz (Å)."""
    try:
        with open(file_path, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        return -999.99
    
    try:
        natoms = int(lines[0].strip())
    except (ValueError, IndexError):
        return -999.99

    if natoms < 2:
        return -888.88

    z_coords = []
    for i in range(2, len(lines)):
        parts = lines[i].strip().split()
        if len(parts) >= 4:
            try:
                z_coords.append(float(parts[3]))
            except ValueError:
                continue
    
    if len(z_coords) != natoms:
        return -999.99

    if natoms >= 2:
        z_min = min(z_coords)
        z_max = max(z_coords)
        distancia_ang = abs(z_max - z_min)
        return distancia_ang
    else:
        return -888.88

def calculate_band_gap_python(file_path):
    """Calcula o gap de energia a partir de um arquivo .bands (eV)."""
    try:
        with open(file_path, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        return -999.99, False
    
    if not lines:
        return -888.88, False

    try:
        fermi = float(lines[0].strip())
    except (ValueError, IndexError):
        return -888.88, False

    energies = []
    for i in range(1, len(lines)):
        line_parts = lines[i].strip().split()
        if line_parts:
            try:
                energies.extend([float(val) for val in line_parts])
            except ValueError:
                continue
    
    if not energies:
        return -777.77, False

    max_val = -float('inf')
    min_cond = float('inf')

    for energy in energies:
        if energy <= fermi and energy > max_val:
            max_val = energy
        elif energy > fermi and energy < min_cond:
            min_cond = energy

    gap = min_cond - max_val
    is_metallic = False

    if min_cond == float('inf') or max_val == -float('inf'):
        return 0.0, True

    if gap <= 0.0:
        is_metallic = True
        return 0.0, is_metallic
    else:
        return gap, is_metallic

def calculate_atom_distances_python(file_path):
    """Calcula distâncias entre pares de átomos a partir de um arquivo .xyz."""
    ang_to_bohr = 1.8897259886

    try:
        with open(file_path, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        return f"Erro ao abrir o arquivo '{os.path.basename(file_path)}'.", []
    except Exception as e:
        return f"Erro ao ler arquivo {os.path.basename(file_path)}: {e}", []

    try:
        num_atoms = int(lines[0].strip())
    except (ValueError, IndexError):
        return f"Erro: Não foi possível ler o número de átomos do arquivo '{os.path.basename(file_path)}'.", []

    if num_atoms < 2:
        return "Erro: Número insuficiente de átomos para calcular distâncias (mínimo de 2).", []

    atoms_data = []
    for i in range(2, len(lines)):
        parts = lines[i].strip().split()
        if len(parts) >= 4:
            try:
                symbol = parts[0]
                x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                atoms_data.append({'symbol': symbol, 'x': x, 'y': y, 'z': z, 'index': i-1})
            except ValueError:
                continue
    
    if len(atoms_data) != num_atoms:
        return f"Erro: O número de átomos lidos ({len(atoms_data)}) não corresponde ao declarado ({num_atoms}).", []

    results = ["Distâncias entre pares de átomos (Å e bohr):"]
    distances_data = []
    
    for i in range(num_atoms):
        for j in range(i + 1, num_atoms):
            atom1 = atoms_data[i]
            atom2 = atoms_data[j]

            dx = atom2['x'] - atom1['x']
            dy = atom2['y'] - atom1['y']
            dz = atom2['z'] - atom1['z']

            dist_ang = np.sqrt(dx*dx + dy*dy + dz*dz)
            dist_bohr = dist_ang * ang_to_bohr

            results.append(
                f"{i+1:3d} {atom1['symbol']:2s} - {j+1:3d} {atom2['symbol']:2s}: "
                f"{dist_ang:10.4f} Å    {dist_bohr:10.4f} bohr"
            )
            
            distances_data.append({
                'atom1_idx': i+1,
                'atom1_sym': atom1['symbol'],
                'atom2_idx': j+1,
                'atom2_sym': atom2['symbol'],
                'distance_ang': dist_ang,
                'distance_bohr': dist_bohr,
                'pair_label': f"{atom1['symbol']}{i+1}-{atom2['symbol']}{j+1}"
            })
    
    return "\n".join(results), distances_data

def plot_atom_distances(distances_data, material_name):
    """Cria gráfico de distâncias atômicas."""
    if not distances_data:
        return None
        
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    
    pair_labels = [d['pair_label'] for d in distances_data]
    dist_ang = [d['distance_ang'] for d in distances_data]
    dist_bohr = [d['distance_bohr'] for d in distances_data]
    
    bars1 = ax1.bar(range(len(pair_labels)), dist_ang, color='skyblue', alpha=0.7)
    ax1.set_title(f'Distâncias Interatômicas - {material_name} (Å)')
    ax1.set_ylabel('Distância (Å)')
    ax1.set_xticks(range(len(pair_labels)))
    ax1.set_xticklabels(pair_labels, rotation=45, ha='right')
    
    for bar, value in zip(bars1, dist_ang):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, 
                f'{value:.3f}', ha='center', va='bottom', fontsize=8)
    
    bars2 = ax2.bar(range(len(pair_labels)), dist_bohr, color='lightcoral', alpha=0.7)
    ax2.set_title(f'Distâncias Interatômicas - {material_name} (bohr)')
    ax2.set_ylabel('Distância (bohr)')
    ax2.set_xlabel('Pares Atômicos')
    ax2.set_xticks(range(len(pair_labels)))
    ax2.set_xticklabels(pair_labels, rotation=45, ha='right')
    
    for bar, value in zip(bars2, dist_bohr):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                f'{value:.3f}', ha='center', va='bottom', fontsize=8)
    
    plt.tight_layout()
    plt.close(fig) 
    return fig

def extrair_dados_calculo(pasta_calculo):
    """Extrai dados de cálculo SIESTA de uma pasta específica."""
    resultados = {
        "Pasta": os.path.basename(pasta_calculo), 
        "Material": "N/A", 
        "Status": "PENDENTE/ERRO",
        "Energia_Total_eV": "N/A", 
        "Fermi_Energy_eV": "N/A", 
        "Dipolo_Debye_XYZ": "N/A",
        "Gap_eV": "N/A", 
        "Distancia_Layers_Ang": "N/A", 
        "Campo_Eletrico_V/Ang": "0 0 0", 
        "Pasta_Mestre_Origem": "",
        "Distancias_Atomicas": "N/A",
        "_distancias_data": []
    }
    
    fdf_path, out_path = None, None
    for file in os.listdir(pasta_calculo):
        if file.endswith('.fdf'):
            fdf_path = os.path.join(pasta_calculo, file)
        elif file.endswith('.out'):
            out_path = os.path.join(pasta_calculo, file)

    # 1. Leitura do FDF (Material e Campo Elétrico)
    if fdf_path:
        try:
            with open(fdf_path, 'r', encoding='utf-8', errors='ignore') as f:
                fdf_content = f.read()
                # SystemName - CORREÇÃO: busca mais flexível
                match_name = re.search(r"SystemName\s+(\S+)", fdf_content, re.IGNORECASE)
                if match_name:
                    resultados["Material"] = match_name.group(1).strip()
                
                # ExternalElectricField
                match_field = re.search(
                    r"%block\s+ExternalElectricField\s+([\d.-]+\s+[\d.-]+\s+[\d.-]+)\s+V/Ang\s+%endblock", 
                    fdf_content, re.IGNORECASE | re.DOTALL
                )
                if match_field:
                    field_values = [f"{float(v):.4f}" for v in match_field.group(1).strip().split()]
                    resultados["Campo_Eletrico_V/Ang"] = " ".join(field_values)
        except Exception as e:
            print(f"Erro na leitura do FDF {fdf_path}: {e}")
            pass
            
    # 2. Leitura do OUT (Energia, Fermi, Dipolo, Status)
    if out_path:
        try:
            with open(out_path, 'r', encoding='utf-8', errors='ignore') as f:
                out_content = f.read()
                
                # Energia Total
                match_etot = re.search(r"siesta:\s+Total\s+=\s+([\d.-]+)", out_content)
                if match_etot:
                    resultados["Energia_Total_eV"] = float(match_etot.group(1).strip())
                
                # Energia de Fermi
                match_fermi = re.search(r"siesta:\s+Fermi\s+=\s+([\d.-]+)", out_content)
                if match_fermi:
                    resultados["Fermi_Energy_eV"] = float(match_fermi.group(1).strip())
                
                # Dipolo Elétrico
                dipole_pattern = r"siesta:\s*Electric\s*dipole\s*\(\s*Debye\s*\)\s*=\s*([\d.-]+)\s*([\d.-]+)\s*([\d.-]+)"
                match_dipole = re.search(dipole_pattern, out_content, re.IGNORECASE)
                if match_dipole:
                    try:
                        dipole_values = [
                            float(match_dipole.group(1)), 
                            float(match_dipole.group(2)), 
                            float(match_dipole.group(3))
                        ]
                        resultados["Dipolo_Debye_XYZ"] = " ".join([f"{v:.4f}" for v in dipole_values])
                    except ValueError:
                        resultados["Dipolo_Debye_XYZ"] = "ERRO: Formato Dipolo"
                
                # Status de Convergência
                if "timer: Elapsed wall time" in out_content and "Final energy" in out_content:
                    resultados["Status"] = "CONCLUÍDO"
                else:
                    resultados["Status"] = "INCOMPLETO"
        except Exception as e:
            print(f"Erro na leitura do OUT {out_path}: {e}")
            resultados["Status"] = "ERRO ao ler OUT"

    # 3. Cálculo de Propriedades do XYZ (Distâncias)
    if resultados["Material"] != "N/A":
        xyz_path = os.path.join(pasta_calculo, f"{resultados['Material']}.xyz")
        if os.path.exists(xyz_path):
            # Distância entre camadas
            dist_ang = calculate_layer_distance_python(xyz_path)
            if dist_ang > 0.0:
                resultados["Distancia_Layers_Ang"] = f"{dist_ang:.4f}"
            elif dist_ang == -888.88:
                resultados["Distancia_Layers_Ang"] = "ERRO: < 2 átomos"
            elif dist_ang == -999.99:
                resultados["Distancia_Layers_Ang"] = "ERRO: Leitura XYZ"
            
            # Distâncias atômicas
            dist_result, dist_data = calculate_atom_distances_python(xyz_path)
            if isinstance(dist_result, str) and not dist_result.startswith("Erro"):
                resultados["Distancias_Atomicas"] = "Calculado"
                resultados["_distancias_data"] = dist_data
                
                distancias_por_tipo = {}
                for d in dist_data:
                    tipo_ligacao = '-'.join(sorted([d['atom1_sym'], d['atom2_sym']]))
                    
                    if tipo_ligacao not in distancias_por_tipo:
                        distancias_por_tipo[tipo_ligacao] = []
                    distancias_por_tipo[tipo_ligacao].append(d['distance_ang'])
                
                for tipo, dists in distancias_por_tipo.items():
                    resultados[f"Dist_Min_{tipo}_Ang"] = f"{min(dists):.4f}" 
            else:
                resultados["Distancias_Atomicas"] = dist_result.replace('\n', ' | ')
    
    # 4. Cálculo do Gap de Banda
    if resultados["Material"] != "N/A":
        bands_path = os.path.join(pasta_calculo, f"{resultados['Material']}.bands")
        if os.path.exists(bands_path):
            gap_val, is_metallic = calculate_band_gap_python(bands_path)
            if is_metallic:
                resultados["Gap_eV"] = "Metálico"
            elif gap_val > 0.0:
                resultados["Gap_eV"] = f"{gap_val:.4f}"
            else:
                resultados["Gap_eV"] = "ERRO: Leitura Bands"
        
    return resultados

# --- FUNÇÃO DE GERAÇÃO DE CATÁLOGO COM UNIFICAÇÃO ---
def criar_catalogo_final_multi(lista_pastas_mestre, pasta_saida_personalizada=None, nome_arquivo_csv=None, unificar_materiais=True):
    """Cria catálogo consolidado a partir de múltiplas pastas mestres."""
    dados_totais = []
    
    if not lista_pastas_mestre:
        return False, "Nenhuma pasta mestre fornecida.", None, [] 
    
    # Define a pasta de saída
    if pasta_saida_personalizada:
        pasta_saida = pasta_saida_personalizada
        os.makedirs(pasta_saida, exist_ok=True)
    else:
        pasta_saida = lista_pastas_mestre[0] 
    
    if nome_arquivo_csv:
        base_name = os.path.splitext(nome_arquivo_csv)[0]
        final_csv_name = f"{base_name}.csv"
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        final_csv_name = f"CATALOGO_FINAL_ANALISE_CONSOLIDADO_{timestamp}.csv"
        
    csv_file_path = os.path.join(pasta_saida, final_csv_name)

    # Inicializa a barra de progresso
    progress_window = None
    progress_bar = None
    if len(lista_pastas_mestre) >= 1:
        progress_window = tk.Toplevel()
        progress_window.title("Processando Pastas")
        progress_window.geometry("400x100")
        tk.Label(progress_window, text="Analisando subpastas...").pack(pady=5)
        progress_bar = ttk.Progressbar(progress_window, orient=tk.HORIZONTAL, length=300, mode='determinate')
        progress_bar.pack(pady=10)
        progress_window.update()

    total_pastas = 0
    subpastas_para_processar = []
    for pasta_mestre in lista_pastas_mestre:
        for root, dirs, files in os.walk(pasta_mestre):
            if root != pasta_mestre and not os.path.basename(root).startswith('.'):
                total_pastas += 1
                subpastas_para_processar.append((pasta_mestre, root))

    if total_pastas == 0:
        if progress_window:
            progress_window.destroy()
        return False, "Nenhuma subpasta válida com resultados SIESTA foi encontrada.", None, []
        
    pastas_processadas = 0

    # Processamento principal
    for pasta_mestre, pasta_calculo in subpastas_para_processar:
        dados = extrair_dados_calculo(pasta_calculo)
        dados["Pasta_Mestre_Origem"] = os.path.basename(pasta_mestre)
        dados_totais.append(dados)
        
        pastas_processadas += 1
        if progress_bar:
            progress_bar['value'] = (pastas_processadas / total_pastas) * 100
            progress_window.update()

    if progress_window:
        progress_window.destroy()

    # --- NOVO: PROCESSAMENTO DE UNIFICAÇÃO ---
    if unificar_materiais:
        dados_totais = unificar_dados_materiais(dados_totais)

    # Ordena por material e campo elétrico
    dados_totais.sort(key=lambda x: (
        x.get("Material", ""), 
        float(x.get("Campo_Eletrico_V/Ang", "0 0 0").split()[2]) if 'Campo_Eletrico_V/Ang' in x and x['Campo_Eletrico_V/Ang'] != "N/A" else 0
    ))

    # Construir cabeçalhos
    csv_headers_fixos = [
        "Pasta_Mestre_Origem", "Pasta", "Material", "Status", 
        "Energia_Total_eV", "Fermi_Energy_eV", "Dipolo_Debye_XYZ", 
        "Gap_eV", "Distancia_Layers_Ang", "Campo_Eletrico_V/Ang", "Distancias_Atomicas"
    ]
    
    dynamic_headers = set()
    for row in dados_totais:
        for key in row.keys():
            if key.startswith("Dist_Min_") and key.endswith("_Ang"):
                dynamic_headers.add(key)
    
    csv_headers = csv_headers_fixos + sorted(list(dynamic_headers))
    
    try:
        with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=csv_headers, delimiter=';', 
                                    extrasaction='ignore')
            writer.writeheader()
            for row in dados_totais:
                row_copy = row.copy()
                row_copy.pop('_distancias_data', None)
                writer.writerow(row_copy)
    except Exception as e:
        return False, f"Erro ao escrever o arquivo CSV: {e}", None, dados_totais 

    return True, f"Catálogo CSV criado com sucesso em: {os.path.basename(csv_file_path)}.", csv_file_path, dados_totais 

def unificar_dados_materiais(dados_totais):
    """Unifica dados de materiais com o mesmo nome, selecionando o melhor ponto para campos repetidos."""
    materiais_agrupados = {}
    
    # Agrupa por material
    for dados in dados_totais:
        material = dados.get("Material", "Desconhecido")
        if material not in materiais_agrupados:
            materiais_agrupados[material] = []
        materiais_agrupados[material].append(dados)
    
    dados_unificados = []
    
    for material, lista_dados in materiais_agrupados.items():
        # Agrupa por campo elétrico Z
        campos_agrupados = {}
        for dados in lista_dados:
            try:
                campo_z = float(dados.get("Campo_Eletrico_V/Ang", "0 0 0").split()[2])
                if campo_z not in campos_agrupados:
                    campos_agrupados[campo_z] = []
                campos_agrupados[campo_z].append(dados)
            except (ValueError, IndexError):
                # Se não conseguir extrair campo Z, mantém individual
                dados_unificados.append(dados)
        
        # Para cada campo elétrico, seleciona o melhor ponto
        campos_ordenados = sorted(campos_agrupados.keys())
        pontos_selecionados = []
        
        for i, campo_z in enumerate(campos_ordenados):
            pontos = campos_agrupados[campo_z]
            
            if len(pontos) == 1:
                # Apenas um ponto, usa diretamente
                pontos_selecionados.append(pontos[0])
            else:
                # Múltiplos pontos - seleciona o mais consistente
                ponto_selecionado = selecionar_ponto_consistente(pontos, campo_z, pontos_selecionados, i, campos_ordenados)
                pontos_selecionados.append(ponto_selecionado)
        
        dados_unificados.extend(pontos_selecionados)
    
    return dados_unificados

def selecionar_ponto_consistente(pontos, campo_atual, pontos_anteriores, indice_atual, todos_campos):
    """Seleciona o ponto mais consistente com a tendência dos campos adjacentes."""
    if len(pontos) == 1:
        return pontos[0]
    
    # Tenta encontrar campos anterior e posterior
    campo_anterior = None
    campo_posterior = None
    
    if indice_atual > 0:
        campo_anterior = todos_campos[indice_atual - 1]
    if indice_atual < len(todos_campos) - 1:
        campo_posterior = todos_campos[indice_atual + 1]
    
    # Calcula tendência baseada em propriedades chave
    melhor_ponto = None
    menor_desvio = float('inf')
    
    for ponto in pontos:
        desvio_total = 0
        propriedades = ['Energia_Total_eV', 'Distancia_Layers_Ang', 'DipoloZ']
        
        for prop in propriedades:
            if prop in ponto and ponto[prop] != "N/A":
                try:
                    valor_atual = float(ponto[prop]) if isinstance(ponto[prop], str) else ponto[prop]
                    
                    # Calcula desvio em relação à tendência esperada
                    if campo_anterior is not None:
                        # Busca valor no campo anterior
                        for ponto_ant in pontos_anteriores:
                            if abs(float(ponto_ant.get("Campo_Eletrico_V/Ang", "0 0 0").split()[2]) - campo_anterior) < 0.001:
                                if prop in ponto_ant and ponto_ant[prop] != "N/A":
                                    valor_anterior = float(ponto_ant[prop]) if isinstance(ponto_ant[prop], str) else ponto_ant[prop]
                                    variacao_esperada = (valor_atual - valor_anterior) / (campo_atual - campo_anterior)
                                    # Penaliza variações muito abruptas
                                    if abs(variacao_esperada) > 100:  # Threshold empírico
                                        desvio_total += 10
                                break
                    
                except (ValueError, TypeError):
                    continue
        
        if desvio_total < menor_desvio:
            menor_desvio = desvio_total
            melhor_ponto = ponto
    
    # Fallback: seleciona o ponto com melhor status
    if melhor_ponto is None:
        for ponto in pontos:
            if ponto.get("Status") == "CONCLUÍDO":
                return ponto
        return pontos[0]  # Fallback final
    
    return melhor_ponto

# --- INTERFACE DE PLOTAGEM COM UNIFICAÇÃO ---
class PlotWindow(tk.Toplevel):
    def __init__(self, parent, csv_path, config_plots, dados_completos):
        super().__init__(parent)
        self.title("Análise de Propriedades DFT")
        self.geometry("1000x700")
        self.csv_path = csv_path
        self.config_plots = config_plots
        self.dados_completos = dados_completos
        
        if not self.csv_path:
            messagebox.showerror("Erro", "Caminho do CSV não fornecido.")
            self.destroy()
            return

        self.df = pd.DataFrame()
        self.criar_interface()
        self.carregar_dados()
        self.criar_graficos()
        
    def criar_interface(self):
        """Cria interface com abas para os gráficos."""
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.frames = {}
        tab_names = [
            "Energia Total", "Dipolo Elétrico", 
            "Gap de Energia", "Distância Interlayer",
        ]
        
        for name in tab_names:
            frame = ttk.Frame(self.notebook)
            self.notebook.add(frame, text=name)
            self.frames[name] = frame
            
    def carregar_dados(self):
        """Carrega e processa os dados do CSV."""
        try:
            self.df = pd.read_csv(self.csv_path, sep=';', na_values=['N/A', 'ERRO', 'Metálico'])
            
            # Limpeza básica
            self.df.dropna(subset=['Energia_Total_eV', 'Campo_Eletrico_V/Ang'], inplace=True)
            
            # Processamento do campo elétrico
            campo_split = self.df['Campo_Eletrico_V/Ang'].str.split(' ', expand=True)
            self.df['CampoX'] = pd.to_numeric(campo_split[0], errors='coerce')
            self.df['CampoY'] = pd.to_numeric(campo_split[1], errors='coerce')
            self.df['CampoZ'] = pd.to_numeric(campo_split[2], errors='coerce')
            
            # Processamento do dipolo
            dipolo_split = self.df['Dipolo_Debye_XYZ'].str.split(' ', expand=True)
            self.df['DipoloX'] = pd.to_numeric(dipolo_split[0], errors='coerce')
            self.df['DipoloY'] = pd.to_numeric(dipolo_split[1], errors='coerce')
            self.df['DipoloZ'] = pd.to_numeric(dipolo_split[2], errors='coerce')
            
            # Converte outras propriedades
            self.df['Gap_eV'] = pd.to_numeric(self.df['Gap_eV'], errors='coerce')
            self.df['Distancia_Layers_Ang'] = pd.to_numeric(self.df['Distancia_Layers_Ang'], errors='coerce')
            
            # --- CORREÇÃO: Usa apenas o nome do material para unificação ---
            self.df['Material_Base'] = self.df['Material']
            
            # Converte colunas de distâncias de ligação
            self.dist_cols = [col for col in self.df.columns if col.startswith('Dist_Min_') and col.endswith('_Ang')]
            for col in self.dist_cols:
                 self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar dados do CSV para plotagem: {e}")
            self.df = pd.DataFrame()

    def criar_graficos(self):
        """Cria os gráficos em cada aba."""
        
        if self.df.empty:
            tk.Label(self.frames["Energia Total"], text="Dados indisponíveis para plotagem.", fg="red").pack(pady=20)
            return

        # Gráficos principais vs Campo Elétrico Z
        propriedades = [
            ('Energia Total', 'Energia_Total_eV', 'Energia Total (eV)', 'Estabilidade Estrutural vs Campo Elétrico'),
            ('Dipolo Elétrico', 'DipoloZ', 'Dipolo Z (Debye)', 'Polarização Ferroelétrica vs Campo Elétrico'),
            ('Gap de Energia', 'Gap_eV', 'Gap de Energia (eV)', 'Modulação Eletrônica vs Campo Elétrico'),
            ('Distância Interlayer', 'Distancia_Layers_Ang', 'Distância de Camadas (Å)', 'Distância Interlayer vs Campo Elétrico')
        ]
        
        # Adiciona abas para distâncias de ligação
        if self.dist_cols:
             for col in self.dist_cols:
                ligacao = col.replace('Dist_Min_', '').replace('_Ang', '')
                tab_name = f"Distância Mínima {ligacao}"
                title = f"Comprimento de Ligação Mínima {ligacao} vs Campo Elétrico"
                
                propriedades.append((
                    tab_name, 
                    col,
                    'Distância de Ligação (Å)', 
                    title
                ))
        
        # Cria os gráficos
        for tab_name, prop, ylabel, title in propriedades:
            if tab_name not in self.frames:
                 frame = ttk.Frame(self.notebook)
                 self.notebook.add(frame, text=tab_name)
                 self.frames[tab_name] = frame
                 
            self.criar_grafico_propriedade_unificado(tab_name, prop, ylabel, title)
            
    def criar_grafico_propriedade_unificado(self, tab_name, propriedade, ylabel, title):
        """Cria gráfico unificado por material."""
        frame = self.frames[tab_name]
        
        for widget in frame.winfo_children():
            widget.destroy()
            
        fig = Figure(figsize=(10, 6))
        ax = fig.add_subplot(111)
        
        # Usar fonte serif genérica (funciona em qualquer sistema)
        font_properties = {'family': 'serif', 'size': 12}
        
        # Itera sobre cada material base (unificado)
        for material_base in self.df['Material_Base'].unique():
            group = self.df[self.df['Material_Base'] == material_base]
            group = group.dropna(subset=['CampoZ', propriedade])
            
            if len(group) > 0:
                # Ordena por campo elétrico
                group = group.sort_values('CampoZ')
                
                # Usa a primeira ocorrência para pegar a configuração
                material_unico_exemplo = group['Material_Base'].iloc[0]
                config = self.config_plots.get(material_unico_exemplo, {})
                
                # Label usa apenas o nome do material
                plot_label = config.get('label', material_base)
                color = config.get('color', None)
                marker = config.get('marker', 'o')
                linestyle = config.get('linestyle', '-')
    
                # Plota a propriedade vs Campo Z
                ax.plot(group['CampoZ'], group[propriedade], 
                    marker=marker, linestyle=linestyle, color=color,
                    label=plot_label, linewidth=2, markersize=6)
        
        # Aplicar fonte serif aos eixos e título
        ax.set_xlabel('Campo Elétrico Z (V/Å)', fontdict=font_properties)
        ax.set_ylabel(ylabel, fontdict=font_properties)
        ax.set_title(title, fontdict={'family': 'serif', 'size': 14, 'weight': 'bold'})
        ax.grid(True, alpha=0.3)
        
        # Configurar fonte serif para os números dos eixos
        ax.tick_params(axis='both', which='major', labelsize=11)
        for tick in ax.get_xticklabels():
            tick.set_fontfamily('serif')
        for tick in ax.get_yticklabels():
            tick.set_fontfamily('serif')
        
        # Configurar fonte para a legenda
        if len(ax.get_legend_handles_labels()[0]) > 8:
            legend = ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize='small')
        else:
            legend = ax.legend(loc='best', fontsize='small')
        
        # Aplicar fonte serif à legenda
        if legend:
            for text in legend.get_texts():
                text.set_family('serif')
        
        canvas = FigureCanvasTkAgg(fig, frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True) 
        
        toolbar = NavigationToolbar2Tk(canvas, frame)
        toolbar.update()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# --- EDITOR DE VISUALIZAÇÃO ATUALIZADO ---
class EditorVisualizacao(tk.Toplevel):
    def __init__(self, parent, csv_path, config_plots):
        super().__init__(parent)
        self.title("Personalizar Visualização")
        self.geometry("700x500")
        self.configure(bg='#f0f0f0')
        
        self.csv_path = csv_path
        self.config_plots = config_plots 
        self.materiais = []
        self.material_selecionado = None
        
        self.carregar_dados()
        self.criar_interface()
        
    def carregar_dados(self):
        """Carrega dados do CSV para obter lista de materiais UNIFICADOS."""
        try:
            df = pd.read_csv(self.csv_path, sep=';')
            # Usa apenas o nome do material para unificação
            self.materiais = df['Material'].unique().tolist()
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar dados para o editor de visualização: {e}")
            
    def criar_interface(self):
        """Cria interface do editor de visualização."""
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame superior com lista e preview
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Lista de materiais UNIFICADOS
        left_frame = ttk.Frame(top_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        ttk.Label(left_frame, text="Materiais (Unificados):").pack(anchor=tk.W)
        
        listbox_frame = ttk.Frame(left_frame)
        listbox_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.materiais_listbox = tk.Listbox(listbox_frame, selectmode=tk.SINGLE, height=10)
        self.materiais_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(listbox_frame, command=self.materiais_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.materiais_listbox.config(yscrollcommand=scrollbar.set)
        
        for material in self.materiais:
            self.materiais_listbox.insert(tk.END, material)
            
        self.materiais_listbox.bind('<<ListboxSelect>>', self.on_material_select)
        
        # Preview do estilo (mantido igual)
        right_frame = ttk.LabelFrame(top_frame, text="Preview do Estilo", padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.preview_frame = ttk.Frame(right_frame, height=150)
        self.preview_frame.pack(fill=tk.BOTH, expand=True)
        self.preview_frame.pack_propagate(False)
        
        self.preview_canvas = tk.Canvas(self.preview_frame, bg='white')
        self.preview_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Frame de configuração (mantido igual)
        config_frame = ttk.LabelFrame(main_frame, text="Configurações do Material Selecionado", padding="10")
        config_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(config_frame, text="Rótulo:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.label_var = tk.StringVar()
        self.label_entry = ttk.Entry(config_frame, textvariable=self.label_var, width=30)
        self.label_entry.grid(row=0, column=1, sticky=tk.W, pady=2)
        self.label_entry.bind('<KeyRelease>', self.atualizar_preview)
        
        ttk.Label(config_frame, text="Cor:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.color_var = tk.StringVar()
        color_frame = ttk.Frame(config_frame)
        color_frame.grid(row=1, column=1, sticky=tk.W, pady=2)
        self.color_entry = ttk.Entry(color_frame, textvariable=self.color_var, width=15)
        self.color_entry.pack(side=tk.LEFT)
        self.color_entry.bind('<KeyRelease>', self.atualizar_preview)
        ttk.Button(color_frame, text="Selecionar", 
                  command=self.selecionar_cor).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(config_frame, text="Marcador:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.marker_var = tk.StringVar(value='o')
        self.marker_combo = ttk.Combobox(config_frame, textvariable=self.marker_var, 
                                   values=['o', 's', '^', 'v', 'D', 'p', '*', '+', 'x', 'None'], state='readonly')
        self.marker_combo.grid(row=2, column=1, sticky=tk.W, pady=2)
        self.marker_combo.bind('<<ComboboxSelected>>', self.atualizar_preview)
        
        ttk.Label(config_frame, text="Estilo de Linha:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.linestyle_var = tk.StringVar(value='-')
        self.linestyle_combo = ttk.Combobox(config_frame, textvariable=self.linestyle_var,
                                      values=['-', '--', '-.', ':', 'None'], state='readonly')
        self.linestyle_combo.grid(row=3, column=1, sticky=tk.W, pady=2)
        self.linestyle_combo.bind('<<ComboboxSelected>>', self.atualizar_preview)
        
        # Botões
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Separator(button_frame, orient='horizontal').pack(fill='x', pady=5) 
        
        ttk.Button(button_frame, text="Aplicar a Todos (Estilo)", 
                  command=self.aplicar_a_todos).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Aplicar (Este)", 
                  command=self.aplicar_configuracao).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Restaurar Padrão", 
                  command=self.restaurar_padrao).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Salvar e Fechar", 
                  command=self.salvar_e_fechar).pack(side=tk.RIGHT, padx=5)
        
    def on_material_select(self, event):
        """Atualiza interface quando material é selecionado."""
        selection = self.materiais_listbox.curselection()
        if selection:
            self.material_selecionado = self.materiais[selection[0]]
            config = self.config_plots.get(self.material_selecionado, {})
            
            self.label_var.set(config.get('label', self.material_selecionado)) 
            self.color_var.set(config.get('color', '#1f77b4'))
            self.marker_var.set(config.get('marker', 'o') or 'None')
            self.linestyle_var.set(config.get('linestyle', '-') or 'None')
            
            self.atualizar_preview()
            
    def selecionar_cor(self):
        """Abre seletor de cores."""
        cor_selecionada = tk.colorchooser.askcolor(title="Selecione uma cor", 
                                      initialcolor=self.color_var.get() or '#1f77b4') 
        if cor_selecionada and cor_selecionada[1]: 
            self.color_var.set(cor_selecionada[1])
            self.atualizar_preview()
            
    def atualizar_preview(self, event=None):
        """Atualiza o preview visual."""
        if not self.material_selecionado:
            return
            
        self.preview_canvas.delete("all")
        
        color = self.color_var.get() or '#1f77b4'
        marker_str = self.marker_var.get()
        marker = marker_str if marker_str != 'None' else ''
        linestyle_str = self.linestyle_var.get()
        linestyle = linestyle_str if linestyle_str != 'None' else ''
        label = self.label_var.get() or self.material_selecionado
        
        width = self.preview_canvas.winfo_width() or 200
        height = self.preview_canvas.winfo_height() or 100
        self.preview_canvas.create_text(width//2, 15, text=f"Preview: {label}", font=('Times New Roman', 10, 'bold'))
        
        y = height // 2
        if linestyle:
            dash_pattern = self.get_dash_pattern(linestyle)
            self.preview_canvas.create_line(20, y, width-20, y, fill=color, dash=dash_pattern, width=2)
        
        if marker:
            x = width // 2
            self.draw_marker(x, y, marker, color)
            
    def get_dash_pattern(self, linestyle):
        patterns = {
            '-': None,
            '--': (10, 5),
            '-.': (10, 5, 2, 5),
            ':': (2, 5)
        }
        return patterns.get(linestyle, None)
        
    def draw_marker(self, x, y, marker, color):
        size = 6
        if marker == 'o':
            self.preview_canvas.create_oval(x-size, y-size, x+size, y+size, outline=color, fill=color, width=1)
        elif marker == 's':
            self.preview_canvas.create_rectangle(x-size, y-size, x+size, y+size, outline=color, fill=color, width=1)
        elif marker == '^':
            self.preview_canvas.create_polygon(x, y-size, x-size, y+size, x+size, y+size, outline=color, fill=color, width=1)
        elif marker == 'v':
            self.preview_canvas.create_polygon(x, y+size, x-size, y-size, x+size, y-size, outline=color, fill=color, width=1)
        elif marker == 'D':
            self.preview_canvas.create_polygon(x, y-size, x+size, y, x, y+size, x-size, y, outline=color, fill=color, width=1)
            
    def aplicar_configuracao(self):
        """Aplica configuração ao material selecionado."""
        if not self.material_selecionado:
            messagebox.showwarning("Aviso", "Selecione um material primeiro.")
            return
            
        marker_val = self.marker_var.get()
        linestyle_val = self.linestyle_var.get()
        
        self.config_plots[self.material_selecionado] = {
            'label': self.label_var.get() or self.material_selecionado,
            'color': self.color_var.get() or '#1f77b4',
            'marker': marker_val if marker_val != 'None' else '',
            'linestyle': linestyle_val if linestyle_val != 'None' else ''
        }
        
        messagebox.showinfo("Sucesso", f"Configuração aplicada para {self.material_selecionado}")
        
    def aplicar_a_todos(self):
        """Aplica a configuração de estilo atual a todos os materiais."""
        if not self.material_selecionado:
            messagebox.showwarning("Aviso", "Selecione um material primeiro para copiar a configuração de estilo.")
            return
            
        marker_val = self.marker_var.get()
        linestyle_val = self.linestyle_var.get()

        config_style = {
            'color': self.color_var.get() or '#1f77b4',
            'marker': marker_val if marker_val != 'None' else '',
            'linestyle': linestyle_val if linestyle_val != 'None' else ''
        }
        
        for material in self.materiais:
            config_copy = config_style.copy()
            config_copy['label'] = material 
            if material in self.config_plots and 'label' in self.config_plots[material]:
                config_copy['label'] = self.config_plots[material]['label']

            self.config_plots[material] = config_copy
            
        messagebox.showinfo("Sucesso", f"Estilo aplicado a todos os {len(self.materiais)} materiais.")
        
    def restaurar_padrao(self):
        """Restaura configuração padrão para o material selecionado."""
        if not self.material_selecionado:
            messagebox.showwarning("Aviso", "Selecione um material para restaurar o padrão.")
            return
            
        self.config_plots.pop(self.material_selecionado, None)
        self.label_var.set(self.material_selecionado)
        self.color_var.set('#1f77b4')
        self.marker_var.set('o')
        self.linestyle_var.set('-')
        self.atualizar_preview()
        
    def salvar_e_fechar(self):
        self.destroy()

# --- JANELA SOBRE MODERNA ---
class SobreWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Sobre o Sistema")
        self.geometry("900x650")
        self.configure(bg='#f8f9fa')
        self.resizable(True, True)
        
        # Centralizar na tela
        self.transient(parent)
        self.grab_set()
        
        self.criar_interface()
        
    def criar_interface(self):
        """Cria a interface moderna da janela Sobre."""
        main_frame = ttk.Frame(self, padding="25")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Cabeçalho
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(header_frame, 
                               text="🧪 Sistema de Análise DFT - SIESTA",
                               font=('Segoe UI', 18, 'bold'),
                               foreground='#2c3e50',
                               background='#f8f9fa')
        title_label.pack(pady=(0, 10))
        
        version_label = ttk.Label(header_frame,
                                text="Versão 2.0 - Catálogo Automatizado de Dados Computacionais",
                                font=('Segoe UI', 11),
                                foreground='#7f8c8d',
                                background='#f8f9fa')
        version_label.pack()
        
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Conteúdo em abas
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Aba Sobre
        sobre_frame = ttk.Frame(notebook, padding="15")
        notebook.add(sobre_frame, text="📋 Sobre o Projeto")
        
        # Texto com scroll
        text_frame = ttk.Frame(sobre_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=('Segoe UI', 10), 
                             padx=15, pady=15, bg='white', relief='flat', spacing1=2, spacing3=2)
        scrollbar = ttk.Scrollbar(text_frame, command=text_widget.yview)
        text_widget.config(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Conteúdo formatado
        sobre_texto = """
🎯 OBJETIVO DO SISTEMA

O software tabel.py foi desenvolvido para revolucionar o tratamento, organização e análise 
de dados obtidos em cálculos de DFT realizados com o pacote SIESTA. Automatiza a extração 
de propriedades estruturais, eletrônicas e dielétricas, transformando dados brutos em 
informações acionáveis.

🚀 PRINCIPAIS CARACTERÍSTICAS

📊 PROCESSAMENTO INTELIGENTE
• Extração automática de informações de múltiplos formatos (.fdf, .out, .xyz, .bands)
• Consolidação inteligente em catálogos CSV unificados
• Identificação e comparação de propriedades físicas sob diferentes condições
• Unificação automática de materiais equivalentes

🎨 VISUALIZAÇÃO AVANÇADA
• Geração de gráficos interativos e personalizáveis
• Interface intuitiva para customização de estilos
• Múltiplas abas para análise comparativa
• Ferramentas profissionais de plotagem

🔧 PROCESSAMENTO ROBUSTO
• Suporte a múltiplas pastas mestres
• Seleção inteligente de pontos consistentes
• Validação automática da qualidade dos dados
• Tratamento de erros e exceções

👥 DESENVOLVIMENTO

Este software representa o resultado de uma iniciação científica voluntária conduzida pelo 
graduando Henrique Lago Liberato, sob orientação do Prof. Dr. Ramon Sampaio F., 
integrantes do Grupo de Nanociência e Computação (GNC) da Universidade Federal do Piauí (UFPI).

🛠 TECNOLOGIAS

• Linguagem: Python 3.x
• Interface: Tkinter Moderna
• Bibliotecas Científicas: NumPy, Pandas, Matplotlib, Seaborn
• Processamento: Análise avançada de arquivos SIESTA
• Saída: Catálogos CSV, gráficos interativos, relatórios

📞 CONTATO E COLABORAÇÕES

Para sugestões, colaborações ou reportar problemas:

📧 henrique.liberato@ufpi.edu.br
🏛 GNC - Grupo de Nanociência e Computação
🎓 UFPI - Universidade Federal do Piauí

        """
        
        text_widget.insert(tk.END, sobre_texto)
        text_widget.config(state=tk.DISABLED)
        
        # Aba Recursos
        recursos_frame = ttk.Frame(notebook, padding="15")
        notebook.add(recursos_frame, text="🔧 Recursos")
        
        recursos_text = """
📈 PROPRIEDADES EXTRAÍDAS

• Energia Total do Sistema (eV)
• Energia de Fermi (eV)
• Dipolo Elétrico (Debye) - Componentes XYZ
• Gap de Energia (eV) - Identificação de materiais metálicos
• Distância Interlayer (Å)
• Distâncias Atômicas Mínimas (Å)
• Status do Cálculo (CONCLUÍDO/INCOMPLETO/ERRO)
• Campo Elétrico Aplicado (V/Å)

🔄 FLUXO DE PROCESSAMENTO

1. Varredura recursiva de diretórios
2. Análise sintática de arquivos de entrada/saída
3. Cálculo de propriedades geométricas e eletrônicas
4. Unificação inteligente de dados redundantes
5. Geração de catálogo consolidado
6. Visualização interativa dos resultados

🎛 RECURSOS AVANÇADOS

• Unificação automática de materiais com mesmo nome
• Detecção de cálculos inconsistentes
• Seleção inteligente de pontos mais confiáveis
• Personalização completa de visualizações
• Exportação para múltiplos formatos
• Interface responsiva e intuitiva
        """
        
        recursos_widget = tk.Text(recursos_frame, wrap=tk.WORD, font=('Segoe UI', 10), 
                                padx=15, pady=15, bg='white', relief='flat', spacing1=2)
        scrollbar2 = ttk.Scrollbar(recursos_frame, command=recursos_widget.yview)
        recursos_widget.config(yscrollcommand=scrollbar2.set)
        
        recursos_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar2.pack(side=tk.RIGHT, fill=tk.Y)
        recursos_widget.insert(tk.END, recursos_text)
        recursos_widget.config(state=tk.DISABLED)
        
        # Rodapé
        footer_frame = ttk.Frame(main_frame)
        footer_frame.pack(fill=tk.X, pady=10)
        
        ttk.Separator(footer_frame, orient='horizontal').pack(fill='x', pady=5)
        
        ttk.Button(footer_frame, text="Fechar", 
                  command=self.destroy, width=15).pack(side=tk.RIGHT, padx=5)

# --- JANELA TUTORIAL MODERNA ---
class TutorialWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Tutorial - Sistema de Análise DFT")
        self.geometry("850x700")
        self.configure(bg='#f8f9fa')
        
        # Centralizar na tela
        self.transient(parent)
        self.grab_set()
        
        self.criar_interface()
        
    def criar_interface(self):
        """Cria a interface moderna do tutorial."""
        main_frame = ttk.Frame(self, padding="25")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Cabeçalho
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(header_frame, 
                               text="📚 Tutorial - Sistema de Análise DFT",
                               font=('Segoe UI', 18, 'bold'),
                               foreground='#2c3e50',
                               background='#f8f9fa')
        title_label.pack(pady=(0, 10))
        
        subtitle_label = ttk.Label(header_frame,
                                 text="Guia completo para utilização do sistema",
                                 font=('Segoe UI', 11),
                                 foreground='#7f8c8d',
                                 background='#f8f9fa')
        subtitle_label.pack()
        
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Conteúdo em abas
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Aba Introdução
        intro_frame = ttk.Frame(notebook, padding="15")
        notebook.add(intro_frame, text="🎯 Introdução")
        
        intro_text = """
BEM-VINDO AO SISTEMA DE ANÁLISE DFT!

Este tutorial irá guiá-lo através de todas as funcionalidades do sistema para 
análise de dados computacionais de simulações DFT realizadas com o SIESTA.

🎯 OBJETIVO PRINCIPAL

Automatizar o processo de extração, organização e análise de dados de cálculos 
DFT, transformando arquivos brutos em informações estruturadas e visualizações 
profissionais.

📁 ESTRUTURA DE ARQUIVOS NECESSÁRIA

Para o funcionamento ideal, suas pastas de cálculo devem conter:

• Arquivo .fdf - Arquivo de entrada do SIESTA
• Arquivo .out - Saída do cálculo com energias e propriedades  
• Arquivo .xyz - Geometria do sistema
• Arquivo .bands - Dados de estrutura de banda (opcional)

💡 DICA IMPORTANTE: Certifique-se de que o arquivo .fdf contenha a tag 
'SystemName' para identificação correta dos materiais.
        """
        
        intro_widget = self.criar_widget_texto(intro_frame, intro_text)
        
        # Aba Passo a Passo
        passos_frame = ttk.Frame(notebook, padding="15")
        notebook.add(passos_frame, text="🚀 Passo a Passo")
        
        passos_text = """
1. 📁 SELEÇÃO DE PASTAS
   • Clique em 'Adicionar Pasta' para selecionar diretórios com cálculos SIESTA
   • O sistema varre recursivamente todas as subpastas
   • Adicione múltiplas pastas mestres para análise consolidada

2. ⚙️ CONFIGURAÇÃO DE SAÍDA
   • Ative/desative a unificação de materiais (recomendado)
   • Defina um nome personalizado para o arquivo CSV
   • Selecione uma pasta de saída específica (opcional)

3. 📊 GERAÇÃO DO CATÁLOGO
   • Clique em 'Gerar Catálogo CSV' para iniciar o processamento
   • Acompanhe o progresso na barra de status
   • O sistema extrai automaticamente todas as propriedades

4. 🎨 PERSONALIZAÇÃO (OPCIONAL)
   • Use 'Personalizar Visualização' para customizar cores e estilos
   • Aplique estilos individuais ou em lote para todos os materiais
   • Defina rótulos personalizados para os materiais

5. 📈 VISUALIZAÇÃO DE GRÁFICOS
   • Clique em 'Visualizar Gráficos em Abas' para gerar os plots
   • Navegue entre as abas para diferentes propriedades
   • Use as ferramentas do matplotlib para zoom e salvamento

🔄 PROCESSAMENTO EM LOTE

O sistema suporta processamento de múltiplos diretórios simultaneamente, 
permitindo análise consolidada de projetos complexos com diversos materiais 
e condições de cálculo.
        """
        
        passos_widget = self.criar_widget_texto(passos_frame, passos_text)
        
        # Aba Dicas e Soluções
        dicas_frame = ttk.Frame(notebook, padding="15")
        notebook.add(dicas_frame, text="💡 Dicas e Soluções")
        
        dicas_text = """
🔍 DICAS PARA MELHORES RESULTADOS

• Verifique se os cálculos estão com status 'CONCLUÍDO' para máxima qualidade
• Mantenha uma estrutura organizada de pastas para facilitar a varredura
• Use nomes descritivos nos SystemName dos arquivos .fdf
• A unificação de materiais evita duplicatas e melhora a clareza dos gráficos

⚠️ SOLUÇÃO DE PROBLEMAS COMUNS

• Cálculos não detectados: Verifique se as pastas contêm arquivos .fdf e .out
• Propriedades faltantes: Confirme se o cálculo foi completado com sucesso
• Erros de leitura: Verifique a integridade dos arquivos de saída
• Gráficos vazios: Confirme se há dados válidos para as propriedades selecionadas

🎛 RECURSOS AVANÇADOS

• Carregamento de CSV existente: Permite trabalhar com catálogos pré-processados
• Unificação inteligente: Seleciona automaticamente os pontos mais consistentes
• Personalização granular: Controle individual de cada material nos gráficos
• Exportação profissional: Gráficos em qualidade de publicação

📞 SUPORTE

Em caso de dúvidas ou problemas, consulte a documentação ou entre em contato 
com a equipe de desenvolvimento.
        """
        
        dicas_widget = self.criar_widget_texto(dicas_frame, dicas_text)
        
        # Rodapé
        footer_frame = ttk.Frame(main_frame)
        footer_frame.pack(fill=tk.X, pady=10)
        
        ttk.Separator(footer_frame, orient='horizontal').pack(fill='x', pady=5)
        
        button_frame = ttk.Frame(footer_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Abrir Sistema", 
                  command=lambda: self.master.focus_set(), width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Fechar", 
                  command=self.destroy, width=15).pack(side=tk.RIGHT, padx=5)
    
    def criar_widget_texto(self, parent, texto):
        """Cria widget de texto formatado para as abas."""
        text_frame = ttk.Frame(parent)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=('Segoe UI', 10), 
                             padx=15, pady=15, bg='white', relief='flat', 
                             spacing1=2, spacing2=1, spacing3=2)
        scrollbar = ttk.Scrollbar(text_frame, command=text_widget.yview)
        text_widget.config(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        text_widget.insert(tk.END, texto)
        text_widget.config(state=tk.DISABLED)
        
        return text_widget
# --- INTERFACE PRINCIPAL MODERNA ---
class AppCatalogadorFinal(tk.Tk):
    def __init__(self):
        super().__init__()
        
        try:
            import pandas as pd
            import matplotlib.pyplot as plt
        except ImportError as e:
            messagebox.showerror("Erro de Dependência", 
                               f"Bibliotecas necessárias não encontradas: {e}")
            self.destroy()
            return

        self.title("🧪 Sistema de Análise DFT - SIESTA")
        self.geometry("900x800")
        
        self.csv_path = None
        self.lista_pastas = []
        self.config_plots = {} 
        self.dados_completos = [] 
        self.unificar_materiais = tk.BooleanVar(value=True)
        
        self.configurar_estilos_modernos()
        self.criar_interface()
        
    def configurar_estilos_modernos(self):
        """Configura todos os estilos visuais modernos."""
        self.style = ttk.Style()
        
        # Tentar usar temas modernos
        temas_disponiveveis = self.style.theme_names()
        tema_escolhido = 'clam' if 'clam' in temas_disponiveveis else 'default'
        self.style.theme_use(tema_escolhido)
        
        # Paleta de cores moderna
        self.colors = {
            'primary': '#3498db',
            'success': '#27ae60',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'dark': '#2c3e50',
            'light': '#ecf0f1',
            'background': '#f8f9fa'
        }
        
        # Configurar estilos
        self.configure(bg=self.colors['background'])
        
        # Frame styles
        self.style.configure('TFrame', background=self.colors['background'])
        
        # Label styles
        self.style.configure('TLabel', 
                            background=self.colors['background'],
                            font=('Segoe UI', 9))
        
        # Button styles
        self.style.configure('Primary.TButton',
                            background=self.colors['primary'],
                            foreground='white',
                            font=('Segoe UI', 10, 'bold'),
                            focuscolor=self.colors['background'])
        
        self.style.map('Primary.TButton',
                      background=[('active', '#2980b9'), ('pressed', '#21618c')])
        
        # Labelframe styles
        self.style.configure('TLabelframe',
                            background=self.colors['background'],
                            bordercolor='#bdc3c7')
        self.style.configure('TLabelframe.Label',
                            background=self.colors['background'],
                            font=('Segoe UI', 10, 'bold'))
    
    def criar_interface(self):
        """Cria a interface gráfica principal moderna."""
        main_frame = ttk.Frame(self, padding="25")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Cabeçalho moderno
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(header_frame, 
                              text="🧪 Sistema de Análise DFT - SIESTA", 
                              font=('Segoe UI', 16, 'bold'),
                              foreground='#2c3e50',
                              background=self.colors['background'])
        title_label.pack(pady=(0, 5))
        
        subtitle_label = ttk.Label(header_frame,
                                 text="Processamento e Visualização de Dados de Simulação",
                                 font=('Segoe UI', 10),
                                 foreground='#7f8c8d',
                                 background=self.colors['background'])
        subtitle_label.pack()
        
        # Separador
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Frame de seleção de pastas
        folder_frame = ttk.LabelFrame(main_frame, text="📁 Gerenciamento de Pastas", padding="15")
        folder_frame.pack(fill=tk.X, pady=(0, 15))
        
        listbox_frame = ttk.Frame(folder_frame)
        listbox_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(listbox_frame, text="Pastas Mestres Selecionadas:", font=('Segoe UI', 9)).pack(anchor=tk.W)
        
        self.listbox = tk.Listbox(listbox_frame, height=4, selectmode=tk.SINGLE, font=('Segoe UI', 9))
        self.listbox.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=5)
        
        scrollbar = ttk.Scrollbar(listbox_frame, command=self.listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox.config(yscrollcommand=scrollbar.set)
        
        button_frame = ttk.Frame(folder_frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(button_frame, text="📁 Adicionar Pasta", 
                  command=self.selecionar_pasta).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="🗑️ Remover Selecionada", 
                  command=self.remover_pasta_selecionada).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🧹 Limpar Todas", 
                  command=self.limpar_pastas).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="📂 Carregar CSV Existente", 
                  command=self.carregar_csv_existente).pack(side=tk.LEFT, padx=5)
        
        # Frame de configuração de saída
        output_frame = ttk.LabelFrame(main_frame, text="⚙️ Configurações de Saída", padding="15")
        output_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Checkbox para unificação
        unificar_frame = ttk.Frame(output_frame)
        unificar_frame.pack(fill=tk.X, pady=5)
        self.check_unificar = ttk.Checkbutton(unificar_frame, 
                                    text="Unificar materiais com mesmo nome (recomendado)", 
                                    variable=self.unificar_materiais)
        self.check_unificar.pack(anchor=tk.W)
        
        ttk.Label(output_frame, text="Nome do Arquivo CSV (Opcional):", font=('Segoe UI', 9)).pack(anchor=tk.W)
        
        output_name_subframe = ttk.Frame(output_frame)
        output_name_subframe.pack(fill=tk.X, pady=5)
        
        self.filename_var = tk.StringVar(value="CATALOGO_PERSONALIZADO.csv")
        self.filename_entry = ttk.Entry(output_name_subframe, textvariable=self.filename_var, 
                                      width=50, font=('Segoe UI', 9))
        self.filename_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        tk.Label(output_name_subframe, text="(.csv)", font=('Segoe UI', 9)).pack(side=tk.RIGHT)
        
        ttk.Label(output_frame, text="Pasta de Saída (Opcional):", font=('Segoe UI', 9)).pack(anchor=tk.W, pady=(10,0))
        
        output_path_subframe = ttk.Frame(output_frame)
        output_path_subframe.pack(fill=tk.X, pady=5)
        
        self.output_var = tk.StringVar()
        self.output_entry = ttk.Entry(output_path_subframe, textvariable=self.output_var, 
                                    width=50, font=('Segoe UI', 9))
        self.output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        ttk.Button(output_path_subframe, text="📁 Selecionar", 
                  command=self.selecionar_pasta_saida).pack(side=tk.RIGHT)

        # Frame de ações principais
        action_frame = ttk.LabelFrame(main_frame, text="🚀 Ações Principais", padding="15")
        action_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.btn_gerar = ttk.Button(action_frame, text="1. 📊 Gerar Catálogo CSV", 
                                   command=self.executar_catalogacao,
                                   style='Primary.TButton')
        self.btn_gerar.pack(fill=tk.X, pady=5)
        
        self.btn_personalizar = ttk.Button(action_frame, text="2. 🎨 Personalizar Visualização (Opcional)", 
                                         command=self.abrir_editor_visualizacao, 
                                         state=tk.DISABLED)
        self.btn_personalizar.pack(fill=tk.X, pady=5)
        
        self.btn_plot = ttk.Button(action_frame, text="3. 📈 Visualizar Gráficos em Abas", 
                                  command=self.executar_plotagem, 
                                  state=tk.DISABLED)
        self.btn_plot.pack(fill=tk.X, pady=5)
        
        # Frame para botões de ajuda
        help_frame = ttk.Frame(main_frame)
        help_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(help_frame, text="📋 Tutorial", 
                  command=self.abrir_tutorial).pack(side=tk.LEFT, padx=5)
        ttk.Button(help_frame, text="ℹ️ Sobre", 
                  command=self.abrir_sobre).pack(side=tk.LEFT, padx=5)
        
        # Status
        self.status_var = tk.StringVar(value="Pronto para iniciar")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, 
                                foreground='#3498db', 
                                background=self.colors['background'],
                                font=('Segoe UI', 9))
        status_label.pack(pady=10)
        
        # Copyright no rodapé
        copyright_label = ttk.Label(main_frame, 
                                   text="GNC-UFPI desenvolvido por Henrique Lago L.",
                                   font=('Segoe UI', 8),
                                   foreground='gray',
                                   background=self.colors['background'])
        copyright_label.pack(pady=5)
    
    # [TODOS OS MÉTODOS RESTANTES PERMANECEM EXATAMENTE OS MESMOS]
    def carregar_csv_existente(self):
        """Carrega um arquivo CSV existente para análise."""
        arquivo = filedialog.askopenfilename(
            title="Selecione um arquivo CSV",
            filetypes=[("Arquivos CSV", "*.csv"), ("Todos os arquivos", "*.*")]
        )
        
        if arquivo:
            try:
                # Testa se o arquivo pode ser lido
                df = pd.read_csv(arquivo, sep=';')
                self.csv_path = arquivo
                self.dados_completos = []  # Limpa dados anteriores
                
                self.atualizar_status(f"CSV carregado: {os.path.basename(arquivo)}", "success")
                self.btn_personalizar.config(state=tk.NORMAL)
                self.btn_plot.config(state=tk.NORMAL)
                
                messagebox.showinfo("Sucesso", 
                                  f"Arquivo CSV carregado com sucesso!\n"
                                  f"Total de registros: {len(df)}\n"
                                  f"Materiais encontrados: {len(df['Material'].unique())}")
                
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível carregar o arquivo CSV:\n{e}")
                
    def abrir_tutorial(self):
        """Abre a janela de tutorial."""
        tutorial_window = TutorialWindow(self)
        tutorial_window.focus_set()
        
    def abrir_sobre(self):
        """Abre a janela Sobre."""
        sobre_window = SobreWindow(self)
        sobre_window.focus_set()
        
    def selecionar_pasta(self):
        pasta = filedialog.askdirectory(title="Selecione uma Pasta Mestre")
        if pasta and pasta not in self.lista_pastas:
            self.lista_pastas.append(pasta)
            self.listbox.insert(tk.END, os.path.basename(pasta)) 
            self.atualizar_status(f"Pasta '{os.path.basename(pasta)}' adicionada")
            
    def remover_pasta_selecionada(self):
        selection = self.listbox.curselection()
        if selection:
            index = selection[0]
            self.listbox.delete(index)
            self.lista_pastas.pop(index)
            self.atualizar_status("Pasta removida")
        else:
            messagebox.showwarning("Aviso", "Selecione uma pasta para remover")
            
    def limpar_pastas(self):
        self.lista_pastas.clear()
        self.listbox.delete(0, tk.END)
        self.atualizar_status("Todas as pastas removidas")
        self.desativar_botoes_secundarios()
        
    def selecionar_pasta_saida(self):
        pasta = filedialog.askdirectory(title="Selecione Pasta de Saída")
        if pasta:
            self.output_var.set(pasta)
            
    def executar_catalogacao(self):
        if not self.lista_pastas:
            messagebox.showerror("Erro", "Adicione pelo menos uma pasta mestre.")
            return
            
        pasta_saida = self.output_var.get() or None 
        nome_csv = self.filename_var.get().strip()
        
        if not nome_csv:
            messagebox.showerror("Erro", "O nome do arquivo CSV não pode ser vazio.")
            return
            
        nome_csv = re.sub(r'[\\/:*?"<>|]', '_', nome_csv)
        
        self.atualizar_status("Processando pastas...", "warning")
        
        # Passa a opção de unificação para a função
        sucesso, mensagem, csv_path, dados_totais = criar_catalogo_final_multi(
            self.lista_pastas, 
            pasta_saida,
            nome_csv,
            self.unificar_materiais.get()
        )
        
        if sucesso:
            self.csv_path = csv_path
            self.dados_completos = dados_totais 
            self.atualizar_status(mensagem, "success")
            self.btn_personalizar.config(state=tk.NORMAL)
            self.btn_plot.config(state=tk.NORMAL)
        else:
            self.atualizar_status(f"Erro: {mensagem}", "danger")
            self.desativar_botoes_secundarios()
            
    def abrir_editor_visualizacao(self):
        if not self.csv_path:
            messagebox.showwarning("Aviso", "Gere o catálogo CSV primeiro.")
            return
            
        editor = EditorVisualizacao(self, self.csv_path, self.config_plots)
        self.wait_window(editor)
        self.config_plots = editor.config_plots 
        
    def executar_plotagem(self):
        if self.csv_path:
            plot_window = PlotWindow(self, self.csv_path, self.config_plots, self.dados_completos)
            plot_window.focus_set() 
            self.atualizar_status("Gráficos gerados em abas separadas", "success")
        else:
            messagebox.showerror("Erro", "Gere o catálogo CSV primeiro.")
            
    def atualizar_status(self, mensagem, tipo="info"):
        cores = {
            "info": "#3498db",
            "success": "#27ae60", 
            "warning": "#f39c12",
            "danger": "#e74c3c"
        }
        self.status_var.set(mensagem)
        # Atualizar cor do status se necessário
        
    def desativar_botoes_secundarios(self):
        self.btn_personalizar.config(state=tk.DISABLED)
        self.btn_plot.config(state=tk.DISABLED)

# --- EXECUÇÃO PRINCIPAL ---
if __name__ == "__main__":
    app = AppCatalogadorFinal()
    app.mainloop()
