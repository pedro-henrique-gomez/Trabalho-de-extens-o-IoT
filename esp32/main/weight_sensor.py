"""
Módulo para leitura do sensor de peso HX711 com célula de carga
Desenvolvido para ESP32 com MicroPython
"""

import machine
import time
from machine import Pin

class HX711:
    def __init__(self, dout_pin=21, pd_sck_pin=22, gain=128):
        """
        Inicializa o sensor HX711
        
        Args:
            dout_pin: Pino de dados (DT)
            pd_sck_pin: Pino de clock (SCK)
            gain: Ganho do amplificador (128 ou 64)
        """
        self.PD_SCK = Pin(pd_sck_pin, Pin.OUT)
        self.DOUT = Pin(dout_pin, Pin.IN)
        
        self.GAIN = gain
        self.OFFSET = 0
        self.SCALE = 1.0
        
        # Aguarda o pino DOUT ficar pronto
        while self.DOUT.value() == 1:
            pass
        
        self.power_up()
        
    def power_up(self):
        """Liga o sensor"""
        self.PD_SCK.value(0)
        time.sleep_us(1)
        
    def power_down(self):
        """Desliga o sensor"""
        self.PD_SCK.value(0)
        self.PD_SCK.value(1)
        time.sleep_us(1)
        
    def is_ready(self):
        """Verifica se o sensor está pronto para leitura"""
        return self.DOUT.value() == 0
        
    def wait_ready(self, delay_ms=0):
        """Aguarda o sensor ficar pronto"""
        if not self.is_ready():
            time.sleep_ms(delay_ms)
            timeout = 0
            while not self.is_ready():
                time.sleep_ms(1)
                timeout += 1
                if timeout > 100:
                    raise Exception("Timeout aguardando sensor HX711")
                    
    def read(self):
        """Lê o valor bruto do sensor"""
        self.wait_ready()
        
        # Gera 25 pulsos de clock para ler 24 bits de dados + 1 bit de ganho
        data = 0
        for i in range(24):
            self.PD_SCK.value(1)
            time.sleep_us(1)
            data = data << 1
            self.PD_SCK.value(0)
            time.sleep_us(1)
            if self.DOUT.value():
                data += 1
                
        # Configura o ganho para a próxima leitura
        for i in range(self.GAIN):
            self.PD_SCK.value(1)
            time.sleep_us(1)
            self.PD_SCK.value(0)
            time.sleep_us(1)
            
        # Converte para valor com sinal
        if data >= 0x800000:
            data -= 0x1000000
            
        return data
        
    def read_average(self, times=3):
        """Faz várias leituras e retorna a média"""
        values = []
        for _ in range(times):
            values.append(self.read())
            time.sleep_ms(10)
        return sum(values) // len(values)
        
    def get_value(self, times=3):
        """Retorna o valor já compensado com o OFFSET"""
        return self.read_average(times) - self.OFFSET
        
    def get_units(self, times=3):
        """Retorna o peso em unidades (kg)"""
        return self.get_value(times) / self.SCALE
        
    def tare(self, times=15):
        """Faz a tara (zera a balança)"""
        self.OFFSET = self.read_average(times)
        
    def set_scale(self, scale):
        """Define o fator de escala"""
        if scale == 0:
            raise ValueError("Scale não pode ser zero")
        self.SCALE = scale
        
    def get_scale(self):
        """Retorna o fator de escala atual"""
        return self.SCALE
        
    def set_offset(self, offset):
        """Define o offset manualmente"""
        self.OFFSET = offset
        
    def get_offset(self):
        """Retorna o offset atual"""
        return self.OFFSET

# Função de calibração
def calibrate_sensor(sensor, known_weight_kg=1.0):
    """
    Calibra o sensor com um peso conhecido
    
    Args:
        sensor: Instância do sensor HX711
        known_weight_kg: Peso conhecido em kg para calibração
    
    Returns:
        Fator de escala calibrado
    """
    print("Iniciando calibração...")
    print("Remova todos os pesos da balança")
    time.sleep(2)
    
    # Faz a tara
    sensor.tare()
    print("Tara realizada. OFFSET =", sensor.get_offset())
    
    print(f"Coloque um peso conhecido de {known_weight_kg}kg na balança")
    time.sleep(3)
    
    # Lê o valor com o peso conhecido
    reading = sensor.get_value(10)
    print(f"Leitura com peso: {reading}")
    
    # Calcula o fator de escala
    scale_factor = reading / known_weight_kg
    sensor.set_scale(scale_factor)
    
    print(f"Fator de escala calculado: {scale_factor}")
    print("Calibração concluída!")
    
    return scale_factor

# Função de teste
def test_sensor(sensor):
    """Testa o sensor e exibe leituras"""
    try:
        while True:
            weight = sensor.get_units(3)
            print(f"Peso: {weight:.3f} kg")
            time.sleep(1)
    except KeyboardInterrupt:
        print("Teste interrompido")
