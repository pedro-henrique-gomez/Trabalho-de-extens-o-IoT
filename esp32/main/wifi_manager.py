"""
Módulo para gerenciamento de conexão WiFi no ESP32
Desenvolvido para MicroPython
"""

import network
import time
import json
import machine
from machine import Pin

class WiFiManager:
    def __init__(self, config_file='wifi_config.json'):
        """
        Inicializa o gerenciador WiFi
        
        Args:
            config_file: Arquivo de configuração WiFi
        """
        self.wlan = network.WLAN(network.STA_IF)
        self.config_file = config_file
        self.config = self.load_config()
        
    def load_config(self):
        """Carrega configurações WiFi do arquivo"""
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except:
            # Configuração padrão
            return {
                'ssid': 'SUA_REDE_WIFI',
                'password': 'SUA_SENHA',
                'server_ip': '192.168.1.100',
                'server_port': 5000,
                'device_id': 'banca_01'
            }
            
    def save_config(self):
        """Salva configurações WiFi no arquivo"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f)
            return True
        except:
            return False
            
    def connect(self, timeout=10):
        """
        Conecta à rede WiFi
        
        Args:
            timeout: Tempo máximo de conexão em segundos
            
        Returns:
            bool: True se conectado, False caso contrário
        """
        if not self.wlan.active():
            self.wlan.active(True)
            
        if self.wlan.isconnected():
            print("Já conectado à rede WiFi")
            return True
            
        print(f"Conectando à rede {self.config['ssid']}...")
        self.wlan.connect(self.config['ssid'], self.config['password'])
        
        start_time = time.time()
        while not self.wlan.isconnected():
            if time.time() - start_time > timeout:
                print("Timeout na conexão WiFi")
                return False
            time.sleep(0.5)
            
        print("Conectado à rede WiFi!")
        print(f"IP: {self.wlan.ifconfig()[0]}")
        return True
        
    def disconnect(self):
        """Desconecta da rede WiFi"""
        if self.wlan.isconnected():
            self.wlan.disconnect()
            self.wlan.active(False)
            print("Desconectado da rede WiFi")
            
    def is_connected(self):
        """Verifica se está conectado à rede WiFi"""
        return self.wlan.isconnected()
        
    def get_ip(self):
        """Retorna o IP atual"""
        if self.wlan.isconnected():
            return self.wlan.ifconfig()[0]
        return None
        
    def scan_networks(self):
        """Escaneia redes WiFi disponíveis"""
        if not self.wlan.active():
            self.wlan.active(True)
            
        networks = self.wlan.scan()
        available_networks = []
        
        for net in networks:
            ssid = net[0].decode('utf-8')
            rssi = net[3]
            available_networks.append({'ssid': ssid, 'rssi': rssi})
            
        return available_networks
        
    def update_config(self, ssid=None, password=None, server_ip=None, server_port=None, device_id=None):
        """Atualiza configurações"""
        if ssid:
            self.config['ssid'] = ssid
        if password:
            self.config['password'] = password
        if server_ip:
            self.config['server_ip'] = server_ip
        if server_port:
            self.config['server_port'] = server_port
        if device_id:
            self.config['device_id'] = device_id
            
        return self.save_config()
        
    def get_config(self):
        """Retorna configuração atual"""
        return self.config

# Função para enviar dados via HTTP
def send_data_http(wifi_manager, data):
    """
    Envia dados para o servidor via HTTP POST
    
    Args:
        wifi_manager: Instância do WiFiManager
        data: Dicionário com dados a serem enviados
        
    Returns:
        bool: True se enviado com sucesso, False caso contrário
    """
    if not wifi_manager.is_connected():
        print("Não conectado ao WiFi")
        return False
        
    try:
        import urequests
        
        url = f"http://{wifi_manager.config['server_ip']}:{wifi_manager.config['server_port']}/api/data"
        headers = {'Content-Type': 'application/json'}
        
        # Adiciona timestamp e device_id aos dados
        data['timestamp'] = time.time()
        data['device_id'] = wifi_manager.config['device_id']
        
        response = urequests.post(url, json=data, headers=headers)
        
        if response.status_code == 200:
            print("Dados enviados com sucesso")
            response.close()
            return True
        else:
            print(f"Erro ao enviar dados: {response.status_code}")
            response.close()
            return False
            
    except Exception as e:
        print(f"Erro ao enviar dados: {e}")
        return False

# Função para enviar dados via MQTT (alternativa)
def send_data_mqtt(wifi_manager, data):
    """
    Envia dados para o servidor via MQTT
    
    Args:
        wifi_manager: Instância do WiFiManager
        data: Dicionário com dados a serem enviados
        
    Returns:
        bool: True se enviado com sucesso, False caso contrário
    """
    try:
        from umqtt.simple import MQTTClient
        
        client = MQTTClient(
            client_id=wifi_manager.config['device_id'],
            server=wifi_manager.config['server_ip'],
            port=wifi_manager.config.get('mqtt_port', 1883)
        )
        
        client.connect()
        
        topic = f"banca/{wifi_manager.config['device_id']}/data"
        payload = json.dumps(data)
        
        client.publish(topic, payload)
        client.disconnect()
        
        print("Dados enviados via MQTT com sucesso")
        return True
        
    except Exception as e:
        print(f"Erro ao enviar dados via MQTT: {e}")
        return False

# Função de teste de conexão
def test_connection(wifi_manager):
    """Testa a conexão e envio de dados"""
    if wifi_manager.connect():
        test_data = {
            'weight': 1.5,
            'product': 'jornal',
            'action': 'test'
        }
        
        if send_data_http(wifi_manager, test_data):
            print("Teste de conexão bem-sucedido!")
            return True
        else:
            print("Falha no teste de envio de dados")
            return False
    else:
        print("Falha na conexão WiFi")
        return False
