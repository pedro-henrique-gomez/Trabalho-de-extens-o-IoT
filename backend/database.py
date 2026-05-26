"""
Configuração do banco de dados SQLite para o sistema de controle de estoque
"""

import sqlite3
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from contextlib import contextmanager
from pathlib import Path

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Gerenciador do banco de dados SQLite"""
    
    def __init__(self, db_path: str = "stock_monitor.db"):
        """
        Inicializa o gerenciador do banco
        
        Args:
            db_path: Caminho para o arquivo do banco de dados
        """
        self.db_path = Path(db_path)
        self.init_database()
        
    @contextmanager
    def get_connection(self):
        """Context manager para conexão com o banco"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Permite acesso por nome de coluna
        try:
            yield conn
        finally:
            conn.close()
            
    def init_database(self):
        """Inicializa as tabelas do banco de dados"""
        logger.info("Inicializando banco de dados...")
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Tabela de dispositivos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS devices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    device_id TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    location TEXT NOT NULL,
                    description TEXT,
                    last_seen TIMESTAMP,
                    battery_level REAL,
                    signal_strength INTEGER,
                    active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabela de produtos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    weight_per_unit REAL NOT NULL,
                    min_stock INTEGER NOT NULL,
                    max_stock INTEGER NOT NULL,
                    unit_type TEXT DEFAULT 'unidade',
                    active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabela de leituras de estoque
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS stock_readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    device_id TEXT NOT NULL,
                    product TEXT NOT NULL,
                    weight_kg REAL NOT NULL,
                    units INTEGER NOT NULL,
                    stock_status TEXT NOT NULL,
                    battery_level REAL,
                    signal_strength INTEGER,
                    reading_time TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (device_id) REFERENCES devices(device_id)
                )
            ''')
            
            # Tabela de alertas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    device_id TEXT NOT NULL,
                    alert_type TEXT NOT NULL,
                    message TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    acknowledged BOOLEAN DEFAULT 0,
                    resolved BOOLEAN DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    resolved_at TIMESTAMP,
                    FOREIGN KEY (device_id) REFERENCES devices(device_id)
                )
            ''')
            
            # Tabela de configurações
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Índices para melhor performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_stock_readings_device_time ON stock_readings(device_id, reading_time)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_stock_readings_product ON stock_readings(product)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_device ON alerts(device_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_resolved ON alerts(resolved)')
            
            # Insere configurações padrão
            default_settings = {
                'data_retention_days': '30',
                'alert_low_stock_threshold': '0.2',
                'alert_critical_stock_threshold': '0.1',
                'reading_interval_minutes': '5',
                'enable_notifications': 'true',
                'email_notifications': 'false',
                'email_recipients': '[]'
            }
            
            for key, value in default_settings.items():
                cursor.execute('''
                    INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)
                ''', (key, value))
            
            # Insere produtos padrão
            default_products = [
                ('Jornal', 0.3, 5, 50, 'unidade'),
                ('Revista', 0.5, 3, 30, 'unidade'),
                ('Conveniência', 0.1, 10, 100, 'unidade')
            ]
            
            for product in default_products:
                cursor.execute('''
                    INSERT OR IGNORE INTO products (name, weight_per_unit, min_stock, max_stock, unit_type)
                    VALUES (?, ?, ?, ?, ?)
                ''', product)
            
            conn.commit()
            logger.info("Banco de dados inicializado com sucesso!")
            
    def insert_device_data(self, device_data: Dict[str, Any]) -> bool:
        """
        Insere dados do dispositivo e leitura de estoque
        
        Args:
            device_data: Dicionário com dados do dispositivo
            
        Returns:
            bool: True se inserido com sucesso
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Converte timestamp Unix para datetime
                reading_time = datetime.fromtimestamp(device_data['timestamp'])
                
                # Atualiza ou insere dispositivo
                cursor.execute('''
                    INSERT OR REPLACE INTO devices 
                    (device_id, name, location, last_seen, battery_level, signal_strength, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    device_data['device_id'],
                    f"Device {device_data['device_id']}",
                    "Banca de Jornal",
                    reading_time,
                    device_data.get('battery_level'),
                    device_data.get('signal_strength'),
                    datetime.now()
                ))
                
                # Insere leitura de estoque
                cursor.execute('''
                    INSERT INTO stock_readings 
                    (device_id, product, weight_kg, units, stock_status, battery_level, signal_strength, reading_time)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    device_data['device_id'],
                    device_data['product'],
                    device_data['weight_kg'],
                    device_data['units'],
                    device_data['stock_status'],
                    device_data.get('battery_level'),
                    device_data.get('signal_strength'),
                    reading_time
                ))
                
                # Verifica e cria alertas se necessário
                self._check_alerts(cursor, device_data)
                
                conn.commit()
                logger.info(f"Dados inseridos para dispositivo {device_data['device_id']}")
                return True
                
        except Exception as e:
            logger.error(f"Erro ao inserir dados do dispositivo: {e}")
            return False
            
    def _check_alerts(self, cursor, device_data: Dict[str, Any]):
        """Verifica e cria alertas baseados nos dados"""
        device_id = device_data['device_id']
        stock_status = device_data['stock_status']
        units = device_data['units']
        product = device_data['product']
        
        # Alerta de estoque baixo
        if stock_status == 'low':
            cursor.execute('''
                INSERT INTO alerts (device_id, alert_type, message, severity)
                VALUES (?, ?, ?, ?)
            ''', (
                device_id,
                'low_stock',
                f'Estoque baixo para {product}: {units} unidades',
                'medium'
            ))
            
        # Alerta de estoque crítico
        elif stock_status == 'unknown' or units == 0:
            cursor.execute('''
                INSERT INTO alerts (device_id, alert_type, message, severity)
                VALUES (?, ?, ?, ?)
            ''', (
                device_id,
                'critical_stock',
                f'Estoque crítico para {product}: {units} unidades',
                'high'
            ))
            
        # Alerta de bateria baixa
        battery_level = device_data.get('battery_level')
        if battery_level and battery_level < 20:
            cursor.execute('''
                INSERT INTO alerts (device_id, alert_type, message, severity)
                VALUES (?, ?, ?, ?)
            ''', (
                device_id,
                'low_battery',
                f'Bateria baixa: {battery_level:.1f}%',
                'medium'
            ))
            
    def get_recent_readings(self, device_id: str = None, limit: int = 100) -> List[Dict]:
        """
        Obtém leituras recentes
        
        Args:
            device_id: ID do dispositivo (opcional)
            limit: Número máximo de leituras
            
        Returns:
            Lista de leituras
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                if device_id:
                    cursor.execute('''
                        SELECT * FROM stock_readings 
                        WHERE device_id = ? 
                        ORDER BY reading_time DESC 
                        LIMIT ?
                    ''', (device_id, limit))
                else:
                    cursor.execute('''
                        SELECT * FROM stock_readings 
                        ORDER BY reading_time DESC 
                        LIMIT ?
                    ''', (limit,))
                    
                return [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            logger.error(f"Erro ao obter leituras recentes: {e}")
            return []
            
    def get_stock_summary(self, device_id: str = None) -> List[Dict]:
        """
        Obtém resumo do estoque atual
        
        Args:
            device_id: ID do dispositivo (opcional)
            
        Returns:
            Lista com resumo do estoque
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                if device_id:
                    cursor.execute('''
                        SELECT 
                            device_id,
                            product,
                            units as current_units,
                            weight_kg as current_weight,
                            stock_status,
                            reading_time as last_reading
                        FROM stock_readings 
                        WHERE device_id = ?
                        AND reading_time = (
                            SELECT MAX(reading_time) 
                            FROM stock_readings sr2 
                            WHERE sr2.device_id = stock_readings.device_id 
                            AND sr2.product = stock_readings.product
                        )
                        ORDER BY product
                    ''', (device_id,))
                else:
                    cursor.execute('''
                        SELECT 
                            device_id,
                            product,
                            units as current_units,
                            weight_kg as current_weight,
                            stock_status,
                            reading_time as last_reading
                        FROM stock_readings 
                        WHERE reading_time = (
                            SELECT MAX(reading_time) 
                            FROM stock_readings sr2 
                            WHERE sr2.device_id = stock_readings.device_id 
                            AND sr2.product = stock_readings.product
                        )
                        ORDER BY device_id, product
                    ''')
                    
                results = []
                for row in cursor.fetchall():
                    row_dict = dict(row)
                    
                    # Adiciona informações do produto
                    cursor.execute('''
                        SELECT min_stock, max_stock FROM products WHERE name = ?
                    ''', (row_dict['product'],))
                    product_info = cursor.fetchone()
                    
                    if product_info:
                        row_dict.update(dict(product_info))
                        
                    results.append(row_dict)
                    
                return results
                
        except Exception as e:
            logger.error(f"Erro ao obter resumo do estoque: {e}")
            return []
            
    def get_active_alerts(self, device_id: str = None, unresolved_only: bool = True) -> List[Dict]:
        """
        Obtém alertas ativos
        
        Args:
            device_id: ID do dispositivo (opcional)
            unresolved_only: Apenas alertas não resolvidos
            
        Returns:
            Lista de alertas
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                query = 'SELECT * FROM alerts WHERE 1=1'
                params = []
                
                if device_id:
                    query += ' AND device_id = ?'
                    params.append(device_id)
                    
                if unresolved_only:
                    query += ' AND resolved = 0'
                    
                query += ' ORDER BY created_at DESC'
                
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            logger.error(f"Erro ao obter alertas: {e}")
            return []
            
    def cleanup_old_data(self, days: int = 30) -> int:
        """
        Remove dados antigos do banco
        
        Args:
            days: Número de dias para manter dados
            
        Returns:
            Número de registros removidos
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Remove leituras antigas
                cursor.execute('''
                    DELETE FROM stock_readings 
                    WHERE created_at < ?
                ''', (cutoff_date,))
                
                readings_deleted = cursor.rowcount
                
                # Remove alertas antigos resolvidos
                cursor.execute('''
                    DELETE FROM alerts 
                    WHERE resolved = 1 
                    AND resolved_at < ?
                ''', (cutoff_date,))
                
                alerts_deleted = cursor.rowcount
                
                conn.commit()
                total_deleted = readings_deleted + alerts_deleted
                
                logger.info(f"Limpeza concluída: {total_deleted} registros removidos")
                return total_deleted
                
        except Exception as e:
            logger.error(f"Erro na limpeza de dados antigos: {e}")
            return 0
            
    def get_dashboard_data(self) -> Dict[str, Any]:
        """
        Obtém dados para o dashboard
        
        Returns:
            Dicionário com dados do dashboard
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Estatísticas gerais
                cursor.execute('SELECT COUNT(*) FROM devices WHERE active = 1')
                total_devices = cursor.fetchone()[0]
                
                cursor.execute('''
                    SELECT COUNT(*) FROM devices 
                    WHERE active = 1 
                    AND last_seen > datetime('now', '-1 hour')
                ''')
                active_devices = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(*) FROM products WHERE active = 1')
                total_products = cursor.fetchone()[0]
                
                # Produtos com estoque baixo
                cursor.execute('''
                    SELECT COUNT(DISTINCT device_id || '-' || product) 
                    FROM stock_readings 
                    WHERE reading_time > datetime('now', '-1 hour')
                    AND stock_status IN ('low', 'unknown')
                ''')
                low_stock_products = cursor.fetchone()[0]
                
                # Alertas críticos
                cursor.execute('''
                    SELECT COUNT(*) FROM alerts 
                    WHERE resolved = 0 
                    AND severity IN ('high', 'critical')
                ''')
                critical_alerts = cursor.fetchone()[0]
                
                # Leituras recentes
                cursor.execute('''
                    SELECT * FROM stock_readings 
                    ORDER BY reading_time DESC 
                    LIMIT 10
                ''')
                recent_readings = [dict(row) for row in cursor.fetchall()]
                
                # Resumo do estoque
                stock_summaries = self.get_stock_summary()
                
                return {
                    'total_devices': total_devices,
                    'active_devices': active_devices,
                    'total_products': total_products,
                    'low_stock_products': low_stock_products,
                    'critical_alerts': critical_alerts,
                    'recent_readings': recent_readings,
                    'stock_summaries': stock_summaries,
                    'last_update': datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Erro ao obter dados do dashboard: {e}")
            return {}
