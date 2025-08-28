"""
Bot principal para automação de lances no WebLic
"""

import asyncio
import re
from typing import Optional, List
from playwright.async_api import async_playwright, Page, Browser
from models.bid_data import BidConfiguration, BidSession, Bid, ConnectionStatus
from utils.logger import get_logger
from utils.notifications import notification_manager
from utils.time_sync import time_sync
from datetime import datetime

class WebLicBot:
    """Bot automatizado para lances no WebLic"""
    
    def __init__(self):
        self.logger = get_logger()
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.is_running = False
        self.is_connected = False
        self.current_session: Optional[BidSession] = None
        self.config: Optional[BidConfiguration] = None
        
    async def start(self):
        """Inicia o bot e o navegador"""
        try:
            self.logger.info("Iniciando WebLic Bot...")
            
            playwright = await async_playwright().start()
            self.browser = await playwright.chromium.launch(
                headless=False,  # Mantém visível para depuração
                args=['--no-sandbox', '--disable-dev-shm-usage']
            )
            
            context = await self.browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            self.page = await context.new_page()
            self.is_running = True
            
            self.logger.info("Bot iniciado com sucesso")
            
        except Exception as e:
            self.logger.error(f"Erro ao iniciar bot: {e}")
            raise
    
    async def stop(self):
        """Para o bot e fecha o navegador"""
        try:
            self.is_running = False
            if self.browser:
                await self.browser.close()
            self.logger.info("Bot parado com sucesso")
        except Exception as e:
            self.logger.error(f"Erro ao parar bot: {e}")
    
    async def login(self, cpf_cnpj: str, password: str) -> bool:
        """Realiza login no portal WebLic"""
        try:
            self.logger.info(f"Tentando login com CPF/CNPJ: {cpf_cnpj[:3]}***")
            
            await self.page.goto('https://licitacao.sc.gov.br/weblic/')
            
            # Aguarda carregamento da página
            await self.page.wait_for_load_state('networkidle')
            
            # Preenche credenciais - ajustar seletores conforme o site real
            await self.page.fill('#cpf_cnpj', cpf_cnpj)
            await self.page.fill('#password', password)
            
            # Clica no botão de login
            await self.page.click('#login_button')
            
            # Aguarda navegação ou mensagem de erro
            await self.page.wait_for_timeout(3000)
            
            # Verifica se login foi bem-sucedido
            if await self._is_logged_in():
                self.is_connected = True
                self.logger.info("Login realizado com sucesso")
                return True
            else:
                self.logger.error("Falha no login - credenciais inválidas ou problema no site")
                return False
                
        except Exception as e:
            self.logger.error(f"Erro durante login: {e}")
            return False
    
    async def _is_logged_in(self) -> bool:
        """Verifica se está logado no sistema"""
        try:
            # Procura por elemento que indica login bem-sucedido
            # Ajustar conforme o site real
            logged_in_indicator = await self.page.query_selector('.user-info, .logout-button, .dashboard')
            return logged_in_indicator is not None
        except:
            return False
    
    async def search_edital(self, edital_number: int, edital_year: int) -> bool:
        """Pesquisa um edital específico"""
        try:
            self.logger.info(f"Pesquisando edital {edital_number}/{edital_year}")
            
            # Navega para página de pesquisa
            await self.page.goto('https://licitacao.sc.gov.br/weblic/pesquisa')
            
            # Preenche filtros - ajustar seletores conforme site real
            await self.page.fill('#numero_edital', str(edital_number))
            await self.page.fill('#ano_edital', str(edital_year))
            
            # Clica em pesquisar
            await self.page.click('#pesquisar_button')
            
            # Aguarda resultados
            await self.page.wait_for_timeout(2000)
            
            # Verifica se encontrou o edital
            edital_found = await self.page.query_selector('.edital-resultado')
            
            if edital_found:
                self.logger.info(f"Edital {edital_number}/{edital_year} encontrado")
                return True
            else:
                self.logger.warning(f"Edital {edital_number}/{edital_year} não encontrado")
                return False
                
        except Exception as e:
            self.logger.error(f"Erro ao pesquisar edital: {e}")
            return False
    
    async def select_item(self, item_number: int) -> bool:
        """Seleciona um item específico para operar"""
        try:
            self.logger.info(f"Selecionando item {item_number}")
            
            # Procura pelo item na lista - ajustar seletores
            item_selector = f'#item_{item_number}, .item-{item_number}'
            item_element = await self.page.query_selector(item_selector)
            
            if not item_element:
                self.logger.error(f"Item {item_number} não encontrado")
                return False
            
            # Clica no item
            await item_element.click()
            
            # Verifica se há lance prévio nosso
            has_previous_bid = await self._check_previous_bid()
            
            if not has_previous_bid:
                self.logger.error("Nenhum lance prévio encontrado. É necessário fazer um lance inicial manualmente.")
                return False
            
            self.logger.info(f"Item {item_number} selecionado com sucesso")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao selecionar item: {e}")
            return False
    
    async def _check_previous_bid(self) -> bool:
        """Verifica se já temos algum lance no item"""
        try:
            # Procura por indicação de lance nosso - ajustar conforme site
            our_bid = await self.page.query_selector('.nossa-proposta, .meu-lance')
            return our_bid is not None
        except:
            return False
    
    async def get_current_best_bid(self) -> Optional[float]:
        """Obtém o valor do melhor lance atual"""
        try:
            # Procura pelo valor do melhor lance - ajustar seletor
            bid_element = await self.page.query_selector('.melhor-lance .valor, .bid-value')
            
            if bid_element:
                bid_text = await bid_element.text_content()
                # Extrai valor numérico
                value_match = re.search(r'R\$?\s*([\d.,]+)', bid_text)
                if value_match:
                    value_str = value_match.group(1).replace('.', '').replace(',', '.')
                    return float(value_str)
            
            return None
            
        except Exception as e:
            self.logger.error(f"Erro ao obter melhor lance: {e}")
            return None
    
    async def get_time_remaining(self) -> Optional[int]:
        """Obtém tempo restante da disputa em segundos"""
        try:
            # Procura pelo contador de tempo - ajustar seletor
            timer_element = await self.page.query_selector('.countdown, .tempo-restante')
            
            if timer_element:
                timer_text = await timer_element.text_content()
                # Converte formato MM:SS para segundos
                time_match = re.search(r'(\d+):(\d+)', timer_text)
                if time_match:
                    minutes = int(time_match.group(1))
                    seconds = int(time_match.group(2))
                    return minutes * 60 + seconds
            
            return None
            
        except Exception as e:
            self.logger.error(f"Erro ao obter tempo restante: {e}")
            return None
    
    async def place_bid(self, value: float) -> bool:
        """Coloca um lance com o valor especificado"""
        try:
            self.logger.info(f"Colocando lance de R$ {value:,.2f}")
            
            # Preenche campo de valor - ajustar seletor
            await self.page.fill('#valor_lance', f"{value:.2f}")
            
            # Clica no botão de enviar lance
            await self.page.click('#enviar_lance')
            
            # Aguarda confirmação
            await self.page.wait_for_timeout(2000)
            
            # Verifica se lance foi aceito
            success = await self._check_bid_success()
            
            if success:
                self.logger.info(f"Lance de R$ {value:,.2f} enviado com sucesso")
                notification_manager.notify_bid_sent(value)
                return True
            else:
                self.logger.error("Lance não foi aceito pelo sistema")
                return False
                
        except Exception as e:
            self.logger.error(f"Erro ao colocar lance: {e}")
            return False
    
    async def _check_bid_success(self) -> bool:
        """Verifica se o último lance foi bem-sucedido"""
        try:
            # Procura por mensagem de sucesso ou nosso lance na lista
            success_indicators = [
                '.lance-sucesso',
                '.mensagem-sucesso', 
                '.nossa-proposta'
            ]
            
            for selector in success_indicators:
                element = await self.page.query_selector(selector)
                if element:
                    return True
            
            return False
            
        except:
            return False
    
    async def monitor_session(self, config: BidConfiguration):
        """Monitora a sessão de lances e executa estratégias"""
        self.config = config
        
        try:
            while self.is_running:
                # Obtém dados atuais
                current_bid = await self.get_current_best_bid()
                time_remaining = await self.get_time_remaining()
                
                if current_bid is None or time_remaining is None:
                    await asyncio.sleep(1)
                    continue
                
                # Verifica se deve executar ações baseadas na configuração
                await self._execute_bid_strategy(current_bid, time_remaining)
                
                # Aguarda antes da próxima verificação
                await asyncio.sleep(1)
                
        except Exception as e:
            self.logger.error(f"Erro durante monitoramento: {e}")
    
    async def _execute_bid_strategy(self, current_best_bid: float, time_remaining: int):
        """Executa estratégia de lances baseada na configuração"""
        try:
            # Verifica momentos específicos para dar lances
            if time_remaining in self.config.bid_moments:
                new_bid_value = current_best_bid - 0.01  # Reduz 1 centavo
                if new_bid_value >= self.config.minimum_bid_value:
                    await self.place_bid(new_bid_value)
            
            # Lance mínimo automático
            if (self.config.auto_minimum_bid_enabled and 
                time_remaining <= self.config.auto_minimum_bid_time):
                
                if current_best_bid > self.config.minimum_bid_value:
                    await self.place_bid(self.config.minimum_bid_value)
            
            # Notificação de 1 minuto
            if time_remaining == 60:
                notification_manager.notify_one_minute_warning()
                
        except Exception as e:
            self.logger.error(f"Erro na estratégia de lances: {e}")
    
    def get_connection_status(self) -> ConnectionStatus:
        """Retorna status atual da conexão"""
        if not self.is_connected:
            return ConnectionStatus.DISCONNECTED
        
        try:
            # Verifica se a página ainda está responsiva
            if self.page:
                return ConnectionStatus.CONNECTED
            else:
                return ConnectionStatus.UNSTABLE
        except:
            return ConnectionStatus.DISCONNECTED