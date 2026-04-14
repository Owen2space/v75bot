// WebSocket connection
const socket = io();

// State
let botRunning = false;
let performanceChart = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeUI();
    setupEventListeners();
    startDataRefresh();
    initializeChart();
});

function initializeUI() {
    updateStatus();
    loadConfig();
    loadPositions();
    loadHistory();
}

function setupEventListeners() {
    document.getElementById('start-btn').addEventListener('click', startBot);
    document.getElementById('stop-btn').addEventListener('click', stopBot);
    document.getElementById('history-filter').addEventListener('change', (e) => {
        loadHistory(e.target.value);
    });
    
    // WebSocket events
    socket.on('connect', () => {
        console.log('Connected to server');
        updateConnectionStatus(true);
    });
    
    socket.on('disconnect', () => {
        console.log('Disconnected from server');
        updateConnectionStatus(false);
    });
    
    socket.on('bot_status', (data) => {
        botRunning = data.running;
        updateBotButtons();
    });
}

function startDataRefresh() {
    // Refresh data every 2 seconds
    setInterval(() => {
        updateStatus();
        loadPositions();
    }, 2000);
    
    // Refresh history every 10 seconds
    setInterval(() => {
        const days = document.getElementById('history-filter').value;
        loadHistory(days);
    }, 10000);
}

async function updateStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        // Update stats
        document.getElementById('balance').textContent = `$${data.balance.toFixed(2)}`;
        document.getElementById('equity').textContent = `$${data.equity.toFixed(2)}`;
        document.getElementById('daily-pnl').textContent = `$${data.profit.toFixed(2)}`;
        document.getElementById('win-rate').textContent = `${data.win_rate}%`;
        document.getElementById('total-trades').textContent = `${data.total_trades} trades`;
        document.getElementById('positions-count').textContent = data.open_positions;
        
        // Update profit change
        const pnlElement = document.getElementById('daily-pnl');
        const pnlChange = document.getElementById('pnl-change');
        if (data.profit > 0) {
            pnlElement.style.color = 'var(--success)';
            pnlChange.textContent = `+${((data.profit / data.balance) * 100).toFixed(2)}%`;
            pnlChange.className = 'stat-change positive';
        } else if (data.profit < 0) {
            pnlElement.style.color = 'var(--danger)';
            pnlChange.textContent = `${((data.profit / data.balance) * 100).toFixed(2)}%`;
            pnlChange.className = 'stat-change negative';
        }
        
        // Update connection status
        updateConnectionStatus(data.mt5_connected);
        
    } catch (error) {
        console.error('Error updating status:', error);
    }
}

async function loadPositions() {
    try {
        const response = await fetch('/api/positions');
        const positions = await response.json();
        
        const container = document.getElementById('positions-list');
        
        if (positions.length === 0) {
            container.innerHTML = '<div class="empty-state">No open positions</div>';
            return;
        }
        
        container.innerHTML = positions.map(pos => `
            <div class="position-item">
                <div class="position-header">
                    <div>
                        <span class="position-type ${pos.type.toLowerCase()}">${pos.type}</span>
                        <span style="margin-left: 8px; color: var(--text-secondary);">#${pos.ticket}</span>
                    </div>
                    <div class="position-profit ${pos.profit >= 0 ? 'positive' : 'negative'}">
                        ${pos.profit >= 0 ? '+' : ''}$${pos.profit.toFixed(2)}
                    </div>
                </div>
                <div class="position-details">
                    <div>
                        <div style="color: var(--text-secondary); font-size: 11px;">Entry</div>
                        <div>${pos.open_price.toFixed(2)}</div>
                    </div>
                    <div>
                        <div style="color: var(--text-secondary); font-size: 11px;">Current</div>
                        <div>${pos.current_price.toFixed(2)}</div>
                    </div>
                    <div>
                        <div style="color: var(--text-secondary); font-size: 11px;">Volume</div>
                        <div>${pos.volume}</div>
                    </div>
                    <div>
                        <div style="color: var(--text-secondary); font-size: 11px;">SL</div>
                        <div>${pos.sl.toFixed(2)}</div>
                    </div>
                    <div>
                        <div style="color: var(--text-secondary); font-size: 11px;">TP</div>
                        <div>${pos.tp.toFixed(2)}</div>
                    </div>
                    <div>
                        <div style="color: var(--text-secondary); font-size: 11px;">Time</div>
                        <div>${pos.open_time.split(' ')[1]}</div>
                    </div>
                </div>
            </div>
        `).join('');
        
    } catch (error) {
        console.error('Error loading positions:', error);
    }
}

async function loadHistory(days = 7) {
    try {
        const response = await fetch(`/api/history?days=${days}`);
        const history = await response.json();
        
        const container = document.getElementById('history-list');
        
        if (history.length === 0) {
            container.innerHTML = '<div class="empty-state">No trades yet</div>';
            return;
        }
        
        container.innerHTML = history.slice(0, 10).map(trade => `
            <div class="history-item">
                <div class="position-header">
                    <div>
                        <span class="position-type ${trade.type.toLowerCase()}">${trade.type}</span>
                        <span style="margin-left: 8px; color: var(--text-secondary); font-size: 12px;">${trade.time}</span>
                    </div>
                    <div class="position-profit ${trade.profit >= 0 ? 'positive' : 'negative'}">
                        ${trade.profit >= 0 ? '+' : ''}$${trade.profit.toFixed(2)}
                    </div>
                </div>
                <div class="position-details">
                    <div>
                        <div style="color: var(--text-secondary); font-size: 11px;">Price</div>
                        <div>${trade.price.toFixed(2)}</div>
                    </div>
                    <div>
                        <div style="color: var(--text-secondary); font-size: 11px;">Volume</div>
                        <div>${trade.volume}</div>
                    </div>
                    <div>
                        <div style="color: var(--text-secondary); font-size: 11px;">Ticket</div>
                        <div>#${trade.ticket}</div>
                    </div>
                </div>
            </div>
        `).join('');
        
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

async function loadConfig() {
    try {
        const response = await fetch('/api/config');
        const config = await response.json();
        
        document.getElementById('config-max-trades').textContent = config.global_limits.max_trades_per_day;
        document.getElementById('config-risk').textContent = `$${config.risk.max_risk_usd_per_trade}`;
        document.getElementById('config-max-pos').textContent = config.global_limits.max_open_positions;
        document.getElementById('config-loss-limit').textContent = `$${config.global_limits.daily_max_loss_usd}`;
        
    } catch (error) {
        console.error('Error loading config:', error);
    }
}

function initializeChart() {
    const ctx = document.getElementById('performance-chart').getContext('2d');
    performanceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Account Balance',
                data: [],
                borderColor: '#6366f1',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)'
                    },
                    ticks: {
                        color: '#94a3b8'
                    }
                },
                x: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)'
                    },
                    ticks: {
                        color: '#94a3b8'
                    }
                }
            }
        }
    });
}

function updateConnectionStatus(connected) {
    const statusBadge = document.getElementById('connection-status');
    if (connected) {
        statusBadge.classList.remove('disconnected');
        statusBadge.innerHTML = '<span class="status-dot"></span> Connected';
    } else {
        statusBadge.classList.add('disconnected');
        statusBadge.innerHTML = '<span class="status-dot"></span> Disconnected';
    }
}

function startBot() {
    socket.emit('start_bot');
    botRunning = true;
    updateBotButtons();
}

function stopBot() {
    socket.emit('stop_bot');
    botRunning = false;
    updateBotButtons();
}

function updateBotButtons() {
    const startBtn = document.getElementById('start-btn');
    const stopBtn = document.getElementById('stop-btn');
    
    if (botRunning) {
        startBtn.style.display = 'none';
        stopBtn.style.display = 'block';
    } else {
        startBtn.style.display = 'block';
        stopBtn.style.display = 'none';
    }
}
