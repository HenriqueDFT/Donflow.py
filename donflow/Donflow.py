import tkinter as tk
from tkinter import ttk, messagebox
import os
import subprocess
import sys
import json
from datetime import datetime

# Pasta do Donflow, independente do diretório de onde ele é aberto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class SessionManager:
    def __init__(self):
        self.session_file = os.path.join(BASE_DIR, "donflow_session.json")
    
    def create_session(self, session_type="calculation"):
        """Cria uma nova sessão"""
        session_data = {
            "active": True,
            "type": session_type,
            "start_time": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat()
        }
        
        with open(self.session_file, 'w') as f:
            json.dump(session_data, f)
        return True
    
    def end_session(self):
        """Finaliza a sessão atual"""
        if os.path.exists(self.session_file):
            os.remove(self.session_file)
            return True
        return False
    
    def is_session_active(self):
        """Verifica se há uma sessão ativa"""
        if not os.path.exists(self.session_file):
            return False
        
        try:
            with open(self.session_file, 'r') as f:
                session_data = json.load(f)
                return session_data.get("active", False)
        except:
            return False
    
    def update_session_activity(self):
        """Atualiza o timestamp da sessão"""
        if self.is_session_active():
            try:
                with open(self.session_file, 'r') as f:
                    session_data = json.load(f)
                
                session_data["last_activity"] = datetime.now().isoformat()
                
                with open(self.session_file, 'w') as f:
                    json.dump(session_data, f)
                return True
            except:
                return False
        return False

class DonflowApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Donflow - Catálogo de Ferramentas")
        self.root.geometry("900x700")
        self.root.configure(bg='#2c3e50')
        
        self.session_manager = SessionManager()
        
        # Verificar se há sessões ativas APENAS se existir
        self.check_active_sessions()
        
        # Criar interface
        self.create_widgets()
        
    def check_active_sessions(self):
        """Verifica se há sessões ativas e abre control.py apenas se existir sessão"""
        if self.session_manager.is_session_active():
            print("Sessão ativa detectada. Abrindo control.py automaticamente...")
            try:
                self.run_script("control.py")
            except Exception as e:
                print(f"Erro ao abrir control.py: {e}")
        else:
            print("Nenhuma sessão ativa detectada. Iniciando normalmente.")
    
    def create_widgets(self):
        """Cria todos os elementos da interface"""
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Cabeçalho
        self.create_header(main_frame)
        
        # Status da sessão
        self.create_session_status(main_frame)
        
        # Área dos botões
        self.create_buttons_area(main_frame)
        
        # Rodapé
        self.create_footer(main_frame)
    
    def create_session_status(self, parent):
        """Cria o indicador de status da sessão"""
        status_frame = tk.Frame(parent, bg='#2c3e50')
        status_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.session_status_var = tk.StringVar()
        self.update_session_status()
        
        status_label = tk.Label(
            status_frame,
            textvariable=self.session_status_var,
            font=('Arial', 10, 'bold'),
            fg='#ecf0f1',
            bg='#2c3e50'
        )
        status_label.pack()
    
    def update_session_status(self):
        """Atualiza o texto do status da sessão"""
        if self.session_manager.is_session_active():
            self.session_status_var.set("🟢 SESSÃO ATIVA - controle de campos em execução")
        else:
            self.session_status_var.set("⚪ Nenhuma sessão ativa")
    
    def create_header(self, parent):
        """Cria o cabeçalho com logos e título"""
        header_frame = tk.Frame(parent, bg='#2c3e50')
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Título principal
        title_label = tk.Label(
            header_frame,
            text="DONFLOW",
            font=('Arial', 28, 'bold'),
            fg='#ecf0f1',
            bg='#2c3e50'
        )
        title_label.pack(pady=5)
        
        # Subtítulo
        subtitle_label = tk.Label(
            header_frame,
            text="Catálogo de Ferramentas Computacionais",
            font=('Arial', 12),
            fg='#bdc3c7',
            bg='#2c3e50'
        )
        subtitle_label.pack()
        
        # Linha separadora
        separator = ttk.Separator(header_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=10)
    
    def create_buttons_area(self, parent):
        """Cria a área com os botões das ferramentas"""
        buttons_frame = tk.Frame(parent, bg='#2c3e50')
        buttons_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Lista de botões e seus scripts
        buttons_info = [
            ("📊 Plotagem Combinada\nBandas + PDOS/DOS", "bandos-plot.py"),
            ("📈 Plotagem DOS", "view.py"),
            ("📉 Plotagem Bandas", "bando.py"),
            ("⚡ Cálculo de Campo Elétrico", "control.py"),
            ("📋 Resultados de Campo", "tabel_2.py"),
            ("🔍 Extrair PDOS e DOS", "orbi.py"),
            ("🏗️ Relatório Estrutural", "layer.py"),
            ("🔢 Extrair Cargas", "charges.py")
        ]
        
        # Criar botões em grid 2x4
        for i, (text, script) in enumerate(buttons_info):
            row = i // 4
            col = i % 4
            
            btn = tk.Button(
                buttons_frame,
                text=text,
                font=('Arial', 10, 'bold'),
                bg='#3498db',
                fg='white',
                width=18,
                height=4,
                relief='raised',
                bd=3,
                command=lambda s=script: self.run_script(s),
                cursor='hand2'
            )
            btn.grid(row=row, column=col, padx=8, pady=8, sticky='nsew')
            
            # Configurar hover effects
            self.setup_button_hover(btn)
        
        # Configurar grid weights
        for i in range(4):
            buttons_frame.columnconfigure(i, weight=1)
        for i in range(2):
            buttons_frame.rowconfigure(i, weight=1)
        
        # Botões de controle de sessão
        self.create_session_controls(buttons_frame)
    
    def create_session_controls(self, parent):
        """Cria botões para controle de sessão"""
        session_frame = tk.Frame(parent, bg='#2c3e50')
        session_frame.grid(row=2, column=0, columnspan=4, pady=20, sticky='nsew')
        
        # Botão para iniciar sessão
        start_session_btn = tk.Button(
            session_frame,
            text="▶️ Auto-ativação de campos",
            font=('Arial', 10, 'bold'),
            bg='#27ae60',
            fg='white',
            width=20,
            height=2,
            command=self.start_new_session,
            cursor='hand2'
        )
        start_session_btn.pack(side=tk.LEFT, padx=10)
        
        # Botão para finalizar sessão
        end_session_btn = tk.Button(
            session_frame,
            text="⏹️ Desativar",
            font=('Arial', 10, 'bold'),
            bg='#e74c3c',
            fg='white',
            width=20,
            height=2,
            command=self.end_current_session,
            cursor='hand2'
        )
        end_session_btn.pack(side=tk.LEFT, padx=10)
        
        # Configurar hover para botões de sessão
        self.setup_button_hover(start_session_btn)
        self.setup_button_hover(end_session_btn)
    
    def start_new_session(self):
        """Inicia uma nova sessão"""
        if self.session_manager.create_session():
            messagebox.showinfo("Sessão", "Nova sessão iniciada com sucesso!")
            self.update_session_status()
            print("Nova sessão criada. control.py será aberto automaticamente na próxima inicialização.")
        else:
            messagebox.showerror("Erro", "Não foi possível iniciar a sessão.")
    
    def end_current_session(self):
        """Finaliza a sessão atual"""
        if self.session_manager.end_session():
            messagebox.showinfo("Sessão", "Sessão finalizada com sucesso!")
            self.update_session_status()
        else:
            messagebox.showinfo("Sessão", "Nenhuma sessão ativa para finalizar.")
    
    def setup_button_hover(self, button):
        """Configura efeitos hover para os botões"""
        original_bg = button['bg']
        
        def on_enter(e):
            if button['bg'] == '#3498db':  # Botões azuis
                button['bg'] = '#2980b9'
            elif button['bg'] == '#27ae60':  # Botões verdes
                button['bg'] = '#229954'
            elif button['bg'] == '#e74c3c':  # Botões vermelhos
                button['bg'] = '#c0392b'
            button['relief'] = 'sunken'
        
        def on_leave(e):
            button['bg'] = original_bg
            button['relief'] = 'raised'
        
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
    
    def create_footer(self, parent):
        """Cria o rodapé com informações e botão Sobre"""
        footer_frame = tk.Frame(parent, bg='#2c3e50')
        footer_frame.pack(fill=tk.X, pady=(20, 0))
        
        # Botão Sobre
        about_btn = tk.Button(
            footer_frame,
            text="ℹ️ Sobre",
            font=('Arial', 10, 'bold'),
            bg='#e67e22',
            fg='white',
            width=15,
            command=self.show_about,
            cursor='hand2'
        )
        about_btn.pack(pady=10)
        
        # Informações de copyright
        copyright_text = "© 2025 Donflow - Desenvolvido por Henrique L. Liberato"
        copyright_label = tk.Label(
            footer_frame,
            text=copyright_text,
            font=('Arial', 9),
            fg='#95a5a6',
            bg='#2c3e50'
        )
        copyright_label.pack()
        
        # Grupo
        group_label = tk.Label(
            footer_frame,
            text="Grupo de Nanofísica Computacional - GNC",
            font=('Arial', 9),
            fg='#95a5a6',
            bg='#2c3e50'
        )
        group_label.pack()
    
    def run_script(self, script_name):
        """Executa o script Python especificado"""
        script_path = os.path.join(BASE_DIR, "scripts", script_name)
        
        # Se for o control.py e houver sessão ativa, atualiza a atividade
        if script_name == "control.py" and self.session_manager.is_session_active():
            self.session_manager.update_session_activity()
        
        if not os.path.exists(script_path):
            # Se não encontrar, tenta sem a extensão .py
            script_path_no_ext = os.path.join(BASE_DIR, "scripts", script_name.replace('.py', ''))
            if os.path.exists(script_path_no_ext):
                script_path = script_path_no_ext
            else:
                messagebox.showwarning(
                    "Script não encontrado",
                    f"O script {script_name} não foi encontrado na pasta scripts.\n\n"
                    f"Caminho procurado: {script_path}"
                )
                return
        
        try:
            if sys.platform == "win32":
                # Windows
                subprocess.Popen([sys.executable, script_path], 
                               creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                # Linux/Mac
                subprocess.Popen([sys.executable, script_path])
            
            print(f"Script {script_name} executado com sucesso!")
            
        except Exception as e:
            messagebox.showerror(
                "Erro",
                f"Erro ao executar {script_name}:\n{str(e)}"
            )
    
    def show_about(self):
        """Mostra a janela Sobre"""
        about_window = tk.Toplevel(self.root)
        about_window.title("Sobre o Donflow")
        about_window.geometry("500x500")
        about_window.configure(bg='#34495e')
        about_window.resizable(False, False)
        
        # Centralizar janela
        about_window.transient(self.root)
        about_window.grab_set()
        
        # Conteúdo da janela Sobre
        content_frame = tk.Frame(about_window, bg='#34495e')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Título
        title_label = tk.Label(
            content_frame,
            text="Donflow",
            font=('Arial', 24, 'bold'),
            fg='#ecf0f1',
            bg='#34495e'
        )
        title_label.pack(pady=10)
        
        # Descrição
        description_text = """
Donflow é um software catalógico moderno desenvolvido para 
facilitar análises computacionais em nanofísica.

O software integra diversas ferramentas especializadas para:
• Processamento de dados de simulação
• Visualização de propriedades eletrônicas
• Cálculos de campo elétrico
• Análise estrutural de materiais

Sistema de Sessões:
• Sessões mantêm o estado dos cálculos
• control.py abre automaticamente se houver sessão ativa
• Permite continuar de onde parou

Desenvolvido para pesquisadores em nanociência e ciência 
de materiais, oferecendo uma interface unificada para 
múltiplas ferramentas computacionais.
        """
        
        desc_label = tk.Label(
            content_frame,
            text=description_text,
            font=('Arial', 10),
            justify=tk.LEFT,
            fg='#bdc3c7',
            bg='#34495e'
        )
        desc_label.pack(pady=15)
        
        # Contato
        contact_frame = tk.Frame(content_frame, bg='#34495e')
        contact_frame.pack(pady=15)
        
        contact_label = tk.Label(
            contact_frame,
            text="Para colaborações e feedback:",
            font=('Arial', 10, 'bold'),
            fg='#ecf0f1',
            bg='#34495e'
        )
        contact_label.pack()
        
        email_label = tk.Label(
            contact_frame,
            text="henrique.liberato@ufpi.edu.br",
            font=('Arial', 10, 'italic'),
            fg='#3498db',
            bg='#34495e',
            cursor='hand2'
        )
        email_label.pack()
        
        # Botão fechar
        close_btn = tk.Button(
            content_frame,
            text="Fechar",
            font=('Arial', 10, 'bold'),
            bg='#e74c3c',
            fg='white',
            width=15,
            command=about_window.destroy
        )
        close_btn.pack(pady=10)

def main():
    """Função principal"""
    try:
        root = tk.Tk()
        app = DonflowApp(root)
        root.mainloop()
    except Exception as e:
        print(f"Erro ao iniciar aplicação: {e}")
        input("Pressione Enter para sair...")

if __name__ == "__main__":
    main()
