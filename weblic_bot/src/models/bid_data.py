from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from enum import Enum

class ConnectionStatus(Enum):
    """Status da conexão com o portal"""
    CONNECTED = "conectado"
    UNSTABLE = "instável" 
    DISCONNECTED = "desconectado"

@dataclass
class BidConfiguration:
    """Configurações do robô de lances"""
    cpf_cnpj: str
    password: str
    edital_number: int
    edital_year: int
    item_number: int
    min_interval_between_bids: float
    minimum_bid_value: float
    bid_moments: List[int]  # Segundos antes do fim
    auto_coverage_enabled: bool
    auto_coverage_value: float
    auto_minimum_bid_enabled: bool
    auto_minimum_bid_time: int  # Segundos antes do fim

@dataclass
class Bid:
    """Representação de um lance"""
    timestamp: datetime
    value: float
    bidder: str
    is_our_bid: bool = False

@dataclass
class BidSession:
    """Sessão de lances ativa"""
    edital_number: int
    edital_year: int
    item_number: int
    current_best_bid: Optional[Bid]
    our_last_bid: Optional[Bid]
    bid_history: List[Bid]
    time_remaining: int  # Segundos
    is_active: bool = False

@dataclass
class Statistics:
    """Estatísticas da sessão"""
    connection_status: ConnectionStatus
    current_best_bid_value: Optional[float]
    our_last_bid_value: Optional[float]
    total_bids_placed: int
    total_opponents_bids: int
    session_start_time: datetime
    estimated_end_time: Optional[datetime]