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
        document.querySelectorAll('.-truistcard-content, .-truisttxn-content, .-truistalert-content').forEach(function(el) {
            if (el) el.style.display = '';
        });
    }, 1500);
}

function initUserDropdown() {
    var userMenuBtn = document.getElementById('-truistuserMenuBtn');
    var userDropdown = document.getElementById('-truistuserDropdown');
    if (!userMenuBtn || !userDropdown) return;
    
    userMenuBtn.addEventListener('click', function(e) {
        e.stopPropagation();
        userDropdown.classList.toggle('active');
    });
    
    // Stop clicks inside dropdown from closing it
    userDropdown.addEventListener('click', function(e) {
        e.stopPropagation();
    });
    
    document.addEventListener('click', function() {
        userDropdown.classList.remove('active');
    });

    // Handle dropdown item actions via delegation
    userDropdown.addEventListener('click', function(e) {
        var item = e.target.closest('.-truistdropdown-item');
        if (!item) return;
        var action = item.getAttribute('data-action');
        if (action === 'open-transactions') {
            e.preventDefault();
            openTransactionsModal();
        }
    });
}

function initSidebar() {
    var menuToggle = document.getElementById('-truistmenuToggle');
    var sidebar = document.getElementById('-truistsidebar');
    if (!menuToggle || !sidebar) return;
    
    menuToggle.addEventListener('click', function() {
        sidebar.classList.toggle('-truistcollapsed');
        var main = document.querySelector('.-truistdashboard-main');
        if (main) {
            main.style.marginLeft = sidebar.classList.contains('-truistcollapsed') ? '64px' : '280px';
        }
    });
}

function initNavMenus() {
    document.querySelectorAll('.-truistnav-link').forEach(function(btn) {
        btn.addEventListener('click', function() {
            var category = this.closest('.-truistnav-category');
            if (category) category.classList.toggle('active');
        });
    });
}

// Sidebar nav group toggle - delegated for reliability
document.addEventListener('click', function(e) {
    var toggleBtn = e.target.closest('.-truistnav-group-toggle');
    if (!toggleBtn) return;
    e.preventDefault();
    e.stopPropagation();
    var group = toggleBtn.closest('.-truistnav-group');
    if (!group) return;
    var items = group.querySelector('.-truistnav-group-items');
    if (!items) return;
    var willOpen = !items.classList.contains('expanded');

    // Close other groups
    document.querySelectorAll('.-truistnav-group-toggle').forEach(function(btn) {
        if (btn !== toggleBtn) {
            btn.classList.remove('active');
            var g = btn.closest('.-truistnav-group');
            if (g) {
                var i = g.querySelector('.-truistnav-group-items');
                if (i) i.classList.remove('expanded');
            }
        }
    });

    if (willOpen) {
        toggleBtn.classList.add('active');
        items.classList.add('expanded');
    } else {
        toggleBtn.classList.remove('active');
        items.classList.remove('expanded');
    }
});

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
    var panel = document.getElementById('-truistservice-panel');
    var content = document.getElementById('-truistpanel-content');
    var data = serviceData[category];
    
    if (!data || !panel) return;
    
    var html = '<button class="-truistback-btn" onclick="showDashboard()">← Back to Overview</button>';
    html += '<h2>' + data.title + '</h2>';
    html += '<p class="-truistpanel-desc">' + data.description + '</p>';
    
    data.products.forEach(function(product) {
        html += '<div class="-truistproduct-card">';
        html += '<div class="-truistproduct-name">' + product.name + '</div>';
        html += '<div class="-truistproduct-details">';
        
        if (product.apr) html += '<div class="-truistdetail-item"><label>APR</label><span>' + product.apr + '</span></div>';
        if (product.apy) html += '<div class="-truistdetail-item"><label>APY</label><span>' + product.apy + '</span></div>';
        if (product.rate) html += '<div class="-truistdetail-item"><label>Rate</label><span>' + product.rate + '</span></div>';
        if (product.fee) html += '<div class="-truistdetail-item"><label>Fee</label><span>' + product.fee + '</span></div>';
        if (product.feeWaiver) html += '<div class="-truistdetail-item"><label>Fee Waiver</label><span>' + product.feeWaiver + '</span></div>';
        if (product.amount) html += '<div class="-truistdetail-item"><label>Amount</label><span>' + product.amount + '</span></div>';
        if (product.term) html += '<div class="-truistdetail-item"><label>Term</label><span>' + product.term + '</span></div>';
        if (product.downPayment) html += '<div class="-truistdetail-item"><label>Down Payment</label><span>' + product.downPayment + '</span></div>';
        if (product.annualFee) html += '<div class="-truistdetail-item"><label>Annual Fee</label><span>' + product.annualFee + '</span></div>';
        if (product.rewards) html += '<div class="-truistdetail-item"><label>Rewards</label><span>' + product.rewards + '</span></div>';
        if (product.creditNeeded) html += '<div class="-truistdetail-item"><label>Credit Needed</label><span>' + product.creditNeeded + '</span></div>';
        
        html += '</div>';
        
        if (product.features && product.features.length) {
            html += '<ul class="-truistproduct-features">';
            product.features.forEach(function(f) { html += '<li>' + f + '</li>'; });
            html += '</ul>';
        }
        
        html += '<button class="-truistapply-btn" onclick="openApplication(\'' + category + '\', \'' + product.name + '\')">Apply Now</button>';
        html += '</div>';
    });
    
    if (data.disclosures && data.disclosures.length) {
        html += '<div class="-truistregulatory-disclosures"><h3>Important Disclosures</h3>';
        data.disclosures.forEach(function(d) { html += '<p>' + d + '</p>'; });
        html += '</div>';
    }
    
    content.innerHTML = html;
    panel.classList.add('active');
};

// GLOBAL: Go back to overview
window.showDashboard = function() {
    var panel = document.getElementById('-truistservice-panel');
    if (panel) panel.classList.remove('active');
    activePanel = null;
};

// GLOBAL: Open application modal
window.openApplication = function(category, productName) {
    var modal = document.getElementById('-truistapply-modal');
    var form = document.getElementById('-truistmodal-form');
    if (!modal || !form) return;
    
    var html = '<h2>Apply for ' + productName + '</h2>';
    html += '<p class="-truistpanel-desc">Complete the information below to apply (demonstration only).</p>';
    html += '<form onsubmit="submitApplication(event, \'' + productName + '\')">';
    html += '<div class="-truistform-group"><label>Full Legal Name *</label><input type="text" name="name" required></div>';
    html += '<div class="-truistform-group"><label>Email *</label><input type="email" name="email" required></div>';
    html += '<div class="-truistform-group"><label>Phone *</label><input type="tel" name="phone" required></div>';
    html += '<div class="-truistform-group"><label>Annual Income *</label><input type="number" name="income" required></div>';
    html += '<div class="-truistform-group"><label>Employment Status *</label><select name="employment" required><option value="">Select...</option><option value="employed">Employed</option><option value="self-employed">Self-Employed</option><option value="retired">Retired</option></select></div>';
    html += '<div class="-truistdisclosure"><strong>Note:</strong> This is a demonstration - no real application will be processed.</div>';
    html += '<button type="submit" class="-truistapply-btn">Submit Application</button>';
    html += '</form>';
    
    form.innerHTML = html;
    modal.style.display = 'flex';
};

// GLOBAL: Close modal
window.closeModal = function() {
    var modal = document.getElementById('-truistapply-modal');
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
    var btn = document.querySelector('.-truistbalance-toggle');
    var eyeIcon = btn.querySelector('.-truisteye-icon');
    var eyeOffIcon = btn.querySelector('.-truisteye-off-icon');
    var accountsGrid = document.querySelector('.-truistaccounts-grid');
    var isHidden = accountsGrid && accountsGrid.classList.contains('-truistbalance-hidden');

    if (isHidden) {
        accountsGrid.classList.remove('-truistbalance-hidden');
        eyeIcon.style.display = 'block';
        eyeOffIcon.style.display = 'none';
    } else {
        accountsGrid.classList.add('-truistbalance-hidden');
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
    if (document.querySelector('.-truisttransactions-page')) {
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
    var tabBtns = document.querySelectorAll('.-truisttab-btn');
    var tabPanels = document.querySelectorAll('.-truisttab-panel');
    
    tabBtns.forEach(function(btn) {
        btn.addEventListener('click', function() {
            var tab = this.getAttribute('data-tab');
            
            // Update active states
            tabBtns.forEach(function(b) { b.classList.remove('active'); });
            tabPanels.forEach(function(p) { p.classList.remove('active'); });
            
            this.classList.add('active');
            document.getElementById('-truist' + tab + '-view').classList.add('active');
            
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
    var form = document.getElementById('-truistfilters-form');
    if (form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            transactionState.currentPage = 1;
            loadTransactions();
        });
    }
}

function clearFilters() {
    var form = document.getElementById('-truistfilters-form');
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
        var el = document.getElementById('-truistfilter-' + field.replace('_', '-'));
        if (el && el.value) {
            params.set(field, el.value);
        }
    });
    
    return params;
}

function loadTransactions() {
    var tbody = document.getElementById('-truisttransactions-body');
    var countEl = document.getElementById('-truistresults-count');
    var paginationEl = document.getElementById('-truistpagination');
    
    if (!tbody) return;
    
    tbody.innerHTML = '<tr><td colspan="5" class="-truistloading-cell">Loading transactions...</td></tr>';
    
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
            tbody.innerHTML = '<tr><td colspan="5" class="-truistloading-cell">Error loading transactions</td></tr>';
        });
}

function renderTransactions(transactions) {
    var tbody = document.getElementById('-truisttransactions-body');
    if (!tbody) return;
    
    if (!transactions || transactions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="-truistloading-cell">No transactions found</td></tr>';
        return;
    }
    
    var html = '';
    transactions.forEach(function(txn) {
        var amountClass = txn.amount >= 0 ? 'positive' : 'negative';
        var amountPrefix = txn.amount >= 0 ? '+' : '';
        var date = new Date(txn.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
        
        html += '<tr>';
        html += '<td class="-truisttxn-date">' + date + '</td>';
        html += '<td class="-truisttxn-description">';
        html += '<span class="description-text">' + escapeHtml(txn.description) + '</span>';
        if (txn.merchant_name) {
            html += '<span class="-truistmerchant-name">' + escapeHtml(txn.merchant_name) + '</span>';
        }
        html += '</td>';
        html += '<td class="-truisttxn-category"><span class="-truistcategory-badge ' + txn.category + '">' + txn.category + '</span></td>';
        html += '<td class="-truisttxn-account">' + (txn.account_id || '--') + '</td>';
        html += '<td class="-truisttxn-amount ' + amountClass + '">' + amountPrefix + '$' + Math.abs(txn.amount).toFixed(2) + '</td>';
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
    html += '<button class="-truistpagination-btn" ' + (currentPage <= 1 ? 'disabled' : '') + ' onclick="goToPage(' + (currentPage - 1) + ')">Prev</button>';
    
    // Page numbers
    var start = Math.max(1, currentPage - 2);
    var end = Math.min(totalPages, currentPage + 2);
    
    for (var i = start; i <= end; i++) {
        html += '<button class="-truistpagination-btn ' + (i === currentPage ? 'active' : '') + '" onclick="goToPage(' + i + ')">' + i + '</button>';
    }
    
    // Next button
    html += '<button class="-truistpagination-btn" ' + (currentPage >= totalPages ? 'disabled' : '') + ' onclick="goToPage(' + (currentPage + 1) + ')">Next</button>';
    
    container.innerHTML = html;
}

window.goToPage = function(page) {
    transactionState.currentPage = page;
    loadTransactions();
    window.scrollTo({ top: 0, behavior: 'smooth' });
};

// Chart Range Selector
function initChartRangeSelector() {
    var rangeBtns = document.querySelectorAll('.-truisrange-btn');
    var customRange = document.getElementById('-truistcustom-range');
    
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
    var startDate = document.getElementById('-truistchart-start-date').value;
    var endDate = document.getElementById('-truistchart-end-date').value;
    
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
    var canvas = document.getElementById('-truistcategory-pie-chart');
    var legendEl = document.getElementById('-truistcategory-legend');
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
            legendHtml += '<div class="-truistlegend-item"><span class="-truistlegend-color" style="background:' + color + '"></span><span>' + label.charAt(0).toUpperCase() + label.slice(1) + ': $' + amount + '</span></div>';
        });
        legendEl.innerHTML = legendHtml;
    }
}

function renderMonthlyBarChart(data) {
    var canvas = document.getElementById('-truistmonthly-bar-chart');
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
    var canvas = document.getElementById('-truistincome-expense-chart');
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
            var totalIncomeEl = document.getElementById('-truisttotal-income');
            var totalExpensesEl = document.getElementById('-truisttotal-expenses');
            var avgDailyEl = document.getElementById('-truistavg-daily-spending');
            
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
    var container = document.getElementById('-truisttop-categories-chart');
    if (!container) return;
    
    if (!categories || categories.length === 0) {
        container.innerHTML = '<div class="-truistloading-placeholder">No data available</div>';
        return;
    }
    
    var max = Math.max.apply(null, categories.map(function(c) { return c.total; }));
    
    var html = '';
    categories.forEach(function(cat) {
        var percent = (cat.total / max) * 100;
        html += '<div class="-truistbar-item">';
        html += '<span class="-truistbar-label">' + cat.category + '</span>';
        html += '<div class="-truistbar-track"><div class="-truistbar-fill" style="width:' + percent + '%"></div></div>';
        html += '<span class="-truistbar-value">$' + cat.total.toFixed(2) + '</span>';
        html += '</div>';
    });
    
    container.innerHTML = html;
}

function renderTopMerchants(merchants) {
    var container = document.getElementById('-truisttop-merchants-list');
    if (!container) return;
    
    if (!merchants || merchants.length === 0) {
        container.innerHTML = '<div class="-truistloading-placeholder">No data available</div>';
        return;
    }
    
    var html = '';
    merchants.forEach(function(m) {
        html += '<div class="-truistmerchant-item">';
        html += '<span class="-truistmerchant-name">' + escapeHtml(m.merchant) + '</span>';
        html += '<span class="-truistmerchant-amount">$' + m.total.toFixed(2) + '</span>';
        html += '</div>';
    });
    
    container.innerHTML = html;
}

function renderBudgetProgress(budgetData) {
    var budgetAmount = document.getElementById('-truistbudget-amount');
    var budgetSpent = document.getElementById('-truistbudget-spent');
    var budgetRemaining = document.getElementById('-truistbudget-remaining');
    var budgetBar = document.getElementById('-truistbudget-bar');
    var budgetFill = document.getElementById('-truistbudget-fill');
    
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

// ==================== Sidebar Navigation Group Toggle ====================
// Handled by delegated click handler in initNavMenus above

// ==================== FAQ Accordion ====================

function toggleFaq(button) {
    var answer = button.nextElementSibling;
    var isOpen = answer.classList.contains('show');

    if (isOpen) {
        answer.classList.remove('show');
    } else {
        answer.classList.add('show');
    }
}

// ==================== Generic Modal Functions ====================

function openModal(modalId) {
    var modal = document.getElementById(modalId);
    if (modal) modal.style.display = 'flex';
}

function closeModalById(modalId) {
    var modal = document.getElementById(modalId);
    if (modal) modal.style.display = 'none';
}

// ==================== API Helper ====================

async function apiCall(url, method, data) {
    try {
        var options = {
            method: method,
            headers: { 'Content-Type': 'application/json' }
        };
        if (data) options.body = JSON.stringify(data);
        var response = await fetch(url, options);
        var result = await response.json();
        return { ok: response.ok, data: result };
    } catch (err) {
        return { ok: false, data: { detail: err.message } };
    }
}

// ==================== Transfer Form Submission ====================

async function submitDomesticTransfer(form) {
    var fromAccount = document.getElementById('domestic-from-account').value;
    var routingNumber = document.getElementById('domestic-routing-number').value;
    var accountNumber = document.getElementById('domestic-account-number').value;
    var holderName = document.getElementById('domestic-holder-name').value;
    var amount = parseFloat(document.getElementById('domestic-amount').value);
    var description = document.getElementById('domestic-description').value;

    if (!fromAccount || !routingNumber || !accountNumber || !holderName || !amount) {
        alert('Please fill in all required fields');
        return;
    }

    if (routingNumber.length !== 9) {
        alert('Routing number must be 9 digits');
        return;
    }

    if (amount <= 0) {
        alert('Amount must be greater than zero');
        return;
    }

    var result = await apiCall('/api/transfers/domestic', 'POST', {
        from_account_id: fromAccount,
        to_routing_number: routingNumber,
        to_account_number: accountNumber,
        to_holder_name: holderName,
        amount: amount,
        description: description
    });

    if (result.ok) {
        alert('Transfer successful! Transfer ID: ' + result.data.transfer_id);
        location.reload();
    } else {
        alert('Transfer failed: ' + (result.data.detail || 'Unknown error'));
    }
}

async function submitForeignTransfer(form) {
    var fromAccount = document.getElementById('foreign-from-account').value;
    var recipientName = document.getElementById('foreign-recipient-name').value;
    var bankName = document.getElementById('foreign-bank-name').value;
    var swiftCode = document.getElementById('foreign-swift-code').value;
    var iban = document.getElementById('foreign-iban').value;
    var street = document.getElementById('foreign-street').value;
    var city = document.getElementById('foreign-city').value;
    var country = document.getElementById('foreign-country').value;
    var postalCode = document.getElementById('foreign-postal-code').value;
    var amount = parseFloat(document.getElementById('foreign-amount').value);
    var currency = document.getElementById('foreign-currency').value;
    var purpose = document.getElementById('foreign-purpose').value;
    var description = document.getElementById('foreign-description').value;

    if (!fromAccount || !recipientName || !bankName || !swiftCode || !iban || !amount || !purpose) {
        alert('Please fill in all required fields');
        return;
    }

    if (swiftCode.length < 8 || swiftCode.length > 11) {
        alert('SWIFT code must be 8 or 11 characters');
        return;
    }

    if (amount <= 0) {
        alert('Amount must be greater than zero');
        return;
    }

    var result = await apiCall('/api/transfers/foreign', 'POST', {
        from_account_id: fromAccount,
        recipient_name: recipientName,
        recipient_bank_name: bankName,
        swift_code: swiftCode,
        iban: iban,
        recipient_address: { street: street, city: city, country: country, postal_code: postalCode },
        amount: amount,
        currency: currency,
        purpose: purpose,
        description: description
    });

    if (result.ok) {
        alert('Wire transfer submitted! Transfer ID: ' + result.data.transfer_id + '\nTotal debited: $' + result.data.total_debit.toFixed(2));
        location.reload();
    } else {
        alert('Transfer failed: ' + (result.data.detail || 'Unknown error'));
    }
}

// ==================== Bill Payment Submission ====================

async function submitBillPayment(billerCategory, billerName) {
    var modal = document.getElementById('bill-pay-modal');
    var fromAccount = document.getElementById('bill-from-account').value;
    var amount = parseFloat(document.getElementById('bill-amount').value);

    if (!fromAccount || !amount || amount <= 0) {
        alert('Please select an account and enter a valid amount');
        return;
    }

    var result = await apiCall('/api/payments/bill', 'POST', {
        from_account_id: fromAccount,
        biller_category: billerCategory,
        biller_name: billerName,
        amount: amount
    });

    if (result.ok) {
        alert('Bill payment successful! Payment ID: ' + result.data.payment_id);
        modal.style.display = 'none';
        location.reload();
    } else {
        alert('Payment failed: ' + (result.data.detail || 'Unknown error'));
    }
}

function openBillPayModal(category, name) {
    document.getElementById('bill-pay-category').value = category;
    document.getElementById('bill-pay-name').value = name;
    document.getElementById('bill-pay-modal-title').textContent = 'Pay ' + name;
    document.getElementById('bill-amount').value = '';
    openModal('bill-pay-modal');
}

// ==================== Zelle Connect ====================

async function connectZelle() {
    var contact = document.getElementById('zelle-contact').value;
    var agree = document.getElementById('zelle-agree').checked;

    if (!contact) {
        alert('Please enter your phone number or email');
        return;
    }

    if (!agree) {
        alert('You must agree to the terms');
        return;
    }

    var result = await apiCall('/api/payments/zelle/connect', 'POST', {
        phone_or_email: contact,
        agree_terms: true
    });

    if (result.ok) {
        alert('Zelle connected successfully!');
        closeModalById('zelle-connect-modal');
        location.reload();
    } else {
        alert('Connection failed: ' + (result.data.detail || 'Unknown error'));
    }
}

// ==================== CashApp Connect ====================

async function connectCashApp() {
    var cashtag = document.getElementById('cashapp-cashtag').value;
    var contact = document.getElementById('cashapp-contact').value;
    var agree = document.getElementById('cashapp-agree').checked;

    if (!cashtag || !contact) {
        alert('Please fill in all fields');
        return;
    }

    if (!agree) {
        alert('You must agree to the terms');
        return;
    }

    var result = await apiCall('/api/payments/cashapp/connect', 'POST', {
        cashtag: cashtag,
        contact: contact,
        agree_terms: true
    });

    if (result.ok) {
        alert('CashApp connected successfully!');
        closeModalById('cashapp-connect-modal');
        location.reload();
    } else {
        alert('Connection failed: ' + (result.data.detail || 'Unknown error'));
    }
}

// ==================== Loan Request Modal ====================

function openLoanModal(loanType) {
    document.getElementById('loan-modal-title').textContent = 'Request ' + loanType;
    document.getElementById('loan-type-field').value = loanType;
    openModal('loan-request-modal');
}

async function submitLoanRequest() {
    var loanType = document.getElementById('loan-type-field').value;
    var purpose = document.getElementById('loan-purpose').value;
    var amount = parseFloat(document.getElementById('loan-amount').value);
    var term = parseInt(document.getElementById('loan-term').value);

    if (!amount || amount <= 0 || !term) {
        alert('Please fill in all required fields');
        return;
    }

    var endpoint = '/api/enroll/';
    var payload = {};

    if (loanType === 'Personal Loan') {
        endpoint += 'personal-loan';
        payload = { purpose: purpose, amount: amount, term_months: term };
    } else if (loanType === 'Auto Loan') {
        endpoint += 'auto-loan';
        payload = { vehicle_type: purpose, vehicle_value: amount, down_payment: 0, term_months: term };
    } else if (loanType === 'Mortgage') {
        endpoint += 'mortgage';
        payload = { type: purpose, property_type: 'single_family', loan_amount: amount, property_value: amount, down_payment: 0 };
    } else if (loanType === 'HELOC') {
        endpoint += 'heloc';
        payload = { property_value: amount, existing_mortgage: false, credit_limit_requested: amount };
    }

    var result = await apiCall(endpoint, 'POST', payload);

    if (result.ok) {
        alert('Loan application submitted! Application ID: ' + result.data.application_id);
        closeModalById('loan-request-modal');
        location.reload();
    } else {
        alert('Application failed: ' + (result.data.detail || 'Unknown error'));
    }
}

// ==================== Transactions Modal ====================

window.openTransactionsModal = function() {
    var modal = document.getElementById('-truisttransactions-modal');
    var iframe = document.getElementById('-truisttransactions-iframe');
    if (!modal || !iframe) return;

    // Close dropdown
    var dropdown = document.getElementById('-truistuserDropdown');
    if (dropdown) dropdown.classList.remove('active');

    modal.style.display = 'flex';
    document.body.style.overflow = 'hidden';
    iframe.src = '/dashboard/transactions';
};

window.closeTransactionsModal = function() {
    var modal = document.getElementById('-truisttransactions-modal');
    var iframe = document.getElementById('-truisttransactions-iframe');
    if (modal) {
        modal.style.display = 'none';
        document.body.style.overflow = '';
    }
    if (iframe) iframe.src = '';
};

// Close modal on backdrop click
document.addEventListener('click', function(e) {
    if (e.target.id === '-truisttransactions-modal') {
        closeTransactionsModal();
    }
});

// Close modal on Escape key
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        closeTransactionsModal();
    }
});