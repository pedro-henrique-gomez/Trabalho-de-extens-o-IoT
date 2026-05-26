"""
Modelos de dados para o sistema de controle de estoque
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

class StockStatus(str, Enum):
    """Status do estoque"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    UNKNOWN = "unknown"

class ProductType(str, Enum):
    """Tipos de produtos"""
    JORNAL = "jornal"
    REVISTA = "revista"
    CONVENIENCIA = "conveniencia"
    OUTRO = "outro"

class DeviceData(BaseModel):
    """Dados recebidos do dispositivo ESP32"""
    device_id: str = Field(..., description="ID único do dispositivo")
    timestamp: float = Field(..., description="Timestamp Unix")
    product: str = Field(..., description="Tipo de produto")
    weight_kg: float = Field(..., ge=0, description="Peso em kg")
    units: int = Field(..., ge=0, description="Número de unidades estimadas")
    stock_status: StockStatus = Field(..., description="Status do estoque")
    battery_level: Optional[float] = Field(None, ge=0, le=100, description="Nível da bateria")
    signal_strength: Optional[int] = Field(None, description="Força do sinal em dBm")

class StockReading(BaseModel):
    """Leitura de estoque processada"""
    id: Optional[int] = None
    device_id: str
    product: str
    weight_kg: float
    units: int
    stock_status: StockStatus
    battery_level: Optional[float]
    signal_strength: Optional[int]
    reading_time: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True

class Product(BaseModel):
    """Configuração de produto"""
    id: Optional[int] = None
    name: str
    weight_per_unit: float = Field(..., gt=0, description="Peso por unidade em kg")
    min_stock: int = Field(..., ge=0, description="Estoque mínimo")
    max_stock: int = Field(..., gt=0, description="Estoque máximo")
    unit_type: str = Field(default="unidade", description="Tipo de unidade")
    active: bool = Field(default=True, description="Produto ativo")
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class Device(BaseModel):
    """Configuração de dispositivo"""
    id: Optional[int] = None
    device_id: str = Field(..., unique=True, description="ID único do dispositivo")
    name: str = Field(..., description="Nome do dispositivo")
    location: str = Field(..., description="Localização")
    description: Optional[str] = None
    last_seen: Optional[datetime] = None
    battery_level: Optional[float] = None
    signal_strength: Optional[int] = None
    active: bool = Field(default=True, description="Dispositivo ativo")
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class Alert(BaseModel):
    """Alerta do sistema"""
    id: Optional[int] = None
    device_id: str
    alert_type: str = Field(..., description="Tipo de alerta")
    message: str = Field(..., description="Mensagem do alerta")
    severity: str = Field(..., description="Severidade: low, medium, high, critical")
    acknowledged: bool = Field(default=False, description="Alerta reconhecido")
    resolved: bool = Field(default=False, description="Alerta resolvido")
    created_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class StockSummary(BaseModel):
    """Resumo do estoque atual"""
    device_id: str
    product: str
    current_units: int
    current_weight: float
    stock_status: StockStatus
    min_stock: int
    max_stock: int
    last_reading: datetime
    trend: Optional[str] = Field(None, description="Tendência: increasing, decreasing, stable")

class DashboardData(BaseModel):
    """Dados para o dashboard"""
    total_devices: int
    active_devices: int
    total_products: int
    low_stock_products: int
    critical_alerts: int
    recent_readings: list[StockReading]
    stock_summaries: list[StockSummary]
    last_update: datetime

class APIResponse(BaseModel):
    """Resposta padrão da API"""
    success: bool
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None

class ConfigSettings(BaseModel):
    """Configurações do sistema"""
    data_retention_days: int = Field(default=30, description="Dias de retenção de dados")
    alert_low_stock_threshold: float = Field(default=0.2, description="Limiar para alerta de estoque baixo")
    alert_critical_stock_threshold: float = Field(default=0.1, description="Limiar para alerta crítico")
    reading_interval_minutes: int = Field(default=5, description="Intervalo de leitura em minutos")
    enable_notifications: bool = Field(default=True, description="Habilitar notificações")
    email_notifications: bool = Field(default=False, description="Notificações por email")
    email_recipients: list[str] = Field(default_factory=list, description="Destinatários de email")
