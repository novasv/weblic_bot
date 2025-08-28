"""
WebLic Bot - Sistema de Lances Automatizado
Desenvolvido para o portal de licitações de Santa Catarina
https://licitacao.sc.gov.br/weblic/
"""

import sys
import os

# Adiciona o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from ui.main_window import MainWindow
from utils.logger import setup_logger

def main():
    """Função principal do aplicativo"""
    try:
        # Configura o sistema de logs
        logger = setup_logger()
        logger.info("Iniciando WebLic Bot...")
        
        # Inicia a aplicação
        app = MainWindow()
        app.run()
        
    except Exception as e:
        print(f"Erro crítico ao iniciar a aplicação: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()