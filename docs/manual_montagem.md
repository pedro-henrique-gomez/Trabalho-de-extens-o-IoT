# Manual de Montagem e Instalação

## 📋 Sumário

1. [Visão Geral](#visão-geral)
2. [Componentes Necessários](#componentes-necessários)
3. [Ferramentas](#ferramentas)
4. [Esquema de Conexão](#esquema-de-conexão)
5. [Montagem Passo a Passo](#montagem-passo-a-passo)
6. [Instalação do MicroPython](#instalação-do-micropython)
7. [Configuração Inicial](#configuração-inicial)
8. [Testes e Validação](#testes-e-validação)
9. [Solução de Problemas](#solução-de-problemas)
10. [Manutenção](#manutenção)

---

## 🔍 Visão Geral

Este manual detalha a montagem completa do sistema de controle de estoque IoT para banca de jornal. O sistema consiste em:

- **Sensor de Peso**: Célula de carga + módulo HX711
- **Processamento**: ESP32 com MicroPython
- **Comunicação**: WiFi para envio de dados
- **Interface**: Dashboard web para visualização

---

## 🧩 Componentes Necessários

### Hardware Principal
| Componente | Quantidade | Especificação |
|------------|------------|--------------|
| ESP32 WiFi + Bluetooth | 1 | Development Board |
| Módulo HX711 | 1 | Amplificador para célula de carga |
| Célula de Carga GL 20kg | 1 | Sensor de peso |
| Protoboard | 1 | 830 furos |
| Jumpers Macho-Macho | 20 | 20cm |
| Jumpers Macho-Fêmea | 20 | 20cm |
| Cabo USB Micro | 1 | 30cm |
| Fonte 5V | 1 | Para alimentação |

### Componentes Adicionais
- Botão push (para calibração)
- Resistores 10kΩ (pull-up)
- LED indicador
- Caixa protetora
- Suporte para célula de carga

---

## 🛠️ Ferramentas

### Essenciais
- **Alicate de corte**: Para cortar jumpers
- **Alicate de crimpagem**: Para conectores
- **Multímetro**: Para testes elétricos
- **Ferro de solda** (opcional): Para conexões permanentes

### Software
- **Thonny IDE**: Programação MicroPython
- **esptool.py**: Flash do firmware
- **Serial Monitor**: Debug e testes

---

## 🔌 Esquema de Conexão

### Conexões HX711 → ESP32

```
HX711    →    ESP32
VCC      →    3.3V
GND      →    GND
DT       →    GPIO 21
SCK      →    GPIO 22
```

### Conexões Célula de Carga → HX711

```
Célula de Carga    →    HX711
Fio Vermelho       →    E+ (Excitação +)
Fio Preto         →    E- (Excitação -)
Fio Verde         →    A+ (Sinal +)
Fio Branco        →    A- (Sinal -)
```

### Conexões Adicionais

```
Componente         →    ESP32
Botão Calibração   →    GPIO 0 + GND
LED Indicador      →    GPIO 2 + GND
```

### Diagrama Completo

```
      +---------------------+
      |      ESP32         |
      |                     |
      | 3.3V ──────┐       |
      | GND  ──────┼───────┐|
      | GPIO 21 ────┼───────┼─ HX711
      | GPIO 22 ────┘       |  │
      | GPIO 0 ──────┐       |  │
      | GPIO 2 ──────┼───────┘  │
      +---------------------+     │
                                │
                    +-----------┴-----------+
                    |      Célula de Carga  |
                    +----------------------+
```

---

## 🔧 Montagem Passo a Passo

### Passo 1: Preparação da Protoboard

1. **Posicione o ESP32** na extremidade esquerda da protoboard
2. **Insira o HX711** ao lado do ESP32, mantendo espaço para jumpers
3. **Verifique polaridade** dos componentes

### Passo 2: Conexões de Alimentação

1. **Conecte VCC do HX711** ao pino 3.3V do ESP32
2. **Conecte GND do HX711** ao pino GND do ESP32
3. **Verifique com multímetro** se tensão está correta (3.3V)

### Passo 3: Conexões de Sinal

1. **Conecte DT (Data)** do HX711 ao GPIO 21 do ESP32
2. **Conecte SCK (Clock)** do HX711 ao GPIO 22 do ESP32
3. **Use jumpers de cores diferentes** para facilitar identificação

### Passo 4: Célula de Carga

1. **Identifique os fios** da célula de carga:
   - Vermelho: Excitação positiva (E+)
   - Preto: Excitação negativa (E-)
   - Verde: Sinal positivo (A+)
   - Branco: Sinal negativo (A-)

2. **Conecte os fios** aos terminais correspondentes no HX711
3. **Aperte os parafusos** firmemente, sem excesso

### Passo 5: Botão de Calibração

1. **Posicione o botão** na protoboard
2. **Conecte um terminal** ao GPIO 0
3. **Conecte o outro terminal** ao GND
4. **Adicione resistor pull-up** de 10kΩ se necessário

### Passo 6: LED Indicador

1. **Conecte o anodo (+) do LED** ao GPIO 2
2. **Conecte o catodo (-) do LED** ao GND
3. **Adicione resistor limitador** de 220Ω se necessário

---

## 💻 Instalação do MicroPython

### 1. Download do Firmware

```bash
# Baixe o firmware adequado para seu ESP32
# Visite: https://micropython.org/download/esp32/

# Exemplo para ESP32 genérico
wget https://micropython.org/resources/firmware/esp32-20210902-v1.17.bin
```

### 2. Instalação do esptool

```bash
pip install esptool
```

### 3. Flash do Firmware

```bash
# Entre no modo bootloader do ESP32 (pressione BOOT + RESET)
# Apague a flash anterior
esptool.py --port COM3 erase_flash

# Grave o novo firmware
esptool.py --port COM3 --baud 460800 write_flash -z 0x1000 esp32-20210902-v1.17.bin
```

### 4. Verificação

1. **Abra o Thonny IDE**
2. **Configure o interpretador** para MicroPython (ESP32)
3. **Teste com**:
   ```python
   import machine
   print("Hello from ESP32!")
   ```

---

## ⚙️ Configuração Inicial

### 1. Upload dos Arquivos

Usando o Thonny IDE, copie os seguintes arquivos para o ESP32:

```
/boot.py
/main/
  ├── main.py
  ├── weight_sensor.py
  └── wifi_manager.py
```

### 2. Configuração WiFi

Crie o arquivo `wifi_config.json`:

```json
{
    "ssid": "SUA_REDE_WIFI",
    "password": "SUA_SENHA_WIFI",
    "server_ip": "192.168.1.100",
    "server_port": 5000,
    "device_id": "banca_01"
}
```

### 3. Primeiro Teste

1. **Conecte o ESP32** ao computador
2. **Abra o Serial Monitor** (115200 baud)
3. **Observe as mensagens** de inicialização

---

## 🧪 Testes e Validação

### Teste 1: Conexão WiFi

```python
# No terminal REPL do ESP32
from wifi_manager import WiFiManager
wifi = WiFiManager()
wifi.connect()
```

**Resultado esperado**: "Conectado à rede WiFi!"

### Teste 2: Sensor HX711

```python
# No terminal REPL
from weight_sensor import HX711
sensor = HX711()
reading = sensor.read()
print(f"Leitura bruta: {reading}")
```

**Resultado esperado**: Valor numérico (ex: -874321)

### Teste 3: Calibração

1. **Pressione o botão de calibração**
2. **Siga as instruções** no serial monitor
3. **Coloque peso conhecido** (ex: 1kg)
4. **Verifique fator de escala** calculado

### Teste 4: Sistema Completo

1. **Posicione produtos** sobre a célula de carga
2. **Observe leituras** no serial monitor
3. **Verifique cálculo** de unidades
4. **Confirme envio** para servidor

---

## 🔧 Solução de Problemas

### Problema: Sensor não lê

**Sintomas**: Leitura sempre 0 ou valores absurdos

**Causas Possíveis**:
- Conexões frouxas
- Fios invertidos
- Sensor danificado

**Soluções**:
1. **Verifique todas as conexões** HX711 ↔ ESP32
2. **Confirme fiação da célula de carga**
3. **Teste com multímetro** continuidade dos fios
4. **Substitua HX711** se necessário

### Problema: WiFi não conecta

**Sintomas**: "Timeout na conexão WiFi"

**Causas Possíveis**:
- SSID/senha incorretos
- Sinal fraco
- Problemas de DHCP

**Soluções**:
1. **Verifique credenciais** no arquivo de configuração
2. **Teste proximidade** ao roteador
3. **Reinicie ESP32** e roteador
4. **Use IP fixo** se necessário

### Problema: Leituras instáveis

**Sintomas**: Valores variando muito sem motivo

**Causas Possíveis**:
- Vibrações
- Interferência elétrica
- Célula de carga mal fixada

**Soluções**:
1. **Isole a célula de carga** de vibrações
2. **Use fios blindados** para longas distâncias
3. **Fixe firmemente** a célula de carga
4. **Adicione média móvel** no software

### Problema: Cálculo incorreto

**Sintomas**: Número de unidades não corresponde à realidade

**Causas Possíveis**:
- Peso por unidade incorreto
- Fator de escala errado
- Unidades de medida diferentes

**Soluções**:
1. **Meça peso real** de um produto
2. **Recalibre o sensor** com peso conhecido
3. **Verifique unidades** (kg vs g)
4. **Ajuste configuração** do produto

---

## 🔧 Manutenção

### Manutenção Diária

- **Verifique LED indicador** de funcionamento
- **Monitore conexão WiFi** através do dashboard
- **Observe leituras** anormais no sistema

### Manutenção Semanal

- **Limpe a célula de carga** com pano seco
- **Verifique cabos e conexões**
- **Teste botão de calibração**
- **Backup do banco de dados**

### Manutenção Mensal

- **Recalibração do sensor**
- **Verificação de precisão** com pesos conhecidos
- **Limpeza geral da protoboard**
- **Atualização de firmware** se necessário

### Calibração Periódica

1. **Frequência**: A cada 30 dias ou quando notar imprecisão
2. **Procedimento**:
   - Remova todos os pesos
   - Pressione botão de calibração
   - Use peso padrão certificado (ex: 1kg)
   - Verifique resultado no dashboard

---

## 📝 Checklists

### Checklist de Montagem

- [ ] ESP32 posicionado corretamente na protoboard
- [ ] HX711 conectado com alimentação 3.3V
- [ ] DT conectado ao GPIO 21
- [ ] SCK conectado ao GPIO 22
- [ ] Célula de carga com fios corretos
- [ ] Botão de calibração no GPIO 0
- [ ] LED indicador no GPIO 2
- [ ] Todas as conexões firmes
- [ ] MicroPython instalado
- [ ] Arquivos de código carregados

### Checklist de Testes

- [ ] Conexão WiFi estabelecida
- [ ] Sensor HX711 respondendo
- [ ] Calibração realizada com sucesso
- [ ] Leitura de peso estável
- [ ] Cálculo de unidades correto
- [ ] Envio de dados funcionando
- [ ] Dashboard recebendo informações
- [ ] Alertas sendo gerados

---

## 🚨 Segurança

### Precauções Elétricas

- **Nunca exceda 3.3V** nos pinos do ESP32
- **Desligue alimentação** durante montagem
- **Use fontes reguladas** e estabilizadas
- **Evite curtos-circuitos** na protoboard

### Precauções Mecânicas

- **Não sobrecarregue** a célula de carga (máx 20kg)
- **Fixe firmemente** todos os componentes
- **Evite quedas** e impactos
- **Proteja contra umidade** e poeira

---

## 📞 Suporte Técnico

### Contato para Dúvidas

- **Disciplina**: Aplicação de Cloud, IoT e Indústria 4.0
- **Instituição**: Universidade Federal Fluminense (UFF)
- **Local**: Banca de jornal - Alameda, Niterói/RJ

### Recursos Online

- **Documentação MicroPython**: https://docs.micropython.org/
- **Datasheet HX711**: Disponível online
- **Forum ESP32**: Comunidades de desenvolvimento

---

## 📄 Histórico de Versões

| Versão | Data | Alterações |
|--------|------|------------|
| 1.0 | 12/05/2024 | Versão inicial completa |
| 1.1 | DD/MM/AAAA | Correções e melhorias |

---

**Este manual foi desenvolvido como parte do projeto de extensão da disciplina de Aplicação de Cloud, IoT e Indústria 4.0.**
