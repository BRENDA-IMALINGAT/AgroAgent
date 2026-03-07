// ==================== BUYER DASHBOARD JS ====================
// Full buyer portal: browse listings, make offers, track trades, rate quality, auto-deals

let _allTrades = [];
let _currentFilter = 'all';

document.addEventListener('DOMContentLoaded', () => {
    // Auth check
    const user = JSON.parse(localStorage.getItem('agro_user') || 'null');
    if (!user) { window.location.href = '/login'; return; }

    document.getElementById('buyer-name').textContent = user.full_name || 'Buyer';

    // Load initial data
    loadDashboardStats();
    loadListings();
    loadMyTrades();
    loadQualityTrades();
    loadAutoRule();

    console.log('🛒 Buyer Dashboard loaded (with live notifications)');
});

// ==================== TAB NAVIGATION ====================
function showTab(tabId) {
    document.querySelectorAll('main > section').forEach(s => s.style.display = 'none');
    document.getElementById('tab-' + tabId).style.display = 'block';
    document.querySelectorAll('.sidebar nav li').forEach(li => li.classList.remove('active'));
    const navItem = document.querySelector(`.sidebar nav li[data-tab="${tabId}"]`);
    if (navItem) navItem.classList.add('active');

    // Refresh data on tab switch
    if (tabId === 'marketplace') loadListings();
    if (tabId === 'my-trades') loadMyTrades();
    if (tabId === 'quality') loadQualityTrades();
}

// ==================== DASHBOARD STATS ====================
async function loadDashboardStats() {
    const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
    try {
        const res = await fetch(`/buyer/dashboard-stats?buyer_email=${encodeURIComponent(user.email || '')}`);
        const data = await res.json();
        if (data.status === 'success') {
            const s = data.stats;
            document.getElementById('stat-listings').textContent = s.available_listings;
            document.getElementById('stat-active').textContent = s.my_active_trades;
            document.getElementById('stat-completed').textContent = s.completed_trades;
            document.getElementById('stat-spent').textContent = s.total_spent ? s.total_spent.toLocaleString() + ' UGX' : '0 UGX';
        }
    } catch (err) {
        console.error('Stats error:', err);
    }

    // Load recent activity
    loadRecentActivity();
}

async function loadRecentActivity() {
    const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
    try {
        const res = await fetch(`/buyer/my-trades?buyer_email=${encodeURIComponent(user.email || '')}`);
        const data = await res.json();
        const container = document.getElementById('recent-activity');
        if (data.trades && data.trades.length > 0) {
            const recent = data.trades.slice(-5).reverse();
            container.innerHTML = recent.map(t => `
                <div style="display: flex; align-items: center; gap: 1rem; padding: 0.8rem; background: rgba(255,255,255,0.03); border-radius: 10px;">
                    <span class="status-badge status-${t.status}">${t.status}</span>
                    <div style="flex: 1;">
                        <span style="font-weight: 600;">${t.crop_type || 'Crop'}</span>
                        <span style="color: var(--text-dim); font-size: 0.85rem;"> — ${t.quantity || 0}kg @ ${(t.price_per_kg || 0).toLocaleString()} UGX/kg</span>
                    </div>
                    <span style="font-size: 0.8rem; color: var(--text-dim);">${t.total_value ? t.total_value.toLocaleString() + ' UGX' : ''}</span>
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p style="color: var(--text-dim); text-align: center; padding: 1.5rem;">No trades yet. Browse the marketplace to get started!</p>';
        }
    } catch (err) {
        document.getElementById('recent-activity').innerHTML = '<p style="color: var(--text-dim); text-align: center;">Could not load activity.</p>';
    }
}

// ==================== MARKETPLACE ====================
async function loadListings() {
    const cropFilter = document.getElementById('filter-crop')?.value || '';
    const locationFilter = document.getElementById('filter-location')?.value || '';
    const priceFilter = document.getElementById('filter-price')?.value || '0';

    const params = new URLSearchParams();
    if (cropFilter) params.append('crop_type', cropFilter);
    if (locationFilter) params.append('location', locationFilter);
    if (parseFloat(priceFilter) > 0) params.append('max_price', priceFilter);

    const grid = document.getElementById('listings-grid');
    grid.innerHTML = '<p style="color: var(--text-dim); text-align: center; padding: 3rem; grid-column: 1/-1;"><i class="fa-solid fa-spinner fa-spin"></i> Loading...</p>';

    try {
        const res = await fetch('/buyer/listings?' + params.toString());
        const data = await res.json();

        if (!data.listings || data.listings.length === 0) {
            grid.innerHTML = `
                <div style="grid-column: 1/-1; text-align: center; padding: 4rem; color: var(--text-dim);">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">🌾</div>
                    <h3>No listings found</h3>
                    <p>Try adjusting your filters or check back later.</p>
                </div>
            `;
            return;
        }

        grid.innerHTML = data.listings.map(l => `
            <div class="glass" style="padding: 1.5rem; border-radius: 14px; display: flex; flex-direction: column; gap: 1rem;">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                    <div>
                        <h4 style="margin: 0; font-size: 1.1rem;">${getCropEmoji(l.crop_type)} ${capitalize(l.crop_type)}</h4>
                        <p style="margin: 0.2rem 0 0; font-size: 0.8rem; color: var(--text-dim);"><i class="fa-solid fa-location-dot"></i> ${l.location || 'Uganda'}</p>
                    </div>
                    <span style="background: rgba(0,255,204,0.12); color: var(--primary); padding: 0.2rem 0.6rem; border-radius: 8px; font-size: 0.75rem; font-weight: 600;">${l.quality || 'Standard'}</span>
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.8rem;">
                    <div style="padding: 0.6rem; background: rgba(255,255,255,0.03); border-radius: 8px; text-align: center;">
                        <div style="font-size: 1.1rem; font-weight: 700; color: #f59e0b;">${(l.price_per_kg || 0).toLocaleString()}</div>
                        <div style="font-size: 0.7rem; color: var(--text-dim);">UGX/kg</div>
                    </div>
                    <div style="padding: 0.6rem; background: rgba(255,255,255,0.03); border-radius: 8px; text-align: center;">
                        <div style="font-size: 1.1rem; font-weight: 700; color: #3b82f6;">${l.quantity || 0}</div>
                        <div style="font-size: 0.7rem; color: var(--text-dim);">kg available</div>
                    </div>
                </div>
                <div style="font-size: 0.8rem; color: var(--text-dim);">
                    Farmer: ${l.farmer_id || 'Unknown'} · Listed: ${l.created_at ? new Date(l.created_at).toLocaleDateString() : 'Recently'}
                </div>
                <div style="display: flex; gap: 0.5rem;">
                    <button onclick="showOfferModal('${l.id}', '${l.crop_type}', ${l.price_per_kg || 0}, ${l.quantity || 0})" 
                        style="flex: 1; padding: 0.6rem; background: linear-gradient(135deg, #00cc99, #0066cc); color: white; border: none; border-radius: 8px; cursor: pointer; font-weight: 600; font-size: 0.9rem;">
                        <i class="fa-solid fa-hand-holding-dollar"></i> Make Offer
                    </button>
                </div>
            </div>
        `).join('');
    } catch (err) {
        grid.innerHTML = '<p style="color: #ef4444; text-align: center; padding: 3rem; grid-column: 1/-1;">Error loading listings. Is the server running?</p>';
    }
}

function showOfferModal(listingId, cropType, askPrice, availableQty) {
    const existing = document.getElementById('offer-modal');
    if (existing) existing.remove();

    const modal = document.createElement('div');
    modal.id = 'offer-modal';
    modal.style.cssText = 'position: fixed; inset: 0; z-index: 99999; background: rgba(0,0,0,0.75); display: flex; align-items: center; justify-content: center; padding: 1rem;';
    modal.innerHTML = `
        <div style="background: #0f1729; border: 1px solid rgba(0,255,204,0.3); border-radius: 16px; padding: 2rem; width: 100%; max-width: 440px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
                <h3 style="margin: 0; color: var(--primary);">${getCropEmoji(cropType)} Make Offer — ${capitalize(cropType)}</h3>
                <button onclick="document.getElementById('offer-modal').remove()" style="background: none; border: none; color: #aaa; font-size: 1.4rem; cursor: pointer;">✕</button>
            </div>
            <div style="background: rgba(255,255,255,0.03); padding: 0.8rem; border-radius: 10px; margin-bottom: 1.2rem; font-size: 0.85rem; color: var(--text-dim);">
                Asking: <strong style="color: #f59e0b;">${askPrice.toLocaleString()} UGX/kg</strong> · Available: <strong>${availableQty} kg</strong>
            </div>
            <div style="display: flex; flex-direction: column; gap: 1rem;">
                <div>
                    <label style="font-size: 0.8rem; color: var(--text-dim); display: block; margin-bottom: 0.3rem;">Your Offer Price (UGX/kg)</label>
                    <input id="offer-price" type="number" value="${askPrice}" min="1" style="width: 100%; padding: 0.6rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; font-size: 1rem; box-sizing: border-box;">
                </div>
                <div>
                    <label style="font-size: 0.8rem; color: var(--text-dim); display: block; margin-bottom: 0.3rem;">Quantity (kg)</label>
                    <input id="offer-qty" type="number" value="${availableQty}" min="1" max="${availableQty}" style="width: 100%; padding: 0.6rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; font-size: 1rem; box-sizing: border-box;">
                </div>
                <div style="background: rgba(59,130,246,0.08); padding: 0.8rem; border-radius: 8px; font-size: 0.9rem;">
                    Total: <strong id="offer-total" style="color: #3b82f6;">${(askPrice * availableQty).toLocaleString()} UGX</strong>
                </div>
            </div>
            <button onclick="submitOffer('${listingId}')" style="width: 100%; margin-top: 1.5rem; padding: 0.8rem; background: linear-gradient(135deg, #00cc99, #0066cc); color: white; border: none; border-radius: 10px; cursor: pointer; font-weight: 700; font-size: 1rem;">
                <i class="fa-solid fa-paper-plane"></i> Submit Offer
            </button>
        </div>
    `;
    document.body.appendChild(modal);
    modal.addEventListener('click', (e) => { if (e.target === modal) modal.remove(); });

    // Update total live
    const priceInput = document.getElementById('offer-price');
    const qtyInput = document.getElementById('offer-qty');
    const totalEl = document.getElementById('offer-total');
    const updateTotal = () => {
        totalEl.textContent = ((parseFloat(priceInput.value) || 0) * (parseFloat(qtyInput.value) || 0)).toLocaleString() + ' UGX';
    };
    priceInput.addEventListener('input', updateTotal);
    qtyInput.addEventListener('input', updateTotal);
}

async function submitOffer(listingId) {
    const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
    const price = parseFloat(document.getElementById('offer-price').value);
    const qty = parseFloat(document.getElementById('offer-qty').value);

    if (!price || !qty) {
        if (typeof showNotification === 'function') showNotification('error', 'Please fill in price and quantity.');
        return;
    }

    try {
        const res = await fetch('/marketplace/make-offer', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                listing_id: listingId,
                buyer_wallet: user.email,
                offered_price: price,
                quantity: qty
            })
        });
        const data = await res.json();
        document.getElementById('offer-modal')?.remove();

        if (data.status === 'success') {
            if (typeof showNotification === 'function') showNotification('success', `✅ Offer submitted! ${qty}kg @ ${price.toLocaleString()} UGX/kg`);
            if (typeof agroNotifications !== 'undefined') agroNotifications.fetchNotifications();
            loadDashboardStats();
        } else {
            if (typeof showNotification === 'function') showNotification('error', data.error || 'Offer failed');
        }
    } catch (err) {
        if (typeof showNotification === 'function') showNotification('error', 'Server error: ' + err.message);
    }
}

// ==================== MY TRADES ====================
async function loadMyTrades() {
    const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
    const container = document.getElementById('trades-list');

    try {
        const res = await fetch(`/buyer/my-trades?buyer_email=${encodeURIComponent(user.email || '')}`);
        const data = await res.json();
        _allTrades = data.trades || [];
        renderTrades(_allTrades);
    } catch (err) {
        container.innerHTML = '<p style="color: #ef4444; text-align: center; padding: 2rem;">Error loading trades.</p>';
    }
}

function filterTrades(status, btn) {
    _currentFilter = status;
    document.querySelectorAll('.trade-filter-btn').forEach(b => b.classList.remove('active'));
    if (btn) btn.classList.add('active');
    const filtered = status === 'all' ? _allTrades : _allTrades.filter(t => t.status === status);
    renderTrades(filtered);
}

function renderTrades(trades) {
    const container = document.getElementById('trades-list');
    if (!trades.length) {
        container.innerHTML = `
            <div style="text-align: center; padding: 4rem; color: var(--text-dim);">
                <div style="font-size: 3rem; margin-bottom: 1rem;">📋</div>
                <h3>No trades ${_currentFilter !== 'all' ? `with status "${_currentFilter}"` : 'yet'}</h3>
                <p>Browse the marketplace and make offers to start trading!</p>
            </div>
        `;
        return;
    }

    container.innerHTML = trades.map(t => {
        let actions = '';
        if (t.status === 'IN_TRANSIT') {
            actions = `<button onclick="confirmDelivery(${t.id})" style="padding: 0.5rem 1rem; background: rgba(139,92,246,0.8); color: white; border: none; border-radius: 8px; cursor: pointer; font-weight: 600; font-size: 0.85rem;"><i class="fa-solid fa-box-open"></i> Confirm Delivery</button>`;
        } else if (t.status === 'DELIVERED') {
            actions = `<button onclick="showTab('quality')" style="padding: 0.5rem 1rem; background: rgba(16,185,129,0.8); color: white; border: none; border-radius: 8px; cursor: pointer; font-weight: 600; font-size: 0.85rem;"><i class="fa-solid fa-star"></i> Rate Quality</button>`;
        }

        return `
        <div class="glass" style="padding: 1.2rem; border-radius: 14px;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.8rem;">
                <div>
                    <h4 style="margin: 0;">${getCropEmoji(t.crop_type)} ${capitalize(t.crop_type || 'Crop')} — Trade #${t.id}</h4>
                    <span style="font-size: 0.8rem; color: var(--text-dim);">Farmer: ${t.farmer_id || 'Unknown'}</span>
                </div>
                <span class="status-badge status-${t.status}">${formatStatus(t.status)}</span>
            </div>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 0.6rem; margin-bottom: 0.8rem;">
                <div style="padding: 0.5rem; background: rgba(255,255,255,0.03); border-radius: 8px; text-align: center;">
                    <div style="font-weight: 700; color: #f59e0b;">${(t.price_per_kg || 0).toLocaleString()}</div>
                    <div style="font-size: 0.7rem; color: var(--text-dim);">UGX/kg</div>
                </div>
                <div style="padding: 0.5rem; background: rgba(255,255,255,0.03); border-radius: 8px; text-align: center;">
                    <div style="font-weight: 700; color: #3b82f6;">${t.quantity || 0} kg</div>
                    <div style="font-size: 0.7rem; color: var(--text-dim);">Quantity</div>
                </div>
                <div style="padding: 0.5rem; background: rgba(255,255,255,0.03); border-radius: 8px; text-align: center;">
                    <div style="font-weight: 700; color: var(--primary);">${(t.total_value || 0).toLocaleString()}</div>
                    <div style="font-size: 0.7rem; color: var(--text-dim);">Total UGX</div>
                </div>
            </div>
            ${t.quality_assessment ? `<div style="font-size: 0.8rem; color: var(--text-dim); margin-bottom: 0.5rem;">Quality: ${t.quality_assessment.score}/100 ${t.quality_assessment.notes ? '— ' + t.quality_assessment.notes : ''}</div>` : ''}
            ${t.settlement ? `<div style="font-size: 0.8rem; color: #10b981; margin-bottom: 0.5rem;">💰 Settled: Farmer paid ${t.settlement.farmer_payout.toLocaleString()} UGX (2.5% platform fee)</div>` : ''}
            ${actions ? `<div style="margin-top: 0.5rem;">${actions}</div>` : ''}
        </div>
        `;
    }).join('');
}

async function confirmDelivery(tradeId) {
    const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
    try {
        const res = await fetch('/buyer/confirm-delivery', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ trade_id: tradeId, buyer_email: user.email })
        });
        const data = await res.json();
        if (data.status === 'success') {
            if (typeof showNotification === 'function') showNotification('success', `📦 Trade #${tradeId} — Delivery confirmed!`);
            if (typeof agroNotifications !== 'undefined') agroNotifications.fetchNotifications();
            loadMyTrades();
            loadDashboardStats();
        } else {
            if (typeof showNotification === 'function') showNotification('error', data.error || 'Failed');
        }
    } catch (err) {
        if (typeof showNotification === 'function') showNotification('error', err.message);
    }
}

// ==================== QUALITY REVIEW ====================
async function loadQualityTrades() {
    const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
    const container = document.getElementById('quality-trades-list');

    try {
        const res = await fetch(`/buyer/my-trades?buyer_email=${encodeURIComponent(user.email || '')}`);
        const data = await res.json();
        const delivered = (data.trades || []).filter(t => t.status === 'DELIVERED');

        if (!delivered.length) {
            container.innerHTML = `
                <div style="text-align: center; padding: 4rem; color: var(--text-dim);">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">✨</div>
                    <h3>No trades awaiting quality review</h3>
                    <p>Once a farmer ships and you confirm delivery, you can rate the quality here.</p>
                </div>
            `;
            return;
        }

        container.innerHTML = delivered.map(t => `
            <div class="glass" style="padding: 1.5rem; border-radius: 14px;">
                <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1rem;">
                    <h4 style="margin: 0;">${getCropEmoji(t.crop_type)} ${capitalize(t.crop_type || 'Crop')} — Trade #${t.id}</h4>
                    <span class="status-badge status-DELIVERED">Awaiting Review</span>
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.8rem; margin-bottom: 1.2rem;">
                    <div style="text-align: center;">
                        <div style="font-weight: 700; color: #f59e0b;">${(t.price_per_kg || 0).toLocaleString()} UGX/kg</div>
                        <div style="font-size: 0.7rem; color: var(--text-dim);">Price</div>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-weight: 700; color: #3b82f6;">${t.quantity || 0} kg</div>
                        <div style="font-size: 0.7rem; color: var(--text-dim);">Quantity</div>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-weight: 700; color: var(--primary);">${(t.total_value || 0).toLocaleString()} UGX</div>
                        <div style="font-size: 0.7rem; color: var(--text-dim);">Total Value</div>
                    </div>
                </div>
                <div style="border-top: 1px solid rgba(255,255,255,0.08); padding-top: 1rem;">
                    <label style="font-size: 0.85rem; font-weight: 600; display: block; margin-bottom: 0.5rem;">Quality Score</label>
                    <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 0.8rem;">
                        <input type="range" id="quality-${t.id}" min="0" max="100" value="85" style="flex: 1; accent-color: var(--primary);"
                            oninput="document.getElementById('quality-val-${t.id}').textContent = this.value">
                        <span id="quality-val-${t.id}" style="font-weight: 700; font-size: 1.1rem; color: var(--primary); min-width: 35px; text-align: right;">85</span>
                        <span style="font-size: 0.8rem; color: var(--text-dim);">/ 100</span>
                    </div>
                    <div style="margin-bottom: 0.8rem;">
                        <label style="font-size: 0.8rem; color: var(--text-dim); display: block; margin-bottom: 0.3rem;">Notes (optional)</label>
                        <textarea id="quality-notes-${t.id}" rows="2" placeholder="Describe quality, condition, packaging..." style="width: 100%; padding: 0.5rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; resize: vertical; box-sizing: border-box;"></textarea>
                    </div>
                    <div style="display: flex; gap: 0.8rem; font-size: 0.75rem; color: var(--text-dim); margin-bottom: 1rem;">
                        <span>70+ = <span style="color: #10b981;">✅ Payment released</span></span>
                        <span>&lt;70 = <span style="color: #ef4444;">⚠️ Dispute opened</span></span>
                    </div>
                    <button onclick="submitQualityRating(${t.id})" style="padding: 0.7rem 1.5rem; background: linear-gradient(135deg, #10b981, #059669); color: white; border: none; border-radius: 10px; cursor: pointer; font-weight: 700; font-size: 0.95rem;">
                        <i class="fa-solid fa-check-double"></i> Submit Rating & Complete Trade
                    </button>
                </div>
            </div>
        `).join('');
    } catch (err) {
        container.innerHTML = '<p style="color: #ef4444; text-align: center; padding: 2rem;">Error loading trades.</p>';
    }
}

async function submitQualityRating(tradeId) {
    const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
    const score = parseInt(document.getElementById(`quality-${tradeId}`).value);
    const notes = document.getElementById(`quality-notes-${tradeId}`).value.trim();

    try {
        const res = await fetch('/buyer/rate-quality', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                trade_id: tradeId,
                buyer_email: user.email,
                quality_score: score,
                notes: notes
            })
        });
        const data = await res.json();

        if (data.status === 'success') {
            if (data.outcome === 'completed') {
                if (typeof showNotification === 'function') showNotification('success', `✅ Trade #${tradeId} completed! ${data.message}`);
            } else {
                if (typeof showNotification === 'function') showNotification('error', `⚠️ Trade #${tradeId} disputed. ${data.message}`);
            }
            if (typeof agroNotifications !== 'undefined') agroNotifications.fetchNotifications();
            loadQualityTrades();
            loadMyTrades();
            loadDashboardStats();
        } else {
            if (typeof showNotification === 'function') showNotification('error', data.error || 'Rating failed');
        }
    } catch (err) {
        if (typeof showNotification === 'function') showNotification('error', err.message);
    }
}

// ==================== HELPERS ====================
function getCropEmoji(crop) {
    const emojis = { coffee: '☕', maize: '🌽', beans: '🫘', rice: '🍚', matooke: '🍌', cocoa: '🍫', vanilla: '🌿', avocado: '🥑', soya: '🫛' };
    return emojis[(crop || '').toLowerCase()] || '🌾';
}

function capitalize(str) {
    return str ? str.charAt(0).toUpperCase() + str.slice(1) : '';
}

function formatStatus(status) {
    const map = { ESCROWED: '⏳ Escrowed', IN_TRANSIT: '🚚 In Transit', DELIVERED: '📦 Delivered', COMPLETED: '✅ Completed', DISPUTED: '⚠️ Disputed' };
    return map[status] || status;
}

function showNotification(type, msg) {
    if (typeof agroNotifications !== 'undefined') {
        agroNotifications.show(type === 'error' ? 'Error' : type === 'success' ? 'Success' : 'Info', msg, type, 4000);
    }
}

// ==================== AUTO-DEAL RULES ====================
async function loadAutoRule() {
    const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
    try {
        const res = await fetch(`/buyer/auto-deal-rule?email=${encodeURIComponent(user.email || '')}`);
        const data = await res.json();
        if (data.rule) {
            const r = data.rule;
            const el = document.getElementById('auto-rule-status');
            if (el) {
                el.innerHTML = `
                    <div style="display: flex; align-items: center; gap: 0.8rem; padding: 1rem; background: rgba(0,255,204,0.06); border-radius: 12px; border: 1px solid rgba(0,255,204,0.2);">
                        <i class="fa-solid fa-robot" style="color: #00ffcc; font-size: 1.5rem;"></i>
                        <div style="flex: 1;">
                            <div style="font-weight: 600; color: #00ffcc;">Auto-Deal Active</div>
                            <div style="font-size: 0.8rem; color: var(--text-dim);">
                                ${r.crop_type || 'Any crop'} · Max ${r.max_price ? r.max_price.toLocaleString() + ' UGX/kg' : 'no limit'}
                                ${r.max_quantity ? ' · Up to ' + r.max_quantity + 'kg' : ''}
                            </div>
                        </div>
                        <button onclick="deleteAutoRule()" style="background: rgba(239,68,68,0.6); color: white; border: none; border-radius: 8px; padding: 0.4rem 0.8rem; cursor: pointer; font-size: 0.8rem;">Disable</button>
                    </div>
                `;
            }
        }
    } catch (e) { /* no rule set */ }
}

async function saveAutoRule() {
    const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
    const crop = document.getElementById('auto-crop')?.value || '';
    const maxPrice = parseFloat(document.getElementById('auto-max-price')?.value || '0');
    const maxQty = parseFloat(document.getElementById('auto-max-qty')?.value || '0');

    try {
        const res = await fetch('/buyer/auto-deal-rule', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                email: user.email, crop_type: crop, max_price: maxPrice,
                max_quantity: maxQty, auto_accept: true, enabled: true
            })
        });
        const data = await res.json();
        if (data.status === 'success') {
            showNotification('success', '🤖 Auto-deal rule saved! You\'ll auto-offer on matching listings.');
            loadAutoRule();
            if (typeof agroNotifications !== 'undefined') agroNotifications.fetchNotifications();
        }
    } catch (err) {
        showNotification('error', err.message);
    }
}

async function deleteAutoRule() {
    const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
    try {
        await fetch('/buyer/auto-deal-rule', {
            method: 'DELETE', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({email: user.email})
        });
        showNotification('info', 'Auto-deal rule disabled.');
        const el = document.getElementById('auto-rule-status');
        if (el) el.innerHTML = '<p style="color: var(--text-dim); font-size: 0.85rem;">No auto-deal rule set. Configure one below.</p>';
    } catch (e) {}
}
