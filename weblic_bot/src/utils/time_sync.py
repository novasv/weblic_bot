"""
Sistema de sincronização de tempo com servidores NTP
"""

import time
from datetime import datetime, timezone, timedelta
from typing import Optional
from utils.logger import get_logger

try:
    import ntplib
    NTP_AVAILABLE = True
except ImportError:
    NTP_AVAILABLE = False

class TimeSync:
    """Sincronizador de tempo com servidores NTP"""
    
    def __init__(self):
        self.logger = get_logger()
        self.ntp_servers = [
            'pool.ntp.br',
            'a.ntp.br', 
            'b.ntp.br',
            'c.ntp.br',
            'pool.ntp.org'
        ]
        self.time_offset = 0.0  # Diferença entre tempo local e servidor
        self.last_sync = None
        
        if not NTP_AVAILABLE:
            self.logger.warning("Biblioteca ntplib não disponível. Usando hora local do sistema.")
    
    def sync_time(self) -> bool:
        """Sincroniza com servidor NTP e calcula offset"""
        if not NTP_AVAILABLE:
            return False
            
        for server in self.ntp_servers:
            try:
                self.logger.info(f"Tentando sincronizar com {server}...")
                
                client = ntplib.NTPClient()
                response = client.request(server, version=3, timeout=5)
                
                # Calcula o offset entre tempo local e servidor
                server_time = response.tx_time
                local_time = time.time()
                self.time_offset = server_time - local_time
                
                self.last_sync = datetime.now()
                
                self.logger.info(f"Sincronização bem-sucedida com {server}")
                self.logger.info(f"Offset calculado: {self.time_offset:.3f} segundos")
                
                return True
                
            except Exception as e:
                self.logger.warning(f"Falha ao sincronizar com {server}: {e}")
                continue
        
        self.logger.error("Falha ao sincronizar com todos os servidores NTP")
        return False
    
    def get_brasilia_time(self) -> datetime:
        """Retorna hora atual de Brasília (GMT-3) sincronizada"""
        # Hora atual com offset de sincronização
        if NTP_AVAILABLE and self.time_offset != 0:
            current_time = time.time() + self.time_offset
            utc_time = datetime.fromtimestamp(current_time, tz=timezone.utc)
        else:
            utc_time = datetime.now(timezone.utc)
        
        # Converte para horário de Brasília (GMT-3)
        brasilia_tz = timezone(timedelta(hours=-3))
        brasilia_time = utc_time.astimezone(brasilia_tz)
        
        return brasilia_time
    
    def get_sync_status(self) -> dict:
        """Retorna status da sincronização"""
        return {
            'is_synced': self.time_offset != 0 and NTP_AVAILABLE,
            'last_sync': self.last_sync,
            'offset_seconds': self.time_offset,
            'ntp_available': NTP_AVAILABLE,
            'current_brasilia_time': self.get_brasilia_time()
        }
    
    def should_resync(self) -> bool:
        """Verifica se deve ressincronizar (a cada 30 minutos)"""
        if not self.last_sync:
            return True
            
        time_since_sync = datetime.now() - self.last_sync
        return time_since_sync.total_seconds() > 1800  # 30 minutos

# Instância global
time_sync = TimeSync()