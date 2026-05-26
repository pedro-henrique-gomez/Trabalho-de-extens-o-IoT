"""
Módulo para integração com plataforma Blynk IoT
Permite monitoramento via aplicativo mobile e web
"""

import urequests
import time
import json

class BlynkManager:
    def __init__(self, auth_token, server='blynk.cloud', port=8080):
        """
        Inicializa gerenciador Blynk
        
        Args:
            auth_token: Token de autenticação do projeto Blynk
            server: Servidor Blynk (padrão: blynk.cloud)
            port: Porta do servidor (padrão: 8080)
        """
        self.auth_token = auth_token
        self.server = server
        self.port = port
        self.base_url = f"http://{server}:{port}"
        
    def send_virtual_pin(self, pin, value):
        """
        Envia valor para pino virtual Blynk
        
        Args:
            pin: Número do pino virtual (ex: V0, V1)
            value: Valor a ser enviado
            
        Returns:
            bool: True se enviado com sucesso
        """
        try:
            url = f"{self.base_url}/{self.auth_token}/update/{pin}"
            response = urequests.get(f"{url}?value={value}")
            
            if response.status_code == 200:
                print(f"Blynk: {pin} = {value}")
                response.close()
                return True
            else:
                print(f"Erro Blynk: {response.status_code}")
                response.close()
                return False
                
        except Exception as e:
            print(f"Erro ao enviar para Blynk: {e}")
            return False
            
    def send_notification(self, message):
        """
        Envia notificação push para dispositivos móveis
        
        Args:
            message: Mensagem da notificação
            
        Returns:
            bool: True se enviado com sucesso
        """
        try:
            url = f"{self.base_url}/{self.auth_token}/notify"
            response = urequests.post(url, data=message.encode())
            
            if response.status_code == 200:
                print(f"Notificação Blynk enviada: {message}")
                response.close()
                return True
            else:
                print(f"Erro notificação Blynk: {response.status_code}")
                response.close()
                return False
                
        except Exception as e:
            print(f"Erro ao enviar notificação: {e}")
            return False
            
    def send_email(self, to, subject, message):
        """
        Envia email via Blynk
        
        Args:
            to: Email do destinatário
            subject: Assunto do email
            message: Corpo do email
            
        Returns:
            bool: True se enviado com sucesso
        """
        try:
            url = f"{self.base_url}/{self.auth_token}/email"
            data = f"{to}\n{subject}\n{message}"
            response = urequests.post(url, data=data.encode())
            
            if response.status_code == 200:
                print(f"Email Blynk enviado para {to}")
                response.close()
                return True
            else:
                print(f"Erro email Blynk: {response.status_code}")
                response.close()
                return False
                
        except Exception as e:
            print(f"Erro ao enviar email: {e}")
            return False
            
    def log_event(self, event_code, description):
        """
        Regra evento no log do Blynk
        
        Args:
            event_code: Código do evento
            description: Descrição do evento
            
        Returns:
            bool: True se registrado com sucesso
        """
        try:
            url = f"{self.base_url}/{self.auth_token}/log/event"
            data = f"{event_code}\n{description}"
            response = urequests.post(url, data=data.encode())
            
            if response.status_code == 200:
                print(f"Evento Blynk registrado: {event_code}")
                response.close()
                return True
            else:
                print(f"Erro evento Blynk: {response.status_code}")
                response.close()
                return False
                
        except Exception as e:
            print(f"Erro ao registrar evento: {e}")
            return False

# Configuração dos pinos virtuais Blynk
BLYNK_PINS = {
    'weight': 'V0',           # Peso atual em kg
    'units': 'V1',            # Número de unidades
    'stock_status': 'V2',     # Status do estoque (0=vazio, 1=baixo, 2=médio, 3=alto)
    'battery': 'V3',          # Nível da bateria (%)
    'signal': 'V4',           # Força do sinal WiFi
    'last_update': 'V5',      # Timestamp da última atualização
    'product_type': 'V6',     # Tipo de produto atual
    'min_stock': 'V7',        # Estoque mínimo configurado
    'calibration_status': 'V8' # Status da calibração
}

# Funções de integração
def send_stock_data(blynk, weight, units, stock_status, battery=None, signal=None, product_type='jornal'):
    """
    Envia dados completos do estoque para Blynk
    
    Args:
        blynk: Instância do BlynkManager
        weight: Peso em kg
        units: Número de unidades
        stock_status: Status do estoque
        battery: Nível da bateria (opcional)
        signal: Força do sinal (opcional)
        product_type: Tipo de produto
    """
    try:
        # Envia dados principais
        blynk.send_virtual_pin(BLYNK_PINS['weight'], f"{weight:.2f}")
        blynk.send_virtual_pin(BLYNK_PINS['units'], units)
        blynk.send_virtual_pin(BLYNK_PINS['product_type'], product_type)
        blynk.send_virtual_pin(BLYNK_PINS['last_update'], int(time.time()))
        
        # Status do estoque (mapeamento para valores numéricos)
        status_map = {'low': 1, 'medium': 2, 'high': 3, 'unknown': 0}
        status_value = status_map.get(stock_status, 0)
        blynk.send_virtual_pin(BLYNK_PINS['stock_status'], status_value)
        
        # Dados opcionais
        if battery is not None:
            blynk.send_virtual_pin(BLYNK_PINS['battery'], f"{battery:.1f}")
            
        if signal is not None:
            blynk.send_virtual_pin(BLYNK_PINS['signal'], signal)
            
        return True
        
    except Exception as e:
        print(f"Erro ao enviar dados para Blynk: {e}")
        return False

def send_alert_notification(blynk, alert_type, product, units, min_stock):
    """
    Envia notificação de alerta via Blynk
    
    Args:
        blynk: Instância do BlynkManager
        alert_type: Tipo de alerta (low, critical)
        product: Nome do produto
        units: Unidades atuais
        min_stock: Estoque mínimo
    """
    try:
        if alert_type == 'critical':
            message = f"🚨 ESTOQUE CRÍTICO! {product}: {units} unidades (mínimo: {min_stock})"
        else:
            message = f"⚠️ Estoque baixo de {product}: {units} unidades (mínimo: {min_stock})"
            
        blynk.send_notification(message)
        
        # Registra evento
        event_code = f"stock_{alert_type}"
        description = f"{product}: {units}/{min_stock} unidades"
        blynk.log_event(event_code, description)
        
        return True
        
    except Exception as e:
        print(f"Erro ao enviar alerta Blynk: {e}")
        return False

def send_calibration_notification(blynk, success=True, error_msg=None):
    """
    Envia notificação sobre calibração
    
    Args:
        blynk: Instância do BlynkManager
        success: Se calibração foi bem-sucedida
        error_msg: Mensagem de erro (se houver)
    """
    try:
        if success:
            message = "✅ Calibração do sensor concluída com sucesso!"
            blynk.send_virtual_pin(BLYNK_PINS['calibration_status'], 1)
        else:
            message = f"❌ Falha na calibração: {error_msg}"
            blynk.send_virtual_pin(BLYNK_PINS['calibration_status'], 0)
            
        blynk.send_notification(message)
        return True
        
    except Exception as e:
        print(f"Erro ao enviar notificação de calibração: {e}")
        return False
