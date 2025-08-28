"""
Configurações gerais do sistema WebLic Bot
"""

import os
from pathlib import Path

# Diretórios
BASE_DIR = Path(__file__).parent.parent
ASSETS_DIR = BASE_DIR / "assets"
SOUNDS_DIR = ASSETS_DIR / "sounds"
LOGS_DIR = BASE_DIR / "logs"

# URLs do WebLic
WEBLIC_BASE_URL = "https://licitacao.sc.gov.br/weblic/login"
WEBLIC_LOGIN_URL = f"{WEBLIC_BASE_URL}login"
WEBLIC_SEARCH_URL = f"{WEBLIC_BASE_URL}pesquisa"

# Configurações de timeout (em segundos)
PAGE_LOAD_TIMEOUT = 30
ELEMENT_WAIT_TIMEOUT = 10
BID_RESPONSE_TIMEOUT = 5

# Configurações de monitoramento
DEFAULT_MONITORING_INTERVAL = 1.0  # segundos
MIN_BID_INTERVAL = 0.5  # segundos mínimos entre lances
MAX_BID_RETRY_ATTEMPTS = 3

# Configurações de NTP
NTP_SERVERS = [
    'pool.ntp.br',
    'a.ntp.br',
    'b.ntp.br', 
    'c.ntp.br',
    'pool.ntp.org'
]
NTP_TIMEOUT = 5
NTP_SYNC_INTERVAL = 1800  # 30 minutos

# Configurações de logging
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'
MAX_LOG_ENTRIES = 1000

# Configurações de interface
WINDOW_TITLE = "WebLic Bot - Sistema de Lances Automatizado"
DEFAULT_WINDOW_SIZE = "600x500"
MIN_WINDOW_SIZE = (500, 400)

# Configurações de notificações sonoras
SOUND_ENABLED = True
SOUND_VOLUME = 0.8

# Configurações padrão de lances
DEFAULT_BID_CONFIG = {
    'min_interval_between_bids': 1.0,
    'minimum_bid_value': 0.01,
    'bid_moments': [300, 180, 60, 30, 10],  # segundos antes do fim
    'auto_coverage_enabled': False,
    'auto_coverage_value': 0.01,
    'auto_minimum_bid_enabled': False,
    'auto_minimum_bid_time': 60
}

# Seletores CSS para o WebLic (ajustar conforme necessário)
WEBLIC_SELECTORS = {
    'login': {
        'cpf_cnpj': '#cpf_cnpj',
        'password': '#password', 
        'submit_button': '#login_button',
        'success_indicator': '.user-info, .logout-button, .dashboard'
    },
    'search': {
        'edital_number': '#numero_edital',
        'edital_year': '#ano_edital',
        'search_button': '#pesquisar_button',
        'results': '.edital-resultado'
    },
    'bidding': {
        'item_selector': '#item_{}, .item-{}',
        'current_bid': '.melhor-lance .valor, .bid-value',
        'bid_input': '#valor_lance',
        'submit_bid': '#enviar_lance',
        'our_bid_indicator': '.nossa-proposta, .meu-lance',
        'timer': '.countdown, .tempo-restante',
        'success_message': '.lance-sucesso, .mensagem-sucesso'
    }
}

# Configurações de segurança
SECURITY_CONFIG = {
    'max_bid_attempts_per_minute': 10,
    'max_session_duration_hours': 8,
    'auto_logout_inactive_minutes': 30
}

# Mensagens do sistema
MESSAGES = {
    'login_success': "Login realizado com sucesso",
    'login_failed': "Falha no login - verifique suas credenciais",
    'edital_not_found': "Edital não encontrado",
    'no_previous_bid': "É necessário fazer um lance inicial manualmente",
    'bid_success': "Lance enviado com sucesso",
    'bid_failed': "Lance não foi aceito pelo sistema",
    'connection_lost': "Conexão com o portal perdida",
    'session_expired': "Sessão expirou - necessário fazer login novamente"
}

# Criar diretórios se não existirem
for directory in [ASSETS_DIR, SOUNDS_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)