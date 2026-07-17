var AdminSPA = {
    currentView: null,
    views: {
        'admin': { api: '/api/admin/stats', render: 'renderDashboard' },
        'admin-clients': { api: '/api/admin/users?limit=50', render: 'renderClients' },
        'admin-credit': { api: null, render: 'renderCreditForm' },
        'admin-debit': { api: null, render: 'renderDebitForm' },
        'admin-client-transfers': { api: '/api/admin/transfers/client', render: 'renderClientTransfers' },
        'admin-admin-transfers': { api: '/api/admin/transfers/admin', render: 'renderAdminTransfers' },
        'admin-modify-balance': { api: null, render: 'renderModifyBalanceForm' },
        'admin-notifications': { api: '/api/admin/notifications', render: 'renderNotifications' }
    },
    urlMap: {
        '/admin': 'admin',
        '/admin/clients': 'admin-clients',
        '/admin/credit': 'admin-credit',
        '/admin/debit': 'admin-debit',
        '/admin/client-transfers': 'admin-client-transfers',
        '/admin/admin-transfers': 'admin-admin-transfers',
        '/admin/modify-balance': 'admin-modify-balance',
        '/admin/notifications': 'admin-notifications'
    },
    urlReverseMap: {},

    init: function() {
        var self = this;
        Object.keys(this.urlMap).forEach(function(url) {
            self.urlReverseMap[url] = self.urlMap[url];
        });

        var sidebar = document.getElementById('-truistsidebar');
        if (sidebar) {
            sidebar.addEventListener('click', function(e) {
                var link = e.target.closest('a[href]');
                if (!link) return;
                var href = link.getAttribute('href');
                if (href === '/admin/clients/add' || href.match(/^\/admin\/clients\/[^/]+$/)) return;
                var view = self.urlMap[href];
                if (view) {
                    e.preventDefault();
                    self.navigateTo(view, href, true);
                }
            });
        }

        window.addEventListener('popstate', function(e) {
            if (e.state && e.state.view) {
                self.navigateTo(e.state.view, null, false);
            } else {
                var path = window.location.pathname;
                var view = self.urlMap[path];
                if (view) self.navigateTo(view, null, false);
            }
        });

        var path = window.location.pathname;
        var view = this.urlMap[path] || 'admin';
        if (!history.state || !history.state.view) {
            window.history.replaceState({ view: view }, '', path);
        }
        this.navigateTo(view, null, false);
    },

    navigateTo: function(view, url, pushState) {
        var self = this;
        this.currentView = view;
        if (pushState && url) {
            window.history.pushState({ view: view }, '', url);
        }
        this.updateActiveState(view);
        var content = document.getElementById('-truistadmin-content');
        if (!content) return;
        var config = this.views[view];
        if (!config) { this.showError('Unknown view: ' + view); return; }
        this.showSkeleton(view);
        if (config.api) {
            this.fetchAndRender(config.api, this[config.render], view);
        } else {
            content.innerHTML = this[config.render]();
        }
    },

    showSkeleton: function(view) {
        var content = document.getElementById('-truistadmin-content');
        if (!content) return;
        if (view === 'admin') content.innerHTML = this.skeletonDashboard();
        else if (view === 'admin-clients') content.innerHTML = this.skeletonTable(['Name', 'Email', 'Password', '2FA', 'Balances', 'Actions']);
        else if (view === 'admin-credit' || view === 'admin-debit') content.innerHTML = this.skeletonForm(['to_account_id', 'from_account_id', 'amount', 'category', 'description', 'merchant_name', 'reference_number']);
        else if (view === 'admin-client-transfers' || view === 'admin-admin-transfers') content.innerHTML = this.skeletonTransferTable();
        else if (view === 'admin-modify-balance') content.innerHTML = this.skeletonForm(['account_id', 'new_balance', 'reason', 'reference_number', 'category', 'merchant_name']);
        else if (view === 'admin-notifications') content.innerHTML = this.skeletonNotifications();
        else content.innerHTML = this.skeletonTable(['Col1', 'Col2', 'Col3']);
    },

    fetchAndRender: function(apiUrl, renderFn, view) {
        var self = this;
        var controller = new AbortController();
        var timeout = setTimeout(function() { controller.abort(); }, 10000);
        fetch(apiUrl, { signal: controller.signal })
            .then(function(response) {
                clearTimeout(timeout);
                if (response.status === 401) { self.showError('Session expired. Please log in again.'); return null; }
                if (response.status === 403) { self.showError('Access denied. Admin privileges required.'); return null; }
                if (!response.ok) throw new Error('HTTP ' + response.status);
                return response.json();
            })
            .then(function(data) {
                if (data) {
                    var content = document.getElementById('-truistadmin-content');
                    if (content && self.currentView === view) content.innerHTML = renderFn.call(self, data);
                }
            })
            .catch(function(err) {
                if (err.name === 'AbortError') self.showError('Request timed out. Please try again.');
                else self.showError('Failed to load data: ' + err.message);
            });
    },

    showError: function(message) {
        var content = document.getElementById('-truistadmin-content');
        if (!content) return;
        content.innerHTML = '<div class="-truistadmin-error"><svg viewBox="0 0 24 24" width="48" height="48"><circle cx="12" cy="12" r="10" fill="none" stroke="#dc2626" stroke-width="2"/><path d="M15 9l-6 6M9 9l6 6" fill="none" stroke="#dc2626" stroke-width="2"/></svg><h2>Error</h2><p>' + escapeHtml(message) + '</p><button class="-truistbtn primary" onclick="AdminSPA.navigateTo(AdminSPA.currentView, null, false)">Retry</button></div>';
    },

    updateActiveState: function(view) {
        var self = this;
        document.querySelectorAll('.-truistcategory-link').forEach(function(el) {
            el.classList.remove('active');
        });
        document.querySelectorAll('.-truistnav-category').forEach(function(el) {
            el.classList.remove('active');
        });
        var matching = document.querySelector('.-truistcategory-link[href]');
        if (matching) {
            var href = matching.getAttribute('href');
            if (self.urlMap[href] === view) matching.classList.add('active');
        }
        document.querySelectorAll('.-truistcategory-link').forEach(function(el) {
            var href = el.getAttribute('href');
            if (self.urlMap[href] === view) el.classList.add('active');
        });
        document.querySelectorAll('.-truistnav-category').forEach(function(cat) {
            var link = cat.querySelector('.-truistcategory-link');
            if (link) {
                var href = link.getAttribute('href');
                if (self.urlMap[href] === view) cat.classList.add('active');
            }
        });
    },

    skeletonDashboard: function() {
        var html = '<section class="-truistwelcome-banner"><div class="-truistwelcome-text"><h1>Admin Dashboard</h1><p>System overview and management</p></div></section>';
        html += '<section class="-truist-skeleton-stats-grid">';
        for (var i = 0; i < 4; i++) html += '<div class="-truist-skeleton-stat-card -truistskeleton-loader"><div class="-truist-skeleton-icon -truistskeleton-loader"></div><div style="flex:1;display:flex;flex-direction:column;gap:8px;"><div class="-truist-skeleton-text lg -truistskeleton-loader"></div><div class="-truist-skeleton-text sm -truistskeleton-loader"></div></div></div>';
        html += '</section>';
        html += '<section><h2 style="font-size:20px;font-weight:600;color:var(--text-dark);margin-bottom:16px;">Quick Actions</h2><div class="-truist-skeleton-quick-grid">';
        for (var j = 0; j < 7; j++) html += '<div class="-truist-skeleton-quick-link -truistskeleton-loader"><div class="-truist-skeleton-quick-icon -truistskeleton-loader"></div><div class="-truist-skeleton-quick-text"><div class="-truist-skeleton-text md -truistskeleton-loader"></div><div class="-truist-skeleton-text full -truistskeleton-loader"></div></div></div>';
        html += '</div></section>';
        html += '<section class="-truistadditional-stats"><div class="-truiststat-row">';
        for (var k = 0; k < 3; k++) html += '<div class="-truiststat-item -truistskeleton-loader" style="height:44px;"></div>';
        html += '</div></section>';
        return html;
    },

    skeletonTable: function(columns) {
        var html = '<section class="-truistpage-header"><div class="-truistheader-text"><h1>Loading...</h1><p>Please wait</p></div></section>';
        html += '<section class="-truisttable-section -truistskeleton-loader"><table class="-truistdata-table"><thead><tr>';
        columns.forEach(function(col) { html += '<th>' + col + '</th>'; });
        html += '</tr></thead><tbody>';
        for (var i = 0; i < 5; i++) {
            html += '<tr>';
            columns.forEach(function() { html += '<td><div class="-truist-skeleton-text full -truistskeleton-loader" style="height:16px;"></div></td>'; });
            html += '</tr>';
        }
        html += '</tbody></table></section>';
        return html;
    },

    skeletonTransferTable: function() {
        var cols = ['Transfer ID', 'User', 'From Account', 'To Account', 'Amount', 'Status', 'Date', 'Actions'];
        return this.skeletonTable(cols);
    },

    skeletonForm: function(fields) {
        var html = '<section class="-truistpage-header"><div class="-truistheader-text"><h1>Loading...</h1><p>Please wait</p></div></section>';
        html += '<section class="-truisttable-section"><div class="-truistform-section -truistskeleton-loader">';
        html += '<div class="-truist-skeleton-form-title -truistskeleton-loader"></div>';
        var half = ['to_account_id', 'from_account_id', 'amount', 'category', 'merchant_name', 'reference_number'];
        for (var i = 0; i < fields.length; i++) {
            if (half.indexOf(fields[i]) >= 0 && fields[i] === half[0] || fields[i] === half[1]) {
                if (fields[i] === half[0]) html += '<div class="-truist-skeleton-form-row">';
                html += '<div class="-truist-skeleton-field"><div class="-truist-skeleton-label -truistskeleton-loader"></div><div class="-truist-skeleton-input -truistskeleton-loader"></div></div>';
                if (fields[i] === half[1]) html += '</div>';
            } else if (fields[i] === 'amount' || fields[i] === 'category') {
                if (fields[i] === 'amount') html += '<div class="-truist-skeleton-form-row">';
                html += '<div class="-truist-skeleton-field"><div class="-truist-skeleton-label -truistskeleton-loader"></div><div class="-truist-skeleton-input -truistskeleton-loader"></div></div>';
                if (fields[i] === 'category') html += '</div>';
            } else if (fields[i] === 'description') {
                html += '<div class="-truist-skeleton-field"><div class="-truist-skeleton-label -truistskeleton-loader"></div><div class="-truist-skeleton-textarea -truistskeleton-loader"></div></div>';
            } else {
                html += '<div class="-truist-skeleton-field"><div class="-truist-skeleton-label -truistskeleton-loader"></div><div class="-truist-skeleton-input -truistskeleton-loader"></div></div>';
            }
        }
        html += '<div class="-truist-skeleton-form-actions"><div class="-truist-skeleton-btn -truistskeleton-loader"></div><div class="-truist-skeleton-btn -truistskeleton-loader"></div></div>';
        html += '</div></section>';
        return html;
    },

    skeletonNotifications: function() {
        var html = '<section class="-truistpage-header"><div class="-truistheader-text"><h1>Notifications</h1><p>Loading...</p></div></section>';
        html += '<section class="-truist-skeleton-stats-grid">';
        for (var i = 0; i < 3; i++) html += '<div class="-truist-skeleton-stat-card -truistskeleton-loader"><div class="-truist-skeleton-icon -truistskeleton-loader"></div><div style="flex:1;display:flex;flex-direction:column;gap:8px;"><div class="-truist-skeleton-text lg -truistskeleton-loader"></div><div class="-truist-skeleton-text sm -truistskeleton-loader"></div></div></div>';
        html += '</section>';
        html += '<section class="-truisttable-section"><div style="padding:20px;">';
        for (var j = 0; j < 4; j++) html += '<div class="-truist-skeleton-card -truistskeleton-loader"><div class="-truist-skeleton-card-icon -truistskeleton-loader"></div><div class="-truist-skeleton-card-body"><div class="-truist-skeleton-text md -truistskeleton-loader"></div><div class="-truist-skeleton-text full -truistskeleton-loader"></div><div class="-truist-skeleton-text sm -truistskeleton-loader"></div></div></div>';
        html += '</div></section>';
        return html;
    },

    renderDashboard: function(data) {
        var stats = data.stats || {};
        var users = stats.users || {};
        var accounts = stats.accounts || {};
        var transactions = stats.transactions || {};
        var applications = stats.applications || {};
        var totalBalance = data.total_balance || 0;
        var html = '<section class="-truistwelcome-banner"><div class="-truistwelcome-text"><h1>Admin Dashboard</h1><p>System overview and management</p></div></section>';
        html += '<section class="-truiststats-grid">';
        html += '<div class="-truiststat-card"><div class="-truiststat-icon users-icon"><svg viewBox="0 0 24 24" width="24" height="24"><circle cx="12" cy="8" r="4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M4 20c0-4 4-6 8-6s8 2 8 6" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truiststat-content"><div class="-truiststat-value">' + (users.total || 0) + '</div><div class="-truiststat-label">Total Users</div></div></div>';
        html += '<div class="-truiststat-card"><div class="-truiststat-icon active-icon"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" fill="none" stroke="currentColor" stroke-width="2"/><path d="M22 4L12 14.01l-3-3" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truiststat-content"><div class="-truiststat-value">' + (users.active || 0) + '</div><div class="-truiststat-label">Active Users</div></div></div>';
        html += '<div class="-truiststat-card"><div class="-truiststat-icon accounts-icon"><svg viewBox="0 0 24 24" width="24" height="24"><rect x="3" y="5" width="18" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 10h18" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truiststat-content"><div class="-truiststat-value">' + (accounts.total || 0) + '</div><div class="-truiststat-label">Total Accounts</div></div></div>';
        html += '<div class="-truiststat-card"><div class="-truiststat-icon balance-icon"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truiststat-content"><div class="-truiststat-value">$' + parseFloat(totalBalance).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 }) + '</div><div class="-truiststat-label">Total Balance</div></div></div>';
        html += '</section>';
        html += '<section class="-truistquick-links-section"><h2>Quick Actions</h2><div class="-truistquick-links-grid">';
        html += '<a href="/admin/clients" class="-truistquick-link-card" data-view="admin-clients"><div class="-truistlink-icon"><svg viewBox="0 0 24 24" width="32" height="32"><circle cx="12" cy="8" r="4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M4 20c0-4 4-6 8-6s8 2 8 6" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truistlink-text"><h3>Clients</h3><p>View, create, edit, or manage client accounts</p></div></a>';
        html += '<a href="/admin/credit" class="-truistquick-link-card" data-view="admin-credit"><div class="-truistlink-icon"><svg viewBox="0 0 24 24" width="32" height="32"><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truistlink-text"><h3>Credit Account</h3><p>Wire transfer funds to a client account</p></div></a>';
        html += '<a href="/admin/debit" class="-truistquick-link-card" data-view="admin-debit"><div class="-truistlink-icon"><svg viewBox="0 0 24 24" width="32" height="32"><path d="M12 22V2M7 7l5-5 5 5" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truistlink-text"><h3>Debit Account</h3><p>Wire transfer funds from a client account</p></div></a>';
        html += '<a href="/admin/client-transfers" class="-truistquick-link-card" data-view="admin-client-transfers"><div class="-truistlink-icon"><svg viewBox="0 0 24 24" width="32" height="32"><path d="M17 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 11V9a4 4 0 0 1 4-4h14" fill="none" stroke="currentColor" stroke-width="2"/><path d="M7 23l-4-4 4-4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M21 13v2a4 4 0 0 1-4 4H3" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truistlink-text"><h3>Client Transfers</h3><p>View and manage user-initiated wire transfers</p></div></a>';
        html += '<a href="/admin/admin-transfers" class="-truistquick-link-card" data-view="admin-admin-transfers"><div class="-truistlink-icon"><svg viewBox="0 0 24 24" width="32" height="32"><rect x="2" y="4" width="20" height="16" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M2 10h20" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truistlink-text"><h3>Admin Transfers</h3><p>View and manage admin-initiated wire transfers</p></div></a>';
        html += '<a href="/admin/modify-balance" class="-truistquick-link-card" data-view="admin-modify-balance"><div class="-truistlink-icon"><svg viewBox="0 0 24 24" width="32" height="32"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 6v12M8 10h8M8 14h8" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truistlink-text"><h3>Modify Balance</h3><p>Directly modify account balance figures</p></div></a>';
        html += '<a href="/admin/notifications" class="-truistquick-link-card" data-view="admin-notifications"><div class="-truistlink-icon"><svg viewBox="0 0 24 24" width="32" height="32"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M13.73 21a2 2 0 0 1-3.46 0" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truistlink-text"><h3>Notifications</h3><p>Send notifications to users or broadcast to all</p></div></a>';
        html += '</div></section>';
        html += '<section class="-truistadditional-stats"><div class="-truiststat-row">';
        html += '<div class="-truiststat-item"><span class="-truiststat-item-label">Total Transactions:</span><span class="-truiststat-item-value">' + (transactions.total || 0) + '</span></div>';
        html += '<div class="-truiststat-item"><span class="-truiststat-item-label">Transactions (Last 7 Days):</span><span class="-truiststat-item-value">' + (transactions.recent_7_days || 0) + '</span></div>';
        html += '<div class="-truiststat-item"><span class="-truiststat-item-label">Pending Applications:</span><span class="-truiststat-item-value">' + (applications.pending || 0) + '</span></div>';
        html += '</div></section>';
        return html;
    },

    renderClients: function(data) {
        var users = data.users || [];
        var search = data.search_query || '';
        var page = data.page || 1;
        var totalPages = data.total_pages || 1;
        var total = data.total || 0;
        var limit = data.limit || 50;
        var self = this;
        var html = '<section class="-truistpage-header"><div class="-truistheader-text"><h1>Client Management</h1><p>View and manage all clients</p></div><div class="-truistheader-actions"><a href="/admin/clients/add" class="-truistbtn primary"><svg viewBox="0 0 24 24" width="18" height="18"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="2"/></svg>Add Client</a></div></section>';
        html += '<section class="-truistfilters-section"><form class="-truistsearch-form" onsubmit="event.preventDefault();var q=document.getElementById(-truistadmin-search-input).value;AdminSPA.navigateTo(\'admin-clients\',\'/admin/clients?q=\'+encodeURIComponent(q),true);"><div class="-truistsearch-input-group"><svg viewBox="0 0 24 24" width="20" height="20"><circle cx="11" cy="11" r="8" fill="none" stroke="currentColor" stroke-width="2"/><path d="M21 21l-4.35-4.35" fill="none" stroke="currentColor" stroke-width="2"/></svg><input type="text" id="-truistadmin-search-input" placeholder="Search by name or email..." value="' + escapeHtml(search) + '"></div><button type="submit" class="-truistbtn secondary">Search</button></form></section>';
        html += '<section class="-truisttable-section"><div class="-truisttable-wrapper"><table class="-truistdata-table -truistclients-table"><thead><tr><th class="-truistcol-name">Name</th><th class="-truistcol-email">Email</th><th class="-truistcol-password">Password</th><th class="-truistcol-2fa">2FA / OTP</th><th class="-truistcol-balances">Balances</th><th class="-truistcol-actions">Actions</th></tr></thead><tbody>';
        if (users.length === 0) {
            html += '<tr><td colspan="6" class="-truistempty-row">No clients found</td></tr>';
        }
        users.forEach(function(user) {
            var rowClass = '-truistclient-row';
            if (!user.is_active) rowClass += ' -truistrow-inactive';
            if (user.is_restricted) rowClass += ' -truistrow-restricted';
            var avatarBg = user.role === 'admin' ? 'var(--primary-dark)' : 'var(--primary)';
            var firstName = user.first_name || '';
            var lastName = user.last_name || '';
            var initials = (firstName[0] || '') + (lastName[0] || '');
            var fullName = escapeHtml(firstName + ' ' + lastName);
            html += '<tr class="' + rowClass + '">';
            html += '<td class="-truistcell-name"><div class="-truistclient-identity"><div class="-truistclient-avatar" style="background:' + avatarBg + '">' + escapeHtml(initials) + '</div><div class="-truistclient-info"><span class="-truistclient-fullname">' + fullName + '</span><span class="-truistclient-meta"><span class="-truistbadge tiny ' + (user.role === 'admin' ? 'badge-admin' : 'badge-user') + '">' + escapeHtml(user.role || 'user') + '</span><span class="-truistclient-id">' + escapeHtml((user.id || '').substring(0, 8)) + '...</span></span></div></div></td>';
            html += '<td class="-truistcell-email"><span class="-truistemail-text">' + escapeHtml(user.email || '') + '</span>';
            if (user.phone) html += '<span class="-truistphone-text">' + escapeHtml(user.phone) + '</span>';
            html += '</td>';
            html += '<td class="-truistcell-password">';
            if (user.password_set) html += '<span class="-truiststatus-chip -truistset"><svg viewBox="0 0 24 24" width="14" height="14"><path d="M20 6L9 17l-5-5" fill="none" stroke="currentColor" stroke-width="2"/></svg> Set</span>';
            else html += '<span class="-truiststatus-chip -truistunset"><svg viewBox="0 0 24 24" width="14" height="14"><path d="M18 6L6 18M6 6l12 12" fill="none" stroke="currentColor" stroke-width="2"/></svg> Not Set</span>';
            html += '</td>';
            html += '<td class="-truistcell-2fa">';
            if (user.two_fa_enabled) {
                html += '<span class="-truiststatus-chip -truistenabled"><svg viewBox="0 0 24 24" width="14" height="14"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" fill="none" stroke="currentColor" stroke-width="2"/></svg> Enabled</span>';
                if (user.two_fa_last_otp) html += '<span class="-truistotp-code">OTP: ' + escapeHtml(user.two_fa_last_otp) + '</span>';
            } else {
                html += '<span class="-truiststatus-chip -truisdisabled"><svg viewBox="0 0 24 24" width="14" height="14"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" fill="none" stroke="currentColor" stroke-width="2"/></svg> Disabled</span>';
            }
            html += '</td>';
            html += '<td class="-truistcell-balances">';
            if (user.accounts && user.accounts.length > 0) {
                html += '<div class="-truistbalances-list">';
                user.accounts.forEach(function(acc) {
                    html += '<div class="-truistbalance-item"><span class="-truistbalance-type">' + escapeHtml((acc.type || '').charAt(0).toUpperCase() + (acc.type || '').slice(1)) + '</span><span class="-truistbalance-amount">$' + parseFloat(acc.balance || 0).toFixed(2) + '</span></div>';
                });
                html += '<div class="-truistbalance-total"><span>Total</span><span class="-truistbalance-total-amount">$' + parseFloat(user.total_balance || 0).toFixed(2) + '</span></div></div>';
            } else {
                html += '<span class="-truistno-accounts">No accounts</span>';
            }
            html += '</td>';
            html += '<td class="-truistcell-actions"><div class="-truistactions-group">';
            html += '<a href="/admin/clients/' + escapeHtml(user.id) + '" class="-truistaction-btn -truistview" title="View Full Details"><svg viewBox="0 0 24 24" width="16" height="16"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="2"/></svg><span>Details</span></a>';
            html += '<button class="-truistaction-btn -truistedit" title="Edit Client" onclick="alert(\'Edit client: ' + escapeHtml(user.id) + '\')"><svg viewBox="0 0 24 24" width="16" height="16"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z" fill="none" stroke="currentColor" stroke-width="2"/></svg><span>Edit</span></button>';
            html += '<button class="-truistaction-btn -truistrestrict" title="' + (user.is_restricted ? 'Unrestrict' : 'Restrict') + ' Activity" onclick="AdminSPA.toggleRestrict(\'' + escapeHtml(user.id) + '\', ' + (user.is_restricted ? 'true' : 'false') + ')"><svg viewBox="0 0 24 24" width="16" height="16"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><path d="M4.93 4.93l14.14 14.14" fill="none" stroke="currentColor" stroke-width="2"/></svg><span>' + (user.is_restricted ? 'Unrestrict' : 'Restrict') + '</span></button>';
            html += '<button class="-truistaction-btn ' + (user.is_active ? '-truistdeactivate' : '-truistactivate') + '" title="' + (user.is_active ? 'Deactivate' : 'Activate') + ' Login" onclick="AdminSPA.toggleLogin(\'' + escapeHtml(user.id) + '\', ' + (user.is_active ? 'true' : 'false') + ')">';
            if (user.is_active) html += '<svg viewBox="0 0 24 24" width="16" height="16"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" fill="none" stroke="currentColor" stroke-width="2"/><polyline points="16 17 21 12 16 7" fill="none" stroke="currentColor" stroke-width="2"/><line x1="21" y1="12" x2="9" y2="12" fill="none" stroke="currentColor" stroke-width="2"/></svg><span>Deactivate</span>';
            else html += '<svg viewBox="0 0 24 24" width="16" height="16"><path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4" fill="none" stroke="currentColor" stroke-width="2"/><polyline points="10 17 15 12 10 7" fill="none" stroke="currentColor" stroke-width="2"/><line x1="15" y1="12" x2="3" y2="12" fill="none" stroke="currentColor" stroke-width="2"/></svg><span>Activate</span>';
            html += '</button>';
            html += '<button class="-truistaction-btn -truistdelete" title="Delete Client" onclick="AdminSPA.confirmDeleteUser(\'' + escapeHtml(user.id) + '\', \'' + escapeHtml(firstName + ' ' + lastName) + '\')"><svg viewBox="0 0 24 24" width="16" height="16"><polyline points="3 6 5 6 21 6" fill="none" stroke="currentColor" stroke-width="2"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" fill="none" stroke="currentColor" stroke-width="2"/></svg><span>Delete</span></button>';
            html += '</div></td></tr>';
        });
        html += '</tbody></table></div></section>';
        html += '<div id="-truistdelete-modal" class="-truistmodal" style="display:none;"><div class="-truistmodal-content"><span class="-truistclose" onclick="AdminSPA.closeDeleteModal()">&times;</span><h2>Delete Client</h2><p>Are you sure you want to delete <strong id="-truistdelete-client-name"></strong>?</p><p class="-truistwarning-text">This will deactivate their account and invalidate all sessions.</p><div class="-truistmodal-actions"><button class="-truistbtn secondary" onclick="AdminSPA.closeDeleteModal()">Cancel</button><button class="-truistbtn danger" id="-truistconfirm-delete-btn" onclick="AdminSPA.executeDeleteUser()">Delete Client</button></div></div></div>';
        if (totalPages > 1) {
            var start = ((page - 1) * limit) + 1;
            var end = Math.min(page * limit, total);
            html += '<section class="-truistpagination-section"><div class="-truistpagination-info">Showing ' + start + ' to ' + end + ' of ' + total + ' clients</div><div class="-truistpagination-controls">';
            if (page > 1) html += '<button class="-truistbtn small" onclick="AdminSPA.navigateTo(\'admin-clients\',\'/admin/clients?page=' + (page - 1) + '\',true)">Previous</button>';
            html += '<span class="-truistpage-indicator">Page ' + page + ' of ' + totalPages + '</span>';
            if (page < totalPages) html += '<button class="-truistbtn small" onclick="AdminSPA.navigateTo(\'admin-clients\',\'/admin/clients?page=' + (page + 1) + '\',true)">Next</button>';
            html += '</div></section>';
        }
        return html;
    },

    renderCreditForm: function() {
        var html = '<section class="-truistpage-header"><div class="-truistheader-text"><h1>Credit Account</h1><p>Wire transfer funds into a client account</p></div><div class="-truistheader-actions"><a href="/admin" class="-truistbtn secondary">Back to Dashboard</a></div></section>';
        html += '<section class="-truisttable-section"><form id="-truistcredit-form" class="-truistform-section"><h2>Wire Transfer — Credit</h2>';
        html += '<div class="-truistform-row"><div class="-truistform-group"><label for="to_account_id">Target Account Number <span class="-truistrequired">*</span></label><input type="text" id="-truistto_account_id" name="to_account_id" required placeholder="e.g. RAD97923404"><span class="-truistfield-hint">The account number to credit</span></div>';
        html += '<div class="-truistform-group"><label for="from_account_id">Source Account</label><input type="text" id="-truistfrom_account_id" name="from_account_id" value="ADMIN-TREASURY" placeholder="e.g. ADMIN-TREASURY"><span class="-truistfield-hint">Where funds originate from</span></div></div>';
        html += '<div class="-truistform-row"><div class="-truistform-group"><label for="amount">Amount <span class="-truistrequired">*</span></label><div class="-truistinput-prefix"><span class="-truistprefix">$</span><input type="number" id="-truistamount" name="amount" step="0.01" min="0.01" required placeholder="0.00"></div></div>';
        html += '<div class="-truistform-group"><label for="category">Category <span class="-truistrequired">*</span></label><select id="-truistcategory" name="category" required><option value="transfer" selected>Transfer</option><option value="income">Income</option><option value="shopping">Shopping</option><option value="groceries">Groceries</option><option value="entertainment">Entertainment</option><option value="dining">Dining</option><option value="travel">Travel</option><option value="bills">Bills</option><option value="other">Other</option></select></div></div>';
        html += '<div class="-truistform-group"><label for="description">Description <span class="-truistrequired">*</span></label><textarea id="-truistdescription" name="description" rows="2" required placeholder="e.g. Initial account funding, promotional bonus, etc."></textarea></div>';
        html += '<div class="-truistform-row"><div class="-truistform-group"><label for="merchant_name">Merchant / Payee Name</label><input type="text" id="-truistmerchant_name" name="merchant_name" placeholder="e.g. Admin Transfer"><span class="-truistfield-hint">Displayed in transaction history</span></div>';
        html += '<div class="-truistform-group"><label for="reference_number">Reference Number</label><input type="text" id="-truistreference_number" name="reference_number" placeholder="e.g. INV-2024-001"><span class="-truistfield-hint">Optional tracking reference</span></div></div>';
        html += '<div id="-truistform-message" class="-truistform-message" style="display: none;"></div>';
        html += '<div class="-truistform-actions"><a href="/admin" class="-truistbtn secondary">Cancel</a><button type="submit" class="-truistbtn primary"><svg viewBox="0 0 24 24" width="18" height="18"><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" fill="none" stroke="currentColor" stroke-width="2"/></svg>Credit Account</button></div></form></section>';
        setTimeout(function() {
            var form = document.getElementById('-truistcredit-form');
            if (form) {
                form.addEventListener('submit', function(e) {
                    e.preventDefault();
                    var formData = new FormData(form);
                    var data = {};
                    formData.forEach(function(v, k) { data[k] = v; });
                    var messageEl = document.getElementById('-truistform-message');
                    fetch('/api/admin/transfers/credit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
                        .then(function(r) { return r.json(); })
                        .then(function(result) {
                            if (result.transfer_id) {
                                messageEl.style.display = 'block';
                                messageEl.className = '-truistform-message success';
                                messageEl.innerHTML = '<strong>Success!</strong> Account credited. Transfer ID: ' + result.transfer_id + ' | New Balance: $' + parseFloat(result.new_balance).toFixed(2);
                            } else {
                                messageEl.style.display = 'block';
                                messageEl.className = '-truistform-message error';
                                messageEl.textContent = result.detail || 'Failed to credit account.';
                            }
                        })
                        .catch(function() {
                            messageEl.style.display = 'block';
                            messageEl.className = '-truistform-message error';
                            messageEl.textContent = 'An error occurred. Please try again.';
                        });
                });
            }
        }, 0);
        return html;
    },

    renderDebitForm: function() {
        var html = '<section class="-truistpage-header"><div class="-truistheader-text"><h1>Debit Account</h1><p>Wire transfer funds out of a client account</p></div><div class="-truistheader-actions"><a href="/admin" class="-truistbtn secondary">Back to Dashboard</a></div></section>';
        html += '<section class="-truisttable-section"><form id="-truistdebit-form" class="-truistform-section"><h2>Wire Transfer — Debit</h2>';
        html += '<div class="-truistform-row"><div class="-truistform-group"><label for="to_account_id">Source Account Number <span class="-truistrequired">*</span></label><input type="text" id="-truistto_account_id" name="to_account_id" required placeholder="e.g. RAD97923404"><span class="-truistfield-hint">The account number to debit from</span></div>';
        html += '<div class="-truistform-group"><label for="from_account_id">Destination Account</label><input type="text" id="-truistfrom_account_id" name="from_account_id" value="ADMIN-TREASURY" placeholder="e.g. ADMIN-TREASURY"><span class="-truistfield-hint">Where funds are sent to</span></div></div>';
        html += '<div class="-truistform-row"><div class="-truistform-group"><label for="amount">Amount <span class="-truistrequired">*</span></label><div class="-truistinput-prefix"><span class="-truistprefix">$</span><input type="number" id="-truistamount" name="amount" step="0.01" min="0.01" required placeholder="0.00"></div></div>';
        html += '<div class="-truistform-group"><label for="category">Category <span class="-truistrequired">*</span></label><select id="-truistcategory" name="category" required><option value="transfer" selected>Transfer</option><option value="shopping">Shopping</option><option value="groceries">Groceries</option><option value="entertainment">Entertainment</option><option value="dining">Dining</option><option value="travel">Travel</option><option value="bills">Bills</option><option value="other">Other</option></select></div></div>';
        html += '<div class="-truistform-group"><label for="description">Description <span class="-truistrequired">*</span></label><textarea id="-truistdescription" name="description" rows="2" required placeholder="e.g. Wire transfer out, account correction, etc."></textarea></div>';
        html += '<div class="-truistform-row"><div class="-truistform-group"><label for="merchant_name">Merchant / Payee Name</label><input type="text" id="-truistmerchant_name" name="merchant_name" placeholder="e.g. Admin Transfer"><span class="-truistfield-hint">Displayed in transaction history</span></div>';
        html += '<div class="-truistform-group"><label for="reference_number">Reference Number</label><input type="text" id="-truistreference_number" name="reference_number" placeholder="e.g. INV-2024-001"><span class="-truistfield-hint">Optional tracking reference</span></div></div>';
        html += '<div id="-truistform-message" class="-truistform-message" style="display: none;"></div>';
        html += '<div class="-truistform-actions"><a href="/admin" class="-truistbtn secondary">Cancel</a><button type="submit" class="-truistbtn danger"><svg viewBox="0 0 24 24" width="18" height="18"><path d="M12 22V2M7 7l5-5 5 5" fill="none" stroke="currentColor" stroke-width="2"/></svg>Debit Account</button></div></form></section>';
        setTimeout(function() {
            var form = document.getElementById('-truistdebit-form');
            if (form) {
                form.addEventListener('submit', function(e) {
                    e.preventDefault();
                    var formData = new FormData(form);
                    var data = {};
                    formData.forEach(function(v, k) { data[k] = v; });
                    var messageEl = document.getElementById('-truistform-message');
                    fetch('/api/admin/transfers/debit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
                        .then(function(r) { return r.json(); })
                        .then(function(result) {
                            if (result.transfer_id) {
                                messageEl.style.display = 'block';
                                messageEl.className = '-truistform-message success';
                                messageEl.innerHTML = '<strong>Success!</strong> Account debited. Transfer ID: ' + result.transfer_id + ' | New Balance: $' + parseFloat(result.new_balance).toFixed(2);
                            } else {
                                messageEl.style.display = 'block';
                                messageEl.className = '-truistform-message error';
                                messageEl.textContent = result.detail || 'Failed to debit account.';
                            }
                        })
                        .catch(function() {
                            messageEl.style.display = 'block';
                            messageEl.className = '-truistform-message error';
                            messageEl.textContent = 'An error occurred. Please try again.';
                        });
                });
            }
        }, 0);
        return html;
    },

    renderClientTransfers: function(data) {
        var transfers = data.transfers || [];
        var page = data.page || 1;
        var totalPages = data.total_pages || 1;
        var total = data.total || 0;
        var html = '<section class="-truistpage-header"><div class="-truistheader-text"><h1>Client Transfers</h1><p>Manage client transfer transactions</p></div></section>';
        html += '<section class="-truisttable-section"><table class="-truistdata-table"><thead><tr><th>Transfer ID</th><th>User</th><th>From Account</th><th>To Account</th><th>Amount</th><th>Type</th><th>Status</th><th>Date</th><th>Actions</th></tr></thead><tbody>';
        if (transfers.length === 0) {
            html += '<tr><td colspan="9" class="-truistempty-row">No transfers found</td></tr>';
        }
        transfers.forEach(function(t) {
            html += '<tr>';
            html += '<td class="-truistuser-id">' + escapeHtml((t.id || '').substring(0, 8)) + '...</td>';
            html += '<td class="-truistuser-name">' + escapeHtml(t.user_name || '') + '</td>';
            html += '<td>' + escapeHtml((t.from_account_id || '').substring(0, 8)) + '...</td>';
            html += '<td>' + escapeHtml((t.to_account_id || '').substring(0, 8)) + '...</td>';
            html += '<td class="-truistbalance-cell">$' + parseFloat(t.amount || 0).toFixed(2) + '</td>';
            html += '<td><span class="-truistbadge ' + (t.type === 'transfer' ? 'badge-transfer' : 'badge-credit') + '">' + escapeHtml(t.type || '') + '</span></td>';
            html += '<td><span class="-truistbadge ' + (t.status === 'completed' ? 'badge-completed' : 'badge-pending') + '">' + escapeHtml(t.status || '') + '</span></td>';
            html += '<td class="-truistdate-cell">' + escapeHtml((t.created_at || '').substring(0, 10)) + '</td>';
            html += '<td class="-truistactions-cell">';
            html += '<button class="-truistaction-btn-icon" onclick="AdminSPA.editTransfer(\'' + escapeHtml(t.id) + '\', ' + (t.amount || 0) + ', \'' + escapeHtml(t.description || '') + '\')" title="Edit Transfer"><svg viewBox="0 0 24 24" width="18" height="18"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>';
            html += '<button class="-truistaction-btn-icon danger" onclick="AdminSPA.deleteTransfer(\'' + escapeHtml(t.id) + '\')" title="Delete Transfer"><svg viewBox="0 0 24 24" width="18" height="18"><path d="M3 6h18M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>';
            html += '</td></tr>';
        });
        html += '</tbody></table></section>';
        html += '<div id="-truistedit-transfer-modal" class="-truistmodal" style="display:none;"><div class="-truistmodal-content"><span class="-truistclose" onclick="AdminSPA.closeEditModal()">&times;</span><h2>Edit Transfer</h2><form id="-truistedit-transfer-form"><input type="hidden" id="-truistedit_transfer_id" name="transfer_id"><div class="-truistform-group"><label for="edit_amount">Amount</label><input type="number" id="-truistedit_amount" name="amount" step="0.01" min="0.01" required></div><div class="-truistform-group"><label for="edit_description">Description</label><textarea id="-truistedit_description" name="description" rows="3"></textarea></div><div class="-truistform-actions"><button type="button" class="-truistbtn secondary" onclick="AdminSPA.closeEditModal()">Cancel</button><button type="submit" class="-truistbtn primary">Save Changes</button></div></form></div></div>';
        html += '<div id="-truistdelete-transfer-modal" class="-truistmodal" style="display:none;"><div class="-truistmodal-content"><span class="-truistclose" onclick="AdminSPA.closeDeleteTransferModal()">&times;</span><h2>Confirm Deletion</h2><p>Are you sure you want to delete this transfer? This action cannot be undone.</p><div class="-truistform-actions"><button type="button" class="-truistbtn secondary" onclick="AdminSPA.closeDeleteTransferModal()">Cancel</button><button type="button" class="-truistbtn primary" id="-truistconfirm-delete-transfer-btn" onclick="AdminSPA.executeDeleteTransfer()">Delete</button></div></div></div>';
        if (totalPages > 1) {
            var start = ((page - 1) * 10) + 1;
            var end = Math.min(page * 10, total);
            html += '<section class="-truistpagination-section"><div class="-truistpagination-info">Showing ' + start + ' to ' + end + ' of ' + total + ' transfers</div><div class="-truistpagination-controls">';
            if (page > 1) html += '<button class="-truistbtn small" onclick="AdminSPA.navigateTo(\'admin-client-transfers\',\'/admin/client-transfers?page=' + (page - 1) + '\',true)">Previous</button>';
            html += '<span class="-truistpage-indicator">Page ' + page + ' of ' + totalPages + '</span>';
            if (page < totalPages) html += '<button class="-truistbtn small" onclick="AdminSPA.navigateTo(\'admin-client-transfers\',\'/admin/client-transfers?page=' + (page + 1) + '\',true)">Next</button>';
            html += '</div></section>';
        }
        setTimeout(function() {
            var editForm = document.getElementById('-truistedit-transfer-form');
            if (editForm) {
                editForm.addEventListener('submit', function(e) {
                    e.preventDefault();
                    var formData = new FormData(editForm);
                    var payload = {};
                    formData.forEach(function(v, k) { payload[k] = v; });
                    var id = payload.transfer_id;
                    delete payload.transfer_id;
                    fetch('/api/admin/transfers/client/' + id, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
                        .then(function(r) { if (r.ok) AdminSPA.navigateTo('admin-client-transfers', null, false); else return r.json().then(function(d) { alert(d.detail || 'Failed to update transfer.'); }); })
                        .catch(function() { alert('An error occurred. Please try again.'); });
                    AdminSPA.closeEditModal();
                });
            }
        }, 0);
        return html;
    },

    renderAdminTransfers: function(data) {
        var transfers = data.transfers || [];
        var page = data.page || 1;
        var totalPages = data.total_pages || 1;
        var total = data.total || 0;
        var html = '<section class="-truistpage-header"><div class="-truistheader-text"><h1>Admin Transfers</h1><p>Manage all system transfers</p></div></section>';
        html += '<section class="-truisttable-section"><table class="-truistdata-table"><thead><tr><th>Transfer ID</th><th>User</th><th>From Account</th><th>To Account</th><th>Amount</th><th>Type</th><th>Status</th><th>Date</th><th>Actions</th></tr></thead><tbody>';
        if (transfers.length === 0) {
            html += '<tr><td colspan="9" class="-truistempty-row">No transfers found</td></tr>';
        }
        transfers.forEach(function(t) {
            html += '<tr>';
            html += '<td class="-truistuser-id">' + escapeHtml((t.id || '').substring(0, 8)) + '...</td>';
            html += '<td class="-truistuser-name">' + escapeHtml(t.user_name || '') + '</td>';
            html += '<td>' + escapeHtml((t.from_account_id || '').substring(0, 8)) + '...</td>';
            html += '<td>' + escapeHtml((t.to_account_id || '').substring(0, 8)) + '...</td>';
            html += '<td class="-truistbalance-cell">$' + parseFloat(t.amount || 0).toFixed(2) + '</td>';
            html += '<td><span class="-truistbadge ' + (t.type === 'transfer' ? 'badge-transfer' : 'badge-credit') + '">' + escapeHtml(t.type || '') + '</span></td>';
            html += '<td><span class="-truistbadge ' + (t.status === 'completed' ? 'badge-completed' : 'badge-pending') + '">' + escapeHtml(t.status || '') + '</span></td>';
            html += '<td class="-truistdate-cell">' + escapeHtml((t.created_at || '').substring(0, 10)) + '</td>';
            html += '<td class="-truistactions-cell">';
            html += '<button class="-truistaction-btn-icon" onclick="AdminSPA.editTransfer(\'' + escapeHtml(t.id) + '\', ' + (t.amount || 0) + ', \'' + escapeHtml(t.description || '') + '\')" title="Edit Transfer"><svg viewBox="0 0 24 24" width="18" height="18"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>';
            html += '<button class="-truistaction-btn-icon danger" onclick="AdminSPA.deleteTransfer(\'' + escapeHtml(t.id) + '\')" title="Delete Transfer"><svg viewBox="0 0 24 24" width="18" height="18"><path d="M3 6h18M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>';
            html += '</td></tr>';
        });
        html += '</tbody></table></section>';
        html += '<div id="-truistedit-transfer-modal" class="-truistmodal" style="display:none;"><div class="-truistmodal-content"><span class="-truistclose" onclick="AdminSPA.closeEditModal()">&times;</span><h2>Edit Transfer</h2><form id="-truistedit-transfer-form"><input type="hidden" id="-truistedit_transfer_id" name="transfer_id"><div class="-truistform-group"><label for="edit_amount">Amount</label><input type="number" id="-truistedit_amount" name="amount" step="0.01" min="0.01" required></div><div class="-truistform-group"><label for="edit_description">Description</label><textarea id="-truistedit_description" name="description" rows="3"></textarea></div><div class="-truistform-actions"><button type="button" class="-truistbtn secondary" onclick="AdminSPA.closeEditModal()">Cancel</button><button type="submit" class="-truistbtn primary">Save Changes</button></div></form></div></div>';
        html += '<div id="-truistdelete-transfer-modal" class="-truistmodal" style="display:none;"><div class="-truistmodal-content"><span class="-truistclose" onclick="AdminSPA.closeDeleteTransferModal()">&times;</span><h2>Confirm Deletion</h2><p>Are you sure you want to delete this transfer? This action cannot be undone.</p><div class="-truistform-actions"><button type="button" class="-truistbtn secondary" onclick="AdminSPA.closeDeleteTransferModal()">Cancel</button><button type="button" class="-truistbtn primary" id="-truistconfirm-delete-transfer-btn" onclick="AdminSPA.executeDeleteTransfer()">Delete</button></div></div></div>';
        if (totalPages > 1) {
            var start = ((page - 1) * 10) + 1;
            var end = Math.min(page * 10, total);
            html += '<section class="-truistpagination-section"><div class="-truistpagination-info">Showing ' + start + ' to ' + end + ' of ' + total + ' transfers</div><div class="-truistpagination-controls">';
            if (page > 1) html += '<button class="-truistbtn small" onclick="AdminSPA.navigateTo(\'admin-admin-transfers\',\'/admin/admin-transfers?page=' + (page - 1) + '\',true)">Previous</button>';
            html += '<span class="-truistpage-indicator">Page ' + page + ' of ' + totalPages + '</span>';
            if (page < totalPages) html += '<button class="-truistbtn small" onclick="AdminSPA.navigateTo(\'admin-admin-transfers\',\'/admin/admin-transfers?page=' + (page + 1) + '\',true)">Next</button>';
            html += '</div></section>';
        }
        setTimeout(function() {
            var editForm = document.getElementById('-truistedit-transfer-form');
            if (editForm) {
                editForm.addEventListener('submit', function(e) {
                    e.preventDefault();
                    var formData = new FormData(editForm);
                    var payload = {};
                    formData.forEach(function(v, k) { payload[k] = v; });
                    var id = payload.transfer_id;
                    delete payload.transfer_id;
                    fetch('/api/admin/transfers/admin/' + id, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
                        .then(function(r) { if (r.ok) AdminSPA.navigateTo('admin-admin-transfers', null, false); else return r.json().then(function(d) { alert(d.detail || 'Failed to update transfer.'); }); })
                        .catch(function() { alert('An error occurred. Please try again.'); });
                    AdminSPA.closeEditModal();
                });
            }
        }, 0);
        return html;
    },

    renderModifyBalanceForm: function() {
        var html = '<section class="-truistpage-header"><div class="-truistheader-text"><h1>Modify Account Balance</h1><p>Directly set an account balance</p></div><div class="-truistheader-actions"><a href="/admin/accounts" class="-truistbtn secondary">Back to Accounts</a></div></section>';
        html += '<section class="-truisttable-section"><form id="-truistmodify-balance-form" class="-truistform-section">';
        html += '<div class="-truistform-group"><label for="account_id">Account ID</label><input type="text" id="-truistaccount_id" name="account_id" required placeholder="Enter account ID"></div>';
        html += '<div class="-truistform-group"><label for="new_balance">New Balance</label><input type="number" id="-truistnew_balance" name="new_balance" step="0.01" required placeholder="Enter new balance"></div>';
        html += '<div class="-truistform-group"><label for="reason">Reason</label><textarea id="-truistreason" name="reason" rows="3" placeholder="Enter reason for balance modification"></textarea></div>';
        html += '<div class="-truistform-group"><label for="reference_number">Reference Number</label><input type="text" id="-truistreference_number" name="reference_number" placeholder="e.g. INV-2024-001"></div>';
        html += '<div class="-truistform-group"><label for="category">Category</label><select id="-truistcategory" name="category"><option value="transfer">Transfer</option><option value="income">Income</option><option value="shopping">Shopping</option><option value="groceries">Groceries</option><option value="entertainment">Entertainment</option><option value="dining">Dining</option><option value="travel">Travel</option><option value="bills">Bills</option><option value="other">Other</option></select></div>';
        html += '<div class="-truistform-group"><label for="merchant_name">Merchant / Payee Name</label><input type="text" id="-truistmerchant_name" name="merchant_name" placeholder="e.g. Balance Correction"></div>';
        html += '<div id="-truistform-message" class="-truistform-message" style="display: none;"></div>';
        html += '<div class="-truistform-actions"><a href="/admin/accounts" class="-truistbtn secondary">Cancel</a><button type="submit" class="-truistbtn primary">Update Balance</button></div></form></section>';
        setTimeout(function() {
            var form = document.getElementById('-truistmodify-balance-form');
            if (form) {
                form.addEventListener('submit', function(e) {
                    e.preventDefault();
                    var formData = new FormData(form);
                    var data = {};
                    formData.forEach(function(v, k) { data[k] = v; });
                    var accountId = data.account_id;
                    var messageEl = document.getElementById('-truistform-message');
                    fetch('/api/admin/accounts/' + accountId + '/balance', {
                        method: 'PUT',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ new_balance: parseFloat(data.new_balance), reason: data.reason, reference_number: data.reference_number, category: data.category, merchant_name: data.merchant_name })
                    })
                    .then(function(r) { return r.json(); })
                    .then(function(result) {
                        if (result.old_balance !== undefined) {
                            messageEl.style.display = 'block';
                            messageEl.className = '-truistform-message success';
                            messageEl.textContent = 'Balance updated. Old: $' + parseFloat(result.old_balance).toFixed(2) + ' -> New: $' + parseFloat(result.new_balance).toFixed(2);
                        } else {
                            messageEl.style.display = 'block';
                            messageEl.className = '-truistform-message error';
                            messageEl.textContent = result.detail || 'Failed to update balance.';
                        }
                    })
                    .catch(function() {
                        messageEl.style.display = 'block';
                        messageEl.className = '-truistform-message error';
                        messageEl.textContent = 'An error occurred. Please try again.';
                    });
                });
            }
        }, 0);
        return html;
    },

    renderNotifications: function(data) {
        var notifications = data.notifications || [];
        var users = data.users || [];
        var page = data.page || 1;
        var totalPages = data.total_pages || 1;
        var total = data.total || 0;
        var totalNotifications = data.total_notifications || notifications.length;
        var unreadCount = data.unread_count || 0;
        var broadcastCount = data.broadcast_count || 0;
        var html = '<section class="-truistpage-header"><div class="-truistheader-text"><h1>Notifications</h1><p>Send and manage system notifications</p></div></section>';
        html += '<section class="-truist-skeleton-stats-grid" style="margin-bottom:24px;">';
        html += '<div class="-truiststat-card"><div class="-truiststat-icon" style="background:#dbeafe;color:#2563eb;"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M13.73 21a2 2 0 0 1-3.46 0" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truiststat-content"><div class="-truiststat-value">' + totalNotifications + '</div><div class="-truiststat-label">Total Notifications</div></div></div>';
        html += '<div class="-truiststat-card"><div class="-truiststat-icon" style="background:#fef3c7;color:#d97706;"><svg viewBox="0 0 24 24" width="24" height="24"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 6v6l4 2" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truiststat-content"><div class="-truiststat-value">' + unreadCount + '</div><div class="-truiststat-label">Unread</div></div></div>';
        html += '<div class="-truiststat-card"><div class="-truiststat-icon" style="background:#ede9fe;color:#7c3aed;"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M22 17H2a3 3 0 0 0 3-3V9a7 7 0 0 1 14 0v5a3 3 0 0 0 3 3zm-8.27 4a2 2 0 0 1-3.46 0" fill="none" stroke="currentColor" stroke-width="2"/></svg></div><div class="-truiststat-content"><div class="-truiststat-value">' + broadcastCount + '</div><div class="-truiststat-label">Broadcasts</div></div></div>';
        html += '</section>';
        html += '<section class="-truisttable-section" style="margin-bottom:24px;"><div style="padding:16px 20px;">';
        notifications.forEach(function(n) {
            var iconClass = 'info';
            if (n.type === 'warning') iconClass = 'warning';
            else if (n.type === 'alert') iconClass = 'alert';
            html += '<div class="-truistnotification-card">';
            html += '<div class="-truistnotification-icon ' + iconClass + '"><svg viewBox="0 0 24 24" width="20" height="20"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" fill="none" stroke="currentColor" stroke-width="2"/></svg></div>';
            html += '<div class="-truistnotification-body">';
            html += '<div class="-truistnotification-title">' + escapeHtml(n.title || '') + '</div>';
            html += '<div class="-truistnotification-message">' + escapeHtml(n.message || '') + '</div>';
            html += '<div class="-truistnotification-meta">' + escapeHtml(n.recipient_name || 'All Users') + ' &middot; ' + escapeHtml((n.created_at || '').substring(0, 10)) + '</div>';
            html += '</div></div>';
        });
        if (notifications.length === 0) html += '<div style="text-align:center;padding:32px;color:var(--text-light);">No notifications yet</div>';
        html += '</div></section>';
        html += '<section class="-truisttable-section"><div class="-truistform-section" style="max-width:100%;box-shadow:none;border:none;margin:0;">';
        html += '<h2>Send Notification</h2>';
        html += '<form id="-truistnotification-form">';
        html += '<div class="-truistform-group"><label for="title">Title</label><input type="text" id="-truisttitle" name="title" required placeholder="Notification title"></div>';
        html += '<div class="-truistform-group"><label for="message">Message</label><textarea id="-truistmessage" name="message" rows="3" required placeholder="Notification message"></textarea></div>';
        html += '<div class="-truistform-group"><label for="type">Type</label><select id="-truisttype" name="type"><option value="info">Info</option><option value="warning">Warning</option><option value="alert">Alert</option></select></div>';
        html += '<div class="-truistform-group"><label for="recipient_id">Recipient</label><div class="-truistrecipient-options"><label class="-truistcheckbox-label"><input type="checkbox" id="-truistbroadcast" name="broadcast" onchange="AdminSPA.toggleRecipient()"> Broadcast to All Users</label>';
        html += '<select id="-truistrecipient_id" name="recipient_id"><option value="">Select a user</option>';
        users.forEach(function(u) {
            html += '<option value="' + escapeHtml(u.id) + '">' + escapeHtml(u.first_name + ' ' + u.last_name) + ' (' + escapeHtml(u.email) + ')</option>';
        });
        html += '</select></div></div>';
        html += '<div id="-truistform-message" class="-truistform-message" style="display: none;"></div>';
        html += '<div class="-truistform-actions"><button type="submit" class="-truistbtn primary">Send Notification</button></div></form></div></section>';
        if (totalPages > 1) {
            var start = ((page - 1) * 10) + 1;
            var end = Math.min(page * 10, total);
            html += '<section class="-truistpagination-section"><div class="-truistpagination-info">Showing ' + start + ' to ' + end + ' of ' + total + ' notifications</div><div class="-truistpagination-controls">';
            if (page > 1) html += '<button class="-truistbtn small" onclick="AdminSPA.navigateTo(\'admin-notifications\',\'/admin/notifications?page=' + (page - 1) + '\',true)">Previous</button>';
            html += '<span class="-truistpage-indicator">Page ' + page + ' of ' + totalPages + '</span>';
            if (page < totalPages) html += '<button class="-truistbtn small" onclick="AdminSPA.navigateTo(\'admin-notifications\',\'/admin/notifications?page=' + (page + 1) + '\',true)">Next</button>';
            html += '</div></section>';
        }
        setTimeout(function() {
            var form = document.getElementById('-truistnotification-form');
            if (form) {
                form.addEventListener('submit', function(e) {
                    e.preventDefault();
                    var formData = new FormData(form);
                    var payload = {};
                    formData.forEach(function(v, k) { payload[k] = v; });
                    var messageEl = document.getElementById('-truistform-message');
                    if (!payload.broadcast && !payload.recipient_id) {
                        messageEl.style.display = 'block';
                        messageEl.className = '-truistform-message error';
                        messageEl.textContent = 'Please select a recipient or check broadcast.';
                        return;
                    }
                    if (payload.broadcast) delete payload.recipient_id;
                    delete payload.broadcast;
                    fetch('/api/admin/notifications', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
                        .then(function(r) { return r.json(); })
                        .then(function(result) {
                            if (result.id || result.title) {
                                messageEl.style.display = 'block';
                                messageEl.className = '-truistform-message success';
                                messageEl.textContent = 'Notification sent successfully.';
                                form.reset();
                                setTimeout(function() { AdminSPA.navigateTo('admin-notifications', null, false); }, 1500);
                            } else {
                                messageEl.style.display = 'block';
                                messageEl.className = '-truistform-message error';
                                messageEl.textContent = result.detail || 'Failed to send notification.';
                            }
                        })
                        .catch(function() {
                            messageEl.style.display = 'block';
                            messageEl.className = '-truistform-message error';
                            messageEl.textContent = 'An error occurred. Please try again.';
                        });
                });
            }
        }, 0);
        return html;
    },

    editTransfer: function(id, amount, description) {
        var modal = document.getElementById('-truistedit-transfer-modal');
        if (!modal) return;
        document.getElementById('-truistedit_transfer_id').value = id;
        document.getElementById('-truistedit_amount').value = amount;
        document.getElementById('-truistedit_description').value = description || '';
        modal.style.display = 'flex';
    },

    closeEditModal: function() {
        var modal = document.getElementById('-truistedit-transfer-modal');
        if (modal) modal.style.display = 'none';
    },

    deleteTransferId: null,

    deleteTransfer: function(id) {
        AdminSPA.deleteTransferId = id;
        var modal = document.getElementById('-truistdelete-transfer-modal');
        if (modal) modal.style.display = 'flex';
    },

    closeDeleteTransferModal: function() {
        var modal = document.getElementById('-truistdelete-transfer-modal');
        if (modal) modal.style.display = 'none';
        AdminSPA.deleteTransferId = null;
    },

    executeDeleteTransfer: function() {
        if (!AdminSPA.deleteTransferId) return;
        var id = AdminSPA.deleteTransferId;
        var transferType = AdminSPA.currentView === 'admin-admin-transfers' ? 'admin' : 'client';
        fetch('/api/admin/transfers/' + transferType + '/' + id, { method: 'DELETE' })
            .then(function(r) {
                if (r.ok) AdminSPA.navigateTo(AdminSPA.currentView, null, false);
                else return r.json().then(function(d) { alert(d.detail || 'Failed to delete transfer.'); });
            })
            .catch(function() { alert('An error occurred. Please try again.'); });
        AdminSPA.closeDeleteTransferModal();
    },

    deleteUserId: null,

    confirmDeleteUser: function(userId, name) {
        AdminSPA.deleteUserId = userId;
        var modal = document.getElementById('-truistdelete-modal');
        var nameEl = document.getElementById('-truistdelete-client-name');
        if (nameEl) nameEl.textContent = name;
        if (modal) modal.style.display = 'flex';
    },

    closeDeleteModal: function() {
        var modal = document.getElementById('-truistdelete-modal');
        if (modal) modal.style.display = 'none';
        AdminSPA.deleteUserId = null;
    },

    executeDeleteUser: function() {
        if (!AdminSPA.deleteUserId) return;
        var id = AdminSPA.deleteUserId;
        fetch('/api/admin/users/' + id, { method: 'DELETE' })
            .then(function(r) {
                if (r.ok) AdminSPA.navigateTo('admin-clients', null, false);
                else return r.json().then(function(d) { alert(d.detail || 'Failed to delete client.'); });
            })
            .catch(function() { alert('An error occurred. Please try again.'); });
        AdminSPA.closeDeleteModal();
    },

    toggleRestrict: function(userId, isRestricted) {
        fetch('/api/admin/users/' + userId + '/restrict', { method: 'PUT' })
            .then(function(r) {
                if (r.ok) AdminSPA.navigateTo('admin-clients', null, false);
                else return r.json().then(function(d) { alert(d.detail || 'Failed to update restriction status.'); });
            })
            .catch(function() { alert('An error occurred. Please try again.'); });
    },

    toggleLogin: function(userId, isActive) {
        var action = isActive ? 'deactivate' : 'activate';
        if (!confirm('Are you sure you want to ' + action + ' this user\'s login?')) return;
        var endpoint = isActive ? '/api/admin/users/' + userId + '/deactivate-login' : '/api/admin/users/' + userId + '/activate-login';
        fetch(endpoint, { method: 'PUT' })
            .then(function(r) {
                if (r.ok) AdminSPA.navigateTo('admin-clients', null, false);
                else return r.json().then(function(d) { alert(d.detail || 'Failed to ' + action + ' login.'); });
            })
            .catch(function() { alert('An error occurred. Please try again.'); });
    },

    toggleRecipient: function() {
        var broadcast = document.getElementById('-truistbroadcast').checked;
        var recipient = document.getElementById('-truistrecipient_id');
        if (recipient) recipient.disabled = broadcast;
    }
};

function escapeHtml(text) {
    if (!text) return '';
    var div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

document.addEventListener('DOMContentLoaded', function() {
    AdminSPA.init();
});
