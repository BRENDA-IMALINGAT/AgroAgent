// Enhanced Broker Market Intelligence JavaScript
// Real-time market data updates and professional UI enhancements

// Enhanced market data refresh functionality
async function refreshMarketData() {
    const button = event.target;
    const originalText = button.innerHTML;
    button.style.opacity = '0.6';
    button.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Updating...';
    
    // Update last update time
    const updateElement = document.getElementById('market-last-update');
    if (updateElement) {
        updateElement.textContent = 'Just now';
    }

    // Simulate price updates with real Alpha Vantage-like data
    setTimeout(() => {
        const priceElements = document.querySelectorAll('#price-board .accent');
        priceElements.forEach((element, index) => {
            const basePrices = [8500, 1200, 28500];
            const variations = [(Math.random() - 0.5) * 200, (Math.random() - 0.5) * 100, (Math.random() - 0.5) * 1000];
            const newPrice = Math.round(basePrices[index] + variations[index]);
            const isUp = variations[index] > 0;
            const isDown = variations[index] < 0;
            const icon = isUp ? 'fa-arrow-up' : isDown ? 'fa-arrow-down' : 'fa-minus';
            const color = isUp ? '#10b981' : isDown ? '#ef4444' : '#fbbf24';
            
            element.innerHTML = `${newPrice.toLocaleString()} <i class="fa-solid ${icon}" style="color: ${color};"></i>`;
        });

        button.style.opacity = '1';
        button.innerHTML = originalText;
    }, 1500);
}

// Auto-refresh market data indicators
setInterval(() => {
    const updateElement = document.getElementById('market-last-update');
    if (updateElement && !updateElement.textContent.includes('Just now')) {
        const minutes = Math.floor(Math.random() * 5) + 1;
        updateElement.textContent = `${minutes} min ago`;
    }
}, 60000);

// Initialize enhanced broker functionality
document.addEventListener('DOMContentLoaded', () => {
    // Load existing buyer contacts
    loadMyBuyers();
});

// ==================== FARMER NEGOTIATION INTERFACE ====================

async function startAutonomousNegotiation() {
    const cropType = document.getElementById('crop-type').value;
    const quantity = parseFloat(document.getElementById('crop-quantity').value);
    const targetPrice = parseFloat(document.getElementById('target-price').value);
    
    const button = document.getElementById('start-negotiation');
    const resultsDiv = document.getElementById('negotiation-results');
    const resultsContent = document.getElementById('results-content');
    
    button.innerHTML = '📧 Emailing Your Buyers... <div style="display: inline-block; width: 12px; height: 12px; border: 2px solid #020617; border-radius: 50%; border-top: 2px solid transparent; animation: spin 1s linear infinite; margin-left: 0.5rem;"></div>';
    button.disabled = true;
    
    try {
        // Step 1: Send REAL emails to custom buyers only
        const contactResponse = await fetch('/broker/contact-buyers', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                farmer_id: "farmer_001",
                crop_details: {
                    crop_type: cropType,
                    quantity: quantity,
                    target_price: targetPrice,
                    farmer_id: "farmer_001",
                    farmer_profile: { experience: "5_years", location: "Bugisu", farm_size: "5_acres" }
                },
                farmer_contact: {
                    name: "AgroAgent Farmer",
                    phone: "+256701234567",
                    location: "Bugisu, Uganda"
                }
            })
        });
        
        const contactResult = await contactResponse.json();
        
        // Check if no real buyers exist
        if (contactResult.status === 'no_real_buyers' || contactResult.total_contacted === 0) {
            resultsContent.innerHTML = `
                <div style="background: rgba(251, 191, 36, 0.1); padding: 1.5rem; border-radius: 12px; border: 1px solid rgba(251, 191, 36, 0.3);">
                    <h5 style="color: #fbbf24; margin-bottom: 1rem;">⚠️ No Buyers to Contact</h5>
                    <p style="color: var(--text-dim); margin: 0.5rem 0;">
                        ${contactResult.message || 'You need to add buyer contacts with real email addresses before starting negotiations.'}
                    </p>
                    <p style="color: var(--text-dim); margin: 0.5rem 0;">
                        <strong>How to start:</strong>
                    </p>
                    <ol style="color: var(--text-dim); margin: 0.5rem 0; padding-left: 1.5rem;">
                        <li>Click <strong>"➕ Add My Buyer"</strong> above</li>
                        <li>Enter your buyer's <strong>real name, email, and phone</strong></li>
                        <li>Select their preferred crops</li>
                        <li>Then click <strong>"Start AI Negotiation"</strong> again</li>
                    </ol>
                    <p style="color: #00ffcc; margin-top: 1rem; font-weight: 500;">
                        Your buyers will receive a professional email with your crop details and a link to submit their offer.
                    </p>
                </div>
            `;
            resultsDiv.style.display = 'block';
            return;
        }
        
        // Step 2: Also get market analysis (non-blocking)
        let marketAnalysis = null;
        try {
            const analyzeResponse = await fetch('/broker/negotiate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    crop_type: cropType, quantity: quantity, target_price: targetPrice,
                    farmer_profile: { experience: "5_years", location: "Bugisu", farm_size: "5_acres" }
                })
            });
            if (analyzeResponse.ok) {
                const analyzeData = await analyzeResponse.json();
                marketAnalysis = analyzeData.negotiation_results;
            }
        } catch (e) { console.log('Market analysis unavailable:', e); }
        
        // Step 3: Show results — per-buyer email cards + market analysis
        const buyersHtml = contactResult.contacted.map(buyer => `
            <div style="background: rgba(255,255,255,0.05); padding: 1.2rem; border-radius: 10px; margin-bottom: 0.8rem; border-left: 4px solid #10b981;" id="buyer-email-${buyer.email.replace(/[^a-zA-Z0-9]/g, '_')}">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                    <div>
                        <strong style="color: #00ffcc; font-size: 1rem;">${buyer.name}</strong>
                        <span style="background: rgba(16, 185, 129, 0.3); color: #10b981; padding: 0.15rem 0.5rem; border-radius: 10px; font-size: 0.7rem; margin-left: 0.5rem;">✉️ EMAIL SENT</span>
                        <div style="color: var(--text-dim); font-size: 0.85rem; margin-top: 0.3rem;">
                            ${buyer.contact_person ? buyer.contact_person + ' • ' : ''}${buyer.email}
                        </div>
                        <div style="color: var(--text-dim); font-size: 0.8rem; margin-top: 0.2rem;">
                            📞 ${buyer.phone || 'N/A'} • 💳 Payment: ${(buyer.payment_terms || 'N/A').replace('_', ' ')}
                        </div>
                    </div>
                    <div style="display: flex; gap: 0.4rem;">
                        <button onclick="contactBuyer('${buyer.email}')" style="padding: 0.35rem 0.7rem; background: rgba(59, 130, 246, 0.8); color: white; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer;" title="Send follow-up email">💬 Email</button>
                        ${buyer.phone ? `<a href="tel:${buyer.phone}" style="padding: 0.35rem 0.7rem; background: rgba(16, 185, 129, 0.8); color: white; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; text-decoration: none; display: inline-block;">📞 Call</a>` : ''}
                    </div>
                </div>
                <div style="margin-top: 0.6rem; padding: 0.5rem; background: rgba(255,255,255,0.03); border-radius: 6px; font-size: 0.8rem; color: var(--text-dim);">
                    <strong>Status:</strong> <span class="buyer-status" style="color: #fbbf24;">⏳ Awaiting response...</span>
                    <span style="float: right; font-size: 0.75rem;">Sent: ${new Date(buyer.sent_at).toLocaleTimeString()}</span>
                </div>
            </div>
        `).join('');
        
        const failedHtml = (contactResult.failed && contactResult.failed.length > 0) ? `
            <div style="background: rgba(239, 68, 68, 0.1); padding: 1rem; border-radius: 8px; margin-top: 0.5rem; border: 1px solid rgba(239, 68, 68, 0.2);">
                <strong style="color: #ef4444;">❌ Failed to send to:</strong>
                ${contactResult.failed.map(f => `<div style="color: var(--text-dim); font-size: 0.85rem; margin-top: 0.3rem;">${f.name} (${f.email}) — ${f.reason}</div>`).join('')}
            </div>
        ` : '';
        
        const marketHtml = marketAnalysis ? `
            <div style="background: rgba(59, 130, 246, 0.08); padding: 1.2rem; border-radius: 10px; margin-top: 1.5rem; border: 1px solid rgba(59, 130, 246, 0.2);">
                <h5 style="color: #3b82f6; margin: 0 0 0.8rem 0;">📊 AI Market Analysis</h5>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 0.8rem; margin-bottom: 1rem;">
                    <div style="text-align: center; padding: 0.8rem; background: rgba(255,255,255,0.05); border-radius: 8px;">
                        <div style="font-size: 1.2rem; font-weight: bold; color: #00ffcc;">${marketAnalysis.market_price?.toLocaleString() || 'N/A'}</div>
                        <small style="color: var(--text-dim);">Market Price (UGX/kg)</small>
                    </div>
                    <div style="text-align: center; padding: 0.8rem; background: rgba(255,255,255,0.05); border-radius: 8px;">
                        <div style="font-size: 1.2rem; font-weight: bold; color: #fbbf24;">${marketAnalysis.confidence_score?.toFixed(0) || 'N/A'}%</div>
                        <small style="color: var(--text-dim);">Confidence</small>
                    </div>
                    <div style="text-align: center; padding: 0.8rem; background: rgba(255,255,255,0.05); border-radius: 8px;">
                        <div style="font-size: 1.2rem; font-weight: bold; color: #10b981;">${marketAnalysis.negotiation_strategy || 'balanced'}</div>
                        <small style="color: var(--text-dim);">Strategy</small>
                    </div>
                </div>
                <div style="font-size: 0.85rem; color: var(--text-dim); font-style: italic;">
                    🤖 ${marketAnalysis.ai_recommendation || 'Wait for buyer responses to compare offers against market rates.'}
                </div>
            </div>
        ` : '';
        
        resultsContent.innerHTML = `
            <div style="background: rgba(16, 185, 129, 0.08); padding: 1.5rem; border-radius: 12px; border: 1px solid rgba(16, 185, 129, 0.2);">
                <h5 style="color: #10b981; margin: 0 0 0.5rem 0;">📧 Real Emails Sent to ${contactResult.total_contacted} Buyer(s)</h5>
                <p style="color: var(--text-dim); font-size: 0.85rem; margin: 0 0 1rem 0;">
                    ${contactResult.message} Each buyer received a professional email with your crop details and a link to submit their offer.
                </p>
                
                ${buyersHtml}
                ${failedHtml}
                
                <div style="display: flex; gap: 0.8rem; margin-top: 1.5rem; flex-wrap: wrap;">
                    <button onclick="checkBuyerResponses()" style="flex: 1; min-width: 180px; padding: 0.75rem; background: linear-gradient(135deg, #00ffcc 0%, #3b82f6 100%); color: #020617; border: none; border-radius: 8px; font-weight: 600; cursor: pointer;">
                        🔄 Check for Responses
                    </button>
                    <button onclick="viewSentEmails()" style="flex: 1; min-width: 180px; padding: 0.75rem; background: rgba(59, 130, 246, 0.8); color: white; border: none; border-radius: 8px; font-weight: 600; cursor: pointer;">
                        📋 View All Sent Emails
                    </button>
                </div>
                
                ${marketHtml}
            </div>
        `;
        
        resultsDiv.style.display = 'block';
        showNotification('success', '📧 Real emails sent to ' + contactResult.total_contacted + ' buyer(s)! Check back for their responses.');

        // Trigger notification system to refresh immediately
        if (typeof agroNotifications !== 'undefined' && agroNotifications.fetchNotifications) {
            agroNotifications.fetchNotifications();
        }

        // Start auto-polling for responses every 30 seconds
        startResponsePolling();
        
    } catch (error) {
        resultsContent.innerHTML = `
            <div style="background: rgba(239, 68, 68, 0.1); padding: 1rem; border-radius: 8px; border: 1px solid rgba(239, 68, 68, 0.3); color: #ef4444;">
                <strong>❌ Error:</strong> ${error.message}
                <br><small style="color: var(--text-dim); margin-top: 0.5rem;">Check your connection and try again.</small>
            </div>
        `;
        resultsDiv.style.display = 'block';
    } finally {
        button.innerHTML = '🤖 Start AI Negotiation';
        button.disabled = false;
    }
}

async function acceptDeal() {
    const quantity = parseFloat(document.getElementById('crop-quantity').value);
    const cropType = document.getElementById('crop-type').value;
    
    try {
        const response = await fetch('/broker/autonomous-deal', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                farmer_id: "farmer_001",
                crop: cropType,
                quantity: quantity,
                min_acceptable_price: 8000, // Will be dynamic based on negotiation
                auto_accept: true
            })
        });
        
        const data = await response.json();
        
        if (data.results.status === 'deal_executed') {
            showNotification('success', '✅ Deal Executed! Smart contract created and payment secured in escrow.');
            
            // Update UI to show contract details
            document.getElementById('results-content').innerHTML += `
                <div style="background: rgba(16, 185, 129, 0.1); padding: 1rem; border-radius: 8px; margin-top: 1rem; border: 1px solid rgba(16, 185, 129, 0.3);">
                    <h5 style="color: #10b981;">📄 Smart Contract Executed</h5>
                    <small style="color: var(--text-dim); display: block; margin-top: 0.5rem;">
                        Contract: ${data.results.execution_details.contract_address}<br>
                        Transaction: ${data.results.execution_details.transaction_id}<br>
                        Expected Delivery: ${data.results.execution_details.expected_delivery}
                    </small>
                </div>
            `;
        } else {
            showNotification('warning', '⚠️ Deal conditions not met. Continue monitoring for better opportunities.');
        }
    } catch (error) {
        showNotification('error', '❌ Error executing deal: ' + error.message);
    }
}

async function setupPriceMonitoring() {
    const cropType = document.getElementById('crop-type').value;
    const targetPrice = parseFloat(document.getElementById('target-price').value);
    
    try {
        const response = await fetch('/broker/setup-monitoring', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                farmer_id: "farmer_001",
                crops_to_monitor: {
                    [cropType]: { threshold: targetPrice }
                },
                price_thresholds: {
                    [`${cropType}_high`]: targetPrice + 500,
                    [`${cropType}_low`]: targetPrice - 500
                }
            })
        });
        
        if (response.ok) {
            showNotification('success', '📊 Price monitoring activated! You\'ll receive alerts when market conditions change.');
        }
    } catch (error) {
        showNotification('error', '❌ Error setting up monitoring: ' + error.message);
    }
}

function showNotification(type, message) {
    // Create notification element
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed; top: 20px; right: 20px; z-index: 10000;
        padding: 1rem 1.5rem; border-radius: 12px; max-width: 400px;
        background: ${type === 'success' ? 'rgba(16, 185, 129, 0.9)' : 
                     type === 'warning' ? 'rgba(251, 191, 36, 0.9)' : 
                     type === 'error' ? 'rgba(239, 68, 68, 0.9)' : 'rgba(59, 130, 246, 0.9)'};
        color: white; font-weight: 500; animation: slideInRight 0.3s ease;
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 5000);
}

// Add required CSS animation keyframes for farmer interface
if (!document.querySelector('#farmer-animations')) {
    const style = document.createElement('style');
    style.id = 'farmer-animations';
    style.textContent = `
        @keyframes slideInRight {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        @keyframes slideOutRight {
            from { transform: translateX(0); opacity: 1; }
            to { transform: translateX(100%); opacity: 0; }
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    `;
    document.head.appendChild(style);
}

// ==================== BUYER MANAGEMENT FUNCTIONS ====================

function showAddBuyerForm() {
    const form = document.getElementById('add-buyer-form');
    const button = document.getElementById('add-buyer-btn');
    
    form.style.display = 'block';
    button.style.display = 'none';
    
    // Focus on first input
    document.getElementById('buyer-name').focus();
}

function hideAddBuyerForm() {
    const form = document.getElementById('add-buyer-form');
    const button = document.getElementById('add-buyer-btn');
    
    form.style.display = 'none';
    button.style.display = 'block';
    
    // Clear form
    clearBuyerForm();
}

function clearBuyerForm() {
    document.getElementById('buyer-name').value = '';
    document.getElementById('buyer-contact-person').value = '';
    document.getElementById('buyer-email').value = '';
    document.getElementById('buyer-phone').value = '';
    document.getElementById('buyer-notes').value = '';
    document.getElementById('buyer-min-qty').value = '10';
    document.getElementById('buyer-payment-terms').value = '7_days';
    document.getElementById('buyer-quality-bonus').value = 'false';
    
    // Clear multi-select
    const cropsSelect = document.getElementById('buyer-crops');
    for (let option of cropsSelect.options) {
        option.selected = false;
    }
}

async function addBuyerContact() {
    // Get form data
    const buyerData = {
        name: document.getElementById('buyer-name').value.trim(),
        contact_person: document.getElementById('buyer-contact-person').value.trim(),
        email: document.getElementById('buyer-email').value.trim(),
        phone: document.getElementById('buyer-phone').value.trim(),
        preferred_crops: Array.from(document.getElementById('buyer-crops').selectedOptions).map(opt => opt.value),
        payment_terms: document.getElementById('buyer-payment-terms').value,
        minimum_quantity: parseInt(document.getElementById('buyer-min-qty').value),
        quality_bonus: document.getElementById('buyer-quality-bonus').value === 'true',
        notes: document.getElementById('buyer-notes').value.trim(),
        priority: 'high'  // Custom buyers get high priority
    };
    
    // Validation
    if (!buyerData.name || !buyerData.contact_person || !buyerData.email || !buyerData.phone) {
        showNotification('error', '❌ Please fill in all required fields (Name, Contact Person, Email, Phone)');
        return;
    }
    
    if (buyerData.preferred_crops.length === 0) {
        showNotification('error', '❌ Please select at least one preferred crop');
        return;
    }
    
    if (!validateEmail(buyerData.email)) {
        showNotification('error', '❌ Please enter a valid email address');
        return;
    }
    
    try {
        const response = await fetch('/broker/add-buyer-contact', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                farmer_id: 'farmer_001',  // This would come from user session
                buyer_info: buyerData
            })
        });
        
        if (response.ok) {
            const result = await response.json();
            showNotification('success', `✅ Buyer contact "${buyerData.name}" added successfully!`);
            hideAddBuyerForm();
            loadMyBuyers();  // Refresh buyer list
        } else {
            const error = await response.json();
            showNotification('error', `❌ Error adding buyer: ${error.message || 'Unknown error'}`);
        }
    } catch (error) {
        showNotification('error', '❌ Error connecting to server: ' + error.message);
    }
}

async function loadMyBuyers() {
    try {
        const response = await fetch('/broker/my-buyers?farmer_id=farmer_001');
        if (response.ok) {
            const buyers = await response.json();
            displayMyBuyers(buyers.buyers || []);
        }
    } catch (error) {
        console.log('Could not load buyer contacts:', error);
    }
}

function displayMyBuyers(buyers) {
    const buyersList = document.getElementById('my-buyers-list');
    
    if (buyers.length === 0) {
        buyersList.innerHTML = `
            <div style="padding: 2rem; text-align: center; color: var(--text-dim); background: rgba(255,255,255,0.03); border-radius: 10px; border: 1px dashed rgba(255,255,255,0.1);">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">📝</div>
                <strong>No custom buyer contacts yet</strong>
                <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">Add your trusted buyers to get premium prices and faster payments!</p>
            </div>
        `;
        return;
    }
    
    buyersList.innerHTML = buyers.map(buyer => {
        // Encode full buyer object for use in edit/delete callbacks
        const buyerJson = encodeURIComponent(JSON.stringify(buyer));
        const buyerId = buyer.buyer_id;
        return `
        <div style="background: rgba(255,255,255,0.05); padding: 1.5rem; border-radius: 10px; border: 1px solid rgba(255,255,255,0.1);" id="buyer-card-${buyerId}">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1rem;">
                <div>
                    <h5 style="margin: 0; color: #00ffcc; font-size: 1.1rem;">${buyer.name}</h5>
                    <p style="margin: 0.2rem 0; color: var(--text-dim); font-size: 0.9rem;">${buyer.contact_person} • ${buyer.phone}</p>
                    <p style="margin: 0; color: var(--text-dim); font-size: 0.8rem;">${buyer.email}</p>
                </div>
                <div style="display: flex; gap: 0.5rem;">
                    <button onclick="editBuyer(decodeURIComponent('${buyerJson}'))" style="padding: 0.4rem 0.8rem; background: rgba(59, 130, 246, 0.8); color: white; border: none; border-radius: 6px; font-size: 0.8rem; cursor: pointer;">✏️ Edit</button>
                    <button onclick="removeBuyer('${buyerId}', '${buyer.name}')" style="padding: 0.4rem 0.8rem; background: rgba(239, 68, 68, 0.8); color: white; border: none; border-radius: 6px; font-size: 0.8rem; cursor: pointer;">🗑️ Remove</button>
                </div>
            </div>
            <div style="display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 1rem;">
                ${buyer.preferred_crops.map(crop => `<span style="background: rgba(0, 255, 204, 0.2); color: #00ffcc; padding: 0.2rem 0.6rem; border-radius: 15px; font-size: 0.8rem;">${crop}</span>`).join('')}
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; font-size: 0.85rem;">
                <div><strong>Payment:</strong> ${buyer.payment_terms.replace('_', ' ')}</div>
                <div><strong>Min Qty:</strong> ${buyer.minimum_quantity}kg</div>
                <div><strong>Quality Bonus:</strong> ${buyer.quality_bonus ? '✅ Yes' : '⚪ No'}</div>
            </div>
            ${buyer.notes ? `<div style="margin-top: 1rem; padding: 0.8rem; background: rgba(255,255,255,0.03); border-radius: 6px; font-size: 0.85rem; color: var(--text-dim);"><strong>Notes:</strong> ${buyer.notes}</div>` : ''}
        </div>
    `}).join('');
}

function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function editBuyer(buyerJson) {
    // Parse buyer object (passed as JSON string)
    let buyer;
    try { buyer = typeof buyerJson === 'string' ? JSON.parse(buyerJson) : buyerJson; }
    catch(e) { showNotification('error', '❌ Could not load buyer data.'); return; }

    // Remove existing modal if any
    const existing = document.getElementById('edit-buyer-modal');
    if (existing) existing.remove();

    const cropsOptions = ['coffee', 'maize', 'beans', 'rice', 'matooke', 'cocoa', 'vanilla', 'avocado', 'macadamia', 'soya'];
    const currentCrops = buyer.preferred_crops || [];

    const modal = document.createElement('div');
    modal.id = 'edit-buyer-modal';
    modal.style.cssText = `
        position: fixed; inset: 0; z-index: 99999;
        background: rgba(0,0,0,0.75); display: flex;
        align-items: center; justify-content: center; padding: 1rem;
    `;
    modal.innerHTML = `
        <div style="background: #0f1729; border: 1px solid rgba(0,255,204,0.3); border-radius: 16px; padding: 2rem; width: 100%; max-width: 540px; max-height: 90vh; overflow-y: auto;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
                <h4 style="margin: 0; color: #00ffcc;">✏️ Edit Buyer: ${buyer.name}</h4>
                <button onclick="closeEditModal()" style="background: none; border: none; color: #aaa; font-size: 1.4rem; cursor: pointer;">✕</button>
            </div>

            <input type="hidden" id="edit-buyer-id" value="${buyer.buyer_id}">

            <div style="display: grid; gap: 1rem;">
                <div>
                    <label style="display: block; margin-bottom: 0.4rem; font-size: 0.85rem; color: var(--text-dim);">Organisation Name *</label>
                    <input id="edit-buyer-name" type="text" value="${buyer.name}" style="width: 100%; padding: 0.6rem 1rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; font-size: 0.95rem; box-sizing: border-box;">
                </div>
                <div>
                    <label style="display: block; margin-bottom: 0.4rem; font-size: 0.85rem; color: var(--text-dim);">Contact Person *</label>
                    <input id="edit-buyer-contact-person" type="text" value="${buyer.contact_person}" style="width: 100%; padding: 0.6rem 1rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; font-size: 0.95rem; box-sizing: border-box;">
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                    <div>
                        <label style="display: block; margin-bottom: 0.4rem; font-size: 0.85rem; color: var(--text-dim);">Email *</label>
                        <input id="edit-buyer-email" type="email" value="${buyer.email}" style="width: 100%; padding: 0.6rem 1rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; font-size: 0.95rem; box-sizing: border-box;">
                    </div>
                    <div>
                        <label style="display: block; margin-bottom: 0.4rem; font-size: 0.85rem; color: var(--text-dim);">Phone *</label>
                        <input id="edit-buyer-phone" type="tel" value="${buyer.phone}" style="width: 100%; padding: 0.6rem 1rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; font-size: 0.95rem; box-sizing: border-box;">
                    </div>
                </div>
                <div>
                    <label style="display: block; margin-bottom: 0.4rem; font-size: 0.85rem; color: var(--text-dim);">Preferred Crops *</label>
                    <select id="edit-buyer-crops" multiple style="width: 100%; padding: 0.6rem 1rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; font-size: 0.95rem; min-height: 100px; box-sizing: border-box;">
                        ${cropsOptions.map(c => `<option value="${c}" ${currentCrops.includes(c) ? 'selected' : ''}>${c.charAt(0).toUpperCase() + c.slice(1)}</option>`).join('')}
                    </select>
                    <small style="color: var(--text-dim); font-size: 0.78rem;">Hold Ctrl/Cmd to select multiple</small>
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                    <div>
                        <label style="display: block; margin-bottom: 0.4rem; font-size: 0.85rem; color: var(--text-dim);">Payment Terms</label>
                        <select id="edit-buyer-payment-terms" style="width: 100%; padding: 0.6rem 1rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; font-size: 0.95rem; box-sizing: border-box;">
                            <option value="immediate" ${buyer.payment_terms === 'immediate' ? 'selected' : ''}>Immediate</option>
                            <option value="7_days" ${buyer.payment_terms === '7_days' ? 'selected' : ''}>7 Days</option>
                            <option value="14_days" ${buyer.payment_terms === '14_days' ? 'selected' : ''}>14 Days</option>
                            <option value="21_days" ${buyer.payment_terms === '21_days' ? 'selected' : ''}>21 Days</option>
                            <option value="30_days" ${buyer.payment_terms === '30_days' ? 'selected' : ''}>30 Days</option>
                        </select>
                    </div>
                    <div>
                        <label style="display: block; margin-bottom: 0.4rem; font-size: 0.85rem; color: var(--text-dim);">Min Quantity (kg)</label>
                        <input id="edit-buyer-min-qty" type="number" value="${buyer.minimum_quantity}" min="1" style="width: 100%; padding: 0.6rem 1rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; font-size: 0.95rem; box-sizing: border-box;">
                    </div>
                </div>
                <div>
                    <label style="display: block; margin-bottom: 0.4rem; font-size: 0.85rem; color: var(--text-dim);">Quality Bonus</label>
                    <select id="edit-buyer-quality-bonus" style="width: 100%; padding: 0.6rem 1rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; font-size: 0.95rem; box-sizing: border-box;">
                        <option value="true" ${buyer.quality_bonus ? 'selected' : ''}>Yes — pays premium for Grade A</option>
                        <option value="false" ${!buyer.quality_bonus ? 'selected' : ''}>No</option>
                    </select>
                </div>
                <div>
                    <label style="display: block; margin-bottom: 0.4rem; font-size: 0.85rem; color: var(--text-dim);">Notes</label>
                    <textarea id="edit-buyer-notes" rows="3" style="width: 100%; padding: 0.6rem 1rem; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; color: white; font-size: 0.95rem; resize: vertical; box-sizing: border-box;">${buyer.notes || ''}</textarea>
                </div>
            </div>

            <div style="display: flex; gap: 1rem; margin-top: 1.5rem;">
                <button onclick="saveEditBuyer()" style="flex: 1; padding: 0.75rem; background: linear-gradient(135deg, #00cc99 0%, #0066cc 100%); color: white; border: none; border-radius: 8px; font-weight: 600; cursor: pointer; font-size: 0.95rem;">💾 Save Changes</button>
                <button onclick="closeEditModal()" style="padding: 0.75rem 1.5rem; background: rgba(255,255,255,0.1); color: white; border: none; border-radius: 8px; cursor: pointer; font-size: 0.95rem;">Cancel</button>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
    // Close on backdrop click
    modal.addEventListener('click', (e) => { if (e.target === modal) closeEditModal(); });
}

function closeEditModal() {
    const modal = document.getElementById('edit-buyer-modal');
    if (modal) modal.remove();
}

async function saveEditBuyer() {
    const buyerId = document.getElementById('edit-buyer-id').value;
    const updates = {
        name: document.getElementById('edit-buyer-name').value.trim(),
        contact_person: document.getElementById('edit-buyer-contact-person').value.trim(),
        email: document.getElementById('edit-buyer-email').value.trim(),
        phone: document.getElementById('edit-buyer-phone').value.trim(),
        preferred_crops: Array.from(document.getElementById('edit-buyer-crops').selectedOptions).map(o => o.value),
        payment_terms: document.getElementById('edit-buyer-payment-terms').value,
        minimum_quantity: parseInt(document.getElementById('edit-buyer-min-qty').value),
        quality_bonus: document.getElementById('edit-buyer-quality-bonus').value === 'true',
        notes: document.getElementById('edit-buyer-notes').value.trim()
    };

    if (!updates.name || !updates.contact_person || !updates.email || !updates.phone) {
        showNotification('error', '❌ Please fill in all required fields.');
        return;
    }
    if (!validateEmail(updates.email)) {
        showNotification('error', '❌ Please enter a valid email address.');
        return;
    }
    if (updates.preferred_crops.length === 0) {
        showNotification('error', '❌ Please select at least one preferred crop.');
        return;
    }

    try {
        const response = await fetch('/broker/update-buyer', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ farmer_id: 'farmer_001', buyer_id: buyerId, updates })
        });
        const result = await response.json();
        if (response.ok && result.success) {
            showNotification('success', `✅ Buyer "${updates.name}" updated successfully!`);
            closeEditModal();
            loadMyBuyers();
        } else {
            showNotification('error', `❌ Update failed: ${result.message || result.error || 'Unknown error'}`);
        }
    } catch (err) {
        showNotification('error', '❌ Server error: ' + err.message);
    }
}

async function removeBuyer(buyerId, buyerName) {
    if (!confirm(`Are you sure you want to remove "${buyerName}" from your contacts?\n\nThis buyer will no longer be contacted during negotiations.`)) return;

    try {
        const response = await fetch(`/broker/remove-buyer?farmer_id=farmer_001&buyer_id=${encodeURIComponent(buyerId)}`, {
            method: 'DELETE'
        });
        const result = await response.json();
        if (response.ok && result.success) {
            // Animate card removal
            const card = document.getElementById(`buyer-card-${buyerId}`);
            if (card) {
                card.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
                card.style.opacity = '0';
                card.style.transform = 'scale(0.95)';
                setTimeout(() => { loadMyBuyers(); }, 350);
            } else {
                loadMyBuyers();
            }
            showNotification('success', `🗑️ "${buyerName}" removed from your buyer contacts.`);
        } else {
            showNotification('error', `❌ Remove failed: ${result.message || result.error || 'Unknown error'}`);
        }
    } catch (err) {
        showNotification('error', '❌ Server error: ' + err.message);
    }
}

// Check for real buyer responses using /farmer/sent-emails
async function checkBuyerResponses() {
    try {
        showNotification('info', '🔄 Checking for buyer responses...');
        const response = await fetch('/farmer/sent-emails?farmer_id=farmer_001');
        const data = await response.json();
        
        if (!response.ok) {
            showNotification('error', '❌ Error: ' + (data.detail || 'Server error'));
            return;
        }
        
        const emails = data.emails || [];
        const responded = emails.filter(e => e.response !== null);
        const pending = emails.filter(e => e.response === null);
        
        if (emails.length === 0) {
            showNotification('info', '📭 No emails sent yet. Start a negotiation first.');
            return;
        }
        
        if (responded.length > 0) {
            displayBuyerResponses(emails);
            showNotification('success', `📬 ${responded.length} buyer(s) have responded!`);
        } else {
            // Update status badges on existing cards
            updateBuyerStatusBadges(emails);
            showNotification('info', `📭 No responses yet. ${pending.length} buyer(s) still pending. Buyers typically respond within 24-48 hours.`);
        }
    } catch (error) {
        showNotification('error', '❌ Error checking responses: ' + error.message);
    }
}

// Show full sent emails view with response status
async function viewSentEmails() {
    try {
        const response = await fetch('/farmer/sent-emails?farmer_id=farmer_001');
        const data = await response.json();
        const emails = data.emails || [];
        
        if (emails.length === 0) {
            showNotification('info', '📭 No emails sent yet.');
            return;
        }
        
        displayBuyerResponses(emails);
    } catch (error) {
        showNotification('error', '❌ Error: ' + error.message);
    }
}

function displayBuyerResponses(emails) {
    const responded = emails.filter(e => e.response !== null);
    const pending = emails.filter(e => e.response === null);
    
    const responseHtml = `
        <div style="margin-top: 1.5rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <h5 style="color: #00ffcc; margin: 0;">📬 Buyer Email Tracker (${emails.length} sent)</h5>
                <div style="font-size: 0.85rem;">
                    <span style="color: #10b981;">✅ ${responded.length} responded</span> • 
                    <span style="color: #fbbf24;">⏳ ${pending.length} pending</span>
                </div>
            </div>
            
            ${responded.length > 0 ? `
            <div style="margin-bottom: 1rem;">
                <h6 style="color: #10b981; margin: 0 0 0.5rem 0;">✅ Buyers Who Responded</h6>
                ${responded.map(em => {
                    const r = em.response;
                    return `
                    <div style="background: rgba(16, 185, 129, 0.1); padding: 1.2rem; border-radius: 10px; margin-bottom: 0.8rem; border-left: 4px solid #10b981;">
                        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                            <div>
                                <strong style="color: #10b981; font-size: 1rem;">${em.name}</strong>
                                <span style="background: rgba(16, 185, 129, 0.3); color: #10b981; padding: 0.15rem 0.5rem; border-radius: 10px; font-size: 0.7rem; margin-left: 0.5rem;">✅ RESPONDED</span>
                                <div style="color: var(--text-dim); font-size: 0.85rem; margin-top: 0.2rem;">${em.email}</div>
                            </div>
                            <span style="font-size: 0.75rem; color: var(--text-dim);">${r.response_time ? new Date(r.response_time).toLocaleString() : ''}</span>
                        </div>
                        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 0.8rem; margin-top: 0.8rem;">
                            <div style="padding: 0.6rem; background: rgba(255,255,255,0.05); border-radius: 6px; text-align: center;">
                                <div style="font-size: 1.1rem; font-weight: bold; color: #00ffcc;">${(r.offered_price || 0).toLocaleString()}</div>
                                <small style="color: var(--text-dim);">UGX/kg Offered</small>
                            </div>
                            <div style="padding: 0.6rem; background: rgba(255,255,255,0.05); border-radius: 6px; text-align: center;">
                                <div style="font-size: 1.1rem; font-weight: bold; color: #fbbf24;">${r.quantity_wanted || 'N/A'}</div>
                                <small style="color: var(--text-dim);">kg Wanted</small>
                            </div>
                            <div style="padding: 0.6rem; background: rgba(255,255,255,0.05); border-radius: 6px; text-align: center;">
                                <div style="font-size: 1rem; font-weight: bold; color: #3b82f6;">${(r.payment_terms || 'N/A').replace(/_/g, ' ')}</div>
                                <small style="color: var(--text-dim);">Payment</small>
                            </div>
                        </div>
                        ${r.notes ? `<div style="margin-top: 0.6rem; padding: 0.5rem; background: rgba(255,255,255,0.03); border-radius: 6px; font-size: 0.85rem; color: var(--text-dim);"><strong>Notes:</strong> ${r.notes}</div>` : ''}
                        <div style="display: flex; gap: 0.5rem; margin-top: 0.8rem;">
                            <button onclick="acceptBuyerOffer('${em.email}', ${r.offered_price || 0})" style="padding: 0.5rem 1rem; background: linear-gradient(135deg, #10b981 0%, #059669 100%); color: white; border: none; border-radius: 6px; cursor: pointer; font-weight: 600;">✅ Accept Offer</button>
                            <button onclick="contactBuyer('${em.email}')" style="padding: 0.5rem 1rem; background: rgba(59, 130, 246, 0.8); color: white; border: none; border-radius: 6px; cursor: pointer;">💬 Email Buyer</button>
                            ${em.phone ? `<a href="tel:${em.phone}" style="padding: 0.5rem 1rem; background: rgba(16, 185, 129, 0.8); color: white; border: none; border-radius: 6px; cursor: pointer; text-decoration: none; display: inline-flex; align-items: center;">📞 Call</a>` : ''}
                            <button onclick="rejectBuyerOffer('${em.email}')" style="padding: 0.5rem 1rem; background: rgba(239, 68, 68, 0.6); color: white; border: none; border-radius: 6px; cursor: pointer;">❌ Decline</button>
                        </div>
                    </div>`;
                }).join('')}
            </div>
            ` : ''}
            
            ${pending.length > 0 ? `
            <div>
                <h6 style="color: #fbbf24; margin: 0 0 0.5rem 0;">⏳ Awaiting Response</h6>
                ${pending.map(em => `
                    <div style="background: rgba(251, 191, 36, 0.05); padding: 1rem; border-radius: 10px; margin-bottom: 0.5rem; border-left: 4px solid rgba(251, 191, 36, 0.5);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <strong style="color: #fbbf24;">${em.name}</strong>
                                <span style="color: var(--text-dim); font-size: 0.85rem; margin-left: 0.5rem;">${em.email}</span>
                            </div>
                            <div style="display: flex; gap: 0.4rem; align-items: center;">
                                <span style="font-size: 0.75rem; color: var(--text-dim);">Sent: ${new Date(em.sent_at).toLocaleTimeString()}</span>
                                <button onclick="contactBuyer('${em.email}')" style="padding: 0.3rem 0.6rem; background: rgba(59, 130, 246, 0.6); color: white; border: none; border-radius: 4px; font-size: 0.75rem; cursor: pointer;">💬 Follow Up</button>
                            </div>
                        </div>
                    </div>
                `).join('')}
            </div>
            ` : ''}
            
            <div style="margin-top: 1rem; display: flex; gap: 0.8rem;">
                <button onclick="checkBuyerResponses()" style="padding: 0.6rem 1.2rem; background: linear-gradient(135deg, #00ffcc 0%, #3b82f6 100%); color: #020617; border: none; border-radius: 8px; font-weight: 600; cursor: pointer;">
                    🔄 Refresh Responses
                </button>
            </div>
        </div>
    `;
    
    let resultsDiv = document.getElementById('results-content');
    if (resultsDiv) {
        // Append after existing content or replace response section
        const existingTracker = resultsDiv.querySelector('.buyer-tracker-section');
        if (existingTracker) {
            existingTracker.innerHTML = responseHtml;
        } else {
            const trackerDiv = document.createElement('div');
            trackerDiv.className = 'buyer-tracker-section';
            trackerDiv.innerHTML = responseHtml;
            resultsDiv.appendChild(trackerDiv);
        }
    }
}

// Update status badges on per-buyer cards
function updateBuyerStatusBadges(emails) {
    emails.forEach(em => {
        const cardId = 'buyer-email-' + em.email.replace(/[^a-zA-Z0-9]/g, '_');
        const card = document.getElementById(cardId);
        if (card) {
            const statusSpan = card.querySelector('.buyer-status');
            if (statusSpan) {
                if (em.response) {
                    statusSpan.style.color = '#10b981';
                    statusSpan.textContent = '✅ Responded! Offered ' + (em.response.offered_price || 0).toLocaleString() + ' UGX/kg';
                } else {
                    statusSpan.style.color = '#fbbf24';
                    statusSpan.textContent = '⏳ Awaiting response...';
                }
            }
        }
    });
}

// Auto-poll for responses
let responsePollingInterval = null;
function startResponsePolling() {
    if (responsePollingInterval) clearInterval(responsePollingInterval);
    responsePollingInterval = setInterval(async () => {
        try {
            const response = await fetch('/farmer/sent-emails?farmer_id=farmer_001');
            const data = await response.json();
            const emails = data.emails || [];
            updateBuyerStatusBadges(emails);
            const responded = emails.filter(e => e.response !== null);
            if (responded.length > 0) {
                showNotification('success', `📬 ${responded.length} buyer(s) have responded! Click "Check for Responses" to see details.`);
                // Also trigger notification bell refresh
                if (typeof agroNotifications !== 'undefined' && agroNotifications.fetchNotifications) {
                    agroNotifications.fetchNotifications();
                }
                clearInterval(responsePollingInterval);
                responsePollingInterval = null;
            }
        } catch (e) { /* silent */ }
    }, 15000); // Poll every 15s for faster response detection
}

function acceptBuyerOffer(buyerEmail, price) {
    // Create escrow via backend marketplace + optionally on-chain
    const cropType = document.getElementById('crop-type')?.value || 'crops';
    const quantity = parseFloat(document.getElementById('crop-quantity')?.value || '0');

    const doAccept = async () => {
        showNotification('info', '⏳ Creating escrow agreement...');

        try {
            // 1. List the crop on marketplace backend
            const listRes = await fetch('/marketplace/list-crop', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    farmer_id: 'farmer_001',
                    farmer_wallet: typeof AgroBlockchain !== 'undefined' ? AgroBlockchain.walletAddress || '' : '',
                    crop_type: cropType,
                    quantity: quantity,
                    price_per_kg: price,
                    quality: 'Grade A',
                    location: 'Uganda'
                })
            });
            const listData = await listRes.json();
            const listingId = listData.listing?.id;

            // 2. Record buyer offer
            await fetch('/marketplace/make-offer', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    listing_id: listingId,
                    buyer_wallet: buyerEmail, // Using email as identifier until buyer connects wallet
                    offered_price: price,
                    quantity: quantity
                })
            });

            // 3. Accept the offer (creates trade in ESCROWED state)
            const acceptRes = await fetch('/marketplace/accept-offer', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    listing_id: listingId,
                    buyer_wallet: buyerEmail
                })
            });
            const acceptData = await acceptRes.json();

            if (acceptData.status === 'success') {
                const trade = acceptData.trade;
                showNotification('success', `🎉 Escrow created! Trade #${trade.id} — ${trade.total_value.toLocaleString()} UGX locked.`);

                // Show trade details in results
                const resultsContent = document.getElementById('results-content');
                if (resultsContent) {
                    resultsContent.innerHTML += `
                        <div style="background: rgba(16, 185, 129, 0.1); padding: 1.5rem; border-radius: 12px; margin-top: 1rem; border: 1px solid rgba(16, 185, 129, 0.3);">
                            <h5 style="color: #10b981;">📄 Trade Agreement #${trade.id}</h5>
                            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 0.8rem; margin-top: 0.8rem;">
                                <div style="padding: 0.6rem; background: rgba(255,255,255,0.05); border-radius: 6px; text-align: center;">
                                    <div style="font-size: 1.1rem; font-weight: bold; color: #00ffcc;">ESCROWED</div>
                                    <small style="color: var(--text-dim);">Status</small>
                                </div>
                                <div style="padding: 0.6rem; background: rgba(255,255,255,0.05); border-radius: 6px; text-align: center;">
                                    <div style="font-size: 1.1rem; font-weight: bold; color: #fbbf24;">${trade.total_value.toLocaleString()}</div>
                                    <small style="color: var(--text-dim);">UGX in Escrow</small>
                                </div>
                                <div style="padding: 0.6rem; background: rgba(255,255,255,0.05); border-radius: 6px; text-align: center;">
                                    <div style="font-size: 1.1rem; font-weight: bold; color: #3b82f6;">${trade.quantity} kg</div>
                                    <small style="color: var(--text-dim);">Quantity</small>
                                </div>
                            </div>
                            <div style="margin-top: 0.8rem; font-size: 0.85rem; color: var(--text-dim);">
                                <strong>Buyer:</strong> ${buyerEmail}<br>
                                <strong>Next:</strong> Mark as shipped once crop is dispatched.<br>
                                ${acceptData.on_chain ? '<span style="color: #10b981;">⛓️ On-chain escrow active</span>' : '<span style="color: #fbbf24;">⚠️ Off-chain escrow — deploy contracts for on-chain security</span>'}
                            </div>
                            <div style="display: flex; gap: 0.5rem; margin-top: 1rem;">
                                <button onclick="markTradeShipped(${trade.id})" style="padding: 0.5rem 1rem; background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%); color: white; border: none; border-radius: 6px; cursor: pointer; font-weight: 600;">🚚 Mark Shipped</button>
                            </div>
                        </div>
                    `;
                }

                // Try on-chain listing if blockchain is connected
                if (typeof AgroBlockchain !== 'undefined' && AgroBlockchain.isConnected()) {
                    try {
                        const onChainResult = await AgroBlockchain.listCropOnChain(
                            cropType, quantity, price / 1e18, // Convert UGX concept to ETH placeholder
                            new Date().toISOString(),
                            new Date(Date.now() + 30*24*60*60*1000).toISOString(),
                            'Grade A', 'Uganda', false, ''
                        );
                        if (onChainResult.success) {
                            showNotification('success', `⛓️ On-chain listing created! TX: ${onChainResult.txHash.slice(0, 10)}...`);
                        }
                    } catch (e) { /* On-chain is optional enhancement */ }
                }
            } else {
                showNotification('error', `❌ Error: ${acceptData.error || 'Failed to create trade'}`);
            }
        } catch (error) {
            showNotification('error', '❌ Error creating escrow: ' + error.message);
        }
    };

    doAccept();
}

async function markTradeShipped(tradeId) {
    try {
        const res = await fetch('/marketplace/mark-shipped', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ trade_id: tradeId })
        });
        const data = await res.json();
        if (data.status === 'success') {
            showNotification('success', `🚚 Trade #${tradeId} marked as shipped!`);
        } else {
            showNotification('error', data.error || 'Failed to update trade');
        }
    } catch (err) {
        showNotification('error', '❌ ' + err.message);
    }
}

function rejectBuyerOffer(buyerEmail) {
    if (confirm(`Decline the offer from ${buyerEmail}? You can still contact them later.`)) {
        showNotification('info', `Offer from ${buyerEmail} declined.`);
    }
}

function contactBuyer(buyerEmail) {
    const crop = document.getElementById('crop-type')?.value || 'crops';
    window.open(`mailto:${encodeURIComponent(buyerEmail)}?subject=${encodeURIComponent('AgroAgent Uganda - Regarding your offer for ' + crop)}&body=${encodeURIComponent('Hello,\n\nThank you for your interest in my crop offering on AgroAgent Uganda. I would like to discuss the details further.\n\nBest regards,\nAgroAgent Farmer')}`);
}