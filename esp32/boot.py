"""
Arquivo de inicialização do ESP32
Executado automaticamente quando o dispositivo é ligado
"""

import machine
import time
import gc

# Configuração inicial
def setup():
    """Configurações iniciais do dispositivo"""
    # Frequência da CPU
    machine.freq(240000000)  # 240 MHz para máximo desempenho
    
    # Limpa garbage collector
    gc.collect()
    
    # Configura watchdog para reiniciar em caso de travamento
    wdt = machine.WDT(timeout=30000)  # 30 segundos
    
    print("=== SISTEMA DE CONTROLE DE ESTOQUE IoT ===")
    print("Versão: 1.0")
    print("Dispositivo: ESP32")
    print(f"Clock: {machine.freq()} Hz")
    print(f"Memória livre: {gc.mem_free()} bytes")
    print("=" * 40)
    
    return wdt

# Função principal de boot
def main():
    """Função principal executada no boot"""
    wdt = setup()
    
    try:
        # Importa e executa o programa principal
        from main import main as run_main
        run_main()
        
    except ImportError as e:
        print(f"Erro ao importar módulo principal: {e}")
        print("Verifique se os arquivos estão corretamente instalados")
        time.sleep(5)
        
    except Exception as e:
        print(f"Erro na execução: {e}")
        print("Reiniciando em 10 segundos...")
        time.sleep(10)
        machine.reset()

# Executa o boot
if __name__ == "__main__":
    main()
