"""
Janela principal da aplicação WebLic Bot
"""

import tkinter as tk
from tkinter import ttk, messagebox
import asyncio
import threading
from typing import Optional
from bot.bid_controller import BidController
from models.bid_data import BidConfiguration, ConnectionStatus
from ui.config_window import ConfigWindow
from ui.stats_window import StatsWindow
from ui.logs_window import LogsWindow
from utils.logger import get_logger

class MainWindow:
    """Janela principal da aplicação"""
    
    def __init__(self):
        self.logger = get_logger()
        self.controller = BidController()
        self.root = tk.Tk()
        self.config_window: Optional[ConfigWindow] = None
        self.stats_window: Optional[StatsWindow] = None
        self.logs_window: Optional[LogsWindow] = None
        self.current_config: Optional[BidConfiguration] = None
        self.is_logged_in = False
        self.is_running = False
        
        self._setup_window()
        self._create_widgets()
        self._setup_callbacks()
        
        # Inicializa o controlador em thread separada
        threading.Thread(target=self._initialize_controller, daemon=True).start()
    
    def _setup_window(self):
        """Configura a janela principal"""
        self.root.title("WebLic Bot - Sistema de Lances Automatizado")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # Ícone e estilo
        try:
            self.root.iconbitmap("assets/icon.ico")
        except:
            pass  # Ícone não encontrado
        
        # Estilo
        style = ttk.Style()
        style.theme_use('clam')
    
    def _create_widgets(self):
        """Cria os widgets da interface"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configura grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Título
        title_label = ttk.Label(main_frame, text="WebLic Bot", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Status da conexão
        status_frame = ttk.LabelFrame(main_frame, text="Status da Conexão", padding="10")
        status_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        status_frame.columnconfigure(1, weight=1)
        
        ttk.Label(status_frame, text="Portal:").grid(row=0, column=0, sticky=tk.W)
        self.status_label = ttk.Label(status_frame, text="Desconectado", foreground="red")
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        # Frame de login
        self.login_frame = ttk.LabelFrame(main_frame, text="Acesso ao Portal", padding="10")
        self.login_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        self.login_frame.columnconfigure(1, weight=1)
        
        # CPF/CNPJ
        ttk.Label(self.login_frame, text="CPF/CNPJ:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.cpf_entry = ttk.Entry(self.login_frame, width=20)
        self.cpf_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=(0, 5))
        
        # Senha
        ttk.Label(self.login_frame, text="Senha:").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.password_entry = ttk.Entry(self.login_frame, width=20, show="*")
        self.password_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=(0, 5))
        
        # Botão conectar
        self.connect_button = ttk.Button(self.login_frame, text="CONECTAR", command=self._on_connect)
        self.connect_button.grid(row=2, column=0, columnspan=2, pady=(10, 0))
        
        # Frame de edital (inicialmente oculto)
        self.edital_frame = ttk.LabelFrame(main_frame, text="Configuração do Edital", padding="10")
        self.edital_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        self.edital_frame.columnconfigure(1, weight=1)
        
        # Número do edital
        ttk.Label(self.edital_frame, text="Número do Edital:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.edital_number_entry = ttk.Entry(self.edital_frame, width=15)
        self.edital_number_entry.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        
        # Ano do edital
        ttk.Label(self.edital_frame, text="Ano do Edital:").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.edital_year_entry = ttk.Entry(self.edital_frame, width=15)
        self.edital_year_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        
        # Item do edital
        ttk.Label(self.edital_frame, text="Número do Item:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.item_number_entry = ttk.Entry(self.edital_frame, width=15)
        self.item_number_entry.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        
        # Botão configurar
        self.setup_button = ttk.Button(self.edital_frame, text="CONFIGURAR SESSÃO", command=self._on_setup_session)
        self.setup_button.grid(row=3, column=0, columnspan=2, pady=(10, 0))
        
        # Frame de controles (inicialmente oculto)
        self.controls_frame = ttk.LabelFrame(main_frame, text="Controles do Bot", padding="10")
        self.controls_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Botões de controle
        controls_button_frame = ttk.Frame(self.controls_frame)
        controls_button_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E))
        controls_button_frame.columnconfigure(0, weight=1)
        controls_button_frame.columnconfigure(1, weight=1)
        controls_button_frame.columnconfigure(2, weight=1)
        
        self.config_button = ttk.Button(controls_button_frame, text="Configurações", command=self._on_open_config)
        self.config_button.grid(row=0, column=0, padx=(0, 5), sticky=(tk.W, tk.E))
        
        self.stats_button = ttk.Button(controls_button_frame, text="Estatísticas", command=self._on_open_stats)
        self.stats_button.grid(row=0, column=1, padx=(5, 5), sticky=(tk.W, tk.E))
        
        self.logs_button = ttk.Button(controls_button_frame, text="Logs", command=self._on_open_logs)
        self.logs_button.grid(row=0, column=2, padx=(5, 0), sticky=(tk.W, tk.E))
        
        # Botão Start/Stop
        self.start_stop_button = ttk.Button(self.controls_frame, text="INICIAR BOT", command=self._on_toggle_bot)
        self.start_stop_button.grid(row=1, column=0, columnspan=2, pady=(10, 0), sticky=(tk.W, tk.E))
        
        # Informações básicas
        info_frame = ttk.LabelFrame(main_frame, text="Informações", padding="10")
        info_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        info_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
        ttk.Label(info_frame, text="Melhor Lance Atual:").grid(row=0, column=0, sticky=tk.W)
        self.best_bid_label = ttk.Label(info_frame, text="R$ -", font=("Arial", 10, "bold"))
        self.best_bid_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        ttk.Label(info_frame, text="Nosso Último Lance:").grid(row=1, column=0, sticky=tk.W)
        self.our_bid_label = ttk.Label(info_frame, text="R$ -", font=("Arial", 10, "bold"))
        self.our_bid_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0))
        
        ttk.Label(info_frame, text="Status do Bot:").grid(row=2, column=0, sticky=tk.W)
        self.bot_status_label = ttk.Label(info_frame, text="Parado", foreground="red")
        self.bot_status_label.grid(row=2, column=1, sticky=tk.W, padx=(10, 0))
        
        # Inicialmente oculta frames que precisam de login
        self._hide_authenticated_sections()
    
    def _setup_callbacks(self):
        """Configura callbacks do controlador"""
        self.controller.set_callbacks(
            on_status_update=self._on_status_update,
            on_bid_update=self._on_bid_update,
            on_log_update=self._on_log_update
        )
        
        # Bind do Enter nos campos de login
        self.password_entry.bind('<Return>', lambda e: self._on_connect())
        
        # Protocol de fechamento da janela
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _initialize_controller(self):
        """Inicializa o controlador em thread separada"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            success = loop.run_until_complete(self.controller.initialize())
            
            if success:
                self.logger.info("Controlador inicializado com sucesso")
            else:
                self.logger.error("Falha ao inicializar controlador")
                
        except Exception as e:
            self.logger.error(f"Erro ao inicializar controlador: {e}")
    
    def _hide_authenticated_sections(self):
        """Oculta seções que precisam de autenticação"""
        self.edital_frame.grid_remove()
        self.controls_frame.grid_remove()
    
    def _show_authenticated_sections(self):
        """Mostra seções que precisam de autenticação"""
        self.edital_frame.grid()
        self.controls_frame.grid_remove()  # Só mostra após configurar sessão
    
    def _show_control_sections(self):
        """Mostra seções de controle do bot"""
        self.controls_frame.grid()
    
    def _on_connect(self):
        """Callback do botão conectar"""
        cpf_cnpj = self.cpf_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not cpf_cnpj or not password:
            messagebox.showerror("Erro", "Por favor, preencha CPF/CNPJ e senha")
            return
        
        # Desabilita botão durante conexão
        self.connect_button.config(state='disabled', text='Conectando...')
        
        # Executa login em thread separada
        def do_login():
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                success = loop.run_until_complete(self.controller.login(cpf_cnpj, password))
                
                # Atualiza UI na thread principal
                self.root.after(0, self._handle_login_result, success)
                
            except Exception as e:
                self.logger.error(f"Erro durante login: {e}")
                self.root.after(0, self._handle_login_result, False)
        
        threading.Thread(target=do_login, daemon=True).start()
    
    def _handle_login_result(self, success: bool):
        """Manipula resultado do login"""
        self.connect_button.config(state='normal', text='CONECTAR')
        
        if success:
            self.is_logged_in = True
            self.status_label.config(text="Conectado", foreground="green")
            self._show_authenticated_sections()
            messagebox.showinfo("Sucesso", "Login realizado com sucesso!")
        else:
            messagebox.showerror("Erro", "Falha no login. Verifique suas credenciais.")
    
    def _on_setup_session(self):
        """Callback para configurar sessão"""
        try:
            edital_number = int(self.edital_number_entry.get())
            edital_year = int(self.edital_year_entry.get())
            item_number = int(self.item_number_entry.get())
        except ValueError:
            messagebox.showerror("Erro", "Por favor, preencha todos os campos com valores válidos")
            return
        
        # Cria configuração temporária para setup
        temp_config = BidConfiguration(
            cpf_cnpj=self.cpf_entry.get(),
            password=self.password_entry.get(),
            edital_number=edital_number,
            edital_year=edital_year,
            item_number=item_number,
            min_interval_between_bids=1.0,  # Valores padrão
            minimum_bid_value=0.01,
            bid_moments=[],
            auto_coverage_enabled=False,
            auto_coverage_value=0.01,
            auto_minimum_bid_enabled=False,
            auto_minimum_bid_time=60
        )
        
        # Desabilita botão durante setup
        self.setup_button.config(state='disabled', text='Configurando...')
        
        # Executa setup em thread separada
        def do_setup():
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                success = loop.run_until_complete(self.controller.setup_session(temp_config))
                
                # Atualiza UI na thread principal
                self.root.after(0, self._handle_setup_result, success, temp_config)
                
            except Exception as e:
                self.logger.error(f"Erro durante setup da sessão: {e}")
                self.root.after(0, self._handle_setup_result, False, None)
        
        threading.Thread(target=do_setup, daemon=True).start()
    
    def _handle_setup_result(self, success: bool, config: BidConfiguration):
        """Manipula resultado do setup da sessão"""
        self.setup_button.config(state='normal', text='CONFIGURAR SESSÃO')
        
        if success:
            self.current_config = config
            self._show_control_sections()
            messagebox.showinfo("Sucesso", "Sessão configurada com sucesso! Configure os parâmetros de lance.")
        else:
            messagebox.showerror("Erro", "Falha ao configurar sessão. Verifique se o edital existe e você possui lance prévio no item.")
    
    def _on_open_config(self):
        """Abre janela de configurações"""
        if self.config_window is None or not self.config_window.is_open:
            self.config_window = ConfigWindow(self.root, self.current_config, self._on_config_saved)
        else:
            self.config_window.focus()
    
    def _on_config_saved(self, config: BidConfiguration):
        """Callback quando configuração é salva"""
        self.current_config = config
        self.logger.info("Configurações salvas com sucesso")
    
    def _on_open_stats(self):
        """Abre janela de estatísticas"""
        if self.stats_window is None or not self.stats_window.is_open:
            self.stats_window = StatsWindow(self.root, self.controller)
        else:
            self.stats_window.focus()
    
    def _on_open_logs(self):
        """Abre janela de logs"""
        if self.logs_window is None or not self.logs_window.is_open:
            self.logs_window = LogsWindow(self.root)
        else:
            self.logs_window.focus()
    
    def _on_toggle_bot(self):
        """Callback para iniciar/parar bot"""
        if not self.current_config:
            messagebox.showerror("Erro", "Configure os parâmetros de lance antes de iniciar o bot")
            self._on_open_config()
            return
        
        if not self.is_running:
            # Iniciar bot
            self.is_running = True
            self.start_stop_button.config(text="PARAR BOT", style="Accent.TButton")
            self.bot_status_label.config(text="Executando", foreground="green")
            
            self.controller.start_monitoring()
            self.logger.info("Bot iniciado")
            
        else:
            # Parar bot
            self.is_running = False
            self.start_stop_button.config(text="INICIAR BOT", style="TButton")
            self.bot_status_label.config(text="Parado", foreground="red")
            
            self.controller.stop_monitoring()
            self.logger.info("Bot parado")
    
    def _on_status_update(self, statistics):
        """Callback para atualização de status"""
        try:
            # Atualiza status da conexão
            status_map = {
                ConnectionStatus.CONNECTED: ("Conectado", "green"),
                ConnectionStatus.UNSTABLE: ("Instável", "orange"),
                ConnectionStatus.DISCONNECTED: ("Desconectado", "red")
            }
            
            status_text, status_color = status_map.get(
                statistics.connection_status, 
                ("Desconhecido", "gray")
            )
            
            self.status_label.config(text=status_text, foreground=status_color)
            
            # Atualiza valores dos lances
            if statistics.current_best_bid_value:
                self.best_bid_label.config(text=f"R$ {statistics.current_best_bid_value:,.2f}")
            
            if statistics.our_last_bid_value:
                self.our_bid_label.config(text=f"R$ {statistics.our_last_bid_value:,.2f}")
            
            # Atualiza janelas filhas se abertas
            if self.stats_window and self.stats_window.is_open:
                self.stats_window.update_stats(statistics)
                
        except Exception as e:
            self.logger.error(f"Erro ao atualizar status na UI: {e}")
    
    def _on_bid_update(self, bid_info):
        """Callback para atualização de lances"""
        # TODO: Implementar se necessário
        pass
    
    def _on_log_update(self, log_message):
        """Callback para atualização de logs"""
        # Atualiza janela de logs se aberta
        if self.logs_window and self.logs_window.is_open:
            self.logs_window.add_log(log_message)
    
    def _on_closing(self):
        """Callback para fechamento da aplicação"""
        if self.is_running:
            if messagebox.askokcancel("Sair", "O bot está em execução. Deseja parar e sair?"):
                self._shutdown_application()
            else:
                return
        else:
            self._shutdown_application()
    
    def _shutdown_application(self):
        """Finaliza a aplicação"""
        try:
            # Para o bot se estiver rodando
            if self.is_running:
                self.controller.stop_monitoring()
            
            # Fecha janelas filhas
            if self.config_window:
                self.config_window.close()
            if self.stats_window:
                self.stats_window.close()
            if self.logs_window:
                self.logs_window.close()
            
            # Finaliza controlador em thread separada para não travar a UI
            def shutdown_controller():
                try:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    loop.run_until_complete(self.controller.shutdown())
                except Exception as e:
                    self.logger.error(f"Erro ao finalizar controlador: {e}")
            
            threading.Thread(target=shutdown_controller, daemon=True).start()
            
            # Fecha aplicação
            self.root.quit()
            self.root.destroy()
            
        except Exception as e:
            self.logger.error(f"Erro ao finalizar aplicação: {e}")
            self.root.quit()
    
    def run(self):
        """Inicia o loop principal da aplicação"""
        try:
            self.logger.info("Iniciando interface gráfica")
            self.root.mainloop()
        except Exception as e:
            self.logger.error(f"Erro na interface gráfica: {e}")
            raise