// Service data - populated from inline script
var serviceData = {};
var activePanel = null;
var activeView = window.activeView || 'home';

// Service key mappings
var serviceKeys = {
    'personal': 'checking',
    'business': 'small-business',
    'checking': 'checking',
    'savings': 'savings',
    'credit-cards': 'credit-cards',
    'mortgage': 'mortgage',
    'loans': 'loans',
    'small-business': 'small-business',
    'bills': 'bills',
    'lifestyle': 'lifestyle',
    'home': 'home',
    'digital': 'digital',
    'support': 'support'
};

// View navigation - navigate to view pages
window.navigateToView = function(view) {
    window.location.href = '/dashboard/' + view;
};

// GLOBAL: Show dashboard home
window.showDashboard = function() {
    window.location.href = '/dashboard/home';
};

// Initialize when DOM ready
document.addEventListener('DOMContentLoaded', function() {
    initSkeletons();
    initUserDropdown();
    initSidebar();
    initNavMenus();
});

function initSkeletons() {
    setTimeout(function() {
        document.querySelectorAll('.skeleton-loader').forEach(function(el) {
            el.style.display = 'none';
        });
        document.querySelectorAll('.card-content, .txn-content, .alert-content').forEach(function(el) {
            if (el) el.style.display = '';
        });
    }, 1500);
}

function initUserDropdown() {
    var userMenuBtn = document.getElementById('userMenuBtn');
    var userDropdown = document.getElementById('userDropdown');
    if (!userMenuBtn || !userDropdown) return;
    
    userMenuBtn.addEventListener('click', function(e) {
        e.stopPropagation();
        userDropdown.classList.toggle('active');
    });
    
    document.addEventListener('click', function() {
        userDropdown.classList.remove('active');
    });
}

function initSidebar() {
    var menuToggle = document.getElementById('menuToggle');
    var sidebar = document.getElementById('sidebar');
    if (!menuToggle || !sidebar) return;
    
    menuToggle.addEventListener('click', function() {
        sidebar.classList.toggle('collapsed');
        var main = document.querySelector('.dashboard-main');
        if (main) {
            main.style.marginLeft = sidebar.classList.contains('collapsed') ? '64px' : '280px';
        }
    });
}

function initNavMenus() {
    document.querySelectorAll('.category-toggle').forEach(function(btn) {
        btn.addEventListener('click', function() {
            var category = this.closest('.nav-category');
            if (category) category.classList.toggle('active');
        });
    });
}

// GLOBAL: Show service panel with optional section scroll
window.showServicePanel = function(key, sectionId) {
    var mappedKey = serviceKeys[key] || key;
    showPanel(mappedKey);
    if (sectionId) {
        setTimeout(function() {
            var el = document.getElementById(sectionId);
            if (el) {
                var headerOffset = 80;
                var elementPosition = el.getBoundingClientRect().top;
                var offsetPosition = elementPosition + window.pageYOffset - headerOffset;
                window.scrollTo({ top: offsetPosition, behavior: 'smooth' });
            }
        }, 100);
    }
};

// GLOBAL: Show panel content
window.showPanel = function(category) {
    var panel = document.getElementById('service-panel');
    var content = document.getElementById('panel-content');
    var data = serviceData[category];
    
    if (!data || !panel) return;
    
    var html = '<button class="back-btn" onclick="showDashboard()">← Back to Overview</button>';
    html += '<h2>' + data.title + '</h2>';
    html += '<p class="panel-desc">' + data.description + '</p>';
    
    data.products.forEach(function(product) {
        html += '<div class="product-card">';
        html += '<div class="product-name">' + product.name + '</div>';
        html += '<div class="product-details">';
        
        if (product.apr) html += '<div class="detail-item"><label>APR</label><span>' + product.apr + '</span></div>';
        if (product.apy) html += '<div class="detail-item"><label>APY</label><span>' + product.apy + '</span></div>';
        if (product.rate) html += '<div class="detail-item"><label>Rate</label><span>' + product.rate + '</span></div>';
        if (product.fee) html += '<div class="detail-item"><label>Fee</label><span>' + product.fee + '</span></div>';
        if (product.feeWaiver) html += '<div class="detail-item"><label>Fee Waiver</label><span>' + product.feeWaiver + '</span></div>';
        if (product.amount) html += '<div class="detail-item"><label>Amount</label><span>' + product.amount + '</span></div>';
        if (product.term) html += '<div class="detail-item"><label>Term</label><span>' + product.term + '</span></div>';
        if (product.downPayment) html += '<div class="detail-item"><label>Down Payment</label><span>' + product.downPayment + '</span></div>';
        if (product.annualFee) html += '<div class="detail-item"><label>Annual Fee</label><span>' + product.annualFee + '</span></div>';
        if (product.rewards) html += '<div class="detail-item"><label>Rewards</label><span>' + product.rewards + '</span></div>';
        if (product.creditNeeded) html += '<div class="detail-item"><label>Credit Needed</label><span>' + product.creditNeeded + '</span></div>';
        
        html += '</div>';
        
        if (product.features && product.features.length) {
            html += '<ul class="product-features">';
            product.features.forEach(function(f) { html += '<li>' + f + '</li>'; });
            html += '</ul>';
        }
        
        html += '<button class="apply-btn" onclick="openApplication(\'' + category + '\', \'' + product.name + '\')">Apply Now</button>';
        html += '</div>';
    });
    
    if (data.disclosures && data.disclosures.length) {
        html += '<div class="regulatory-disclosures"><h3>Important Disclosures</h3>';
        data.disclosures.forEach(function(d) { html += '<p>' + d + '</p>'; });
        html += '</div>';
    }
    
    content.innerHTML = html;
    panel.classList.add('active');
};

// GLOBAL: Go back to overview
window.showDashboard = function() {
    var panel = document.getElementById('service-panel');
    if (panel) panel.classList.remove('active');
    activePanel = null;
};

// GLOBAL: Open application modal
window.openApplication = function(category, productName) {
    var modal = document.getElementById('apply-modal');
    var form = document.getElementById('modal-form');
    if (!modal || !form) return;
    
    var html = '<h2>Apply for ' + productName + '</h2>';
    html += '<p class="panel-desc">Complete the information below to apply (demonstration only).</p>';
    html += '<form onsubmit="submitApplication(event, \'' + productName + '\')">';
    html += '<div class="form-group"><label>Full Legal Name *</label><input type="text" name="name" required></div>';
    html += '<div class="form-group"><label>Email *</label><input type="email" name="email" required></div>';
    html += '<div class="form-group"><label>Phone *</label><input type="tel" name="phone" required></div>';
    html += '<div class="form-group"><label>Annual Income *</label><input type="number" name="income" required></div>';
    html += '<div class="form-group"><label>Employment Status *</label><select name="employment" required><option value="">Select...</option><option value="employed">Employed</option><option value="self-employed">Self-Employed</option><option value="retired">Retired</option></select></div>';
    html += '<div class="disclosure"><strong>Note:</strong> This is a demonstration - no real application will be processed.</div>';
    html += '<button type="submit" class="apply-btn">Submit Application</button>';
    html += '</form>';
    
    form.innerHTML = html;
    modal.style.display = 'flex';
};

// GLOBAL: Close modal
window.closeModal = function() {
    var modal = document.getElementById('apply-modal');
    if (modal) modal.style.display = 'none';
};

// GLOBAL: Submit application (demo)
window.submitApplication = function(event, productName) {
    event.preventDefault();
    alert('Thank you! Your application for ' + productName + ' has been submitted (demonstration only).');
    closeModal();
};

// GLOBAL: Toggle balance visibility
window.toggleBalances = function() {
    var btn = document.querySelector('.balance-toggle');
    var eyeIcon = btn.querySelector('.eye-icon');
    var eyeOffIcon = btn.querySelector('.eye-off-icon');
    var accountsGrid = document.querySelector('.accounts-grid');
    var isHidden = accountsGrid && accountsGrid.classList.contains('balance-hidden');

    if (isHidden) {
        accountsGrid.classList.remove('balance-hidden');
        eyeIcon.style.display = 'block';
        eyeOffIcon.style.display = 'none';
    } else {
        accountsGrid.classList.add('balance-hidden');
        eyeIcon.style.display = 'none';
        eyeOffIcon.style.display = 'block';
    }
};

// ============================================
// TRANSACTIONS PAGE FUNCTIONALITY
// ============================================

// Transaction state
var transactionState = {
    currentPage: 1,
    totalPages: 1,
    currentTab: 'list',
    chartRange: 30,
    charts: {}
};

// Initialize transactions page
document.addEventListener('DOMContentLoaded', function() {
    if (document.querySelector('.transactions-page')) {
        initTransactionsPage();
    }
});

function initTransactionsPage() {
    initTabNavigation();
    initFilters();
    initChartRangeSelector();
    
    // Load initial data
    loadTransactions();
}

function initTabNavigation() {
    var tabBtns = document.querySelectorAll('.tab-btn');
    var tabPanels = document.querySelectorAll('.tab-panel');
    
    tabBtns.forEach(function(btn) {
        btn.addEventListener('click', function() {
            var tab = this.getAttribute('data-tab');
            
            // Update active states
            tabBtns.forEach(function(b) { b.classList.remove('active'); });
            tabPanels.forEach(function(p) { p.classList.remove('active'); });
            
            this.classList.add('active');
            document.getElementById(tab + '-view').classList.add('active');
            
            transactionState.currentTab = tab;
            
            // Load data for the tab
            if (tab === 'list') {
                loadTransactions();
            } else if (tab === 'charts') {
                loadChartsData();
            } else if (tab === 'analytics') {
                loadAnalyticsData();
            }
        });
    });
}

function initFilters() {
    var form = document.getElementById('filters-form');
    if (form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            transactionState.currentPage = 1;
            loadTransactions();
        });
    }
}

function clearFilters() {
    var form = document.getElementById('filters-form');
    if (form) {
        form.reset();
        transactionState.currentPage = 1;
        loadTransactions();
    }
}

function getFilterParams() {
    var params = new URLSearchParams();
    params.set('page', transactionState.currentPage);
    params.set('limit', 50);
    
    var fields = ['start_date', 'end_date', 'account_id', 'category', 'min_amount', 'max_amount', 'search', 'sort'];
    fields.forEach(function(field) {
        var el = document.getElementById('filter-' + field.replace('_', '-'));
        if (el && el.value) {
            params.set(field, el.value);
        }
    });
    
    return params;
}

function loadTransactions() {
    var tbody = document.getElementById('transactions-body');
    var countEl = document.getElementById('results-count');
    var paginationEl = document.getElementById('pagination');
    
    if (!tbody) return;
    
    tbody.innerHTML = '<tr><td colspan="5" class="loading-cell">Loading transactions...</td></tr>';
    
    var params = getFilterParams();
    fetch('/api/transactions?' + params.toString())
        .then(function(response) { return response.json(); })
        .then(function(data) {
            renderTransactions(data.transactions);
            
            if (countEl) {
                countEl.textContent = data.total + ' transactions found';
            }
            
            transactionState.totalPages = data.total_pages;
            renderPagination(paginationEl, data.page, data.total_pages);
        })
        .catch(function(error) {
            console.error('Error loading transactions:', error);
            tbody.innerHTML = '<tr><td colspan="5" class="loading-cell">Error loading transactions</td></tr>';
        });
}

function renderTransactions(transactions) {
    var tbody = document.getElementById('transactions-body');
    if (!tbody) return;
    
    if (!transactions || transactions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="loading-cell">No transactions found</td></tr>';
        return;
    }
    
    var html = '';
    transactions.forEach(function(txn) {
        var amountClass = txn.amount >= 0 ? 'positive' : 'negative';
        var amountPrefix = txn.amount >= 0 ? '+' : '';
        var date = new Date(txn.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
        
        html += '<tr>';
        html += '<td class="txn-date">' + date + '</td>';
        html += '<td class="txn-description">';
        html += '<span class="description-text">' + escapeHtml(txn.description) + '</span>';
        if (txn.merchant_name) {
            html += '<span class="merchant-name">' + escapeHtml(txn.merchant_name) + '</span>';
        }
        html += '</td>';
        html += '<td class="txn-category"><span class="category-badge ' + txn.category + '">' + txn.category + '</span></td>';
        html += '<td class="txn-account">' + (txn.account_id || '--') + '</td>';
        html += '<td class="txn-amount ' + amountClass + '">' + amountPrefix + '$' + Math.abs(txn.amount).toFixed(2) + '</td>';
        html += '</tr>';
    });
    
    tbody.innerHTML = html;
}

function renderPagination(container, currentPage, totalPages) {
    if (!container) return;
    
    if (totalPages <= 1) {
        container.innerHTML = '';
        return;
    }
    
    var html = '';
    
    // Previous button
    html += '<button class="pagination-btn" ' + (currentPage <= 1 ? 'disabled' : '') + ' onclick="goToPage(' + (currentPage - 1) + ')">Prev</button>';
    
    // Page numbers
    var start = Math.max(1, currentPage - 2);
    var end = Math.min(totalPages, currentPage + 2);
    
    for (var i = start; i <= end; i++) {
        html += '<button class="pagination-btn ' + (i === currentPage ? 'active' : '') + '" onclick="goToPage(' + i + ')">' + i + '</button>';
    }
    
    // Next button
    html += '<button class="pagination-btn" ' + (currentPage >= totalPages ? 'disabled' : '') + ' onclick="goToPage(' + (currentPage + 1) + ')">Next</button>';
    
    container.innerHTML = html;
}

window.goToPage = function(page) {
    transactionState.currentPage = page;
    loadTransactions();
    window.scrollTo({ top: 0, behavior: 'smooth' });
};

// Chart Range Selector
function initChartRangeSelector() {
    var rangeBtns = document.querySelectorAll('.range-btn');
    var customRange = document.getElementById('custom-range');
    
    rangeBtns.forEach(function(btn) {
        btn.addEventListener('click', function() {
            var range = this.getAttribute('data-range');
            
            rangeBtns.forEach(function(b) { b.classList.remove('active'); });
            this.classList.add('active');
            
            if (range === 'custom') {
                customRange.style.display = 'flex';
            } else {
                customRange.style.display = 'none';
                transactionState.chartRange = parseInt(range);
                loadChartsData();
            }
        });
    });
}

window.applyCustomRange = function() {
    var startDate = document.getElementById('chart-start-date').value;
    var endDate = document.getElementById('chart-end-date').value;
    
    if (startDate && endDate) {
        loadChartsData(startDate, endDate);
    }
};

function loadChartsData(startDate, endDate) {
    var params = new URLSearchParams();
    if (startDate) params.set('start_date', startDate);
    if (endDate) params.set('end_date', endDate);
    
    fetch('/api/transactions/charts?' + params.toString())
        .then(function(response) { return response.json(); })
        .then(function(data) {
            renderCategoryPieChart(data.spending_by_category);
            renderMonthlyBarChart(data.monthly_trends);
            renderIncomeExpenseChart(data.income_vs_expenses);
        })
        .catch(function(error) {
            console.error('Error loading charts data:', error);
        });
}

function renderCategoryPieChart(data) {
    var canvas = document.getElementById('category-pie-chart');
    var legendEl = document.getElementById('category-legend');
    if (!canvas) return;
    
    var ctx = canvas.getContext('2d');
    
    if (transactionState.charts.categoryPie) {
        transactionState.charts.categoryPie.destroy();
    }
    
    var colors = {
        'shopping': '#3b82f6',
        'groceries': '#f59e0b',
        'entertainment': '#ec4899',
        'dining': '#ef4444',
        'travel': '#8b5cf6',
        'bills': '#06b6d4',
        'transfer': '#6b7280',
        'other': '#14b8a6'
    };
    
    var labels = Object.keys(data);
    var values = Object.values(data);
    var bgColors = labels.map(function(l) { return colors[l] || colors['other']; });
    
    transactionState.charts.categoryPie = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels.map(function(l) { return l.charAt(0).toUpperCase() + l.slice(1); }),
            datasets: [{
                data: values,
                backgroundColor: bgColors,
                borderWidth: 2,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
    
    // Render custom legend
    if (legendEl) {
        var legendHtml = '';
        labels.forEach(function(label, i) {
            var color = bgColors[i];
            var amount = values[i].toFixed(2);
            legendHtml += '<div class="legend-item"><span class="legend-color" style="background:' + color + '"></span><span>' + label.charAt(0).toUpperCase() + label.slice(1) + ': $' + amount + '</span></div>';
        });
        legendEl.innerHTML = legendHtml;
    }
}

function renderMonthlyBarChart(data) {
    var canvas = document.getElementById('monthly-bar-chart');
    if (!canvas) return;
    
    var ctx = canvas.getContext('2d');
    
    if (transactionState.charts.monthlyBar) {
        transactionState.charts.monthlyBar.destroy();
    }
    
    var labels = data.map(function(d) {
        var parts = d.month.split('-');
        var date = new Date(parts[0], parts[1] - 1);
        return date.toLocaleDateString('en-US', { month: 'short' });
    });
    
    transactionState.charts.monthlyBar = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Income',
                data: data.map(function(d) { return d.income; }),
                backgroundColor: '#10b981',
                borderRadius: 4
            }, {
                label: 'Expenses',
                data: data.map(function(d) { return d.expenses; }),
                backgroundColor: '#ef4444',
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    grid: { display: false }
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '$' + value;
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    position: 'top'
                }
            }
        }
    });
}

function renderIncomeExpenseChart(data) {
    var canvas = document.getElementById('income-expense-chart');
    if (!canvas) return;
    
    var ctx = canvas.getContext('2d');
    
    if (transactionState.charts.incomeExpense) {
        transactionState.charts.incomeExpense.destroy();
    }
    
    transactionState.charts.incomeExpense = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Totals'],
            datasets: [{
                label: 'Income',
                data: [data.income],
                backgroundColor: '#10b981',
                borderRadius: 4
            }, {
                label: 'Expenses',
                data: [data.expenses],
                backgroundColor: '#ef4444',
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            scales: {
                x: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '$' + value;
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    position: 'top'
                }
            }
        }
    });
}

// Analytics
function loadAnalyticsData() {
    fetch('/api/transactions/analytics')
        .then(function(response) { return response.json(); })
        .then(function(data) {
            renderAnalyticsSummary(data);
            renderTopCategories(data.top_spending_categories);
            renderTopMerchants(data.top_merchants);
            renderBudgetProgress(data.budget_vs_actual);
        })
        .catch(function(error) {
            console.error('Error loading analytics:', error);
        });
}

function renderAnalyticsSummary(data) {
    // Get totals from charts for income/expenses
    fetch('/api/transactions/charts')
        .then(function(response) { return response.json(); })
        .then(function(chartData) {
            var totalIncomeEl = document.getElementById('total-income');
            var totalExpensesEl = document.getElementById('total-expenses');
            var avgDailyEl = document.getElementById('avg-daily-spending');
            
            if (totalIncomeEl) {
                totalIncomeEl.textContent = '$' + chartData.income_vs_expenses.income.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2});
            }
            if (totalExpensesEl) {
                totalExpensesEl.textContent = '$' + chartData.income_vs_expenses.expenses.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2});
            }
            if (avgDailyEl) {
                avgDailyEl.textContent = '$' + data.average_daily_spending.toFixed(2);
            }
        });
}

function renderTopCategories(categories) {
    var container = document.getElementById('top-categories-chart');
    if (!container) return;
    
    if (!categories || categories.length === 0) {
        container.innerHTML = '<div class="loading-placeholder">No data available</div>';
        return;
    }
    
    var max = Math.max.apply(null, categories.map(function(c) { return c.total; }));
    
    var html = '';
    categories.forEach(function(cat) {
        var percent = (cat.total / max) * 100;
        html += '<div class="bar-item">';
        html += '<span class="bar-label">' + cat.category + '</span>';
        html += '<div class="bar-track"><div class="bar-fill" style="width:' + percent + '%"></div></div>';
        html += '<span class="bar-value">$' + cat.total.toFixed(2) + '</span>';
        html += '</div>';
    });
    
    container.innerHTML = html;
}

function renderTopMerchants(merchants) {
    var container = document.getElementById('top-merchants-list');
    if (!container) return;
    
    if (!merchants || merchants.length === 0) {
        container.innerHTML = '<div class="loading-placeholder">No data available</div>';
        return;
    }
    
    var html = '';
    merchants.forEach(function(m) {
        html += '<div class="merchant-item">';
        html += '<span class="merchant-name">' + escapeHtml(m.merchant) + '</span>';
        html += '<span class="merchant-amount">$' + m.total.toFixed(2) + '</span>';
        html += '</div>';
    });
    
    container.innerHTML = html;
}

function renderBudgetProgress(budgetData) {
    var budgetAmount = document.getElementById('budget-amount');
    var budgetSpent = document.getElementById('budget-spent');
    var budgetRemaining = document.getElementById('budget-remaining');
    var budgetBar = document.getElementById('budget-bar');
    var budgetFill = document.getElementById('budget-fill');
    
    if (budgetAmount) budgetAmount.textContent = '$' + budgetData.budget.toLocaleString();
    if (budgetSpent) budgetSpent.textContent = '$' + budgetData.actual.toFixed(2);
    if (budgetRemaining) {
        var remaining = budgetData.budget - budgetData.actual;
        budgetRemaining.textContent = '$' + remaining.toFixed(2);
        budgetRemaining.style.color = remaining < 0 ? '#ef4444' : '';
    }
    
    if (budgetBar && budgetFill) {
        var percent = (budgetData.actual / budgetData.budget) * 100;
        budgetFill.style.width = Math.min(percent, 100) + '%';
        
        budgetBar.classList.remove('over-budget', 'exceeded');
        if (percent > 100) {
            budgetBar.classList.add('exceeded');
        } else if (percent > 80) {
            budgetBar.classList.add('over-budget');
        }
    }
}

// Utility: Escape HTML
function escapeHtml(text) {
    if (!text) return '';
    var div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}