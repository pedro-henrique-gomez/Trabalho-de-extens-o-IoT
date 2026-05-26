# Guia de Configuração do Blynk

## 📋 Sumário

1. [Visão Geral](#visão-geral)
2. [Criação do Projeto Blynk](#criação-do-projeto-blynk)
3. [Configuração dos Widgets](#configuração-dos-widgets)
4. [Mapeamento de Pinos](#mapeamento-de-pinos)
5. [Notificações](#notificações)
6. [Troubleshooting](#troubleshooting)

---

## 🔍 Visão Geral

O Blynk é uma plataforma IoT que permite criar interfaces mobile e web para monitorar dispositivos. Neste projeto, utilizamos o Blynk para:

- **Monitoramento em tempo real** via aplicativo mobile
- **Notificações push** para alertas de estoque
- **Visualização de dados** históricos
- **Controle remoto** do sistema

---

## 📱 Criação do Projeto Blynk

### 1. Instale o Aplicativo Blynk

- **Android**: [Google Play Store](https://play.google.com/store/apps/details?id=cc.blynk)
- **iOS**: [App Store](https://apps.apple.com/app/blynk-iot/id1434778253)

### 2. Crie sua Conta

1. Abra o aplicativo Blynk
2. Faça registro com email ou redes sociais
3. Verifique seu email

### 3. Crie Novo Projeto

1. Toque em **"New Project"**
2. Configure o projeto:
   - **Name**: `Controle Estoque Banca`
   - **Device**: `ESP32`
   - **Connection Type**: `WiFi`
   - **Auth Token**: Será gerado automaticamente

### 4. Obtenha o Auth Token

O Auth Token será enviado para seu email. Copie este token - ele será usado no código ESP32.

---

## 🎛️ Configuração dos Widgets

### Widget 1: Display de Peso (V0)

- **Tipo**: `Value Display`
- **Pino Virtual**: `V0`
- **Nome**: `Peso (kg)`
- **Configurações**:
  - Reading Frequency: `PUSH`
  - Decimal Places: `2`
  - Color: Azul

### Widget 2: Display de Unidades (V1)

- **Tipo**: `Value Display`
- **Pino Virtual**: `V1`
- **Nome**: `Unidades`
- **Configurações**:
  - Reading Frequency: `PUSH`
  - Decimal Places: `0`
  - Color: Verde

### Widget 3: Status do Estoque (V2)

- **Tipo**: `LED`
- **Pino Virtual**: `V2`
- **Nome**: `Status Estoque`
- **Configurações**:
  - Colors:
    - 0: Vermelho (Vazio/Crítico)
    - 1: Laranja (Baixo)
    - 2: Amarelo (Médio)
    - 3: Verde (Alto)

### Widget 4: Nível da Bateria (V3)

- **Tipo**: `Gauge`
- **Pino Virtual**: `V3`
- **Nome**: `Bateria (%)`
- **Configurações**:
  - Min: `0`
  - Max: `100`
  - Color: Verde para amarelo para vermelho

### Widget 5: Força do Sinal (V4)

- **Tipo**: `SuperChart`
- **Pino Virtual**: `V4`
- **Nome**: `Sinal WiFi`
- **Configurações**:
  - Style: `Line`
  - Y-axis: `-100 a 0` (dBm)

### Widget 6: Tipo de Produto (V6)

- **Tipo**: `LCD`
- **Pino Virtual**: `V6`
- **Nome**: `Produto`
- **Configurações**:
  - Advanced mode: OFF
  - Text: `Produto: /pin/`

### Widget 7: Gráfico de Peso Histórico

- **Tipo**: `SuperChart`
- **Pino Virtual**: `V0`
- **Nome**: `Histórico de Peso`
- **Configurações**:
  - Style: `Line`
  - Time Range: `1D` (1 dia)
  - Data Points: `144` (10 minutos)

### Widget 8: Gráfico de Unidades

- **Tipo**: `SuperChart`
- **Pino Virtual**: `V1`
- **Nome**: `Histórico de Unidades`
- **Configurações**:
  - Style: `Bars`
  - Time Range: `1D`
  - Data Points: `144`

### Widget 9: Botão de Calibração

- **Tipo**: `Button`
- **Pino Virtual**: `V8`
- **Nome**: `Calibrar`
- **Configurações**:
  - Mode: `Push`
  - Color: Azul

---

## 🔌 Mapeamento de Pinos Virtuais

| Pino Virtual | Dado Enviado | Widget | Descrição |
|--------------|---------------|---------|-----------|
| V0 | Peso em kg | Value Display | Peso atual da pilha |
| V1 | Número de unidades | Value Display | Quantidade calculada |
| V2 | Status do estoque | LED | 0=vazio, 1=baixo, 2=médio, 3=alto |
| V3 | Bateria (%) | Gauge | Nível da bateria do ESP32 |
| V4 | Sinal WiFi | SuperChart | Força do sinal em dBm |
| V5 | Timestamp | Label | Última atualização |
| V6 | Tipo de produto | LCD | Nome do produto atual |
| V7 | Estoque mínimo | Value Display | Configuração do produto |
| V8 | Status calibração | LED | 0=falha, 1=sucesso |

---

## 🔔 Configuração de Notificações

### Notificações Push

1. No projeto Blynk, vá em **Device Settings**
2. Ative **Push Notifications**
3. Configure as notificações no código ESP32

### Email Notifications

1. Configure seu email no perfil Blynk
2. Ative **Email Notifications**
3. Configure destinatários no código

### Eventos

O sistema envia notificações automaticamente para:

- **Estoque Baixo**: Quando unidades ≤ estoque mínimo
- **Estoque Crítico**: Quando unidades = 0 ou status desconhecido
- **Calibração**: Sucesso ou falha na calibração
- **Bateria Baixa**: Quando bateria < 20%

---

## 📱 Layout Sugerido

Organize os widgets na tela do celular:

```
┌─────────────────────────┐
│    Controle Estoque     │
│        Banca           │
├─────────────────────────┤
│ Peso: 3.50 kg        │
│ Unidades: 23          │
│ Status: ● Verde       │
├─────────────────────────┤
│ Produto: Jornal       │
│ Bateria: 85%         │
│ Sinal: -45 dBm       │
├─────────────────────────┤
│ [Gráfico de Peso]     │
│ [Gráfico Unidades]    │
├─────────────────────────┤
│    [Calibrar]         │
└─────────────────────────┘
```

---

## ⚙️ Configuração no ESP32

### 1. Atualize blynk_config.json

```json
{
    "enabled": true,
    "auth_token": "SEU_TOKEN_AQUI",
    "notifications": true,
    "email_alerts": false,
    "server": "blynk.cloud",
    "port": 8080
}
```

### 2. Reinicie o ESP32

O sistema irá:
- Conectar ao Blynk automaticamente
- Enviar dados iniciais para todos os widgets
- Começar o monitoramento em tempo real

---

## 🧪 Testes de Funcionamento

### Teste 1: Conexão Blynk

1. Verifique se o dispositivo aparece online no app
2. Observe os widgets recebendo dados
3. Confirme timestamp de última atualização

### Teste 2: Leitura de Dados

1. Coloque produtos sobre a célula de carga
2. Verifique peso em V0
3. Confirme cálculo de unidades em V1
4. Observe status em V2

### Teste 3: Alertas

1. Remova produtos até estoque baixo
2. Aguarde notificação push
3. Verifique mudança de cor no LED V2

### Teste 4: Calibração

1. Pressione botão de calibração no app
2. Siga instruções no Serial Monitor
3. Confirme sucesso no LED V8

---

## 🔧 Troubleshooting

### Problema: Widgets não atualizam

**Causas Possíveis**:
- Auth Token incorreto
- Dispositivo offline
- Problemas de conexão WiFi

**Soluções**:
1. Verifique Auth Token no blynk_config.json
2. Confirme conexão WiFi do ESP32
3. Reinicie o dispositivo

### Problema: Notificações não funcionam

**Causas Possíveis**:
- Notificações desativadas
- Permissões do app
- Limite de notificações

**Soluções**:
1. Ative notificações no app Blynk
2. Verifique permissões do celular
3. Aguarde alguns minutos

### Problema: Dados incorretos

**Causas Possíveis**:
- Calibração incorreta
- Peso por unidade errado
- Interferência no sensor

**Soluções**:
1. Recalibre o sensor
2. Verifique configuração do produto
3. Isole o sensor de vibrações

### Problema: Conexão instável

**Causas Possíveis**:
- Sinal WiFi fraco
- Consumo de energia
- Conflito de pinos

**Soluções**:
1. Melhore sinal WiFi
2. Use fonte de alimentação adequada
3. Verifique configuração dos pinos

---

## 📊 Limitações e Considerações

### Limitações Gratuitas

- **Energy**: 1.000 unidades/dia
- **DataPoints**: 5 por device
- **Widgets**: Limitado por plano

### Otimização

- Envie dados apenas quando necessário
- Use intervalos adequados entre envios
- Limpe dados antigos regularmente

### Melhores Práticas

- Monitore consumo de energy
- Use widgets eficientes
- Otimize código para reduzir requisições

---

## 🔄 Manutenção

### Diária

- Verifique status dos widgets
- Monitore consumo de energy
- Confirme recebimento de dados

### Semanal

- Limpe dados antigos dos gráficos
- Verifique calibração
- Teste notificações

### Mensal

- Revise configuração de widgets
- Otimize layout do dashboard
- Atualize firmware se necessário

---

## 📞 Suporte Blynk

- **Documentação**: https://blynk.io/docs
- **Comunidade**: https://community.blynk.cc
- **Suporte**: support@blynk.io

---

**Este guia foi desenvolvido como parte do projeto de controle de estoque IoT para a disciplina de Aplicação de Cloud, IoT e Indústria 4.0.**
