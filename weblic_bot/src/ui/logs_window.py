"""
Janela de logs detalhados do sistema
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from typing import List
from utils.logger import get_logger, log_handler
import os

class LogsWindow:
    """Janela para visualização de logs detalhados"""
    
    def __init__(self, parent):
        self.logger = get_logger()
"""
Janela de logs detalhados do sistema
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from typing import List
from utils.logger import get_logger, log_handler
import os

class LogsWindow:
    """Janela para visualização de logs detalhados"""
    
    def __init__(self, parent):
        self.logger = get_logger()
        self.parent = parent
        self.is_open = True
        self.auto_scroll = True
        
        # Cria janela
        self.window = tk.Toplevel(parent)
        self._setup_window()
        self._create_widgets()
        self._load_existing_logs()
        
        # Inicia atualização automática
        self._schedule_update()
        
        # Centraliza na tela
        self._center_window()
    
    def _setup_window(self):
        """Configura a janela"""
        self.window.title("Logs do Sistema")
        self.window.geometry("900x600")
        self.window.resizable(True, True)
        self.window.transient(self.parent)
        
        # Protocol de fechamento
        self.window.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_widgets(self):
        """Cria os widgets da janela"""
        # Frame principal
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        # Título e controles
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill="x", pady=(0, 10))
        
        title_label = ttk.Label(header_frame, text="Logs do Sistema", font=("Arial", 14, "bold"))
        title_label.pack(side="left")
        
        # Frame de controles
        controls_frame = ttk.Frame(header_frame)
        controls_frame.pack(side="right")
        
        # Checkbox para auto-scroll
        self.auto_scroll_var = tk.BooleanVar(value=True)
        auto_scroll_check = ttk.Checkbutton(
            controls_frame,
            text="Auto-scroll",
            variable=self.auto_scroll_var,
            command=self._toggle_auto_scroll
        )
        auto_scroll_check.pack(side="left", padx=(0, 10))
        
        # Filtro de nível de log
        ttk.Label(controls_frame, text="Filtro:").pack(side="left")
        self.filter_var = tk.StringVar(value="TODOS")
        filter_combo = ttk.Combobox(
            controls_frame,
            textvariable=self.filter_var,
            values=["TODOS", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
            width=10,
            state="readonly"
        )
        filter_combo.pack(side="left", padx=(5, 10))
        filter_combo.bind("<<ComboboxSelected>>", self._apply_filter)
        
        # Botão limpar
        clear_button = ttk.Button(controls_frame, text="Limpar", command=self._clear_logs)
        clear_button.pack(side="left", padx=(0, 5))
        
        # Botão salvar
        save_button = ttk.Button(controls_frame, text="Salvar", command=self._save_logs)
        save_button.pack(side="left")
        
        # Frame para área de texto e scrollbars
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Área de texto para logs
        self.log_text = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=("Consolas", 9),
            bg="#f8f9fa",
            fg="#212529",
            selectbackground="#007bff",
            selectforeground="white"
        )
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=self.log_text.yview)
        h_scrollbar = ttk.Scrollbar(text_frame, orient="horizontal", command=self.log_text.xview)
        
        self.log_text.configure(
            yscrollcommand=v_scrollbar.set,
            xscrollcommand=h_scrollbar.set
        )
        
        # Grid layout
        self.log_text.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        text_frame.grid_rowconfigure(0, weight=1)
        text_frame.grid_columnconfigure(0, weight=1)
        
        # Configuração de tags para colorir diferentes níveis de log
        self._setup_text_tags()
        
        # Frame de estatísticas
        stats_frame = ttk.LabelFrame(main_frame, text="Estatísticas", padding="10")
        stats_frame.pack(fill="x")
        
        stats_inner_frame = ttk.Frame(stats_frame)
        stats_inner_frame.pack(fill="x")
        
        # Labels de estatísticas
        ttk.Label(stats_inner_frame, text="Total de logs:").grid(row=0, column=0, sticky="w", padx=(0, 10))
        self.total_logs_label = ttk.Label(stats_inner_frame, text="0", font=("Arial", 10, "bold"))
        self.total_logs_label.grid(row=0, column=1, sticky="w")
        
        ttk.Label(stats_inner_frame, text="Erros:").grid(row=0, column=2, sticky="w", padx=(20, 10))
        self.error_logs_label = ttk.Label(stats_inner_frame, text="0", font=("Arial", 10, "bold"), foreground="red")
        self.error_logs_label.grid(row=0, column=3, sticky="w")
        
        ttk.Label(stats_inner_frame, text="Avisos:").grid(row=0, column=4, sticky="w", padx=(20, 10))
        self.warning_logs_label = ttk.Label(stats_inner_frame, text="0", font=("Arial", 10, "bold"), foreground="orange")
        self.warning_logs_label.grid(row=0, column=5, sticky="w")
        
        ttk.Label(stats_inner_frame, text="Último log:").grid(row=1, column=0, sticky="w", padx=(0, 10), pady=(5, 0))
        self.last_log_label = ttk.Label(stats_inner_frame, text="Nenhum", font=("Arial", 9))
        self.last_log_label.grid(row=1, column=1, columnspan=5, sticky="w", pady=(5, 0))
        
        # Configura peso das colunas
        stats_inner_frame.columnconfigure(1, weight=1)
    
    def _setup_text_tags(self):
        """Configura tags para colorir diferentes tipos de log"""
        # Tag para DEBUG
        self.log_text.tag_configure("DEBUG", foreground="#6c757d", font=("Consolas", 8))
        
        # Tag para INFO
        self.log_text.tag_configure("INFO", foreground="#212529")
        
        # Tag para WARNING
        self.log_text.tag_configure("WARNING", foreground="#fd7e14", font=("Consolas", 9, "bold"))
        
        # Tag para ERROR
        self.log_text.tag_configure("ERROR", foreground="#dc3545", font=("Consolas", 9, "bold"))
        
        # Tag para CRITICAL
        self.log_text.tag_configure("CRITICAL", foreground="#721c24", background="#f8d7da", font=("Consolas", 9, "bold"))
        
        # Tag para timestamps
        self.log_text.tag_configure("TIMESTAMP", foreground="#495057", font=("Consolas", 8))
        
        # Tag para destacar bot events
        self.log_text.tag_configure("BOT_EVENT", foreground="#007bff", font=("Consolas", 9, "bold"))
    
    def _load_existing_logs(self):
        """Carrega logs existentes na inicialização"""
        logs = log_handler.get_logs()
        for log in logs:
            self._add_log_to_text(log)
        self._update_statistics()
    
    def add_log(self, log_message: str):
        """Adiciona um novo log à visualização"""
        self._add_log_to_text(log_message)
        self._update_statistics()
        
        if self.auto_scroll:
            self.log_text.see(tk.END)
    
    def _add_log_to_text(self, log_message: str):
        """Adiciona log ao widget de texto com formatação"""
        try:
            # Determina o nível do log
            level = "INFO"
            if "ERROR:" in log_message:
                level = "ERROR"
            elif "WARNING:" in log_message:
                level = "WARNING"
            elif "DEBUG:" in log_message:
                level = "DEBUG"
            elif "CRITICAL:" in log_message:
                level = "CRITICAL"
            
            # Verifica filtro
            if self.filter_var.get() != "TODOS" and self.filter_var.get() not in log_message:
                return
            
            # Separa timestamp do resto da mensagem
            parts = log_message.split("] ", 1)
            if len(parts) == 2:
                timestamp_part = parts[0] + "] "
                message_part = parts[1]
            else:
                timestamp_part = ""
                message_part = log_message
            
            # Adiciona timestamp com tag específica
            if timestamp_part:
                self.log_text.insert(tk.END, timestamp_part, "TIMESTAMP")
            
            # Verifica se é evento do bot
            bot_keywords = ["Lance", "Bot", "Edital", "Login", "Conectado", "🔊"]
            is_bot_event = any(keyword in message_part for keyword in bot_keywords)
            
            # Adiciona mensagem com tag apropriada
            if is_bot_event and level == "INFO":
                self.log_text.insert(tk.END, message_part, "BOT_EVENT")
            else:
                self.log_text.insert(tk.END, message_part, level)
            
            self.log_text.insert(tk.END, "\n")
            
        except Exception as e:
            # Fallback: adiciona log sem formatação
            self.log_text.insert(tk.END, log_message + "\n")
    
    def _update_statistics(self):
        """Atualiza estatísticas dos logs"""
        try:
            content = self.log_text.get("1.0", tk.END)
            lines = content.strip().split("\n")
            
            total_logs = len([line for line in lines if line.strip()])
            error_count = len([line for line in lines if "ERROR:" in line])
            warning_count = len([line for line in lines if "WARNING:" in line])
            
            self.total_logs_label.config(text=str(total_logs))
            self.error_logs_label.config(text=str(error_count))
            self.warning_logs_label.config(text=str(warning_count))
            
            # Último log
            if lines and lines[-1].strip():
                last_log = lines[-1][:60] + "..." if len(lines[-1]) > 60 else lines[-1]
                self.last_log_label.config(text=last_log)
            elif len(lines) > 1 and lines[-2].strip():
                last_log = lines[-2][:60] + "..." if len(lines[-2]) > 60 else lines[-2]
                self.last_log_label.config(text=last_log)
            
        except Exception as e:
            self.logger.error(f"Erro ao atualizar estatísticas dos logs: {e}")
    
    def _toggle_auto_scroll(self):
        """Alterna auto-scroll"""
        self.auto_scroll = self.auto_scroll_var.get()
        if self.auto_scroll:
            self.log_text.see(tk.END)
    
    def _apply_filter(self, event=None):
        """Aplica filtro de nível de log"""
        # Limpa conteúdo atual
        self.log_text.delete("1.0", tk.END)
        
        # Recarrega logs com filtro
        logs = log_handler.get_logs()
        filter_level = self.filter_var.get()
        
        for log in logs:
            if filter_level == "TODOS" or filter_level in log:
                self._add_log_to_text(log)
        
        self._update_statistics()
        
        if self.auto_scroll:
            self.log_text.see(tk.END)
    
    def _clear_logs(self):
        """Limpa todos os logs da visualização"""
        if messagebox.askyesno("Confirmar", "Deseja limpar todos os logs da visualização?"):
            self.log_text.delete("1.0", tk.END)
            self._update_statistics()
    
    def _save_logs(self):
        """Salva logs em arquivo"""
        try:
            # Abre diálogo para salvar arquivo
            filename = filedialog.asksaveasfilename(
                title="Salvar Logs",
                defaultextension=".txt",
                filetypes=[
                    ("Arquivos de texto", "*.txt"),
                    ("Todos os arquivos", "*.*")
                ],
                initialname=f"weblic_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            )
            
            if filename:
                # Obtém conteúdo dos logs
                content = self.log_text.get("1.0", tk.END)
                
                # Adiciona cabeçalho
                header = f"""WebLic Bot - Logs do Sistema
Exportado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
Total de logs: {self.total_logs_label.cget('text')}
Filtro aplicado: {self.filter_var.get()}
{'='*50}

"""
                
                # Salva arquivo
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(header + content)
                
                messagebox.showinfo("Sucesso", f"Logs salvos em:\n{filename}")
                
        except Exception as e:
            self.logger.error(f"Erro ao salvar logs: {e}")
            messagebox.showerror("Erro", f"Erro ao salvar logs:\n{e}")
    
    def _schedule_update(self):
        """Agenda próxima atualização automática"""
        if self.is_open:
            # Verifica se há novos logs
            current_logs = log_handler.get_logs()
            current_count = len(current_logs)
            
            # Obtém contagem atual na interface
            try:
                displayed_count = int(self.total_logs_label.cget('text'))
            except:
                displayed_count = 0
            
            # Se há novos logs, atualiza
            if current_count > displayed_count:
                new_logs = current_logs[displayed_count:]
                for log in new_logs:
                    self._add_log_to_text(log)
                
                self._update_statistics()
                
                if self.auto_scroll:
                    self.log_text.see(tk.END)
            
            # Agenda próxima atualização em 1 segundo
            self.window.after(1000, self._schedule_update)
    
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
        