"""
Aplicação Flask para o backend do sistema de controle de estoque IoT
"""

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from datetime import datetime, timedelta
import logging
import json
from pathlib import Path

from database import DatabaseManager
from models import DeviceData, StockReading, Product, Device, Alert, APIResponse

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Inicialização do banco de dados
db = DatabaseManager()

@app.route('/')
def index():
    """Página principal - redireciona para mobile se for mobile"""
    user_agent = request.headers.get('User-Agent', '').lower()
    
    # Detecta se é dispositivo móvel
    mobile_keywords = ['mobile', 'android', 'iphone', 'ipad', 'tablet']
    is_mobile = any(keyword in user_agent for keyword in mobile_keywords)
    
    if is_mobile:
        return send_from_directory('mobile_app', 'index.html')
    else:
        return send_from_directory(app.static_folder, 'index.html')

@app.route('/mobile')
def mobile():
    """Acesso direto à versão mobile"""
    return send_from_directory('mobile_app', 'index.html')

@app.route('/api/data', methods=['POST'])
def receive_data():
    """Recebe dados do dispositivo ESP32"""
    try:
        data = request.get_json()
        
        if not data:
            return APIResponse(
                success=False,
                message="Dados não fornecidos"
            ).dict(), 400
            
        # Validação dos dados
        device_data = DeviceData(**data)
        
        # Insere no banco de dados
        success = db.insert_device_data(device_data.dict())
        
        if success:
            logger.info(f"Dados recebidos do dispositivo {device_data.device_id}")
            return APIResponse(
                success=True,
                message="Dados recebidos com sucesso"
            ).dict(), 200
        else:
            return APIResponse(
                success=False,
                message="Erro ao salvar dados"
            ).dict(), 500
            
    except Exception as e:
        logger.error(f"Erro ao receber dados: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao processar dados: {str(e)}"
        ).dict(), 500

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """Retorna dados do dashboard"""
    try:
        dashboard_data = db.get_dashboard_data()
        
        return APIResponse(
            success=True,
            message="Dados do dashboard obtidos com sucesso",
            data=dashboard_data
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro ao obter dashboard: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao obter dashboard: {str(e)}"
        ).dict(), 500

@app.route('/api/readings', methods=['GET'])
def get_readings():
    """Retorna leituras recentes"""
    try:
        device_id = request.args.get('device_id')
        limit = int(request.args.get('limit', 100))
        
        readings = db.get_recent_readings(device_id, limit)
        
        return APIResponse(
            success=True,
            message="Leituras obtidas com sucesso",
            data=readings
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro ao obter leituras: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao obter leituras: {str(e)}"
        ).dict(), 500

@app.route('/api/stock-summary', methods=['GET'])
def get_stock_summary():
    """Retorna resumo do estoque atual"""
    try:
        device_id = request.args.get('device_id')
        summary = db.get_stock_summary(device_id)
        
        return APIResponse(
            success=True,
            message="Resumo do estoque obtido com sucesso",
            data=summary
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro ao obter resumo do estoque: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao obter resumo do estoque: {str(e)}"
        ).dict(), 500

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Retorna alertas"""
    try:
        device_id = request.args.get('device_id')
        unresolved_only = request.args.get('unresolved_only', 'true').lower() == 'true'
        
        alerts = db.get_active_alerts(device_id, unresolved_only)
        
        return APIResponse(
            success=True,
            message="Alertas obtidos com sucesso",
            data=alerts
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro ao obter alertas: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao obter alertas: {str(e)}"
        ).dict(), 500

@app.route('/api/alerts/<int:alert_id>/acknowledge', methods=['POST'])
def acknowledge_alert(alert_id):
    """Marca alerta como reconhecido"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'UPDATE alerts SET acknowledged = 1 WHERE id = ?',
                (alert_id,)
            )
            conn.commit()
            
        return APIResponse(
            success=True,
            message="Alerta reconhecido com sucesso"
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro ao reconhecer alerta: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao reconhecer alerta: {str(e)}"
        ).dict(), 500

@app.route('/api/alerts/<int:alert_id>/resolve', methods=['POST'])
def resolve_alert(alert_id):
    """Marca alerta como resolvido"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'UPDATE alerts SET resolved = 1, resolved_at = ? WHERE id = ?',
                (datetime.now(), alert_id)
            )
            conn.commit()
            
        return APIResponse(
            success=True,
            message="Alerta resolvido com sucesso"
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro ao resolver alerta: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao resolver alerta: {str(e)}"
        ).dict(), 500

@app.route('/api/devices', methods=['GET'])
def get_devices():
    """Retorna dispositivos cadastrados"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM devices ORDER BY name')
            devices = [dict(row) for row in cursor.fetchall()]
            
        return APIResponse(
            success=True,
            message="Dispositivos obtidos com sucesso",
            data=devices
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro ao obter dispositivos: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao obter dispositivos: {str(e)}"
        ).dict(), 500

@app.route('/api/products', methods=['GET'])
def get_products():
    """Retorna produtos cadastrados"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM products WHERE active = 1 ORDER BY name')
            products = [dict(row) for row in cursor.fetchall()]
            
        return APIResponse(
            success=True,
            message="Produtos obtidos com sucesso",
            data=products
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro ao obter produtos: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao obter produtos: {str(e)}"
        ).dict(), 500

@app.route('/api/products', methods=['POST'])
def create_product():
    """Cria novo produto"""
    try:
        data = request.get_json()
        
        product = Product(**data)
        
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO products (name, weight_per_unit, min_stock, max_stock, unit_type)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                product.name,
                product.weight_per_unit,
                product.min_stock,
                product.max_stock,
                product.unit_type
            ))
            conn.commit()
            
        return APIResponse(
            success=True,
            message="Produto criado com sucesso"
        ).dict(), 201
        
    except Exception as e:
        logger.error(f"Erro ao criar produto: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao criar produto: {str(e)}"
        ).dict(), 500

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    """Atualiza produto existente"""
    try:
        data = request.get_json()
        
        with db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Constrói query dinamicamente
            update_fields = []
            params = []
            
            for field in ['name', 'weight_per_unit', 'min_stock', 'max_stock', 'unit_type', 'active']:
                if field in data:
                    update_fields.append(f"{field} = ?")
                    params.append(data[field])
                    
            if update_fields:
                params.append(datetime.now())  # updated_at
                params.append(product_id)
                
                query = f'''
                    UPDATE products 
                    SET {', '.join(update_fields)}, updated_at = ?
                    WHERE id = ?
                '''
                
                cursor.execute(query, params)
                conn.commit()
                
        return APIResponse(
            success=True,
            message="Produto atualizado com sucesso"
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro ao atualizar produto: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao atualizar produto: {str(e)}"
        ).dict(), 500

@app.route('/api/stats/historical', methods=['GET'])
def get_historical_stats():
    """Retorna estatísticas históricas"""
    try:
        device_id = request.args.get('device_id')
        days = int(request.args.get('days', 7))
        
        start_date = datetime.now() - timedelta(days=days)
        
        with db.get_connection() as conn:
            cursor = conn.cursor()
            
            query = '''
                SELECT 
                    DATE(reading_time) as date,
                    product,
                    AVG(units) as avg_units,
                    MIN(units) as min_units,
                    MAX(units) as max_units,
                    COUNT(*) as readings_count
                FROM stock_readings 
                WHERE reading_time >= ?
            '''
            params = [start_date]
            
            if device_id:
                query += ' AND device_id = ?'
                params.append(device_id)
                
            query += '''
                GROUP BY DATE(reading_time), product
                ORDER BY date DESC, product
            '''
            
            cursor.execute(query, params)
            results = [dict(row) for row in cursor.fetchall()]
            
        return APIResponse(
            success=True,
            message="Estatísticas históricas obtidas com sucesso",
            data=results
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro ao obter estatísticas históricas: {e}")
        return APIResponse(
            success=False,
            message=f"Erro ao obter estatísticas históricas: {str(e)}"
        ).dict(), 500

@app.route('/api/system/cleanup', methods=['POST'])
def cleanup_old_data():
    """Limpa dados antigos do sistema"""
    try:
        days = int(request.json.get('days', 30))
        
        deleted_count = db.cleanup_old_data(days)
        
        return APIResponse(
            success=True,
            message=f"Limpeza concluída: {deleted_count} registros removidos",
            data={'deleted_records': deleted_count}
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro na limpeza de dados: {e}")
        return APIResponse(
            success=False,
            message=f"Erro na limpeza de dados: {str(e)}"
        ).dict(), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Verificação de saúde da API"""
    try:
        # Testa conexão com banco de dados
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT 1')
            cursor.fetchone()
            
        return APIResponse(
            success=True,
            message="API funcionando normalmente",
            data={
                'timestamp': datetime.now().isoformat(),
                'database': 'connected',
                'version': '1.0.0'
            }
        ).dict(), 200
        
    except Exception as e:
        logger.error(f"Erro na verificação de saúde: {e}")
        return APIResponse(
            success=False,
            message=f"Erro na verificação de saúde: {str(e)}"
        ).dict(), 500

# Tratamento de erros globais
@app.errorhandler(404)
def not_found(error):
    return APIResponse(
        success=False,
        message="Endpoint não encontrado"
    ).dict(), 404

@app.errorhandler(500)
def internal_error(error):
    return APIResponse(
        success=False,
        message="Erro interno do servidor"
    ).dict(), 500

if __name__ == '__main__':
    logger.info("Iniciando servidor Flask...")
    app.run(host='0.0.0.0', port=5000, debug=True)
