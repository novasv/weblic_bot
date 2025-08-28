WebLic Bot - Sistema de Lances Automatizado
Sistema automatizado para lances no portal de licitações WebLic (https://licitacao.sc.gov.br/weblic/) desenvolvido em Python com interface gráfica moderna.
⚡ Características Principais

Interface Gráfica Intuitiva: Desenvolvida com Tkinter
Automação Inteligente: Sistema de lances baseado em estratégias configuráveis
Sincronização de Tempo: Integração com servidores NTP para precisão máxima
Notificações Sonoras: Alertas para eventos importantes
Logs Detalhados: Sistema completo de logging e monitoramento
Estatísticas em Tempo Real: Acompanhamento detalhado da sessão

🚀 Funcionalidades
Estratégias de Lance

Lances em Momentos Específicos: Configure segundos antes do fim para dar lances
Cobertura Automática: Cobertura instantânea de lances adversários
Lance Mínimo Automático: Lance com valor mínimo quando falta tempo determinado
Intervalo Configurável: Controle do tempo mínimo entre lances

Monitoramento

Status da conexão em tempo real
Acompanhamento do melhor lance atual
Histórico completo de lances
Estatísticas detalhadas da sessão

Notificações

🔊 Lance adversário detectado
🔊 1 minuto para o fim da disputa
🔊 Lance enviado com sucesso

📋 Pré-requisitos

Python 3.8+
Windows 10/11 (testado)
Acesso à internet para sincronização NTP
Credenciais válidas do WebLic

🛠️ Instalação
Opção 1: Executável (Recomendado)

Baixe o executável WebLicBot.exe
Execute como administrador
Pronto para usar!

Opção 2: Código Fonte

Clone o repositório:

bashgit clone https://github.com/seu-usuario/weblic-bot.git
cd weblic-bot

Instale as dependências:

bashpip install -r requirements.txt

Instale o Playwright:

bashplaywright install

Execute o programa:

bashpython main.py
🎯 Como Usar
1. Login Inicial

Insira seu CPF/CNPJ e senha do WebLic
Clique em "CONECTAR"

2. Configurar Sessão

Digite número do edital, ano e item
Clique em "CONFIGURAR SESSÃO"
Importante: É necessário ter um lance prévio no item

3. Definir Estratégias

Clique em "Configurações" para abrir as opções avançadas
Configure:

Intervalo mínimo entre lances
Valor mínimo de lance
Momentos específicos para lances
Cobertura automática
Lance mínimo automático



4. Iniciar Bot

Clique em "INICIAR BOT"
Monitore através das janelas de estatísticas e logs
Use "PARAR BOT" quando necessário

⚙️ Configurações Detalhadas
Configurações Básicas

Intervalo mínimo entre lances: Tempo de espera entre lances (recomendado: 1-3 segundos)
Valor mínimo de lance: Valor limite para seus lances

Momentos dos Lances
Configure os segundos antes do fim da disputa para dar lances automáticos:
Exemplo: 300,180,60,30,10
Isso dará lances quando faltarem 5min, 3min, 1min, 30s e 10s.
Cobertura Automática
Quando habilitada, o bot automaticamente cobrirá lances adversários:

Detecta novo lance do oponente
Calcula novo valor (reduz valor configurado)
Envia lance automaticamente

Lance Mínimo Automático
Quando habilitado, dará lance com valor mínimo configurado quando faltar o tempo determinado.
📊 Monitoramento
Janela Principal

Status da conexão
Melhor lance atual
Nosso último lance
Status do bot (rodando/parado)

Janela de Estatísticas

Status Geral: Conexão, lances, tempo de sessão
Sessão Atual: Dados do edital, tempo restante, configurações ativas
Histórico: Todos os lances da sessão
Sincronização: Status do NTP e horários

Janela de Logs

Logs detalhados em tempo real
Filtros por nível (DEBUG, INFO, WARNING, ERROR)
Opção de salvar logs em arquivo
Auto-scroll configurável

🔧 Resolução de Problemas
Problemas de Conexão

Verifique sua conexão com a internet
Confirme se o portal WebLic está acessível
Tente fazer login manual no portal

Erros de Lance

Verifique se você possui lance prévio no item
Confirme se a disputa ainda está ativa
Verifique se o valor está dentro dos limites

Problemas de Sincronização

Verifique conexão com a internet
Tente sincronização manual na aba "Sincronização"
Firewall pode estar bloqueando conexões NTP

Performance

Feche programas desnecessários
Execute como administrador
Verifique se não há antivírus interferindo

📁 Estrutura do Projeto
weblic_bot/
├── main.py                 # Arquivo principal
├── requirements.txt        # Dependências
├── config/                 # Configurações
├── src/                   # Código fonte
│   ├── bot/               # Lógica do bot
│   ├── ui/                # Interface gráfica
│   ├── utils/             # Utilitários
│   └── models/            # Modelos de dados
weblic_bot/
├── main.py                 # Arquivo principal
├── requirements.txt        # Dependências
├── config/                 # Configurações
├── src/                   # Código fonte
│   ├── bot/               # Lógica do bot
│   ├── ui/                # Interface gráfica
│   ├── utils/             # Utilitários
│   └── models/            # Modelos de dados
├── assets/                # Recursos
│   └── sounds/            # Arquivos de som
├── logs/                  # Logs do sistema
└── build/                 # Scripts de build

## 🔒 Segurança e Ética

### Práticas de Segurança
- **Credenciais**: Nunca armazena senhas em texto plano
- **Conexão Segura**: Todas as conexões usam HTTPS
- **Logs Seguros**: Dados sensíveis são mascarados nos logs
- **Timeouts**: Conexões têm timeout para evitar travamentos

### Uso Responsável
- Use apenas com suas próprias credenciais
- Respeite os termos de uso do portal WebLic
- Configure intervalos adequados entre lances
- Monitore o sistema durante o uso

### Limitações
- Máximo de 10 tentativas de lance por minuto
- Sessão máxima de 8 horas
- Auto-logout após 30 minutos de inatividade

## 🎵 Arquivos de Som

O sistema suporta notificações sonoras personalizadas. Coloque os arquivos na pasta `assets/sounds/`:

- `opponent_bid.wav` - Lance adversário
- `one_minute_warning.wav` - Aviso de 1 minuto
- `bid_sent.wav` - Lance enviado

### Formatos Suportados
- WAV (recomendado)
- MP3
- OGG

## 📝 Logs do Sistema

### Localização
Os logs são salvos na pasta `logs/` com nome baseado na data:
logs/weblic_20240315.log

### Níveis de Log
- **DEBUG**: Informações detalhadas para depuração
- **INFO**: Eventos normais do sistema
- **WARNING**: Situações que merecem atenção
- **ERROR**: Erros que não impedem funcionamento
- **CRITICAL**: Erros críticos do sistema

### Rotação de Logs
- Logs são rotacionados diariamente
- Mantém histórico dos últimos 30 dias
- Limpeza automática de logs antigos

## 🚀 Criando Executável

Para criar seu próprio executável:

1. Instale cx-freeze:
```bash
pip install cx-freeze

Execute o script de build:

bashcd build
python build_exe.py build

O executável será criado em build/dist/

Customizações do Build

Edite build/build_exe.py para personalizar
Adicione ícone personalizado em assets/icon.ico
Configure arquivos adicionais em include_files

🤖 API e Extensibilidade
Hooks Personalizados
O sistema suporta hooks para personalização:
python# Exemplo de hook personalizado
def on_bid_placed(bid_value, timestamp):
    print(f"Lance de R$ {bid_value} enviado às {timestamp}")

# Registrar hook
controller.register_hook('bid_placed', on_bid_placed)
Estratégias Customizadas
Você pode implementar estratégias personalizadas:
pythonclass CustomBidStrategy(BidStrategy):
    def should_place_bid(self, current_bid, time_remaining):
        # Sua lógica personalizada aqui
        return True
    
    def calculate_bid_value(self, current_bid):
        # Cálculo do valor do lance
        return current_bid - 0.01
📊 Métricas e Analytics
Métricas Disponíveis

Total de lances colocados
Taxa de sucesso dos lances
Tempo médio de resposta
Eficiência por estratégia
Economia gerada

Exportação de Dados

Exportar estatísticas em CSV
Relatórios em PDF
Integração com planilhas Excel

🔄 Atualizações
Verificação Automática
O sistema verifica automaticamente por atualizações:

Ao iniciar o programa
Uma vez por dia durante o uso
Notificação discreta na interface

Atualização Manual

Baixe a versão mais recente
Substitua o executável
Configurações são mantidas automaticamente

🆘 Suporte
Canais de Suporte

GitHub Issues: Para bugs e sugestões
Email: suporte@weblicbot.com
Documentação: Wiki completo no GitHub

Informações para Suporte
Ao reportar problemas, inclua:

Versão do sistema operacional
Versão do WebLic Bot
Logs relevantes (janela de logs → salvar)
Passos para reproduzir o problema

FAQ
P: O bot pode ser detectado pelo portal?
R: O bot simula interação humana normal. Use intervalos adequados entre lances.
P: Posso usar em múltiplos editais simultaneamente?
R: Não, o sistema foi projetado para um edital por vez para máxima segurança.
P: E se minha conexão cair durante uma disputa?
R: O sistema detecta quedas de conexão e para automaticamente para evitar problemas.
P: Como garantir que meus lances sejam enviados no tempo certo?
R: Use a sincronização NTP e configure momentos estratégicos com margem de segurança.
P: Posso personalizar os sons de notificação?
R: Sim, substitua os arquivos na pasta assets/sounds/ pelos seus próprios.
📜 Licença
Este software é fornecido "como está", sem garantias de qualquer tipo. O uso é de total responsabilidade do usuário.
Termos de Uso

Uso pessoal e comercial permitido
Proibida redistribuição sem autorização
Respeite os termos do portal WebLic
Use de forma ética e responsável

🏆 Contribuições
Contribuições são bem-vindas! Para contribuir:

Fork o projeto
Crie uma branch para sua feature (git checkout -b feature/AmazingFeature)
Commit suas mudanças (git commit -m 'Add some AmazingFeature')
Push para a branch (git push origin feature/AmazingFeature)
Abra um Pull Request

Diretrizes de Contribuição

Siga as convenções de código Python (PEP 8)
Adicione testes para novas funcionalidades
Documente mudanças no README
Mantenha commits limpos e descritivos

🎯 Roadmap
Versão 1.1 (Próxima)

 Suporte a múltiplos editais
 Modo escuro para interface
 Backup automático de configurações
 Relatórios em PDF

Versão 1.2

 Plugin system para estratégias personalizadas
 API REST para integração externa
 Dashboard web opcional
 Suporte a outros portais de licitação

Versão 2.0

 Inteligência artificial para otimização de lances
 Análise preditiva de padrões
 Interface mobile complementar
 Sistema de equipes/colaboração

📞 Contato

Desenvolvedor: Seu Nome
Email: contato@weblicbot.com
GitHub: https://github.com/seu-usuario/weblic-bot
LinkedIn: https://linkedin.com/in/seu-perfil


⭐ Se este projeto foi útil para você, considere dar uma estrela no GitHub!
Versão: 1.0.0
Última atualização: Agosto 2025
Compatibilidade: Windows 10/11, Python 3.8+