"""
Sistema de logging para o WebLic Bot
"""

import logging
import os
from datetime import datetime
from typing import List

class LogHandler:
    """Gerenciador de logs personalizado"""
    
    def __init__(self):
        self.logs: List[str] = []
        self.max_logs = 1000
        
    def add_log(self, message: str, level: str = "INFO"):
        """Adiciona um log à lista"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        formatted_log = f"[{timestamp}] {level}: {message}"
        
        self.logs.append(formatted_log)
        
        # Mantém apenas os últimos logs
        if len(self.logs) > self.max_logs:
            self.logs = self.logs[-self.max_logs:]
            
    def get_logs(self) -> List[str]:
        """Retorna todos os logs"""
        return self.logs.copy()
        
    def clear_logs(self):
        """Limpa todos os logs"""
        self.logs.clear()

# Instância global do handler
log_handler = LogHandler()

def setup_logger():
    """Configura o sistema de logging"""
    
    # Cria diretório de logs se não existir
    if not os.path.exists('logs'):
        os.makedirs('logs')
    
    # Configura o logger
    logger = logging.getLogger('weblic_bot')
    logger.setLevel(logging.DEBUG)
    
    # Remove handlers existentes
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Handler para arquivo
    file_handler = logging.FileHandler(
        f'logs/weblic_{datetime.now().strftime("%Y%m%d")}.log',
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    
    # Handler para console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # Formato das mensagens
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Adiciona os handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    # Handler customizado para a UI
    class UIHandler(logging.Handler):
        def emit(self, record):
            log_handler.add_log(record.getMessage(), record.levelname)
    
    ui_handler = UIHandler()
    ui_handler.setLevel(logging.INFO)
    logger.addHandler(ui_handler)
    
    return logger

def get_logger():
    """Retorna o logger configurado"""
    return logging.getLogger('weblic_bot')