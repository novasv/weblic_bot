"""
Janela de configurações do bot de lances
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable, List
from models.bid_data import BidConfiguration
from utils.logger import get_logger

class ConfigWindow:
    """Janela de configurações avançadas do bot"""
    
    def __init__(self, parent, current_config: Optional[BidConfiguration], 
                 on_save_callback: Callable[[BidConfiguration], None]):
        self.logger = get_logger()
        self.parent = parent
        self.current_config = current_config
        self.on_save_callback = on_save_callback
        self.is_open = True
        
        # Cria janela
        self.window = tk.Toplevel(parent)
        self._setup_window()
        self._create_widgets()
        self._load_current_config()
        
        # Centraliza na tela
        self._center_window()
    
    def _setup_window(self):
        """Configura a janela"""
        self.window.title("Configurações do Bot")
        self.window.geometry("500x600")
        self.window.resizable(False, False)
        self.window.transient(self.parent)
        self.window.grab_set()
        
        # Protocol de fechamento
        self.window.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_widgets(self):
        """Cria os widgets da janela"""
        # Frame principal com scroll
        canvas = tk.Canvas(self.window)
        scrollbar = ttk.Scrollbar(self.window, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Empacota canvas e scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Frame principal para conteúdo
        main_frame = ttk.Frame(scrollable_frame, padding="15")
        main_frame.pack(fill="both", expand=True)
        
        # Título
        title_label = ttk.Label(main_frame, text="Configurações do Bot", font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 15))
        
        # 1. Configurações básicas
        basic_frame = ttk.LabelFrame(main_frame, text="Configurações Básicas", padding="10")
        basic_frame.pack(fill="x", pady=(0, 10))
        
        # Intervalo mínimo entre lances
        ttk.Label(basic_frame, text="Intervalo mínimo entre lances (segundos):").pack(anchor="w")
        self.min_interval_var = tk.StringVar(value="1.0")
        interval_frame = ttk.Frame(basic_frame)
        interval_frame.pack(fill="x", pady=(5, 10))
        ttk.Entry(interval_frame, textvariable=self.min_interval_var, width=10).pack(side="left")
        ttk.Label(interval_frame, text="(Recomendado: 1-3 segundos)").pack(side="left", padx=(10, 0))
        
        # Valor mínimo de lance
        ttk.Label(basic_frame, text="Valor mínimo de lance (R$):").pack(anchor="w")
        self.min_bid_var = tk.StringVar(value="0.01")
        min_bid_frame = ttk.Frame(basic_frame)
        min_bid_frame.pack(fill="x", pady=(5, 0))
        ttk.Entry(min_bid_frame, textvariable=self.min_bid_var, width=15).pack(side="left")
        ttk.Label(min_bid_frame, text="(Valor limite para seus lances)").pack(side="left", padx=(10, 0))
        
        # 2. Momentos dos lances
        moments_frame = ttk.LabelFrame(main_frame, text="Momentos para Lances Automáticos", padding="10")
        moments_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(moments_frame, text="Segundos antes do fim da disputa para dar lances:").pack(anchor="w")
        ttk.Label(moments_frame, text="(Digite os valores separados por vírgula, ex: 300,180,60,30,10)", 
                 font=("Arial", 8)).pack(anchor="w", pady=(0, 5))
        
        self.bid_moments_var = tk.StringVar(value="300,180,60,30,10")
        self.bid_moments_entry = tk.Text(moments_frame, height=3, width=50)
        self.bid_moments_entry.pack(fill="x", pady=(5, 0))
        
        # 3. Cobertura automática
        coverage_frame = ttk.LabelFrame(main_frame, text="Cobertura Automática", padding="10")
        coverage_frame.pack(fill="x", pady=(0, 10))
        
        self.auto_coverage_var = tk.BooleanVar(value=False)
        coverage_check = ttk.Checkbutton(
            coverage_frame, 
            text="Habilitar cobertura automática instantânea",
            variable=self.auto_coverage_var,
            command=self._toggle_coverage_options
        )
        coverage_check.pack(anchor="w", pady=(0, 10))
        
        ttk.Label(coverage_frame, text="Quando um oponente der um lance, o bot automaticamente cobrirá").pack(anchor="w")
        
        # Frame para opções de cobertura
        self.coverage_options_frame = ttk.Frame(coverage_frame)
        self.coverage_options_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Label(self.coverage_options_frame, text="Valor de cobertura (R$):").pack(anchor="w")
        coverage_value_frame = ttk.Frame(self.coverage_options_frame)
        coverage_value_frame.pack(fill="x", pady=(5, 0))
        
        self.coverage_value_var = tk.StringVar(value="0.01")
        self.coverage_value_entry = ttk.Entry(coverage_value_frame, textvariable=self.coverage_value_var, width=15)
        self.coverage_value_entry.pack(side="left")
        ttk.Label(coverage_value_frame, text="(Valor a ser reduzido do lance oponente)").pack(side="left", padx=(10, 0))
        
        # 4. Lance mínimo automático
        auto_min_frame = ttk.LabelFrame(main_frame, text="Lance Mínimo Automático", padding="10")
        auto_min_frame.pack(fill="x", pady=(0, 10))
        
        self.auto_min_bid_var = tk.BooleanVar(value=False)
        auto_min_check = ttk.Checkbutton(
            auto_min_frame,
            text="Habilitar lance mínimo automático",
            variable=self.auto_min_bid_var,
            command=self._toggle_auto_min_options
        )
        auto_min_check.pack(anchor="w", pady=(0, 10))
        
        ttk.Label(auto_min_frame, text="Dar lance mínimo quando faltar tempo determinado").pack(anchor="w")
        
        # Frame para opções de lance mínimo
        self.auto_min_options_frame = ttk.Frame(auto_min_frame)
        self.auto_min_options_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Label(self.auto_min_options_frame, text="Segundos antes do fim:").pack(anchor="w")
        auto_min_time_frame = ttk.Frame(self.auto_min_options_frame)
        auto_min_time_frame.pack(fill="x", pady=(5, 0))
        
        self.auto_min_time_var = tk.StringVar(value="60")
        self.auto_min_time_entry = ttk.Entry(auto_min_time_frame, textvariable=self.auto_min_time_var, width=10)
        self.auto_min_time_entry.pack(side="left")
        ttk.Label(auto_min_time_frame, text="(Quando ativar o lance mínimo)").pack(side="left", padx=(10, 0))
        
        # 5. Configurações de som
        sound_frame = ttk.LabelFrame(main_frame, text="Notificações Sonoras", padding="10")
        sound_frame.pack(fill="x", pady=(0, 10))
        
        self.sound_enabled_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            sound_frame,
            text="Habilitar notificações sonoras",
            variable=self.sound_enabled_var
        ).pack(anchor="w")
        
        # Informações sobre os sons
        sound_info_text = """Sons disponíveis:
• Lance adversário detectado
• 1 minuto para o fim da disputa  
• Lance enviado com sucesso"""
        
        ttk.Label(sound_frame, text=sound_info_text, font=("Arial", 8)).pack(anchor="w", pady=(10, 0))
        
        # 6. Botões
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill="x", pady=(20, 0))
        
        # Botão Salvar
        save_button = ttk.Button(buttons_frame, text="SALVAR CONFIGURAÇÕES", command=self._on_save)
        save_button.pack(side="right", padx=(10, 0))
        
        # Botão Cancelar
        cancel_button = ttk.Button(buttons_frame, text="CANCELAR", command=self._on_closing)
        cancel_button.pack(side="right")
        
        # Botão Restaurar Padrões
        defaults_button = ttk.Button(buttons_frame, text="Restaurar Padrões", command=self._restore_defaults)
        defaults_button.pack(side="left")
        
        # Inicialmente desabilita opções condicionais
        self._toggle_coverage_options()
        self._toggle_auto_min_options()
    
    def _toggle_coverage_options(self):
        """Habilita/desabilita opções de cobertura automática"""
        state = "normal" if self.auto_coverage_var.get() else "disabled"
        
        for widget in self.coverage_options_frame.winfo_children():
            if isinstance(widget, ttk.Frame):
                for child in widget.winfo_children():
                    if hasattr(child, 'configure'):
                        try:
                            child.configure(state=state)
                        except tk.TclError:
                            pass
            elif hasattr(widget, 'configure'):
                try:
                    widget.configure(state=state)
                except tk.TclError:
                    pass
    
    def _toggle_auto_min_options(self):
        """Habilita/desabilita opções de lance mínimo automático"""
        state = "normal" if self.auto_min_bid_var.get() else "disabled"
        
        for widget in self.auto_min_options_frame.winfo_children():
            if isinstance(widget, ttk.Frame):
                for child in widget.winfo_children():
                    if hasattr(child, 'configure'):
                        try:
                            child.configure(state=state)
                        except tk.TclError:
                            pass
            elif hasattr(widget, 'configure'):
                try:
                    widget.configure(state=state)
                except tk.TclError:
                    pass
    
    def _load_current_config(self):
        """Carrega configuração atual nos campos"""
        if not self.current_config:
            return
        
        try:
            # Configurações básicas
            self.min_interval_var.set(str(self.current_config.min_interval_between_bids))
            self.min_bid_var.set(str(self.current_config.minimum_bid_value))
            
            # Momentos dos lances
            moments_text = ",".join(map(str, self.current_config.bid_moments))
            self.bid_moments_entry.delete(1.0, tk.END)
            self.bid_moments_entry.insert(1.0, moments_text)
            
            # Cobertura automática
            self.auto_coverage_var.set(self.current_config.auto_coverage_enabled)
            self.coverage_value_var.set(str(self.current_config.auto_coverage_value))
            
            # Lance mínimo automático
            self.auto_min_bid_var.set(self.current_config.auto_minimum_bid_enabled)
            self.auto_min_time_var.set(str(self.current_config.auto_minimum_bid_time))
            
            # Atualiza estados dos widgets
            self._toggle_coverage_options()
            self._toggle_auto_min_options()
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar configuração atual: {e}")
    
    def _restore_defaults(self):
        """Restaura configurações padrão"""
        self.min_interval_var.set("1.0")
        self.min_bid_var.set("0.01")
        
        self.bid_moments_entry.delete(1.0, tk.END)
        self.bid_moments_entry.insert(1.0, "300,180,60,30,10")
        
        self.auto_coverage_var.set(False)
        self.coverage_value_var.set("0.01")
        
        self.auto_min_bid_var.set(False)
        self.auto_min_time_var.set("60")
        
        self.sound_enabled_var.set(True)
        
        self._toggle_coverage_options()
        self._toggle_auto_min_options()
        
        messagebox.showinfo("Sucesso", "Configurações padrão restauradas")
    
    def _validate_inputs(self) -> bool:
        """Valida os inputs do usuário"""
        try:
            # Valida intervalo mínimo
            min_interval = float(self.min_interval_var.get())
            if min_interval < 0.5:
                messagebox.showerror("Erro", "Intervalo mínimo deve ser pelo menos 0,5 segundos")
                return False
            
            # Valida valor mínimo de lance
            min_bid = float(self.min_bid_var.get())
            if min_bid <= 0:
                messagebox.showerror("Erro", "Valor mínimo de lance deve ser maior que zero")
                return False
            
            # Valida momentos dos lances
            moments_text = self.bid_moments_entry.get(1.0, tk.END).strip()
            if moments_text:
                moments = [int(x.strip()) for x in moments_text.split(",") if x.strip()]
                for moment in moments:
                    if moment <= 0:
                        messagebox.showerror("Erro", "Momentos dos lances devem ser valores positivos")
                        return False
            
            # Valida cobertura automática
            if self.auto_coverage_var.get():
                coverage_value = float(self.coverage_value_var.get())
                if coverage_value <= 0:
                    messagebox.showerror("Erro", "Valor de cobertura deve ser maior que zero")
                    return False
            
            # Valida lance mínimo automático
            if self.auto_min_bid_var.get():
                auto_min_time = int(self.auto_min_time_var.get())
                if auto_min_time <= 0:
                    messagebox.showerror("Erro", "Tempo para lance mínimo deve ser maior que zero")
                    return False
            
            return True
            
        except ValueError as e:
            messagebox.showerror("Erro", f"Valores inválidos nos campos: {e}")
            return False
        except Exception as e:
            messagebox.showerror("Erro", f"Erro na validação: {e}")
            return False
    
    def _create_config_from_inputs(self) -> BidConfiguration:
        """Cria objeto de configuração a partir dos inputs"""
        # Parse dos momentos dos lances
        moments_text = self.bid_moments_entry.get(1.0, tk.END).strip()
        bid_moments = []
        if moments_text:
            bid_moments = [int(x.strip()) for x in moments_text.split(",") if x.strip()]
        
        # Usa valores da configuração atual como base
        base_config = self.current_config if self.current_config else BidConfiguration(
            cpf_cnpj="", password="", edital_number=0, edital_year=0, item_number=0,
            min_interval_between_bids=1.0, minimum_bid_value=0.01, bid_moments=[],
            auto_coverage_enabled=False, auto_coverage_value=0.01,
            auto_minimum_bid_enabled=False, auto_minimum_bid_time=60
        )
        
        # Cria nova configuração com valores atualizados
        return BidConfiguration(
            cpf_cnpj=base_config.cpf_cnpj,
            password=base_config.password,
            edital_number=base_config.edital_number,
            edital_year=base_config.edital_year,
            item_number=base_config.item_number,
            min_interval_between_bids=float(self.min_interval_var.get()),
            minimum_bid_value=float(self.min_bid_var.get()),
            bid_moments=bid_moments,
            auto_coverage_enabled=self.auto_coverage_var.get(),
            auto_coverage_value=float(self.coverage_value_var.get()) if self.auto_coverage_var.get() else 0.01,
            auto_minimum_bid_enabled=self.auto_min_bid_var.get(),
            auto_minimum_bid_time=int(self.auto_min_time_var.get()) if self.auto_min_bid_var.get() else 60
        )
    
    def _on_save(self):
        """Callback do botão salvar"""
        if not self._validate_inputs():
            return
        
        try:
            new_config = self._create_config_from_inputs()
            
            # Chama callback de salvamento
            if self.on_save_callback:
                self.on_save_callback(new_config)
            
            messagebox.showinfo("Sucesso", "Configurações salvas com sucesso!")
            self._on_closing()
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar configurações: {e}")
            messagebox.showerror("Erro", f"Erro ao salvar configurações: {e}")
    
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