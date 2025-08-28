"""
Sistema de notificações sonoras
"""

import os
import threading
from typing import Dict
from utils.logger import get_logger

try:
    from playsound import playsound
    SOUND_AVAILABLE = True
except ImportError:
    SOUND_AVAILABLE = False

class NotificationManager:
    """Gerenciador de notificações sonoras"""
    
    def __init__(self):
        self.logger = get_logger()
        self.sound_enabled = True
        self.sound_files = {
            'opponent_bid': 'assets/sounds/opponent_bid.wav',
            'one_minute_warning': 'assets/sounds/one_minute_warning.wav',
            'bid_sent': 'assets/sounds/bid_sent.wav'
        }
        self._check_sound_files()
    
    def _check_sound_files(self):
        """Verifica se os arquivos de som existem"""
        if not SOUND_AVAILABLE:
            self.logger.warning("Biblioteca playsound não disponível. Notificações sonoras desabilitadas.")
            self.sound_enabled = False
            return
            
        missing_files = []
        for name, path in self.sound_files.items():
            if not os.path.exists(path):
                missing_files.append(f"{name}: {path}")
        
        if missing_files:
            self.logger.warning(f"Arquivos de som não encontrados: {', '.join(missing_files)}")
    
    def play_sound(self, sound_type: str):
        """Toca um som específico em thread separada"""
        if not self.sound_enabled or not SOUND_AVAILABLE:
            return
            
        sound_file = self.sound_files.get(sound_type)
        if not sound_file or not os.path.exists(sound_file):
            self.logger.warning(f"Arquivo de som não encontrado: {sound_type}")
            return
        
        def _play():
            try:
                playsound(sound_file, block=False)
            except Exception as e:
                self.logger.error(f"Erro ao reproduzir som {sound_type}: {e}")
        
        thread = threading.Thread(target=_play, daemon=True)
        thread.start()
    
    def notify_opponent_bid(self):
        """Notificação para lance adversário"""
        self.logger.info("🔊 Lance adversário detectado!")
        self.play_sound('opponent_bid')
    
    def notify_one_minute_warning(self):
        """Notificação para 1 minuto restante"""
        self.logger.info("🔊 1 minuto para o fim da disputa!")
        self.play_sound('one_minute_warning')
    
    def notify_bid_sent(self, value: float):
        """Notificação para lance enviado"""
        self.logger.info(f"🔊 Lance enviado com sucesso: R$ {value:,.2f}")
        self.play_sound('bid_sent')
    
    def enable_sound(self):
        """Habilita notificações sonoras"""
        self.sound_enabled = True
        self.logger.info("Notificações sonoras habilitadas")
    
    def disable_sound(self):
        """Desabilita notificações sonoras"""
        self.sound_enabled = False
        self.logger.info("Notificações sonoras desabilitadas")

# Instância global
notification_manager = NotificationManager()