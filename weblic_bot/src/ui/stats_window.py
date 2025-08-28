"""
Janela de estatísticas detalhadas
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
from typing import Optional
from models.bid_data import Statistics, ConnectionStatus
from bot.bid_controller import BidController
from utils.logger import get_logger
from utils.time_sync import time_sync

class StatsWindow:
    """Janela de estatísticas e informações detalhadas"""
    
    def __init__(self, parent, controller: BidController):
        self.logger = get_logger()
        self.parent = parent
        self.controller = controller
        self.is_open = True
        
        # Cria janela
        self.window = tk.Toplevel(parent)
        self._setup_window()
        self._create_widgets()
        
        # Inicia atualização automática
        self._schedule_update()
        
        # Centraliza na tela
        self._center_window()
    
    def _setup_window(self):
        """Configura a janela"""
        self.window.title("Estatísticas do Bot")
        self.window.geometry("700x600")
        self.window.resizable(True, True)
        self.window.transient(self.parent)
        
        # Protocol de fechamento
        self.window.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_widgets(self):
        """Cria os widgets da janela"""
        # Frame principal
        main_frame = ttk.Frame(self.window, padding="15")
        main_frame.pack(fill="both", expand=True)
        
        # Título
        title_label = ttk.Label(main_frame, text="Estatísticas do Bot", font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 15))
        
        # Notebook para abas
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill="both", expand=True)
        
        # 1. Aba Status Geral
        status_frame = ttk.Frame(notebook)
        notebook.add(status_frame, text="Status Geral")
        self._create_status_tab(status_frame)
        
        # 2. Aba Informações da Sessão
        session_frame = ttk.Frame(notebook)
        notebook.add(session_frame, text="Sessão Atual")
        self._create_session_tab(session_frame)
        
        # 3. Aba Histórico de Lances
        history_frame = ttk.Frame(notebook)
        notebook.add(history_frame, text="Histórico")
        self._create_history_tab(history_frame)
        
        # 4. Aba Sincronização de Tempo
        time_frame = ttk.Frame(notebook)
        notebook.add(time_frame, text="Sincronização")
        self._create_time_tab(time_frame)
        
        # Botão Atualizar
        update_button = ttk.Button(main_frame, text="Atualizar Agora", command=self._manual_update)
        update_button.pack(pady=(10, 0))
    
    def _create_status_tab(self, parent):
        """Cria aba de status geral"""
        # Frame com scroll
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        content_frame = ttk.Frame(scrollable_frame, padding="10")
        content_frame.pack(fill="both", expand=True)
        
        # Status da Conexão
        conn_frame = ttk.LabelFrame(content_frame, text="Status da Conexão", padding="10")
        conn_frame.pack(fill="x", pady=(0, 10))
        conn_frame.columnconfigure(1, weight=1)
        
        ttk.Label(conn_frame, text="Portal WebLic:").grid(row=0, column=0, sticky="w", pady=2)
        self.connection_status_label = ttk.Label(conn_frame, text="Verificando...", font=("Arial", 10, "bold"))
        self.connection_status_label.grid(row=0, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(conn_frame, text="Última verificação:").grid(row=1, column=0, sticky="w", pady=2)
        self.last_check_label = ttk.Label(conn_frame, text="Nunca")
        self.last_check_label.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=2)
        
        # Estatísticas de Lances
        bids_frame = ttk.LabelFrame(content_frame, text="Estatísticas de Lances", padding="10")
        bids_frame.pack(fill="x", pady=(0, 10))
        bids_frame.columnconfigure(1, weight=1)
        
        ttk.Label(bids_frame, text="Melhor lance atual:").grid(row=0, column=0, sticky="w", pady=2)
        self.current_best_bid_label = ttk.Label(bids_frame, text="R$ -", font=("Arial", 10, "bold"), foreground="blue")
        self.current_best_bid_label.grid(row=0, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(bids_frame, text="Nosso último lance:").grid(row=1, column=0, sticky="w", pady=2)
        self.our_last_bid_label = ttk.Label(bids_frame, text="R$ -", font=("Arial", 10, "bold"), foreground="green")
        self.our_last_bid_label.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(bids_frame, text="Total de lances nossos:").grid(row=2, column=0, sticky="w", pady=2)
        self.total_our_bids_label = ttk.Label(bids_frame, text="0")
        self.total_our_bids_label.grid(row=2, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(bids_frame, text="Total de lances oponentes:").grid(row=3, column=0, sticky="w", pady=2)
        self.total_opponent_bids_label = ttk.Label(bids_frame, text="0")
        self.total_opponent_bids_label.grid(row=3, column=1, sticky="w", padx=(10, 0), pady=2)
        
        # Tempo de Sessão
        time_frame = ttk.LabelFrame(content_frame, text="Tempo de Sessão", padding="10")
        time_frame.pack(fill="x", pady=(0, 10))
        time_frame.columnconfigure(1, weight=1)
        
        ttk.Label(time_frame, text="Início da sessão:").grid(row=0, column=0, sticky="w", pady=2)
        self.session_start_label = ttk.Label(time_frame, text="Não iniciada")
        self.session_start_label.grid(row=0, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(time_frame, text="Tempo decorrido:").grid(row=1, column=0, sticky="w", pady=2)
        self.session_duration_label = ttk.Label(time_frame, text="00:00:00")
        self.session_duration_label.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(time_frame, text="Tempo estimado para fim:").grid(row=2, column=0, sticky="w", pady=2)
        self.estimated_end_label = ttk.Label(time_frame, text="Desconhecido")
        self.estimated_end_label.grid(row=2, column=1, sticky="w", padx=(10, 0), pady=2)
    
    def _create_session_tab(self, parent):
        """Cria aba de informações da sessão"""
        content_frame = ttk.Frame(parent, padding="10")
        content_frame.pack(fill="both", expand=True)
        
        # Informações do Edital
        edital_frame = ttk.LabelFrame(content_frame, text="Dados do Edital", padding="10")
        edital_frame.pack(fill="x", pady=(0, 10))
        edital_frame.columnconfigure(1, weight=1)
        
        ttk.Label(edital_frame, text="Número do Edital:").grid(row=0, column=0, sticky="w", pady=2)
        self.edital_number_label = ttk.Label(edital_frame, text="-", font=("Arial", 10, "bold"))
        self.edital_number_label.grid(row=0, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(edital_frame, text="Ano do Edital:").grid(row=1, column=0, sticky="w", pady=2)
        self.edital_year_label = ttk.Label(edital_frame, text="-", font=("Arial", 10, "bold"))
        self.edital_year_label.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(edital_frame, text="Item:").grid(row=2, column=0, sticky="w", pady=2)
        self.item_number_label = ttk.Label(edital_frame, text="-", font=("Arial", 10, "bold"))
        self.item_number_label.grid(row=2, column=1, sticky="w", padx=(10, 0), pady=2)
        
        # Status da Disputa
        dispute_frame = ttk.LabelFrame(content_frame, text="Status da Disputa", padding="10")
        dispute_frame.pack(fill="x", pady=(0, 10))
        dispute_frame.columnconfigure(1, weight=1)
        
        ttk.Label(dispute_frame, text="Disputa ativa:").grid(row=0, column=0, sticky="w", pady=2)
        self.dispute_active_label = ttk.Label(dispute_frame, text="Não")
        self.dispute_active_label.grid(row=0, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(dispute_frame, text="Tempo restante:").grid(row=1, column=0, sticky="w", pady=2)
        self.time_remaining_label = ttk.Label(dispute_frame, text="00:00", font=("Arial", 12, "bold"), foreground="red")
        self.time_remaining_label.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=2)
        
        # Configurações Ativas
        config_frame = ttk.LabelFrame(content_frame, text="Configurações Ativas", padding="10")
        config_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Treeview para configurações
        config_tree = ttk.Treeview(config_frame, columns=("value",), show="tree headings", height=8)
        config_tree.heading("#0", text="Configuração")
        config_tree.heading("value", text="Valor")
        config_tree.column("#0", width=200)
        config_tree.column("value", width=150)
        
        # Scrollbar para treeview
        config_scrollbar = ttk.Scrollbar(config_frame, orient="vertical", command=config_tree.yview)
        config_tree.configure(yscrollcommand=config_scrollbar.set)
        
        config_tree.pack(side="left", fill="both", expand=True)
        config_scrollbar.pack(side="right", fill="y")
        
        self.config_tree = config_tree
    
    def _create_history_tab(self, parent):
        """Cria aba de histórico de lances"""
        content_frame = ttk.Frame(parent, padding="10")
        content_frame.pack(fill="both", expand=True)
        
        # Frame de controles
        controls_frame = ttk.Frame(content_frame)
        controls_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(controls_frame, text="Histórico de Lances:").pack(side="left")
        
        refresh_button = ttk.Button(controls_frame, text="Atualizar", command=self._refresh_history)
        refresh_button.pack(side="right")
        
        clear_button = ttk.Button(controls_frame, text="Limpar", command=self._clear_history)
        clear_button.pack(side="right", padx=(0, 5))
        
        # Treeview para histórico
        columns = ("time", "value", "bidder", "type")
        self.history_tree = ttk.Treeview(content_frame, columns=columns, show="headings", height=15)
        
        self.history_tree.heading("time", text="Horário")
        self.history_tree.heading("value", text="Valor")
        self.history_tree.heading("bidder", text="Licitante")
        self.history_tree.heading("type", text="Tipo")
        
        self.history_tree.column("time", width=120)
        self.history_tree.column("value", width=100)
        self.history_tree.column("bidder", width=120)
        self.history_tree.column("type", width=80)
        
        # Scrollbars
        history_v_scrollbar = ttk.Scrollbar(content_frame, orient="vertical", command=self.history_tree.yview)
        history_h_scrollbar = ttk.Scrollbar(content_frame, orient="horizontal", command=self.history_tree.xview)
        
        self.history_tree.configure(
            yscrollcommand=history_v_scrollbar.set,
            xscrollcommand=history_h_scrollbar.set
        )
        
        # Grid layout para treeview e scrollbars
        self.history_tree.grid(row=0, column=0, sticky="nsew")
        history_v_scrollbar.grid(row=0, column=1, sticky="ns")
        history_h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)
        
        # Frame para estatísticas do histórico
        stats_frame = ttk.LabelFrame(content_frame, text="Resumo", padding="10")
        stats_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        stats_frame.columnconfigure(1, weight=1)
        stats_frame.columnconfigure(3, weight=1)
        
        ttk.Label(stats_frame, text="Total de lances:").grid(row=0, column=0, sticky="w")
        self.total_history_bids_label = ttk.Label(stats_frame, text="0", font=("Arial", 10, "bold"))
        self.total_history_bids_label.grid(row=0, column=1, sticky="w", padx=(10, 20))
        
        ttk.Label(stats_frame, text="Nossos lances:").grid(row=0, column=2, sticky="w")
        self.our_history_bids_label = ttk.Label(stats_frame, text="0", font=("Arial", 10, "bold"), foreground="green")
        self.our_history_bids_label.grid(row=0, column=3, sticky="w", padx=(10, 0))
    
    def _create_time_tab(self, parent):
        """Cria aba de sincronização de tempo"""
        content_frame = ttk.Frame(parent, padding="10")
        content_frame.pack(fill="both", expand=True)
        
        # Informações de Sincronização
        sync_frame = ttk.LabelFrame(content_frame, text="Sincronização NTP", padding="10")
        sync_frame.pack(fill="x", pady=(0, 10))
        sync_frame.columnconfigure(1, weight=1)
        
        ttk.Label(sync_frame, text="Status da sincronização:").grid(row=0, column=0, sticky="w", pady=2)
        self.sync_status_label = ttk.Label(sync_frame, text="Verificando...", font=("Arial", 10, "bold"))
        self.sync_status_label.grid(row=0, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(sync_frame, text="Última sincronização:").grid(row=1, column=0, sticky="w", pady=2)
        self.last_sync_label = ttk.Label(sync_frame, text="Nunca")
        self.last_sync_label.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(sync_frame, text="Offset do servidor:").grid(row=2, column=0, sticky="w", pady=2)
        self.time_offset_label = ttk.Label(sync_frame, text="0.000s")
        self.time_offset_label.grid(row=2, column=1, sticky="w", padx=(10, 0), pady=2)
        
        # Horários
        time_frame = ttk.LabelFrame(content_frame, text="Horários", padding="10")
        time_frame.pack(fill="x", pady=(0, 10))
        time_frame.columnconfigure(1, weight=1)
        
        ttk.Label(time_frame, text="Hora local:").grid(row=0, column=0, sticky="w", pady=2)
        self.local_time_label = ttk.Label(time_frame, text="--:--:--", font=("Arial", 12, "bold"))
        self.local_time_label.grid(row=0, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(time_frame, text="Hora de Brasília:").grid(row=1, column=0, sticky="w", pady=2)
        self.brasilia_time_label = ttk.Label(time_frame, text="--:--:--", font=("Arial", 12, "bold"), foreground="blue")
        self.brasilia_time_label.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=2)
        
        # Botão de sincronização manual
        sync_button = ttk.Button(content_frame, text="Sincronizar Agora", command=self._manual_sync)
        sync_button.pack(pady=(10, 0))
        
        # Informações adicionais
        info_frame = ttk.LabelFrame(content_frame, text="Informações", padding="10")
        info_frame.pack(fill="both", expand=True, pady=(10, 0))
        
        info_text = """A sincronização de tempo é importante para garantir a precisão dos lances automáticos.

O sistema tenta sincronizar automaticamente com servidores NTP brasileiros a cada 30 minutos.

Servidores utilizados:
• pool.ntp.br
• a.ntp.br, b.ntp.br, c.ntp.br
• pool.ntp.org (fallback)

O offset mostrado é a diferença entre o relógio local e o servidor NTP em segundos."""
        
        info_label = ttk.Label(info_frame, text=info_text, justify="left", font=("Arial", 9))
        info_label.pack(anchor="w")
    
    def update_stats(self, statistics: Statistics):
        """Atualiza estatísticas na interface"""
        try:
            # Aba Status Geral
            self._update_status_tab(statistics)
            
            # Aba Sessão
            self._update_session_tab()
            
            # Aba Histórico
            self._update_history_tab()
            
            # Aba Tempo
            self._update_time_tab()
            
        except Exception as e:
            self.logger.error(f"Erro ao atualizar estatísticas: {e}")
    
    def _update_status_tab(self, statistics: Statistics):
        """Atualiza aba de status"""
        # Status da conexão
        status_map = {
            ConnectionStatus.CONNECTED: ("🟢 Conectado", "green"),
            ConnectionStatus.UNSTABLE: ("🟡 Instável", "orange"),
            ConnectionStatus.DISCONNECTED: ("🔴 Desconectado", "red")
        }
        
        status_text, status_color = status_map.get(
            statistics.connection_status,
            ("❓ Desconhecido", "gray")
        )
        
        self.connection_status_label.config(text=status_text, foreground=status_color)
        self.last_check_label.config(text=datetime.now().strftime("%H:%M:%S"))
        
        # Lances
        if statistics.current_best_bid_value:
            self.current_best_bid_label.config(text=f"R$ {statistics.current_best_bid_value:,.2f}")
        
        if statistics.our_last_bid_value:
            self.our_last_bid_label.config(text=f"R$ {statistics.our_last_bid_value:,.2f}")
        
        self.total_our_bids_label.config(text=str(statistics.total_bids_placed))
        self.total_opponent_bids_label.config(text=str(statistics.total_opponents_bids))
        
        # Tempo
        self.session_start_label.config(text=statistics.session_start_time.strftime("%H:%M:%S"))
        
        duration = datetime.now() - statistics.session_start_time
        duration_str = str(duration).split('.')[0]  # Remove microssegundos
        self.session_duration_label.config(text=duration_str)
        
        if statistics.estimated_end_time:
            self.estimated_end_label.config(text=statistics.estimated_end_time.strftime("%H:%M:%S"))
    
    def _update_session_tab(self):
        """Atualiza aba de sessão"""
        session = self.controller.get_session()
        config = self.controller.config
        
        if session:
            self.edital_number_label.config(text=str(session.edital_number))
            self.edital_year_label.config(text=str(session.edital_year))
            self.item_number_label.config(text=str(session.item_number))
            
            if session.is_active:
                self.dispute_active_label.config(text="✅ Sim", foreground="green")
            else:
                self.dispute_active_label.config(text="❌ Não", foreground="red")
            
            # Tempo restante
            if session.time_remaining:
                minutes = session.time_remaining // 60
                seconds = session.time_remaining % 60
                time_str = f"{minutes:02d}:{seconds:02d}"
                color = "red" if session.time_remaining <= 60 else "orange" if session.time_remaining <= 300 else "black"
                self.time_remaining_label.config(text=time_str, foreground=color)
        
        # Configurações ativas
        self._update_config_tree(config)
    
    def _update_config_tree(self, config):
        """Atualiza árvore de configurações"""
        if not config:
            return
        
        # Limpa árvore
        for item in self.config_tree.get_children():
            self.config_tree.delete(item)
        
        # Adiciona configurações
        configs = [
            ("Intervalo mínimo entre lances", f"{config.min_interval_between_bids}s"),
            ("Valor mínimo de lance", f"R$ {config.minimum_bid_value:,.2f}"),
            ("Momentos dos lances", f"{len(config.bid_moments)} momentos"),
            ("Cobertura automática", "Habilitada" if config.auto_coverage_enabled else "Desabilitada"),
            ("Lance mínimo automático", "Habilitado" if config.auto_minimum_bid_enabled else "Desabilitado"),
        ]
        
        for name, value in configs:
            self.config_tree.insert("", "end", text=name, values=(value,))
        
        if config.bid_moments:
            moments_parent = self.config_tree.insert("", "end", text="Momentos específicos", values=("",))
            for moment in sorted(config.bid_moments, reverse=True):
                self.config_tree.insert(moments_parent, "end", text=f"  {moment}s antes do fim", values=("",))
    
    def _update_history_tab(self):
        """Atualiza aba de histórico"""
        session = self.controller.get_session()
        
        if not session:
            return
        
        # Limpa histórico atual
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        # Adiciona lances do histórico
        our_count = 0
        for bid in reversed(session.bid_history):  # Mais recentes primeiro
            bid_type = "Nosso" if bid.is_our_bid else "Oponente"
            color = "green" if bid.is_our_bid else "black"
            
            if bid.is_our_bid:
                our_count += 1
            
            item = self.history_tree.insert("", "end", values=(
                bid.timestamp.strftime("%H:%M:%S"),
                f"R$ {bid.value:,.2f}",
                bid.bidder,
                bid_type
            ))
            
            # Configura cor baseada no tipo
            if bid.is_our_bid:
                self.history_tree.set(item, "bidder", "✅ " + bid.bidder)
        
        # Atualiza estatísticas do histórico
        total_bids = len(session.bid_history)
        self.total_history_bids_label.config(text=str(total_bids))
        self.our_history_bids_label.config(text=str(our_count))
    
    def _update_time_tab(self):
        """Atualiza aba de sincronização de tempo"""
        sync_status = time_sync.get_sync_status()
        
        # Status da sincronização
        if sync_status['is_synced']:
            self.sync_status_label.config(text="✅ Sincronizado", foreground="green")
        else:
            if sync_status['ntp_available']:
                self.sync_status_label.config(text="⚠️ Não sincronizado", foreground="orange")
            else:
                self.sync_status_label.config(text="❌ NTP indisponível", foreground="red")
        
        # Última sincronização
        if sync_status['last_sync']:
            self.last_sync_label.config(text=sync_status['last_sync'].strftime("%H:%M:%S"))
        
        # Offset
        self.time_offset_label.config(text=f"{sync_status['offset_seconds']:+.3f}s")
        
        # Horários atuais
        now = datetime.now()
        brasilia_time = sync_status['current_brasilia_time']
        
        self.local_time_label.config(text=now.strftime("%H:%M:%S"))
        self.brasilia_time_label.config(text=brasilia_time.strftime("%H:%M:%S"))
    
    def _refresh_history(self):
        """Atualiza histórico manualmente"""
        self._update_history_tab()
    
    def _clear_history(self):
        """Limpa histórico (apenas visual)"""
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        self.total_history_bids_label.config(text="0")
        self.our_history_bids_label.config(text="0")
    
    def _manual_sync(self):
        """Executa sincronização manual"""
        import threading
        
        def sync_thread():
            success = time_sync.sync_time()
            # Atualiza UI na thread principal
            self.window.after(0, lambda: self._handle_sync_result(success))
        
        threading.Thread(target=sync_thread, daemon=True).start()
    
    def _handle_sync_result(self, success: bool):
        """Manipula resultado da sincronização"""
        if success:
            self._update_time_tab()
        else:
            self.sync_status_label.config(text="❌ Falha na sincronização", foreground="red")
    
    def _manual_update(self):
        """Atualização manual de todas as estatísticas"""
        statistics = self.controller.get_statistics()
        self.update_stats(statistics)
    
    def _schedule_update(self):
        """Agenda próxima atualização automática"""
        if self.is_open:
            self._manual_update()
            # Agenda próxima atualização em 2 segundos
            self.window.after(2000, self._schedule_update)
    
    def _center_window(self):
        """Centraliza a janela na tela"""
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (self.window.winfo_width() // 2)
        y = (self.window.winfo_screenheight() // 2) - (self.window.winfo_height() // 2)
        self.window.geometry(f"+{x}+{y}")
    
    def _on_closing(self):
        """Callback de fechamento da janela"""
        self.is_open = False
        self.window.destroy()
    
    def focus(self):
        """Traz a janela para foco"""
        self.window.lift()
        self.window.focus_force()
    
    def close(self):
        """Fecha a janela programaticamente"""
        if self.is_open:
            self._on_closing()