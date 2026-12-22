# controle_sessoes_tkinter.py
import os
import sys
import json
import time
import signal
import subprocess
import threading
import shutil
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import platform
from PIL import Image, ImageTk

class GerenciadorSessoes:
    def __init__(self):
        self.script_dir = Path(__file__).resolve().parent
        self.sessoes_dir = self.script_dir / "sessoes"
        self.omni_script = self.script_dir / "OMNI.py"
        self.siesta_script = self.script_dir / "siesta.py"
        self.imagens_dir = self.script_dir / "imagens"
        self.config_file = self.script_dir / "config_sessoes.json"
        
        # Garantir que diretórios existam
        self.sessoes_dir.mkdir(exist_ok=True)
        
        # Carregar configurações
        self.config = self.carregar_config()
        
        # Dicionário para armazenar processos ativos
        self.processos_ativos = {}
        
        # Lock para operações thread-safe
        self.lock = threading.Lock()
        
    def carregar_config(self):
        """Carregar configurações do arquivo JSON"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
                
        # Configuração padrão
        config_padrao = {
            "sessoes_ativas": [],
            "auto_restore": True,
            "log_level": "INFO",
            "ocultar_finalizadas": False
        }
        self.salvar_config(config_padrao)
        return config_padrao
    
    def salvar_config(self, config=None):
        """Salvar configurações no arquivo JSON"""
        if config is None:
            config = self.config
            
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"❌ Erro ao salvar configuração: {e}")
            return False
    
    def copiar_arquivos_para_sessao(self, sessao_path):
        """Copiar OMNI.py, siesta.py e pasta imagens para a pasta da sessão"""
        try:
            # Verificar se os scripts originais existem
            if not self.omni_script.exists():
                return False, f"Script OMNI.py não encontrado em: {self.omni_script}"
            
            # Copiar OMNI.py
            omni_dest = sessao_path / "OMNI.py"
            shutil.copy2(self.omni_script, omni_dest)
            
            # Copiar siesta.py se existir
            if self.siesta_script.exists():
                siesta_dest = sessao_path / "siesta.py"
                shutil.copy2(self.siesta_script, siesta_dest)
            
            # Copiar pasta imagens se existir
            if self.imagens_dir.exists() and self.imagens_dir.is_dir():
                imagens_dest = sessao_path / "imagens"
                if imagens_dest.exists():
                    shutil.rmtree(imagens_dest)
                shutil.copytree(self.imagens_dir, imagens_dest)
            
            return True, f"Arquivos copiados para: {sessao_path}"
            
        except Exception as e:
            return False, f"Erro ao copiar arquivos: {e}"
    
    def criar_sessao(self, nome_sessao):
        """Criar uma nova sessão"""
        sessao_path = self.sessoes_dir / nome_sessao
        
        # Limpar sessão existente se necessário
        if sessao_path.exists():
            # Se a sessão já existe, vamos limpar e recriar
            shutil.rmtree(sessao_path)
        
        sessao_path.mkdir(exist_ok=True)
        
        # Copiar arquivos para a sessão
        success, msg = self.copiar_arquivos_para_sessao(sessao_path)
        if not success:
            return None, msg
        
        # Criar arquivo de status da sessão
        status_file = sessao_path / "status.json"
        status_info = {
            "nome": nome_sessao,
            "criada_em": datetime.now().isoformat(),
            "status": "iniciando",
            "pid": None,
            "ultima_atividade": datetime.now().isoformat(),
            "arquivos_copiados": True
        }
        
        with open(status_file, 'w', encoding='utf-8') as f:
            json.dump(status_info, f, indent=4, ensure_ascii=False)
        
        return sessao_path, f"Sessão '{nome_sessao}' criada com sucesso"
    
    def verificar_arquivos_na_sessao(self, sessao_path):
        """Verificar se todos os arquivos necessários estão presentes na sessão"""
        omni_local = sessao_path / "OMNI.py"
        if not omni_local.exists():
            success, msg = self.copiar_arquivos_para_sessao(sessao_path)
            return success
        return True
    
    def iniciar_sessao(self, nome_sessao, callback=None):
        """Iniciar uma sessão executando OMNI.py local"""
        def _iniciar():
            try:
                sessao_path = self.sessoes_dir / nome_sessao
                
                if not sessao_path.exists():
                    sessao_path, msg = self.criar_sessao(nome_sessao)
                    if not sessao_path:
                        if callback: callback(False, msg)
                        return
                
                # Verificar se sessão já está ativa
                if self.verificar_sessao_ativa(nome_sessao):
                    if callback: callback(False, f"Sessão '{nome_sessao}' já está ativa")
                    return
                
                # Verificar se arquivos estão na sessão
                if not self.verificar_arquivos_na_sessao(sessao_path):
                    if callback: callback(False, f"Falha ao copiar arquivos para a sessão")
                    return
                
                # Mudar para o diretório da sessão
                os.chdir(sessao_path)
                
                # Caminho do OMNI.py local (dentro da sessão)
                omni_local = sessao_path / "OMNI.py"
                
                # Criar arquivo de log para a sessão
                log_file = sessao_path / f"{nome_sessao}.log"
                
                # Iniciar OMNI.py local em subprocesso
                with open(log_file, 'w', encoding='utf-8') as log:
                    processo = subprocess.Popen(
                        [sys.executable, str(omni_local)],
                        stdout=log,
                        stderr=log,
                        stdin=subprocess.PIPE,
                        text=True,
                        bufsize=1,
                        cwd=str(sessao_path)
                    )
                
                # Aguardar para verificar se o processo continua
                time.sleep(1)
                
                # Verificar se o processo ainda está rodando
                if processo.poll() is not None:
                    # Processo terminou imediatamente
                    with open(log_file, 'r', encoding='utf-8') as f:
                        log_content = f.read()
                    if callback: callback(False, f"Sessão terminou imediatamente. Verifique o log.")
                    return
                
                # Atualizar status da sessão
                self.atualizar_status_sessao(nome_sessao, "ativa", processo.pid)
                
                # Adicionar à lista de processos ativos
                with self.lock:
                    self.processos_ativos[nome_sessao] = processo
                
                # Adicionar à lista de sessões ativas na configuração
                if nome_sessao not in self.config["sessoes_ativas"]:
                    self.config["sessoes_ativas"].append(nome_sessao)
                    self.salvar_config()
                
                if callback: 
                    callback(True, f"Sessão '{nome_sessao}' iniciada (PID: {processo.pid})")
                
                # Thread para monitorar o processo
                monitor_thread = threading.Thread(
                    target=self.monitorar_processo,
                    args=(nome_sessao, processo, log_file, callback),
                    daemon=True
                )
                monitor_thread.start()
                
            except Exception as e:
                if callback: callback(False, f"Erro: {str(e)}")
        
        thread = threading.Thread(target=_iniciar, daemon=True)
        thread.start()
    
    def abrir_omni_sessao(self, nome_sessao, callback=None):
        """Abrir OMNI.py da sessão selecionada (sem iniciar como sessão)"""
        def _abrir():
            try:
                sessao_path = self.sessoes_dir / nome_sessao
                
                if not sessao_path.exists():
                    if callback: callback(False, f"Sessão '{nome_sessao}' não encontrada")
                    return
                
                # Verificar se OMNI.py está na sessão
                omni_local = sessao_path / "OMNI.py"
                if not omni_local.exists():
                    if callback: callback(False, f"OMNI.py não encontrado na sessão '{nome_sessao}'")
                    return
                
                # Mudar para o diretório da sessão
                os.chdir(sessao_path)
                
                # Iniciar OMNI.py local em subprocesso
                processo = subprocess.Popen(
                    [sys.executable, str(omni_local)],
                    cwd=str(sessao_path)
                )
                
                if callback: 
                    callback(True, f"OMNI.py da sessão '{nome_sessao}' aberto (PID: {processo.pid})")
                
            except Exception as e:
                if callback: callback(False, f"Erro ao abrir OMNI: {str(e)}")
        
        thread = threading.Thread(target=_abrir, daemon=True)
        thread.start()
    
    def excluir_sessao(self, nome_sessao, callback=None):
        """Excluir completamente uma sessão"""
        def _excluir():
            try:
                sessao_path = self.sessoes_dir / nome_sessao
                
                if not sessao_path.exists():
                    if callback: callback(False, f"Sessão '{nome_sessao}' não encontrada")
                    return
                
                # Verificar se há arquivos de resultados importantes
                resultados_encontrados = self.verificar_resultados_sessao(sessao_path)
                
                # Parar sessão se estiver ativa
                if self.verificar_sessao_ativa(nome_sessao):
                    self.parar_sessao(nome_sessao)
                    time.sleep(2)  # Aguardar parada
                
                # Remover diretório da sessão
                shutil.rmtree(sessao_path)
                
                # Remover das listas
                with self.lock:
                    if nome_sessao in self.processos_ativos:
                        self.processos_ativos.pop(nome_sessao)
                
                if nome_sessao in self.config["sessoes_ativas"]:
                    self.config["sessoes_ativas"].remove(nome_sessao)
                    self.salvar_config()
                
                if callback: 
                    if resultados_encontrados:
                        callback(True, f"Sessão '{nome_sessao}' excluída com sucesso\n⚠️  Resultados foram perdidos: {resultados_encontrados}")
                    else:
                        callback(True, f"Sessão '{nome_sessao}' excluída com sucesso")
                
            except Exception as e:
                if callback: callback(False, f"Erro ao excluir sessão: {str(e)}")
        
        thread = threading.Thread(target=_excluir, daemon=True)
        thread.start()
    
    def verificar_resultados_sessao(self, sessao_path):
        """Verificar se existem arquivos de resultados importantes na sessão"""
        extensoes_importantes = ['.csv', '.json', '.txt', '.log', '.xlsx', '.pdf', '.png', '.jpg', '.jpeg']
        arquivos_importantes = []
        
        try:
            for arquivo in sessao_path.rglob('*'):
                if arquivo.is_file() and arquivo.suffix.lower() in extensoes_importantes:
                    # Ignorar arquivos do sistema
                    if arquivo.name not in ['status.json', 'OMNI.py', 'siesta.py']:
                        arquivos_importantes.append(arquivo.name)
            
            return arquivos_importantes[:5]  # Retorna até 5 arquivos como exemplo
        except:
            return []
    
    def ocultar_sessao(self, nome_sessao, callback=None):
        """Ocultar sessão da visualização (não excluir)"""
        def _ocultar():
            try:
                sessao_path = self.sessoes_dir / nome_sessao
                
                if not sessao_path.exists():
                    if callback: callback(False, f"Sessão '{nome_sessao}' não encontrada")
                    return
                
                # Atualizar status para "oculta"
                self.atualizar_status_sessao(nome_sessao, "oculta")
                
                if callback: callback(True, f"Sessão '{nome_sessao}' ocultada da visualização")
                
            except Exception as e:
                if callback: callback(False, f"Erro ao ocultar sessão: {str(e)}")
        
        thread = threading.Thread(target=_ocultar, daemon=True)
        thread.start()
    
    def mostrar_sessoes_ocultas(self, callback=None):
        """Mostrar todas as sessões ocultas"""
        def _mostrar():
            try:
                sessoes_ocultas = []
                for item in self.sessoes_dir.iterdir():
                    if item.is_dir():
                        status_file = item / "status.json"
                        if status_file.exists():
                            try:
                                with open(status_file, 'r', encoding='utf-8') as f:
                                    info = json.load(f)
                                    if info.get('status') == 'oculta':
                                        # Mudar status para "finalizada" para aparecer na lista
                                        self.atualizar_status_sessao(info['nome'], "finalizada")
                                        sessoes_ocultas.append(info['nome'])
                            except:
                                pass
                
                if callback: 
                    if sessoes_ocultas:
                        callback(True, f"Sessões ocultas mostradas: {', '.join(sessoes_ocultas)}")
                    else:
                        callback(False, "Nenhuma sessão oculta encontrada")
                
            except Exception as e:
                if callback: callback(False, f"Erro ao mostrar sessões ocultas: {str(e)}")
        
        thread = threading.Thread(target=_mostrar, daemon=True)
        thread.start()
    
    def monitorar_processo(self, nome_sessao, processo, log_file, callback=None):
        """Monitorar o processo da sessão"""
        try:
            processo.wait()
            returncode = processo.returncode
            
            # Quando processo terminar, atualizar status
            with self.lock:
                if nome_sessao in self.processos_ativos:
                    self.processos_ativos.pop(nome_sessao)
            
            # Determinar motivo do término
            if returncode == 0:
                status_msg = f"Sessão '{nome_sessao}' encerrada normalmente"
                self.atualizar_status_sessao(nome_sessao, "finalizada")
            elif returncode == 2:
                status_msg = f"Sessão '{nome_sessao}' falhou (erro de execução)"
                self.atualizar_status_sessao(nome_sessao, "erro_execucao")
            else:
                status_msg = f"Sessão '{nome_sessao}' interrompida (código: {returncode})"
                self.atualizar_status_sessao(nome_sessao, "interrompida")
            
            # Remover da lista de ativas
            if nome_sessao in self.config["sessoes_ativas"]:
                self.config["sessoes_ativas"].remove(nome_sessao)
                self.salvar_config()
            
            if callback: callback(False, status_msg)
                
        except Exception as e:
            if callback: callback(False, f"Erro no monitoramento: {str(e)}")
    
    def parar_sessao(self, nome_sessao, callback=None):
        """Parar uma sessão ativa"""
        def _parar():
            try:
                with self.lock:
                    if nome_sessao not in self.processos_ativos:
                        if callback: callback(False, f"Sessão '{nome_sessao}' não está ativa")
                        return
                    processo = self.processos_ativos[nome_sessao]
                
                # Tentativa de encerramento gracioso
                processo.terminate()
                
                # Aguardar
                try:
                    processo.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    processo.kill()
                    processo.wait()
                
                # Atualizar status
                self.atualizar_status_sessao(nome_sessao, "parada")
                
                # Remover das listas
                with self.lock:
                    if nome_sessao in self.processos_ativos:
                        self.processos_ativos.pop(nome_sessao)
                
                if nome_sessao in self.config["sessoes_ativas"]:
                    self.config["sessoes_ativas"].remove(nome_sessao)
                    self.salvar_config()
                
                if callback: callback(True, f"Sessão '{nome_sessao}' parada com sucesso")
                
            except Exception as e:
                if callback: callback(False, f"Erro ao parar sessão: {str(e)}")
        
        thread = threading.Thread(target=_parar, daemon=True)
        thread.start()
    
    def restaurar_sessoes(self, callback=None):
        """Restaurar sessões que estavam ativas"""
        def _restaurar():
            if not self.config.get("auto_restore", True):
                if callback: callback(False, "Auto-restore desativado")
                return
            
            sessoes_para_restaurar = self.config.get("sessoes_ativas", [])
            
            if not sessoes_para_restaurar:
                if callback: callback(False, "Nenhuma sessão para restaurar")
                return
            
            if callback: callback(True, f"Restaurando {len(sessoes_para_restaurar)} sessões...")
            
            for i, sessao in enumerate(sessoes_para_restaurar):
                def criar_callback(index, total):
                    def cb(success, msg):
                        if callback: callback(success, f"[{index+1}/{total}] {msg}")
                    return cb
                
                self.iniciar_sessao(sessao, criar_callback(i, len(sessoes_para_restaurar)))
                time.sleep(2)
        
        thread = threading.Thread(target=_restaurar, daemon=True)
        thread.start()
    
    def listar_sessoes(self, incluir_ocultas=False):
        """Listar todas as sessões"""
        sessoes = []
        
        for item in self.sessoes_dir.iterdir():
            if item.is_dir():
                status_file = item / "status.json"
                if status_file.exists():
                    try:
                        with open(status_file, 'r', encoding='utf-8') as f:
                            info = json.load(f)
                            # Se não incluir ocultas, pular sessões com status "oculta"
                            if not incluir_ocultas and info.get('status') == 'oculta':
                                continue
                            sessoes.append(info)
                    except:
                        sessoes.append({
                            "nome": item.name,
                            "status": "desconhecido",
                            "criada_em": "desconhecido"
                        })
        
        return sessoes
    
    def verificar_sessao_ativa(self, nome_sessao):
        """Verificar se uma sessão está ativa"""
        with self.lock:
            return nome_sessao in self.processos_ativos
    
    def atualizar_status_sessao(self, nome_sessao, status, pid=None):
        """Atualizar status de uma sessão"""
        sessao_path = self.sessoes_dir / nome_sessao
        status_file = sessao_path / "status.json"
        
        try:
            if status_file.exists():
                with open(status_file, 'r', encoding='utf-8') as f:
                    info = json.load(f)
            else:
                info = {"nome": nome_sessao}
            
            info["status"] = status
            info["ultima_atividade"] = datetime.now().isoformat()
            if pid:
                info["pid"] = pid
            if status in ["finalizada", "parada", "interrompida", "erro_execucao"]:
                info["finalizada_em"] = datetime.now().isoformat()
            
            with open(status_file, 'w', encoding='utf-8') as f:
                json.dump(info, f, indent=4, ensure_ascii=False)
                
        except Exception as e:
            print(f"Erro ao atualizar status: {e}")
    
    def ler_log_sessao(self, nome_sessao, linhas=50):
        """Ler últimas linhas do log de uma sessão"""
        sessao_path = self.sessoes_dir / nome_sessao
        log_file = sessao_path / f"{nome_sessao}.log"
        
        if not log_file.exists():
            return f"Arquivo de log não encontrado para sessão '{nome_sessao}'"
        
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            return ''.join(lines[-linhas:])
            
        except Exception as e:
            return f"Erro ao ler log: {e}"
    
    def abrir_diretorio_sessao(self, nome_sessao):
        """Abrir diretório da sessão no explorador de arquivos"""
        sessao_path = self.sessoes_dir / nome_sessao
        
        if not sessao_path.exists():
            return False, f"Diretório da sessão '{nome_sessao}' não encontrado"
        
        try:
            if platform.system() == "Windows":
                os.startfile(sessao_path)
            elif platform.system() == "Darwin":  # macOS
                subprocess.run(["open", sessao_path])
            else:  # Linux
                subprocess.run(["xdg-open", sessao_path])
            
            return True, f"Diretório aberto: {sessao_path}"
            
        except Exception as e:
            return False, f"Erro ao abrir diretório: {e}"

class ModernButton(ttk.Frame):
    """Botão moderno com ícone e cor"""
    def __init__(self, parent, text, command, icon=None, color="#4CAF50", width=120, height=40):
        super().__init__(parent)
        self.command = command
        self.color = color
        
        self.configure(relief="raised", borderwidth=1)
        self.bind("<Button-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        
        # Frame interno
        inner_frame = tk.Frame(self, bg=color, relief="flat")
        inner_frame.pack(fill="both", expand=True, padx=1, pady=1)
        
        # Label do botão
        self.label = tk.Label(inner_frame, text=text, bg=color, fg="white", 
                             font=('Arial', 9, 'bold'), cursor="hand2")
        self.label.pack(fill="both", expand=True, padx=10, pady=8)
        
        self.label.bind("<Button-1>", self._on_press)
        self.label.bind("<ButtonRelease-1>", self._on_release)
        self.label.bind("<Enter>", self._on_enter)
        self.label.bind("<Leave>", self._on_leave)
        
        self.configure(width=width, height=height)
        self.pack_propagate(False)
    
    def _on_press(self, event):
        self.configure(relief="sunken")
    
    def _on_release(self, event):
        self.configure(relief="raised")
        self.command()
    
    def _on_enter(self, event):
        # Efeito hover - cor mais clara
        r, g, b = self._hex_to_rgb(self.color)
        hover_color = f'#{min(r+20, 255):02x}{min(g+20, 255):02x}{min(b+20, 255):02x}'
        self.label.configure(bg=hover_color)
        self.children['!frame'].configure(bg=hover_color)
    
    def _on_leave(self, event):
        self.label.configure(bg=self.color)
        self.children['!frame'].configure(bg=self.color)
    
    def _hex_to_rgb(self, hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

class InterfaceGerenciador:
    def __init__(self, root):
        self.root = root
        self.gerenciador = GerenciadorSessoes()
        
        # Carregar logo
        self.logo_image = None
        self.carregar_logo()
        
        self.setup_ui()
        
        # Restaurar sessões ao iniciar
        if self.gerenciador.config.get("auto_restore", True):
            self.restaurar_sessoes()
    
    def carregar_logo(self):
        """Carregar a logo do Grupo GNC"""
        try:
            logo_path = self.gerenciador.imagens_dir / "gnc.png"
            if logo_path.exists():
                image = Image.open(logo_path)
                # Redimensionar para tamanho adequado
                image = image.resize((120, 60), Image.Resampling.LANCZOS)
                self.logo_image = ImageTk.PhotoImage(image)
                return True
            else:
                print("⚠️  Logo gnc.png não encontrada em scripts/imagens")
                return False
        except Exception as e:
            print(f"⚠️  Erro ao carregar logo: {e}")
            return False
    
    def setup_ui(self):
        """Configurar a interface gráfica moderna"""
        self.root.title("🎮 Gerenciador de Sessões - OMNI.py")
        self.root.geometry("1000x800")
        self.root.configure(bg='#2c3e50')
        
        # Configurar estilo moderno
        self.setup_styles()
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header com logo e título
        header_frame = tk.Frame(main_frame, bg='#34495e', relief='raised', bd=1)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Container do header
        header_container = tk.Frame(header_frame, bg='#34495e')
        header_container.pack(fill=tk.X, padx=20, pady=10)
        
        # Logo à esquerda
        if self.logo_image:
            logo_label = tk.Label(header_container, image=self.logo_image, bg='#34495e')
            logo_label.pack(side=tk.LEFT, padx=(0, 20))
        
        # Título no centro
        title_label = tk.Label(header_container, text="🎮 Gerenciador de Sessões OMNI.py", 
                              font=('Arial', 18, 'bold'), bg='#34495e', fg='#ecf0f1')
        title_label.pack(side=tk.LEFT, expand=True)
        
        # Botão tutorial à direita
        tutorial_btn = ModernButton(header_container, "📚 Tutorial", 
                                   self.mostrar_tutorial, color="#9b59b6", width=100, height=40)
        tutorial_btn.pack(side=tk.RIGHT)
        
        # Container principal
        container = tk.Frame(main_frame, bg='#2c3e50')
        container.pack(fill=tk.BOTH, expand=True)
        
        # Painel esquerdo - Controles
        left_panel = tk.Frame(container, bg='#34495e', relief='raised', bd=1)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Painel direito - Lista e informações
        right_panel = tk.Frame(container, bg='#2c3e50')
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Botões de controle
        control_buttons = [
            ("🚀 Nova Sessão", self.criar_nova_sessao, "#27ae60"),
            ("🔄 Atualizar", self.atualizar_lista, "#2980b9"),
            ("🔄 Restaurar", self.restaurar_sessoes, "#8e44ad"),
            ("▶️ Abrir OMNI", self.abrir_omni_sessao, "#3498db"),
            ("⏸️ Parar", self.parar_sessao_selecionada, "#e67e22"),
            ("📝 Ver Log", self.ver_log_sessao, "#9b59b6"),
            ("📁 Abrir Pasta", self.abrir_diretorio_sessao, "#16a085"),
            ("👁️ Ocultar", self.ocultar_sessao_selecionada, "#f39c12"),
            ("🗑️ Excluir", self.excluir_sessao_selecionada, "#e74c3c"),
            ("👁️ Mostrar Ocultas", self.mostrar_sessoes_ocultas, "#d35400"),
            ("⚙️ Config", self.abrir_configuracoes, "#7f8c8d"),
        ]
        
        for i, (text, command, color) in enumerate(control_buttons):
            btn = ModernButton(left_panel, text, command, color=color, width=140, height=45)
            btn.pack(pady=5, padx=10)
        
        # Frame da lista de sessões
        list_frame = tk.Frame(right_panel, bg='#34495e', relief='raised', bd=1)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Título da lista
        list_title = tk.Label(list_frame, text="📋 Sessões Ativas", font=('Arial', 12, 'bold'),
                             bg='#34495e', fg='#ecf0f1')
        list_title.pack(pady=10)
        
        # Treeview para lista de sessões
        tree_frame = tk.Frame(list_frame, bg='#34495e')
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        columns = ('Nome', 'Status', 'Criada', 'PID')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=12)
        
        # Definir cabeçalhos
        for col in columns:
            self.tree.heading(col, text=col)
        
        self.tree.column('Nome', width=180)
        self.tree.column('Status', width=120)
        self.tree.column('Criada', width=150)
        self.tree.column('PID', width=80)
        
        # Scrollbar para a treeview
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        
        # Frame de informações
        info_frame = tk.Frame(right_panel, bg='#34495e', relief='raised', bd=1)
        info_frame.pack(fill=tk.BOTH, pady=(0, 10))
        
        info_title = tk.Label(info_frame, text="📊 Informações da Sessão", font=('Arial', 12, 'bold'),
                             bg='#34495e', fg='#ecf0f1')
        info_title.pack(pady=10)
        
        self.info_text = scrolledtext.ScrolledText(info_frame, height=6, wrap=tk.WORD, 
                                                  bg='#2c3e50', fg='#ecf0f1', 
                                                  insertbackground='white',
                                                  font=('Consolas', 9))
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Frame de status
        status_frame = tk.Frame(main_frame, bg='#34495e', relief='sunken', bd=1)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.status_var = tk.StringVar(value="🟢 Pronto")
        status_label = tk.Label(status_frame, textvariable=self.status_var, 
                               bg='#34495e', fg='#ecf0f1', font=('Arial', 10),
                               anchor=tk.W, padx=10)
        status_label.pack(fill=tk.X, pady=5)
        
        # Bind events
        self.tree.bind('<<TreeviewSelect>>', self.on_sessao_selecionada)
        self.tree.bind('<Double-1>', self.on_double_click)
        
        # Atualizar lista inicial
        self.atualizar_lista()
        
        # Auto-atualização
        self.auto_update()
    
    def setup_styles(self):
        """Configurar estilos modernos para a interface"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configurar cores
        style.configure("Treeview", 
                       background="#ecf0f1",
                       foreground="#2c3e50",
                       rowheight=25,
                       fieldbackground="#ecf0f1",
                       font=('Arial', 10))
        
        style.configure("Treeview.Heading",
                       background="#34495e",
                       foreground="#ecf0f1",
                       relief="flat",
                       font=('Arial', 10, 'bold'))
        
        style.map('Treeview.Heading',
                 background=[('active', '#2c3e50')])
        
        style.configure("TScrollbar", 
                       background="#bdc3c7",
                       troughcolor="#34495e")
    
    def mostrar_tutorial(self):
        """Mostrar tutorial de uso do gerenciador"""
        tutorial_text = """
🎮 TUTORIAL - GERENCIADOR DE SESSÕES OMNI.py

📋 O QUE É UMA SESSÃO?
• Cada sessão é um ambiente isolado com sua própria cópia do OMNI.py
• Permite executar múltiplas instâncias independentes
• Mantém logs e arquivos separados para cada sessão

🚀 COMO CRIAR UMA NOVA SESSÃO:
1. Clique em '🚀 Nova Sessão'
2. Digite um nome único para a sessão
3. Clique em 'Criar' - a sessão será criada e iniciada automaticamente

🎯 PRINCIPAIS FUNÇÕES:

▶️ ABRIR OMNI - Abre o OMNI.py da sessão selecionada
⏸️ PARAR - Para uma sessão ativa
📝 VER LOG - Mostra o log de execução da sessão
📁 ABRIR PASTA - Abre o diretório da sessão no explorador
👁️ OCULTAR - Remove a sessão da visualização (sem excluir)
🗑️ EXCLUIR - Exclui permanentemente a sessão e todos os arquivos
👁️ MOSTRAR OCULTAS - Recupera sessões ocultadas

⚙️ CONFIGURAÇÕES:
• Restauração automática de sessões
• Ocultação automática de sessões finalizadas

💡 DICAS IMPORTANTES:
• Sessões ativas aparecem em VERDE
• Sessões finalizadas em CINZA
• Sessões com erro em VERMELHO
• Use 'Ocultar' para limpar a visualização sem perder dados
• 'Excluir' remove permanentemente - CUIDADO com resultados importantes!

🔧 GERENCIAMENTO AVANÇADO:
• Cada sessão tem seu próprio diretório em 'sessoes/'
• Logs são salvos em arquivos separados
• Status é atualizado automaticamente
        """
        
        # Diálogo de tutorial
        dialog = tk.Toplevel(self.root)
        dialog.title("📚 Tutorial - Gerenciador de Sessões")
        dialog.geometry("700x600")
        dialog.configure(bg='#2c3e50')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Frame do título
        title_frame = tk.Frame(dialog, bg='#34495e')
        title_frame.pack(fill=tk.X, padx=10, pady=10)
        
        title_label = tk.Label(title_frame, text="📚 Tutorial do Gerenciador", 
                              font=('Arial', 14, 'bold'), bg='#34495e', fg='#ecf0f1')
        title_label.pack(pady=10)
        
        # Área de texto para o tutorial
        text_frame = tk.Frame(dialog, bg='#2c3e50')
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        text_area = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, 
                                             bg='#1a1a1a', fg='#ffffff',
                                             insertbackground='white',
                                             font=('Arial', 10),
                                             padx=10, pady=10)
        text_area.pack(fill=tk.BOTH, expand=True)
        
        # Inserir texto do tutorial
        text_area.insert(1.0, tutorial_text)
        text_area.config(state=tk.DISABLED)
        
        # Botão fechar
        btn_frame = tk.Frame(dialog, bg='#2c3e50')
        btn_frame.pack(pady=10)
        
        close_btn = ModernButton(btn_frame, "✅ Entendi", dialog.destroy, color="#27ae60", width=120, height=40)
        close_btn.pack()
    
    def auto_update(self):
        """Auto-atualizar a lista periodicamente"""
        self.atualizar_lista()
        self.root.after(5000, self.auto_update)  # Atualizar a cada 5 segundos
    
    def atualizar_lista(self):
        """Atualizar a lista de sessões"""
        # Salvar seleção atual
        selection = self.tree.selection()
        selected_name = None
        if selection:
            selected_name = self.tree.item(selection[0])['values'][0]
        
        # Limpar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Adicionar sessões (não incluir ocultas)
        sessoes = self.gerenciador.listar_sessoes(incluir_ocultas=False)
        for sessao in sessoes:
            nome = sessao.get('nome', 'N/A')
            status = sessao.get('status', 'desconhecido')
            criada = sessao.get('criada_em', 'N/A')[:19]  # Apenas data/hora
            pid = sessao.get('pid', 'N/A')
            
            # Adicionar à treeview
            item_id = self.tree.insert('', 'end', values=(nome, status, criada, pid))
            
            # Colorir baseado no status
            if status == 'ativa':
                self.tree.item(item_id, tags=('ativa',))
            elif status in ['finalizada', 'parada']:
                self.tree.item(item_id, tags=('finalizada',))
            elif status in ['erro_execucao', 'interrompida']:
                self.tree.item(item_id, tags=('erro',))
            
            # Restaurar seleção se existir
            if selected_name == nome:
                self.tree.selection_set(item_id)
                self.tree.focus(item_id)
        
        # Configurar tags para cores
        self.tree.tag_configure('ativa', background='#d4edda')
        self.tree.tag_configure('finalizada', background='#f8f9fa')
        self.tree.tag_configure('erro', background='#f8d7da')
        
        # Atualizar status bar
        sessoes_ativas = len([s for s in sessoes if s.get('status') == 'ativa'])
        total_sessoes = len(sessoes)
        
        if sessoes_ativas > 0:
            status_icon = "🟢"
        elif total_sessoes > 0:
            status_icon = "🟡"
        else:
            status_icon = "🔴"
            
        self.status_var.set(f"{status_icon} Total: {total_sessoes} sessões | Ativas: {sessoes_ativas}")
    
    def on_sessao_selecionada(self, event):
        """Quando uma sessão é selecionada na lista"""
        selection = self.tree.selection()
        if not selection:
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(1.0, "ℹ️  Selecione uma sessão para ver detalhes...")
            return
        
        item = selection[0]
        nome_sessao = self.tree.item(item)['values'][0]
        
        # Buscar informações detalhadas
        sessoes = self.gerenciador.listar_sessoes(incluir_ocultas=True)
        sessao_info = next((s for s in sessoes if s.get('nome') == nome_sessao), None)
        
        if sessao_info:
            # Ícone baseado no status
            status_icons = {
                'ativa': '🟢',
                'iniciando': '🟡', 
                'finalizada': '⚫',
                'parada': '⏸️',
                'erro_execucao': '🔴',
                'interrompida': '🟠',
                'oculta': '👁️'
            }
            
            status = sessao_info.get('status', 'desconhecido')
            status_icon = status_icons.get(status, '❓')
            
            info_text = f"{status_icon} Nome: {sessao_info.get('nome', 'N/A')}\n"
            info_text += f"📊 Status: {status}\n"
            info_text += f"📅 Criada: {sessao_info.get('criada_em', 'N/A')}\n"
            info_text += f"🕒 Última atividade: {sessao_info.get('ultima_atividade', 'N/A')}\n"
            info_text += f"🔢 PID: {sessao_info.get('pid', 'N/A')}\n"
            
            if sessao_info.get('arquivos_copiados'):
                info_text += "📁 Arquivos: ✅ OMNI.py, siesta.py e imagens copiados\n"
            else:
                info_text += "📁 Arquivos: ❌ Arquivos não copiados\n"
            
            # Adicionar informações extras se disponíveis
            if sessao_info.get('finalizada_em'):
                info_text += f"⏹️  Finalizada: {sessao_info.get('finalizada_em')}\n"
            
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(1.0, info_text)
    
    def on_double_click(self, event):
        """Duplo clique para ver log"""
        self.ver_log_sessao()
    
    def criar_nova_sessao(self):
        """Criar uma nova sessão"""
        def criar():
            nome = nome_entry.get().strip()
            if not nome:
                messagebox.showerror("Erro", "Nome da sessão não pode ser vazio!")
                return
            
            dialog.destroy()
            
            def callback(success, message):
                if success:
                    messagebox.showinfo("Sucesso", message)
                    self.status_var.set(f"🟢 {message}")
                else:
                    messagebox.showerror("Erro", message)
                    self.status_var.set(f"🔴 {message}")
                self.atualizar_lista()
            
            self.gerenciador.iniciar_sessao(nome, callback)
        
        # Diálogo para nome da sessão
        dialog = tk.Toplevel(self.root)
        dialog.title("➕ Nova Sessão")
        dialog.geometry("350x200")
        dialog.configure(bg='#2c3e50')
        dialog.transient(self.root)
        dialog.grab_set()
        
        title = tk.Label(dialog, text="Criar Nova Sessão", font=('Arial', 14, 'bold'),
                        bg='#2c3e50', fg='#ecf0f1')
        title.pack(pady=15)
        
        tk.Label(dialog, text="Nome da sessão:", bg='#2c3e50', fg='#ecf0f1').pack(pady=5)
        nome_entry = tk.Entry(dialog, width=30, font=('Arial', 11))
        nome_entry.pack(pady=10, ipady=5)
        nome_entry.focus()
        
        btn_frame = tk.Frame(dialog, bg='#2c3e50')
        btn_frame.pack(pady=15)
        
        criar_btn = ModernButton(btn_frame, "🚀 Criar", criar, color="#27ae60", width=100, height=35)
        criar_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ModernButton(btn_frame, "❌ Cancelar", dialog.destroy, color="#e74c3c", width=100, height=35)
        cancel_btn.pack(side=tk.LEFT, padx=5)
        
        # Enter para criar
        nome_entry.bind('<Return>', lambda e: criar())
    
    def abrir_omni_sessao(self):
        """Abrir OMNI.py da sessão selecionada"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma sessão para abrir o OMNI!")
            return
        
        nome_sessao = self.tree.item(selection[0])['values'][0]
        
        def callback(success, message):
            if success:
                messagebox.showinfo("Sucesso", message)
                self.status_var.set(f"🟢 {message}")
            else:
                messagebox.showerror("Erro", message)
                self.status_var.set(f"🔴 {message}")
        
        self.gerenciador.abrir_omni_sessao(nome_sessao, callback)
    
    def parar_sessao_selecionada(self):
        """Parar sessão selecionada"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma sessão para parar!")
            return
        
        nome_sessao = self.tree.item(selection[0])['values'][0]
        
        if messagebox.askyesno("Confirmar", f"Parar sessão '{nome_sessao}'?"):
            def callback(success, message):
                if success:
                    messagebox.showinfo("Sucesso", message)
                    self.status_var.set(f"🟢 {message}")
                else:
                    messagebox.showerror("Erro", message)
                    self.status_var.set(f"🔴 {message}")
                self.atualizar_lista()
            
            self.gerenciador.parar_sessao(nome_sessao, callback)
    
    def excluir_sessao_selecionada(self):
        """Excluir sessão selecionada com alerta sobre perda de resultados"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma sessão para excluir!")
            return
        
        nome_sessao = self.tree.item(selection[0])['values'][0]
        
        # Verificar se há resultados importantes
        sessao_path = self.gerenciador.sessoes_dir / nome_sessao
        resultados = self.gerenciador.verificar_resultados_sessao(sessao_path)
        
        mensagem_alerta = f"EXCLUIR PERMANENTEMENTE A SESSÃO '{nome_sessao}'?\n\n"
        mensagem_alerta += "🚨 🚨 🚨  ATENÇÃO: ESTA AÇÃO É IRREVERSÍVEL  🚨 🚨 🚨\n\n"
        
        if resultados:
            mensagem_alerta += f"📁 ARQUIVOS QUE SERÃO PERDIDOS:\n"
            for arquivo in resultados:
                mensagem_alerta += f"   • {arquivo}\n"
            mensagem_alerta += f"\n... e todos os outros arquivos da sessão\n\n"
        else:
            mensagem_alerta += "Todos os arquivos e resultados da sessão serão perdidos!\n\n"
        
        mensagem_alerta += "⚠️  Você tem certeza que deseja continuar?"
        
        if messagebox.askyesno("🚨 CONFIRMAÇÃO DE EXCLUSÃO", mensagem_alerta, icon='warning'):
            def callback(success, message):
                if success:
                    # Mostrar mensagem adicional se houve perda de resultados
                    if "Resultados foram perdidos" in message:
                        messagebox.showwarning("Exclusão Concluída", 
                                             f"✅ Sessão excluída com sucesso!\n\n"
                                             f"⚠️  Resultados importantes foram perdidos.\n"
                                             f"Arquivos excluídos: {len(resultados)}")
                    else:
                        messagebox.showinfo("Sucesso", message)
                    self.status_var.set(f"🟢 Sessão '{nome_sessao}' excluída")
                else:
                    messagebox.showerror("Erro", message)
                    self.status_var.set(f"🔴 {message}")
                self.atualizar_lista()
            
            self.gerenciador.excluir_sessao(nome_sessao, callback)
    
    def ocultar_sessao_selecionada(self):
        """Ocultar sessão selecionada da visualização"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma sessão para ocultar!")
            return
        
        nome_sessao = self.tree.item(selection[0])['values'][0]
        
        if messagebox.askyesno("Confirmar", 
                              f"Ocultar sessão '{nome_sessao}' da visualização?\n\n"
                              f"A sessão não será excluída, apenas removida da lista.\n"
                              f"Use 'Mostrar Ocultas' para visualizá-la novamente."):
            def callback(success, message):
                if success:
                    messagebox.showinfo("Sucesso", message)
                    self.status_var.set(f"🟢 {message}")
                else:
                    messagebox.showerror("Erro", message)
                    self.status_var.set(f"🔴 {message}")
                self.atualizar_lista()
            
            self.gerenciador.ocultar_sessao(nome_sessao, callback)
    
    def mostrar_sessoes_ocultas(self):
        """Mostrar sessões ocultas"""
        def callback(success, message):
            if success:
                messagebox.showinfo("Sucesso", message)
                self.status_var.set(f"🟢 {message}")
            else:
                messagebox.showinfo("Info", message)
                self.status_var.set(f"🟡 {message}")
            self.atualizar_lista()
        
        self.gerenciador.mostrar_sessoes_ocultas(callback)
    
    def restaurar_sessoes(self):
        """Restaurar sessões automaticamente"""
        def callback(success, message):
            self.status_var.set(f"🟡 {message}")
            if not success and "Nenhuma sessão" not in message:
                messagebox.showinfo("Info", message)
            self.atualizar_lista()
        
        self.gerenciador.restaurar_sessoes(callback)
    
    def ver_log_sessao(self):
        """Ver log da sessão selecionada"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma sessão para ver o log!")
            return
        
        nome_sessao = self.tree.item(selection[0])['values'][0]
        
        # Diálogo de log
        dialog = tk.Toplevel(self.root)
        dialog.title(f"📝 Log da Sessão: {nome_sessao}")
        dialog.geometry("900x600")
        dialog.configure(bg='#2c3e50')
        
        # Frame do título
        title_frame = tk.Frame(dialog, bg='#34495e')
        title_frame.pack(fill=tk.X, padx=10, pady=10)
        
        title_label = tk.Label(title_frame, text=f"📋 Log da Sessão: {nome_sessao}", 
                              font=('Arial', 12, 'bold'), bg='#34495e', fg='#ecf0f1')
        title_label.pack(pady=10)
        
        # Área de texto para o log
        text_frame = tk.Frame(dialog, bg='#2c3e50')
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        text_area = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, 
                                             bg='#1a1a1a', fg='#00ff00',
                                             insertbackground='white',
                                             font=('Consolas', 10))
        text_area.pack(fill=tk.BOTH, expand=True)
        
        # Carregar log
        log_content = self.gerenciador.ler_log_sessao(nome_sessao, 200)
        text_area.insert(1.0, log_content)
        text_area.config(state=tk.DISABLED)
        
        # Botão fechar
        btn_frame = tk.Frame(dialog, bg='#2c3e50')
        btn_frame.pack(pady=10)
        
        close_btn = ModernButton(btn_frame, "❌ Fechar", dialog.destroy, color="#e74c3c", width=120, height=40)
        close_btn.pack()
    
    def abrir_diretorio_sessao(self):
        """Abrir diretório da sessão selecionada"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma sessão!")
            return
        
        nome_sessao = self.tree.item(selection[0])['values'][0]
        success, message = self.gerenciador.abrir_diretorio_sessao(nome_sessao)
        
        if not success:
            messagebox.showerror("Erro", message)
        else:
            self.status_var.set(f"🟢 {message}")
    
    def abrir_configuracoes(self):
        """Abrir diálogo de configurações"""
        def salvar_config():
            self.gerenciador.config['auto_restore'] = auto_restore_var.get()
            self.gerenciador.config['ocultar_finalizadas'] = ocultar_finalizadas_var.get()
            self.gerenciador.salvar_config()
            messagebox.showinfo("Sucesso", "✅ Configurações salvas!")
            self.atualizar_lista()
            dialog.destroy()
        
        dialog = tk.Toplevel(self.root)
        dialog.title("⚙️ Configurações")
        dialog.geometry("400x300")
        dialog.configure(bg='#2c3e50')
        dialog.transient(self.root)
        dialog.grab_set()
        
        title = tk.Label(dialog, text="Configurações do Gerenciador", 
                        font=('Arial', 14, 'bold'), bg='#2c3e50', fg='#ecf0f1')
        title.pack(pady=20)
        
        auto_restore_var = tk.BooleanVar(value=self.gerenciador.config.get('auto_restore', True))
        ocultar_finalizadas_var = tk.BooleanVar(value=self.gerenciador.config.get('ocultar_finalizadas', False))
        
        check_frame = tk.Frame(dialog, bg='#2c3e50')
        check_frame.pack(pady=20)
        
        ttk.Checkbutton(check_frame, text="🔄 Restaurar sessões automaticamente ao iniciar",
                       variable=auto_restore_var, style='TCheckbutton').pack(anchor='w', pady=5)
        
        ttk.Checkbutton(check_frame, text="👁️ Ocultar sessões finalizadas automaticamente",
                       variable=ocultar_finalizadas_var, style='TCheckbutton').pack(anchor='w', pady=5)
        
        btn_frame = tk.Frame(dialog, bg='#2c3e50')
        btn_frame.pack(pady=20)
        
        save_btn = ModernButton(btn_frame, "💾 Salvar", salvar_config, color="#27ae60", width=100, height=35)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        cancel_btn = ModernButton(btn_frame, "❌ Cancelar", dialog.destroy, color="#e74c3c", width=100, height=35)
        cancel_btn.pack(side=tk.LEFT, padx=10)

def main():
    root = tk.Tk()
    app = InterfaceGerenciador(root)
    root.mainloop()

if __name__ == "__main__":
    main()
