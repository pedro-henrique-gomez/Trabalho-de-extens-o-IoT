# Sistema de Controle de Estoque IoT para Banca de Jornal

## Descrição do Projeto

Este projeto desenvolve um sistema completo baseado em Internet das Coisas (IoT) para monitoramento automatizado de estoque em uma banca de jornal localizada em Niterói (RJ). O sistema utiliza sensores de peso posicionados sob as pilhas de produtos para calcular automaticamente a quantidade de itens em estoque através da lógica: **peso_total ÷ peso_por_unidade = número_de_unidades**.

## 🎯 Objetivos Principais

- **Monitoramento Automático**: Detectar quantidade de produtos baseado no peso da pilha
- **Alertas Inteligentes**: Notificar quando estoque está baixo ou crítico
- **Interface Intuitiva**: Dashboard web para visualização em tempo real
- **Histórico Completo**: Registro de variações de estoque para análise
- **Calibração Simples**: Sistema fácil de calibrar para diferentes produtos

## 🛠️ Componentes Utilizados

### Hardware
- **ESP32 WiFi + Bluetooth**: Microcontrolador principal para processamento e comunicação
- **Módulo Sensor HX711**: Amplificador e conversor ADC de 24 bits para célula de carga
- **Célula de Carga GL 20kg**: Sensor de peso de alta precisão para medição de produtos
- **Protoboard 830 furos**: Para montagem e conexões dos componentes
- **Kit Jumper 40 unidades**: Cabos macho-macho (20cm) e macho-fêmea (20cm)
- **Cabo USB Micro 30cm**: Para programação e alimentação do ESP32

### Software
- **MicroPython**: Firmware para ESP32
- **Python 3.8+**: Backend com Flask
- **SQLite**: Banco de dados local
- **HTML5/CSS3/JavaScript**: Frontend responsivo
- **Bootstrap 5**: Framework CSS
- **Chart.js**: Visualização de dados
- **Blynk IoT**: Plataforma de monitoramento mobile

## 📁 Estrutura do Projeto

```
controle-estoque-iot/
├── esp32/                     # Código para o microcontrolador ESP32
│   ├── main/
│   │   ├── weight_sensor.py   # Driver HX711 com calibração
│   │   ├── wifi_manager.py    # Gerenciamento WiFi e envio de dados
│   │   ├── blynk_manager.py  # Integração com plataforma Blynk
│   │   └── main.py           # Lógica principal de monitoramento
│   ├── boot.py               # Inicialização do sistema
│   └── blynk_config.json    # Configuração do Blynk
├── backend/                   # Servidor Python para processamento de dados
│   ├── app.py                # API REST com Flask
│   ├── database.py           # Gerenciamento SQLite
│   └── models.py             # Modelos de dados com Pydantic
├── frontend/                  # Interface web responsiva
│   ├── index.html            # Página principal com dashboard
│   ├── style.css             # Estilos personalizados
│   └── script.js             # Lógica JavaScript e chamadas API
├── docs/                      # Documentação e esquemas
│   ├── manual_montagem.md    # Instruções detalhadas
│   └── configuracao_blynk.md # Guia de configuração Blynk
├── requirements.txt           # Dependências Python
└── README.md                 # Este arquivo
```

## ⚡ Funcionalidades Implementadas

### 1. Sistema de Monitoramento
- **Leitura Contínua**: Medição de peso a cada 5 segundos
- **Cálculo Automático**: Converte peso em número de unidades
- **Detecção de Mudanças**: Identifica adição/remoção de produtos
- **Validação de Dados**: Filtra leituras inconsistentes

### 2. Comunicação e Conectividade
- **WiFi Automático**: Conexão e reconexão automática
- **Envio de Dados**: Transmissão via HTTP POST para servidor
- **Backup Local**: Armazena dados quando sem conexão
- **Monitoramento de Bateria**: Verificação nível de bateria do dispositivo

### 3. Interface Web Completa
- **Dashboard Principal**: Cards com estatísticas em tempo real
- **Gráficos Dinâmicos**: Visualização do estoque atual
- **Tabela de Estoque**: Status detalhado por produto/dispositivo
- **Sistema de Alertas**: Gerenciamento de notificações
- **Histórico de Leituras**: Consulta filtrável de dados
- **Configurações**: Cadastro de produtos e ajustes do sistema

### 4. Sistema de Alertas
- **Estoque Baixo**: Alerta quando abaixo do mínimo configurado
- **Estoque Crítico**: Notificação urgente para reposição
- **Bateria Baixa**: Aviso quando energia do dispositivo está fraca
- **Gerenciamento**: Reconhecimento e resolução de alertas

### 5. Calibração Inteligente
- **Calibração Automática**: Com peso conhecido de referência
- **Ajuste Manual**: Configuração por produto
- **Validação**: Verificação de precisão das medições
- **Persistência**: Salva configurações de calibração

### 6. Integração Blynk IoT
- **Monitoramento Mobile**: Dashboard no aplicativo Blynk
- **Notificações Push**: Alertas em tempo real no celular
- **Gráficos em Tempo Real**: Visualização de dados históricos
- **Configuração Remota**: Ajuste de parâmetros via app
- **Múltiplos Widgets**: Displays, gauges, LEDs e gráficos

## 🔧 Como Funciona

### Lógica Principal
O sistema opera com base na seguinte equação:

```
número_de_unidades = peso_total_da_pilha ÷ peso_por_unidade
```

**Exemplo Prático:**
- Peso medido pela célula de carga: 3.0 kg
- Peso configurado por jornal: 0.150 kg
- Cálculo: 3.0 ÷ 0.150 = 20 jornais na pilha

### Fluxo de Dados
1. **ESP32** lê peso do sensor HX711
2. **Calcula** número de unidades baseado no produto atual
3. **Envia** dados via WiFi para servidor Python
4. **Servidor** armazena no banco SQLite
5. **Interface Web** exibe em tempo real

## 📋 Instalação e Configuração

### Pré-requisitos
- Python 3.8 ou superior
- Node.js (opcional, para desenvolvimento)
- IDE para ESP32 (Thonny IDE recomendado)

### 1. Backend Python
```bash
# Clone o repositório
git clone <repositório>
cd controle-estoque-iot

# Instale dependências
pip install -r requirements.txt

# Execute o servidor
cd backend
python app.py
```

### 2. Configuração do ESP32
```bash
# Instale MicroPython no ESP32
# Use Thonny IDE ou esptool

# Copie os arquivos para o ESP32:
# - esp32/boot.py
# - esp32/main/main.py
# - esp32/main/weight_sensor.py
# - esp32/main/wifi_manager.py
```

### 3. Configuração WiFi
Edite o arquivo `wifi_config.json` no ESP32:
```json
{
    "ssid": "SUA_REDE_WIFI",
    "password": "SUA_SENHA",
    "server_ip": "192.168.1.100",
    "server_port": 5000,
    "device_id": "banca_01"
}
```

### 4. Configuração Blynk
1. Crie projeto no aplicativo Blynk
2. Copie o Auth Token gerado
3. Edite `esp32/blynk_config.json` com seu token
4. Configure os widgets conforme guia

### 5. Acesso à Interface
- **Web Desktop**: Abra navegador e acesse `http://localhost:5000`
- **Web Mobile**: Acesse `http://localhost:5000` no celular (redireciona automaticamente)
- **APK Android**: Gere APK instalável via Cordova (veja pasta `cordova_app/`)
- **Blynk**: Instale app Blynk e use seu Auth Token

## 🔌 Esquema de Conexão

### HX711 → ESP32
- **VCC** → 3.3V
- **GND** → GND
- **DT** → GPIO 21
- **SCK** → GPIO 22

### Célula de Carga → HX711
- **Vermelho** → E+ (Excitação +)
- **Preto** → E- (Excitação -)
- **Branco** → A- (Sinal -)
- **Verde** → A+ (Sinal +)

### Botão de Calibração
- **Botão** → GPIO 0 (com pull-up)
- **LED** → GPIO 2 (LED onboard)

## ⚙️ Configuração de Produtos

### Exemplos de Configuração
```python
products = {
    'jornal': {
        'weight_per_unit': 0.150,  # 150g por jornal
        'min_stock': 5,             # Alertar com 5 ou menos
        'description': 'Jornal diário'
    },
    'revista': {
        'weight_per_unit': 0.300,  # 300g por revista
        'min_stock': 3,             # Alertar com 3 ou menos
        'description': 'Revista semanal'
    }
}
```

## 📱 Interface Web

### Dashboard Principal
- **Cards de Status**: Dispositivos ativos, produtos monitorados, estoque baixo, alertas críticos
- **Gráfico de Barras**: Visualização do estoque atual por produto
- **Leituras Recentes**: Últimas 5 medições com timestamp

### Aba de Estoque
- **Tabela Detalhada**: Status por dispositivo e produto
- **Indicadores Visuais**: Cores para status (alto/médio/baixo)
- **Ações Rápidas**: Botões para histórico e detalhes

### Sistema de Alertas
- **Lista de Alertas**: Todos os alertas ativos
- **Filtros**: Por dispositivo, tipo, severidade
- **Ações**: Reconhecer, resolver, limpar resolvidos

### Histórico de Leituras
- **Consulta Avançada**: Filtros por dispositivo, data, limite
- **Tabela Completa**: Todas as leituras com detalhes
- **Exportação**: Possibilidade de exportar dados

## 🚀 Primeiros Passos

### 1. Montagem do Hardware
1. Monte o circuito na protoboard seguindo o esquema
2. Posicione a célula de carga sob a pilha de produtos
3. Conecte o ESP32 ao computador para programação

### 2. Calibração Inicial
1. Pressione o botão de calibração (GPIO 0)
2. Remova todos os pesos da balança
3. Coloque um peso conhecido (ex: 1kg)
4. Sistema calcula fator de escala automaticamente

### 3. Configuração de Produtos
1. Acesse a interface web
2. Vá para aba "Configurações"
3. Adicione produtos com peso por unidade real
4. Defina estoques mínimos para alertas

### 4. Monitoramento
1. Sistema começa monitoramento automático
2. Dados são enviados a cada 30 segundos ou quando há mudança
3. Interface web atualiza em tempo real
4. Alertas são gerados automaticamente

## 🛡️ Segurança e Boas Práticas

### Segurança
- Senhas WiFi armazenadas criptografadas
- Validação de dados na API
- Proteção contra injeção SQL
- Logs de acesso e erros

### Boas Práticas
- Backup automático do banco de dados
- Limpeza periódica de dados antigos
- Monitoramento de saúde do sistema
- Documentação completa

## 🔮 Funcionalidades Futuras

- **Múltiplos Dispositivos**: Suporte a várias balanças simultâneas
- **Machine Learning**: Previsão de demanda baseada em histórico
- **Notificações Push**: Alertas para dispositivos móveis
- **Integração ERP**: Conexão com sistemas de gestão
- **Relatórios Avançados**: Análises estatísticas detalhadas

## 📞 Suporte e Manutenção

### Troubleshooting Comum
- **Sensor não lê**: Verifique conexões HX711
- **WiFi não conecta**: Confirme SSID e senha
- **Dados inconsistentes**: Recalibre o sensor
- **Interface não carrega**: Verifique se servidor está rodando

### Manutenção Preventiva
- Limpeza da célula de carga mensalmente
- Verificação de cabos e conexões
- Backup semanal do banco de dados
- Atualização de firmware quando necessário

## 👥 Autores e Contribuição

**Projeto desenvolvido para disciplina de Aplicação de Cloud, IoT e Indústria 4.0**

- **Instituição**: Universidade Federal Fluminense (UFF)
- **Local de Aplicação**: Banca de jornal - Alameda, Niterói/RJ
- **Ano**: 2024

### Licença
Este projeto está licenciado sob a MIT License - sinta-se livre para usar, modificar e distribuir.

---

**Para dúvidas ou sugestões, entre em contato através dos canais da disciplina.**
