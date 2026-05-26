// JavaScript para o Sistema de Controle de Estoque IoT

// Variáveis globais
let stockChart = null;
let currentAlertId = null;
let refreshInterval = null;
let autoRefreshEnabled = true;

// Configuração da API
const API_BASE = '/api';

// Inicialização
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Carrega dados iniciais
    loadDashboard();
    loadDevices();
    
    // Configura listeners
    setupEventListeners();
    
    // Inicia atualização automática
    startAutoRefresh();
    
    // Configura gráfico
    initializeChart();
}

function setupEventListeners() {
    // Form de produtos
    document.getElementById('product-form').addEventListener('submit', handleProductSubmit);
    
    // Form de configurações
    document.getElementById('system-form').addEventListener('submit', handleSystemSubmit);
    
    // Filtros
    document.getElementById('device-filter').addEventListener('change', refreshReadings);
    document.getElementById('limit-filter').addEventListener('change', refreshReadings);
    document.getElementById('date-filter').addEventListener('change', refreshReadings);
    
    // Botão resolver alerta
    document.getElementById('resolveAlertBtn').addEventListener('click', resolveCurrentAlert);
    
    // Tabs
    document.querySelectorAll('button[data-bs-toggle="tab"]').forEach(tab => {
        tab.addEventListener('shown.bs.tab', function(e) {
            const target = e.target.getAttribute('data-bs-target');
            handleTabChange(target);
        });
    });
}

function handleTabChange(target) {
    switch(target) {
        case '#dashboard':
            loadDashboard();
            break;
        case '#stock':
            refreshStock();
            break;
        case '#alerts':
            refreshAlerts();
            break;
        case '#readings':
            refreshReadings();
            break;
        case '#config':
            loadProducts();
            break;
    }
}

// Funções de API
async function apiCall(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call error:', error);
        showNotification('Erro na comunicação com o servidor', 'danger');
        throw error;
    }
}

// Dashboard
async function loadDashboard() {
    try {
        const data = await apiCall('/dashboard');
        updateDashboardCards(data.data);
        updateRecentReadings(data.data.recent_readings);
        updateStockChart(data.data.stock_summaries);
        updateConnectionStatus(true);
    } catch (error) {
        updateConnectionStatus(false);
    }
}

function updateDashboardCards(data) {
    document.getElementById('active-devices').textContent = data.active_devices || 0;
    document.getElementById('total-products').textContent = data.total_products || 0;
    document.getElementById('low-stock').textContent = data.low_stock_products || 0;
    document.getElementById('critical-alerts').textContent = data.critical_alerts || 0;
    
    // Atualiza badge de alertas
    const alertsBadge = document.getElementById('alerts-badge');
    if (data.critical_alerts > 0) {
        alertsBadge.textContent = data.critical_alerts;
        alertsBadge.style.display = 'inline-block';
    } else {
        alertsBadge.style.display = 'none';
    }
}

function updateRecentReadings(readings) {
    const container = document.getElementById('recent-readings-list');
    
    if (!readings || readings.length === 0) {
        container.innerHTML = '<div class="text-center text-muted">Nenhuma leitura recente</div>';
        return;
    }
    
    const html = readings.slice(0, 5).map(reading => `
        <div class="recent-reading">
            <div class="d-flex justify-content-between align-items-center">
                <div>
                    <div class="reading-value">${reading.units} ${reading.product}</div>
                    <div class="reading-time">${formatDateTime(reading.reading_time)}</div>
                </div>
                <span class="stock-indicator stock-${reading.stock_status}">
                    ${getStatusText(reading.stock_status)}
                </span>
            </div>
        </div>
    `).join('');
    
    container.innerHTML = html;
}

// Gráfico de estoque
function initializeChart() {
    const ctx = document.getElementById('stockChart').getContext('2d');
    stockChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: 'Unidades em Estoque',
                data: [],
                backgroundColor: 'rgba(13, 110, 253, 0.6)',
                borderColor: 'rgba(13, 110, 253, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Unidades'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Produtos'
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

function updateStockChart(stockSummaries) {
    if (!stockChart || !stockSummaries) return;
    
    const labels = stockSummaries.map(item => `${item.product} (${item.device_id})`);
    const data = stockSummaries.map(item => item.current_units);
    
    stockChart.data.labels = labels;
    stockChart.data.datasets[0].data = data;
    stockChart.update();
}

// Estoque
async function refreshStock() {
    try {
        const deviceId = document.getElementById('device-filter')?.value;
        const data = await apiCall(`/stock-summary${deviceId ? '?device_id=' + deviceId : ''}`);
        updateStockTable(data.data);
    } catch (error) {
        console.error('Error loading stock:', error);
    }
}

function updateStockTable(stockSummaries) {
    const tbody = document.getElementById('stock-table-body');
    
    if (!stockSummaries || stockSummaries.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="text-center text-muted">Nenhum dado de estoque encontrado</td></tr>';
        return;
    }
    
    const html = stockSummaries.map(item => `
        <tr>
            <td>${item.device_id}</td>
            <td>${item.product}</td>
            <td><strong>${item.current_units}</strong></td>
            <td>${item.current_weight?.toFixed(2) || '0.00'} kg</td>
            <td>
                <span class="stock-indicator stock-${item.stock_status}">
                    ${getStatusText(item.stock_status)}
                </span>
            </td>
            <td>${formatDateTime(item.last_reading)}</td>
            <td>
                <button class="btn btn-sm btn-outline-primary" onclick="viewHistory('${item.device_id}', '${item.product}')">
                    <i class="bi bi-clock-history"></i>
                </button>
            </td>
        </tr>
    `).join('');
    
    tbody.innerHTML = html;
}

// Alertas
async function refreshAlerts() {
    try {
        const deviceId = document.getElementById('device-filter')?.value;
        const data = await apiCall(`/alerts${deviceId ? '?device_id=' + deviceId : ''}`);
        updateAlertsList(data.data);
    } catch (error) {
        console.error('Error loading alerts:', error);
    }
}

function updateAlertsList(alerts) {
    const container = document.getElementById('alerts-list');
    
    if (!alerts || alerts.length === 0) {
        container.innerHTML = '<div class="text-center text-muted">Nenhum alerta encontrado</div>';
        return;
    }
    
    const html = alerts.map(alert => `
        <div class="alert-item alert-${alert.severity}">
            <div class="d-flex justify-content-between align-items-start">
                <div>
                    <div class="alert-message">${alert.message}</div>
                    <div class="alert-timestamp">
                        <i class="bi bi-clock"></i> ${formatDateTime(alert.created_at)}
                        <span class="ms-2">Dispositivo: ${alert.device_id}</span>
                    </div>
                </div>
                <div class="alert-actions">
                    ${!alert.acknowledged ? `
                        <button class="btn btn-sm btn-outline-secondary" onclick="acknowledgeAlert(${alert.id})">
                            <i class="bi bi-check"></i> Reconhecer
                        </button>
                    ` : ''}
                    ${!alert.resolved ? `
                        <button class="btn btn-sm btn-outline-success" onclick="showResolveAlertModal(${alert.id})">
                            <i class="bi bi-check-circle"></i> Resolver
                        </button>
                    ` : `
                        <span class="badge bg-success">Resolvido</span>
                    `}
                </div>
            </div>
        </div>
    `).join('');
    
    container.innerHTML = html;
}

async function acknowledgeAlert(alertId) {
    try {
        await apiCall(`/alerts/${alertId}/acknowledge`, { method: 'POST' });
        showNotification('Alerta reconhecido', 'success');
        refreshAlerts();
    } catch (error) {
        console.error('Error acknowledging alert:', error);
    }
}

function showResolveAlertModal(alertId) {
    currentAlertId = alertId;
    const modal = new bootstrap.Modal(document.getElementById('alertModal'));
    modal.show();
}

async function resolveCurrentAlert() {
    if (!currentAlertId) return;
    
    try {
        await apiCall(`/alerts/${currentAlertId}/resolve`, { method: 'POST' });
        showNotification('Alerta resolvido', 'success');
        bootstrap.Modal.getInstance(document.getElementById('alertModal')).hide();
        refreshAlerts();
        currentAlertId = null;
    } catch (error) {
        console.error('Error resolving alert:', error);
    }
}

async function clearAllAlerts() {
    if (!confirm('Tem certeza que deseja limpar todos os alertas resolvidos?')) return;
    
    try {
        await apiCall('/system/cleanup', {
            method: 'POST',
            body: JSON.stringify({ days: 0 })
        });
        showNotification('Alertas resolvidos removidos', 'success');
        refreshAlerts();
    } catch (error) {
        console.error('Error clearing alerts:', error);
    }
}

// Leituras
async function refreshReadings() {
    try {
        const deviceId = document.getElementById('device-filter')?.value;
        const limit = document.getElementById('limit-filter')?.value || 50;
        const date = document.getElementById('date-filter')?.value;
        
        let url = `/readings?limit=${limit}`;
        if (deviceId) url += `&device_id=${deviceId}`;
        if (date) url += `&date=${date}`;
        
        const data = await apiCall(url);
        updateReadingsTable(data.data);
    } catch (error) {
        console.error('Error loading readings:', error);
    }
}

function updateReadingsTable(readings) {
    const tbody = document.getElementById('readings-table-body');
    
    if (!readings || readings.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">Nenhuma leitura encontrada</td></tr>';
        return;
    }
    
    const html = readings.map(reading => `
        <tr>
            <td>${formatDateTime(reading.reading_time)}</td>
            <td>${reading.device_id}</td>
            <td>${reading.product}</td>
            <td><strong>${reading.units}</strong></td>
            <td>${reading.weight_kg?.toFixed(2) || '0.00'} kg</td>
            <td>
                <span class="stock-indicator stock-${reading.stock_status}">
                    ${getStatusText(reading.stock_status)}
                </span>
            </td>
            <td>
                ${reading.battery_level ? `${reading.battery_level.toFixed(1)}%` : 'N/A'}
            </td>
            <td>
                ${reading.signal_strength ? `${reading.signal_strength} dBm` : 'N/A'}
            </td>
        </tr>
    `).join('');
    
    tbody.innerHTML = html;
}

// Dispositivos
async function loadDevices() {
    try {
        const data = await apiCall('/devices');
        updateDeviceFilters(data.data);
    } catch (error) {
        console.error('Error loading devices:', error);
    }
}

function updateDeviceFilters(devices) {
    const deviceFilter = document.getElementById('device-filter');
    if (!deviceFilter) return;
    
    const currentValue = deviceFilter.value;
    
    deviceFilter.innerHTML = '<option value="">Todos</option>';
    devices.forEach(device => {
        deviceFilter.innerHTML += `<option value="${device.device_id}">${device.name} (${device.device_id})</option>`;
    });
    
    deviceFilter.value = currentValue;
}

// Produtos
async function loadProducts() {
    try {
        const data = await apiCall('/products');
        updateProductsList(data.data);
    } catch (error) {
        console.error('Error loading products:', error);
    }
}

function updateProductsList(products) {
    // Aqui você pode implementar uma lista de produtos na aba de configurações
    console.log('Products loaded:', products);
}

async function handleProductSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const product = {
        name: formData.get('name') || document.getElementById('product-name').value,
        weight_per_unit: parseFloat(document.getElementById('product-weight').value),
        min_stock: parseInt(document.getElementById('product-min-stock').value),
        max_stock: parseInt(document.getElementById('product-max-stock').value),
        unit_type: 'unidade'
    };
    
    try {
        await apiCall('/products', {
            method: 'POST',
            body: JSON.stringify(product)
        });
        
        showNotification('Produto adicionado com sucesso', 'success');
        e.target.reset();
        loadProducts();
    } catch (error) {
        console.error('Error adding product:', error);
    }
}

// Configurações do sistema
async function handleSystemSubmit(e) {
    e.preventDefault();
    
    const settings = {
        retention_days: parseInt(document.getElementById('retention-days').value),
        alert_low_stock_threshold: parseFloat(document.getElementById('low-stock-threshold').value) / 100,
        alert_critical_stock_threshold: parseFloat(document.getElementById('critical-stock-threshold').value) / 100,
        enable_notifications: document.getElementById('enable-notifications').checked
    };
    
    try {
        // Aqui você implementaria a API para salvar configurações
        showNotification('Configurações salvas com sucesso', 'success');
    } catch (error) {
        console.error('Error saving settings:', error);
    }
}

// Utilitários
function formatDateTime(dateTimeString) {
    if (!dateTimeString) return 'N/A';
    
    const date = new Date(dateTimeString);
    return date.toLocaleString('pt-BR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function getStatusText(status) {
    const statusMap = {
        'high': 'Alto',
        'medium': 'Médio',
        'low': 'Baixo',
        'unknown': 'Desconhecido'
    };
    return statusMap[status] || status;
}

function showNotification(message, type = 'info') {
    // Cria um toast ou notificação
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    document.body.appendChild(toast);
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    toast.addEventListener('hidden.bs.toast', () => {
        document.body.removeChild(toast);
    });
}

function updateConnectionStatus(connected) {
    const statusElement = document.getElementById('connection-status');
    const indicator = document.querySelector('.connection-indicator') || createConnectionIndicator();
    
    if (connected) {
        statusElement.textContent = 'Conectado';
        indicator.className = 'connection-indicator connection-connected';
    } else {
        statusElement.textContent = 'Desconectado';
        indicator.className = 'connection-indicator connection-disconnected';
    }
}

function createConnectionIndicator() {
    const indicator = document.createElement('span');
    indicator.className = 'connection-indicator';
    document.getElementById('connection-status').prepend(indicator);
    return indicator;
}

// Atualização automática
function startAutoRefresh() {
    if (refreshInterval) {
        clearInterval(refreshInterval);
    }
    
    refreshInterval = setInterval(() => {
        if (autoRefreshEnabled && document.visibilityState === 'visible') {
            loadDashboard();
        }
    }, 30000); // Atualiza a cada 30 segundos
}

function stopAutoRefresh() {
    if (refreshInterval) {
        clearInterval(refreshInterval);
        refreshInterval = null;
    }
}

// Funções públicas
function refreshData() {
    loadDashboard();
    showNotification('Dados atualizados', 'success');
}

function viewHistory(deviceId, product) {
    // Implementar visualização de histórico específico
    console.log('View history for:', deviceId, product);
}

// Limpa intervalos ao fechar a página
window.addEventListener('beforeunload', () => {
    stopAutoRefresh();
});
