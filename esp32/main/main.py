"""
Programa principal para ESP32 - Sistema de Controle de Estoque IoT
Monitora peso de produtos e envia dados para servidor
"""

import time
import machine
from machine import Pin, ADC
import json

# Importar módulos locais
from weight_sensor import HX711, calibrate_sensor
from wifi_manager import WiFiManager, send_data_http
from blynk_manager import BlynkManager, send_stock_data, send_alert_notification, send_calibration_notification

# Configurações dos pinos
HX711_DOUT_PIN = 21  # Pino DT do HX711
HX711_SCK_PIN = 22   # Pino SCK do HX711
LED_PIN = 2          # LED onboard para indicação
BUTTON_PIN = 0       # Botão para calibração

# Configurações do sistema
READING_INTERVAL = 5      # Intervalo entre leituras (segundos)
SEND_INTERVAL = 30       # Intervalo entre envios (segundos)
STABLE_READINGS = 3       # Número de leituras para estabilização
WEIGHT_THRESHOLD = 0.1   # Limiar para detectar mudança de peso (kg)
BLYNK_SEND_INTERVAL = 60 # Intervalo de envio para Blynk (segundos)

class StockMonitor:
    def __init__(self):
        """Inicializa o sistema de monitoramento"""
        print("Iniciando Sistema de Monitoramento de Estoque...")
        
        # Inicializa componentes
        self.led = Pin(LED_PIN, Pin.OUT)
        self.button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)
        
        # Inicializa sensor de peso
        self.sensor = HX711(dout_pin=HX711_DOUT_PIN, pd_sck_pin=HX711_SCK_PIN)
        
        # Inicializa WiFi
        self.wifi = WiFiManager()
        
        # Inicializa Blynk (será configurado após carregar configuração)
        self.blynk = None
        self.blynk_config = self.load_blynk_config()
        
        # Variáveis de controle
        self.last_weight = 0
        self.last_send_time = 0
        self.last_blynk_send = 0
        self.calibrated = False
        self.running = True
        
        # Configurações de produtos baseadas em pesos reais
        # PESO POR UNIDADE: ajuste conforme o peso real de cada produto
        self.products = {
            'jornal': {
                'weight_per_unit': 0.150,  # 150g por jornal (exemplo)
                'min_stock': 5,             # Alertar com 5 ou menos
                'description': 'Jornal diário'
            },
            'revista': {
                'weight_per_unit': 0.300,  # 300g por revista (exemplo)
                'min_stock': 3,             # Alertar com 3 ou menos
                'description': 'Revista semanal'
            },
            'conveniencia': {
                'weight_per_unit': 0.050,  # 50g por item de conveniência (exemplo)
                'min_stock': 10,            # Alertar com 10 ou menos
                'description': 'Produtos de conveniência'
            }
        }
        
        self.current_product = 'jornal'  # Produto atual sendo monitorado
        
        # Inicializa Blynk se configurado
        if self.blynk_config.get('enabled', False):
            self.blynk = BlynkManager(self.blynk_config['auth_token'])
            print("Blynk inicializado com sucesso!")
        else:
            print("Blynk desabilitado na configuração")
            
        print("Sistema inicializado com sucesso!")
        
    def load_blynk_config(self):
        """Carrega configuração do Blynk"""
        try:
            with open('blynk_config.json', 'r') as f:
                return json.load(f)
        except:
            # Configuração padrão
            return {
                'enabled': False,
                'auth_token': 'SEU_BLYNK_AUTH_TOKEN',
                'notifications': True,
                'email_alerts': False
            }
            
    def save_blynk_config(self):
        """Salva configuração do Blynk"""
        try:
            with open('blynk_config.json', 'w') as f:
                json.dump(self.blynk_config, f)
            return True
        except:
            return False
        
    def calibrate(self):
        """Executa rotina de calibração"""
        print("\n=== MODO DE CALIBRAÇÃO ===")
        self.led.on()
        
        try:
            # Calibração automática com peso conhecido
            scale_factor = calibrate_sensor(self.sensor, known_weight_kg=1.0)
            self.calibrated = True
            self.led.off()
            print("Calibração concluída com sucesso!")
            
            # Envia notificação para Blynk
            if self.blynk and self.blynk_config.get('notifications', False):
                send_calibration_notification(self.blynk, success=True)
                
            return True
            
        except Exception as e:
            print(f"Erro na calibração: {e}")
            self.led.off()
            return False
            
    def read_stable_weight(self):
        """Faz múltiplas leituras e retorna o peso estável"""
        readings = []
        
        for _ in range(STABLE_READINGS):
            try:
                weight = self.sensor.get_units(1)
                readings.append(weight)
                time.sleep(0.5)
            except:
                continue
                
        if not readings:
            return None
            
        # Remove outliers e calcula média
        readings.sort()
        if len(readings) > 2:
            readings = readings[1:-1]  # Remove extremos
            
        return sum(readings) / len(readings)
        
    def detect_product_change(self, current_weight):
        """Detecta se houve mudança no produto baseado no peso"""
        if abs(current_weight - self.last_weight) > WEIGHT_THRESHOLD:
            # Simples detecção - pode ser melhorada com ML
            for product, config in self.products.items():
                expected_units = round(current_weight / config['weight_per_unit'])
                if expected_units > 0:
                    self.current_product = product
                    return True
        return False
        
    def calculate_stock_level(self, weight):
        """
        Calcula nível de estoque baseado no peso total da pilha
        Lógica principal: peso_total / peso_por_unidade = número_de_unidades
        """
        if not self.calibrated:
            return 0, 'unknown'
            
        product_config = self.products.get(self.current_product, {})
        weight_per_unit = product_config.get('weight_per_unit', 0.3)
        min_stock = product_config.get('min_stock', 5)
        
        # Cálculo principal: divide o peso total pelo peso individual
        # Exemplo: 3.0kg (peso da pilha) / 0.3kg (peso por jornal) = 10 jornais
        units = round(weight / weight_per_unit)
        
        # Validação para evitar valores negativos ou absurdos
        if units < 0:
            units = 0
        elif weight < 0.01:  # Peso muito baixo, considera como vazio
            units = 0
            
        # Classificação do status do estoque
        if units <= min_stock:
            status = 'low'
        elif units <= min_stock * 2:
            status = 'medium'
        else:
            status = 'high'
            
        # Log para depuração
        print(f"Cálculo de estoque: {weight:.3f}kg ÷ {weight_per_unit}kg/unidade = {units} unidades (Status: {status})")
        
        return units, status
        
    def prepare_data_payload(self, weight, units, status):
        """Prepara os dados para envio ao servidor"""
        return {
            'device_id': self.wifi.config['device_id'],
            'timestamp': time.time(),
            'product': self.current_product,
            'weight_kg': round(weight, 3),
            'units': units,
            'stock_status': status,
            'battery_level': self.get_battery_level(),
            'signal_strength': self.get_signal_strength()
        }
        
    def get_battery_level(self):
        """Retorna nível da bateria (simulado)"""
        # Em implementação real, ler ADC do divisor de tensão
        adc = ADC(Pin(34))
        adc.atten(ADC.ATTN_11DB)
        reading = adc.read()
        # Simulação: converte para percentual
        return min(100, max(0, (reading / 4095) * 100))
        
    def get_signal_strength(self):
        """Retorna força do sinal WiFi"""
        if self.wifi.is_connected():
            # Simulação - em implementação real usar APIs específicas
            return -50  # dBm (bom sinal)
        return None
        
    def send_data(self, data):
        """Envia dados para o servidor"""
        try:
            success = send_data_http(self.wifi, data)
            if success:
                self.led.on()
                time.sleep(0.2)
                self.led.off()
            return success
        except Exception as e:
            print(f"Erro ao enviar dados: {e}")
            return False
            
    def check_button_press(self):
        """Verifica se o botão foi pressionado para calibração"""
        if self.button.value() == 0:  # Botão pressionado (pull-up)
            time.sleep(0.05)  # Debounce
            if self.button.value() == 0:
                print("Botão pressionado - iniciando calibração...")
                self.calibrate()
                # Aguarda soltar o botão
                while self.button.value() == 0:
                    time.sleep(0.1)
                    
    def run(self):
        """Loop principal do sistema"""
        print("\n=== INICIANDO MONITORAMENTO ===")
        
        # Tenta conectar ao WiFi
        if not self.wifi.connect():
            print("Aviso: Sem conexão WiFi. Dados serão armazenados localmente.")
            
        # Loop principal
        while self.running:
            try:
                # Verifica botão de calibração
                self.check_button_press()
                
                # Lê peso estável
                current_weight = self.read_stable_weight()
                
                if current_weight is not None:
                    print(f"Peso atual: {current_weight:.3f} kg")
                    
                    # Detecta mudanças
                    if self.detect_product_change(current_weight):
                        print(f"Produto detectado: {self.current_product}")
                        
                    # Calcula nível de estoque
                    units, status = self.calculate_stock_level(current_weight)
                    print(f"Estimativa: {units} unidades - Status: {status}")
                    
                    # Prepara dados
                    data = self.prepare_data_payload(current_weight, units, status)
                    
                    # Envio para servidor local
                    current_time = time.time()
                    weight_change = abs(current_weight - self.last_weight) > WEIGHT_THRESHOLD
                    
                    if (current_time - self.last_send_time > SEND_INTERVAL or 
                        weight_change):
                        
                        if self.wifi.is_connected():
                            if self.send_data(data):
                                self.last_send_time = current_time
                                print("Dados enviados com sucesso!")
                            else:
                                print("Falha ao enviar dados")
                        else:
                            # Tenta reconectar
                            if self.wifi.connect():
                                if self.send_data(data):
                                    self.last_send_time = current_time
                                    print("Dados enviados após reconexão!")
                            else:
                                print("Sem conexão WiFi - dados não enviados")
                                
                    # Envio para Blynk (intervalo diferente)
                    if self.blynk and (current_time - self.last_blynk_send > BLYNK_SEND_INTERVAL or 
                                       weight_change):
                        
                        if self.wifi.is_connected():
                            battery = self.get_battery_level()
                            signal = self.get_signal_strength()
                            
                            if send_stock_data(self.blynk, current_weight, units, status, 
                                             battery, signal, self.current_product):
                                self.last_blynk_send = current_time
                                print("Dados enviados para Blynk!")
                                
                            # Envia alertas para Blynk se necessário
                            if self.blynk_config.get('notifications', False):
                                product_config = self.products.get(self.current_product, {})
                                min_stock = product_config.get('min_stock', 5)
                                
                                if status == 'low':
                                    send_alert_notification(self.blynk, 'low', 
                                                          self.current_product, units, min_stock)
                                elif status == 'unknown' or units == 0:
                                    send_alert_notification(self.blynk, 'critical', 
                                                          self.current_product, units, min_stock)
                                            
                            self.last_weight = current_weight
                            
                        else:
                            print("Erro na leitura do sensor")
                    
                else:
                    print("Erro na leitura do sensor")
                    
                # Piscar LED para indicar funcionamento
                self.led.on()
                time.sleep(0.1)
                self.led.off()
                
                # Aguarda próxima leitura
                time.sleep(READING_INTERVAL)
                
            except KeyboardInterrupt:
                print("\nPrograma interrompido pelo usuário")
                self.running = False
                
            except Exception as e:
                print(f"Erro no loop principal: {e}")
                time.sleep(5)  # Aguarda antes de tentar novamente
                
        print("Sistema encerrado")

# Função principal
def main():
    """Função principal de execução"""
    try:
        monitor = StockMonitor()
        
        # Se não estiver calibrado, inicia calibração automática
        if not monitor.calibrated:
            print("Realizando calibração inicial...")
            if not monitor.calibrate():
                print("Falha na calibração. Verifique as conexões.")
                return
                
        # Inicia monitoramento
        monitor.run()
        
    except Exception as e:
        print(f"Erro fatal: {e}")
        # Reinicia o ESP32 em caso de erro
        machine.reset()

if __name__ == "__main__":
    main()
