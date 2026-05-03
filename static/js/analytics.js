// Analytics Dashboard JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Animate metric values on load
    animateMetrics();
    
    // Animate chart bars
    animateCharts();
    
    // Handle time filter changes
    const timeFilter = document.querySelector('.time-filter');
    if (timeFilter) {
        timeFilter.addEventListener('change', function() {
            refreshDashboard(this.value);
        });
    }
    
    // Handle chart filter changes
    document.querySelectorAll('.chart-filter').forEach(filter => {
        filter.addEventListener('change', function() {
            refreshChart(this.closest('.chart-card'), this.value);
        });
    });
});

function animateMetrics() {
    const metrics = document.querySelectorAll('.metric-value');
    
    metrics.forEach(metric => {
        const text = metric.textContent;
        const hasPercent = text.includes('%');
        const hasTime = text.includes('s');
        const numericValue = parseFloat(text.replace(/[^0-9.]/g, ''));
        
        if (!isNaN(numericValue)) {
            let current = 0;
            const increment = numericValue / 50;
            const timer = setInterval(() => {
                current += increment;
                if (current >= numericValue) {
                    if (hasPercent) {
                        metric.textContent = numericValue + '%';
                    } else if (hasTime) {
                        metric.textContent = numericValue + 's';
                    } else {
                        metric.textContent = Math.round(numericValue).toLocaleString();
                    }
                    clearInterval(timer);
                } else {
                    if (hasPercent) {
                        metric.textContent = current.toFixed(1) + '%';
                    } else if (hasTime) {
                        metric.textContent = current.toFixed(1) + 's';
                    } else {
                        metric.textContent = Math.round(current).toLocaleString();
                    }
                }
            }, 20);
        }
    });
}

function animateCharts() {
    // Animate trend bars
    const trendBars = document.querySelectorAll('.trend-bar');
    trendBars.forEach((bar, index) => {
        const height = bar.style.height;
        bar.style.height = '0%';
        setTimeout(() => {
            bar.style.transition = 'height 0.8s ease';
            bar.style.height = height;
        }, index * 100);
    });
    
    // Animate performance bars
    const performanceFills = document.querySelectorAll('.performance-fill');
    performanceFills.forEach((fill, index) => {
        const width = fill.style.width;
        fill.style.width = '0%';
        setTimeout(() => {
            fill.style.width = width;
        }, index * 200);
    });
}

function refreshDashboard(period) {
    // Show loading state
    const main = document.querySelector('.dashboard-main');
    main.style.opacity = '0.6';
    main.style.pointerEvents = 'none';
    
    // Simulate data refresh
    setTimeout(() => {
        main.style.opacity = '1';
        main.style.pointerEvents = 'auto';
        
        // Re-animate metrics
        animateMetrics();
        animateCharts();
        
        // Show notification
        showNotification(`Dashboard updated for ${period}`);
    }, 800);
}

function refreshChart(chartCard, period) {
    const chartContent = chartCard.querySelector('.chart-content');
    chartContent.style.opacity = '0.6';
    
    setTimeout(() => {
        chartContent.style.opacity = '1';
        animateCharts();
    }, 500);
}

function showNotification(message) {
    const notification = document.createElement('div');
    notification.className = 'notification';
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: var(--primary-color);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        z-index: 1000;
        animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Mobile sidebar toggle
const createMobileToggle = () => {
    if (window.innerWidth <= 768) {
        const sidebar = document.querySelector('.sidebar');
        const main = document.querySelector('.dashboard-main');
        
        if (!document.querySelector('.mobile-toggle')) {
            const toggle = document.createElement('button');
            toggle.className = 'mobile-toggle';
            toggle.innerHTML = `
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M3 12h18M3 6h18M3 18h18"/>
                </svg>
            `;
            toggle.style.cssText = `
                position: fixed;
                top: 1rem;
                left: 1rem;
                z-index: 1001;
                background: var(--primary-color);
                color: white;
                border: none;
                padding: 0.75rem;
                border-radius: 8px;
                cursor: pointer;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
            `;
            
            toggle.addEventListener('click', () => {
                sidebar.classList.toggle('open');
            });
            
            document.body.appendChild(toggle);
            
            // Close sidebar when clicking outside
            main.addEventListener('click', () => {
                if (sidebar.classList.contains('open')) {
                    sidebar.classList.remove('open');
                }
            });
        }
    }
};

createMobileToggle();
window.addEventListener('resize', createMobileToggle);
