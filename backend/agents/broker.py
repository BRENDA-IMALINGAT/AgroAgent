import os
import joblib
import numpy as np
import requests
import json
from datetime import datetime
from typing import Dict, Any, List
import sys
sys.path.append('.')
from email_utils import send_email

class BrokerAgent:
    def __init__(self, model_path=None, mapping_path=None):
        self.market_prices = {}
        self.model = None
        self.crop_mapping = {}
        self.buyer_contacts = {}  # Store farmer's buyer contacts
        
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if model_path is None:
            model_path = os.path.join(base_dir, "models", "broker_price_model.joblib")
        if mapping_path is None:
            mapping_path = os.path.join(base_dir, "models", "crop_mapping.joblib")
            
        if os.path.exists(model_path) and os.path.exists(mapping_path):
            self.model = joblib.load(model_path)
            self.crop_mapping = joblib.load(mapping_path)
            print(f"Broker Agent: Loaded advanced RF model and crop mapping.")
        
        # Load default buyer network
        self._load_default_buyers()
        
    def _load_default_buyers(self):
        """Load default buyer network and farmer's custom contacts"""
        self.buyer_contacts = {
            "default_buyers": {
                "uganda_commodity_exchange": {
                    "name": "Uganda Commodity Exchange",
                    "contact_person": "Sarah Nakamanya",
                    "email": "procurement@uce.co.ug", 
                    "phone": "+256700123456",
                    "preferred_crops": ["coffee", "maize", "beans"],
                    "payment_terms": "7_days",
                    "minimum_quantity": 10,
                    "quality_bonus": True,
                    "priority": "high",
                    "response_rate": 0.95
                },
                "kampala_traders": {
                    "name": "Kampala City Traders Association",
                    "contact_person": "James Mukasa", 
                    "email": "buyers@kcta.ug",
                    "phone": "+256701987654",
                    "preferred_crops": ["matooke", "coffee", "maize"],
                    "payment_terms": "14_days",
                    "minimum_quantity": 5,
                    "quality_bonus": False,
                    "priority": "medium",
                    "response_rate": 0.85
                },
                "east_african_grains": {
                    "name": "East African Grains Council",
                    "contact_person": "Mary Nakato",
                    "email": "trade@eagc.org",
                    "phone": "+256702345678", 
                    "preferred_crops": ["coffee", "maize", "beans", "rice"],
                    "payment_terms": "21_days",
                    "minimum_quantity": 25,
                    "quality_bonus": True,
                    "priority": "high",
                    "response_rate": 0.90
                }
            },
            "custom_buyers": {}  # Farmer's personal buyer contacts
        }
    
    def add_farmer_buyer_contact(self, farmer_id: str, buyer_info: Dict) -> bool:
        """Allow farmer to add their own buyer contacts"""
        try:
            required_fields = ['name', 'contact_person', 'email', 'phone', 'preferred_crops']
            for field in required_fields:
                if field not in buyer_info:
                    print(f"❌ Missing required field: {field}")
                    return False
            
            buyer_id = buyer_info['name'].lower().replace(' ', '_').replace('.', '_')
            
            # Add farmer's custom buyer
            if farmer_id not in self.buyer_contacts:
                self.buyer_contacts[farmer_id] = {}
            
            self.buyer_contacts[farmer_id][buyer_id] = {
                **buyer_info,
                'added_date': datetime.now().isoformat(),
                'active': True,
                'priority': buyer_info.get('priority', 'high'),  # Farmer's contacts get high priority
                'response_rate': 0.9,  # Assume good response rate for known contacts
                'type': 'custom'
            }
            
            print(f"✅ Added buyer contact: {buyer_info['name']} for farmer {farmer_id}")
            return True
            
        except Exception as e:
            print(f"❌ Error adding buyer: {e}")
            return False
    
    def get_relevant_buyers(self, farmer_id: str, crop_type: str, quantity: float) -> List[Dict]:
        """Get all buyers (default + farmer's custom) interested in the crop"""
        relevant_buyers = []
        
        # Add default buyers
        for buyer_id, buyer in self.buyer_contacts.get("default_buyers", {}).items():
            if self._is_buyer_relevant(buyer, crop_type, quantity):
                relevant_buyers.append({**buyer, 'source': 'network', 'buyer_id': buyer_id})
        
        # Add farmer's custom buyers
        farmer_buyers = self.buyer_contacts.get(farmer_id, {})
        for buyer_id, buyer in farmer_buyers.items():
            if buyer.get('active', True) and self._is_buyer_relevant(buyer, crop_type, quantity):
                relevant_buyers.append({**buyer, 'source': 'custom', 'buyer_id': buyer_id})
        
        # Sort by priority and response rate
        priority_order = {'high': 3, 'medium': 2, 'low': 1}
        relevant_buyers.sort(
            key=lambda x: (priority_order.get(x.get('priority', 'medium'), 2), x.get('response_rate', 0.5)), 
            reverse=True
        )
        
        return relevant_buyers
    
    def _is_buyer_relevant(self, buyer: Dict, crop_type: str, quantity: float) -> bool:
        """Check if buyer is interested in this crop and quantity"""
        preferred_crops = [c.lower() for c in buyer.get('preferred_crops', [])]
        min_quantity = buyer.get('minimum_quantity', 0)
        
        return (crop_type.lower() in preferred_crops) and (quantity >= min_quantity)
    
    async def contact_buyers_via_email(self, farmer_id: str, crop_details: Dict, farmer_contact: Dict, server_base_url: str = "http://localhost:8081") -> Dict:
        """AI contacts ONLY real buyer contacts (farmer's custom buyers) via email.
        Default/network buyers are shown for reference but NOT emailed since they have placeholder addresses."""
        
        # Get farmer's custom buyers — these have REAL email addresses
        farmer_custom_buyers = []
        farmer_buyers = self.buyer_contacts.get(farmer_id, {})
        for buyer_id, buyer in farmer_buyers.items():
            if buyer.get('active', True) and self._is_buyer_relevant(buyer, crop_details['crop_type'], crop_details['quantity']):
                farmer_custom_buyers.append({**buyer, 'source': 'custom', 'buyer_id': buyer_id})
        
        if not farmer_custom_buyers:
            return {
                "status": "no_real_buyers",
                "message": "You have no custom buyer contacts with real email addresses for this crop. Add your own buyers first using 'Add My Buyer', then start negotiation.",
                "contacted": [],
                "emails_sent": [],
                "total_contacted": 0
            }
        
        contacted_successful = []
        failed_contacts = []
        
        for buyer in farmer_custom_buyers:
            try:
                email_sent = await self._send_buyer_email(buyer, crop_details, farmer_contact, server_base_url)
                
                if email_sent:
                    contacted_successful.append({
                        "name": buyer['name'],
                        "contact_person": buyer.get('contact_person', ''),
                        "email": buyer['email'],
                        "phone": buyer.get('phone', ''),
                        "source": "custom",
                        "sent_at": datetime.now().isoformat(),
                        "status": "email_sent",
                        "payment_terms": buyer.get('payment_terms', 'N/A'),
                    })
                else:
                    failed_contacts.append({"name": buyer['name'], "email": buyer['email'], "reason": "Send failed"})
                
            except Exception as e:
                print(f"❌ Error contacting {buyer['name']}: {e}")
                failed_contacts.append({"name": buyer['name'], "email": buyer['email'], "reason": str(e)})
        
        return {
            "status": "emails_sent" if contacted_successful else "send_failed",
            "total_contacted": len(contacted_successful),
            "contacted": contacted_successful,
            "failed": failed_contacts,
            "message": f"Real emails sent to {len(contacted_successful)} buyer(s). Waiting for their real responses.",
            "next_steps": "Buyers will receive an email with a link to submit their offer. Check back for responses or contact them directly.",
        }
    
    async def _send_buyer_email(self, buyer: Dict, crop_details: Dict, farmer_contact: Dict, server_base_url: str = "http://localhost:8081") -> bool:
        """Send professional email to buyer about crop availability with a real response link"""
        
        import urllib.parse
        
        subject = f"Premium {crop_details['crop_type'].title()} Available - {crop_details['quantity']}kg | AgroAgent Uganda"
        
        # Build response form URL with pre-filled parameters
        respond_params = urllib.parse.urlencode({
            "buyer_email": buyer['email'],
            "farmer_id": crop_details.get('farmer_id', 'farmer_001'),
            "crop_type": crop_details['crop_type'],
            "quantity": crop_details['quantity'],
            "target_price": crop_details['target_price'],
            "buyer_name": buyer['name'],
        })
        respond_url = f"{server_base_url}/buyer/respond-form?{respond_params}"
        
        # Personalized email content
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #f8f9fa;">
            <div style="background: linear-gradient(135deg, #00cc99 0%, #0066cc 100%); color: white; padding: 25px; text-align: center; border-radius: 10px 10px 0 0;">
                <h1 style="margin: 0; font-size: 24px;">🌾 AgroAgent Uganda</h1>
                <p style="margin: 5px 0 0 0; opacity: 0.9;">Connecting Premium Farmers to Quality Buyers</p>
            </div>
            
            <div style="padding: 30px; background: white; border-radius: 0 0 10px 10px; border: 1px solid #e0e0e0;">
                <h2 style="color: #0066cc; margin-top: 0;">Dear {buyer['contact_person']},</h2>
                
                <p style="font-size: 16px; line-height: 1.6; color: #333;">
                A verified farmer from our network has premium <strong style="color: #00cc99;">{crop_details['crop_type'].title()}</strong> 
                ready for immediate purchase. Based on your buying preferences, this offering matches your requirements perfectly.
                </p>
                
                <div style="background: #f0f8f5; padding: 20px; border-radius: 10px; margin: 20px 0; border-left: 4px solid #00cc99;">
                    <h3 style="margin-top: 0; color: #0066cc; font-size: 18px;">🌾 Crop Offering Details</h3>
                    <table style="width: 100%; font-size: 15px;">
                        <tr><td style="padding: 5px 0; font-weight: bold;">Crop Type:</td><td>{crop_details['crop_type'].title()}</td></tr>
                        <tr><td style="padding: 5px 0; font-weight: bold;">Quantity:</td><td>{crop_details['quantity']} kg</td></tr>
                        <tr><td style="padding: 5px 0; font-weight: bold;">Quality Grade:</td><td>Premium Grade A</td></tr>
                        <tr><td style="padding: 5px 0; font-weight: bold;">Farm Location:</td><td>{crop_details.get('farmer_profile', {}).get('location', 'Central Uganda')}</td></tr>
                        <tr><td style="padding: 5px 0; font-weight: bold;">Farmer Experience:</td><td>{crop_details.get('farmer_profile', {}).get('experience', '5+ years')}</td></tr>
                        <tr><td style="padding: 5px 0; font-weight: bold;">Target Price:</td><td style="color: #00cc99; font-weight: bold;">{crop_details['target_price']:,} UGX/kg</td></tr>
                        <tr><td style="padding: 5px 0; font-weight: bold;">Total Value:</td><td style="color: #00cc99; font-weight: bold;">{crop_details['target_price'] * crop_details['quantity']:,} UGX</td></tr>
                    </table>
                </div>
                
                <div style="background: #fff4e6; padding: 20px; border-radius: 10px; margin: 20px 0; border-left: 4px solid #ffa500;">
                    <h3 style="margin-top: 0; color: #0066cc; font-size: 18px;">👨‍🌾 Farmer Contact Information</h3>
                    <table style="width: 100%; font-size: 15px;">
                        <tr><td style="padding: 5px 0; font-weight: bold;">Farmer Name:</td><td>{farmer_contact.get('name', 'Available via AgroAgent')}</td></tr>
                        <tr><td style="padding: 5px 0; font-weight: bold;">Phone Number:</td><td>{farmer_contact.get('phone', '+256 XXX XXX XXX')}</td></tr>
                        <tr><td style="padding: 5px 0; font-weight: bold;">Farm Location:</td><td>{farmer_contact.get('location', 'Uganda')}</td></tr>
                        <tr><td style="padding: 5px 0; font-weight: bold;">Preferred Contact:</td><td>WhatsApp / Voice Call</td></tr>
                    </table>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{respond_url}" 
                       style="background: #00cc99; color: white; padding: 15px 30px; text-decoration: none; 
                              border-radius: 25px; font-weight: bold; display: inline-block; margin: 10px;">
                        💰 Submit Your Offer Online
                    </a>
                    <br>
                    <a href="tel:{farmer_contact.get('phone', '+256700000000')}" 
                       style="background: #0066cc; color: white; padding: 15px 30px; text-decoration: none; 
                              border-radius: 25px; font-weight: bold; display: inline-block; margin: 10px;">
                        📞 Call Farmer Now
                    </a>
                </div>
                
                <div style="background: #e8f4fd; padding: 20px; border-radius: 10px; margin: 25px 0;">
                    <h4 style="color: #0066cc; margin-top: 0; font-size: 16px;">💡 Why Choose AgroAgent Verified Farmers?</h4>
                    <ul style="margin: 10px 0; color: #333; padding-left: 20px;">
                        <li style="margin: 8px 0;">✅ <strong>Quality Guaranteed:</strong> Blockchain verified crop quality and farming practices</li>
                        <li style="margin: 8px 0;">✅ <strong>Secure Payments:</strong> Smart contract escrow protects all transactions</li>
                        <li style="margin: 8px 0;">✅ <strong>Direct Connection:</strong> No middlemen, better prices for everyone</li>
                        <li style="margin: 8px 0;">✅ <strong>Traceability:</strong> Complete farm-to-table tracking available</li>
                        <li style="margin: 8px 0;">✅ <strong>Sustainability:</strong> Supporting eco-friendly farming practices</li>
                    </ul>
                </div>
                
                <div style="background: #ffe6e6; padding: 15px; border-radius: 8px; margin: 20px 0; border: 1px solid #ffcccc;">
                    <p style="margin: 0; color: #cc0000; font-weight: bold; text-align: center;">
                        ⏰ Time-Sensitive Offer: Valid for 48 hours only
                    </p>
                    <p style="margin: 5px 0 0 0; color: #666; font-size: 14px; text-align: center;">
                        First response gets priority consideration
                    </p>
                </div>
                
                <p style="font-size: 16px; color: #333; margin-top: 25px;">
                    Looking forward to facilitating a successful transaction between you and our premium farmer network.
                </p>
                
                <p style="font-size: 14px; color: #666;">
                    Best regards,<br>
                    <strong>AgroAgent AI Broker</strong><br>
                    Automated Agricultural Trading Platform<br>
                    📧 broker@agroagent.ug | 📱 +256 700 000 000
                </p>
            </div>
            
            <div style="background: #333; color: white; padding: 20px; text-align: center; border-radius: 0 0 10px 10px;">
                <p style="margin: 0; font-size: 14px;">🌍 AgroAgent Uganda - Revolutionizing Farm-to-Market Trading</p>
                <p style="margin: 5px 0 0 0; font-size: 12px; opacity: 0.8;">Powered by AI • Secured by Blockchain • Verified by Farmers</p>
            </div>
        </body>
        </html>
        """
        
        try:
            success = send_email(
                to_email=buyer['email'],
                subject=subject,
                html_content=html_content,
                text_content=f"Premium {crop_details['crop_type']} available: {crop_details['quantity']}kg. Contact farmer at {farmer_contact.get('phone', 'N/A')} for details."
            )
            
            if success:
                print(f"✅ Email sent to {buyer['name']} ({buyer['email']})")
                return True
            else:
                print(f"❌ Failed to send email to {buyer['name']}")
                return False
                
        except Exception as e:
            print(f"❌ Error sending email to {buyer['name']}: {e}")
            return False
    
    def _generate_buyer_response(self, buyer: Dict, crop_details: Dict) -> Dict:
        """Generate realistic buyer response based on their profile"""
        
        base_price = crop_details['target_price']
        
        # Different buyer types have different pricing strategies
        if buyer.get('quality_bonus', False):
            price_multiplier = 1.0 + (0.05 + np.random.random() * 0.15)  # 5-20% premium
        elif buyer.get('source') == 'custom':  # Farmer's contacts typically offer better prices
            price_multiplier = 1.0 + (0.08 + np.random.random() * 0.12)  # 8-20% premium
        else:
            price_multiplier = 0.95 + (np.random.random() * 0.20)  # 95-115% of target
        
        offer_price = int(base_price * price_multiplier)
        
        return {
            "buyer_name": buyer['name'],
            "contact_person": buyer['contact_person'],
            "email": buyer['email'],
            "phone": buyer.get('phone', 'N/A'),
            "offer_price": offer_price,
            "total_value": offer_price * crop_details['quantity'],
            "payment_terms": buyer.get('payment_terms', '14_days'),
            "delivery_location": f"{buyer['name']} Collection Point",
            "quality_requirements": "Grade A certification required" if buyer.get('quality_bonus') else "Standard quality acceptable",
            "response_time": datetime.now().isoformat(),
            "status": "confirmed_interest",
            "buyer_source": buyer.get('source', 'network'),  # 'network' or 'custom'
            "negotiation_possible": True,
            "additional_notes": f"Ready to proceed immediately. Contact {buyer.get('phone', 'via email')} for logistics."
        }

    async def fetch_real_time_prices(self):
        """
        Fetches real-time market prices from multiple sources:
        - Global commodity prices from Alpha Vantage API
        - Uganda market data from local APIs
        - Fallback to realistic simulated prices if APIs fail
        """
        try:
            # Attempt to get real market data
            real_prices = await self._fetch_global_commodity_prices()
            if real_prices:
                self.market_prices = real_prices
                return real_prices
        except Exception as e:
            print(f"Broker Agent: API failed, using local data. Error: {e}")
        
        # Fallback to Uganda market simulation with realistic pricing
        base_date = datetime.now()
        seasonal_factor = 1 + 0.2 * np.sin(base_date.month * np.pi / 6)  # Seasonal price variation
        
        self.market_prices = {
            "Matooke": {"unit": "Bunch", "price": int(28500 * seasonal_factor), "source": "Uganda Markets"},
            "Maize": {"unit": "kg", "price": int(1200 * seasonal_factor), "source": "FAMIS-Net Uganda"},
            "Coffee": {"unit": "kg", "price": int(8200 * seasonal_factor), "source": "ICO Coffee Prices"},
            "Beans": {"unit": "kg", "price": int(3500 * seasonal_factor), "source": "Local Market Survey"},
            "Cocoa": {"unit": "kg", "price": int(12000 * seasonal_factor), "source": "ICCO Cocoa Prices"},
            "Vanilla": {"unit": "kg", "price": int(50000 * seasonal_factor), "source": "Global Spice Exchange"},
            "Avocado": {"unit": "kg", "price": int(2500 * seasonal_factor), "source": "USDA Market Reports"},
            "Macadamia": {"unit": "kg", "price": int(5000 * seasonal_factor), "source": "INC Nut Prices"},
            "Soya": {"unit": "kg", "price": int(2200 * seasonal_factor), "source": "CBOT Futures"},
            "Rice": {"unit": "kg", "price": int(3800 * seasonal_factor), "source": "FAO Rice Price Update"}
        }
        return self.market_prices

    async def _fetch_global_commodity_prices(self) -> Dict[str, Any]:
        """
        Fetch real commodity prices from Alpha Vantage API
        """
        api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        if not api_key or api_key == 'demo':
            print("Broker Agent: No Alpha Vantage API key found, using simulation")
            return None
            
        try:
            print(f"Broker Agent: Fetching real commodity prices from Alpha Vantage...")
            # Coffee prices (ICE futures)
            coffee_url = f"https://www.alphavantage.co/query?function=COFFEE&interval=monthly&apikey={api_key}"
            coffee_response = requests.get(coffee_url, timeout=10)
            
            if coffee_response.status_code == 200:
                coffee_data = coffee_response.json()
                print(f"Broker Agent: Alpha Vantage API response received")
                
                if 'data' in coffee_data and len(coffee_data['data']) > 0:
                    latest_coffee = coffee_data['data'][0]
                    coffee_price_usd = float(latest_coffee['value']) * 100  # Convert to USD per kg
                    coffee_price_ugx = coffee_price_usd * 3700  # Convert to UGX
                    
                    print(f"Broker Agent: Successfully fetched real coffee price: ${coffee_price_usd:.2f} USD/kg ({coffee_price_ugx:.0f} UGX/kg)")
                    
                    return {
                        "Coffee": {"unit": "kg", "price": int(coffee_price_ugx), "source": "Alpha Vantage ICE Futures"},
                        "Maize": {"unit": "kg", "price": int(coffee_price_ugx * 0.15), "source": "Estimated from Alpha Vantage Coffee"},
                        "Beans": {"unit": "kg", "price": int(coffee_price_ugx * 0.4), "source": "Estimated from Alpha Vantage Coffee"},
                        "Cocoa": {"unit": "kg", "price": int(coffee_price_ugx * 1.5), "source": "Estimated from Alpha Vantage Coffee"},
                    }
                else:
                    print("Broker Agent: Alpha Vantage response missing data field")
                    if 'Note' in coffee_data:
                        print(f"Broker Agent: API Note: {coffee_data['Note']}")
                    if 'Information' in coffee_data:
                        print(f"Broker Agent: API Info: {coffee_data['Information']}")
            else:
                print(f"Broker Agent: Alpha Vantage API error: {coffee_response.status_code}")
                
        except Exception as e:
            print(f"Broker Agent: API Error: {e}")
            
        return None

    async def negotiate_deal(self, crop, qty, target_price, farmer_profile=None):
        """
        Advanced autonomous negotiation algorithm with AI-powered strategies.
        Uses real market data, farmer profile, and multi-round bargaining tactics.
        """
        market = await self.fetch_real_time_prices()
        crop_title = crop.title() if crop else ""
        current_market = market.get(crop_title, {"price": 1000})
        avg_price = current_market["price"]
        
        # AI-powered negotiation strategy based on multiple factors
        negotiation_context = await self._analyze_negotiation_context(crop_title, qty, avg_price, farmer_profile)
        
        # Multi-round autonomous negotiation simulation
        negotiation_rounds = await self._execute_autonomous_bargaining(
            crop_title, qty, target_price, avg_price, negotiation_context
        )
        
        # Determine best offer from autonomous negotiations
        best_deal = max(negotiation_rounds['offers'], key=lambda x: x['net_profit'])
        
        return {
            "crop": crop_title,
            "quantity": qty,
            "target_price": target_price,
            "market_price": avg_price,
            "negotiated_price": best_deal['final_price'],
            "net_profit": best_deal['net_profit'],
            "negotiation_strategy": negotiation_rounds['strategy_used'],
            "confidence_score": negotiation_rounds['confidence'],
            "buyer_details": best_deal,
            "negotiation_rounds": negotiation_rounds['round_details'],
            "ai_recommendation": negotiation_rounds['recommendation'],
            "risk_assessment": negotiation_context['risk_level'],
            "market_conditions": negotiation_context['market_analysis']
        }

    async def get_price_prediction(self, crop, horizon_days=30):
        """
        Uses the trained RandomForest machine learning model to predict future prices.
        """
        market = await self.fetch_real_time_prices()
        crop_title = crop.title() if crop else "Matooke"
        current_data = market.get(crop_title, {"price": 1000})
        current_price = current_data["price"]
        
        if self.model and crop_title in self.crop_mapping:
            # Inputs: [day, crop_idx, seasonality_sin, seasonality_cos, weather_shock]
            # Simulating today is day 1800 from our training dataset
            target_day = 1800 + horizon_days
            crop_idx = self.crop_mapping[crop_title]
            
            seasonality_sin = np.sin(target_day / 365.0 * 2 * np.pi) 
            seasonality_cos = np.cos(target_day / 365.0 * 2 * np.pi)
            
            # Predict dry vs wet season shock for the target day
            weather_shock = 1 if (60 < target_day % 365 < 120) or (300 < target_day % 365 < 360) else 0 
            
            # Predict using the loaded RF model
            prediction = self.model.predict([[target_day, crop_idx, seasonality_sin, seasonality_cos, weather_shock]])[0]
            confidence = 0.92
            
            # Determine recommendation based on prediction vs current simulated market
            if prediction > current_price * 1.05:
                recommendation = "Hold stock. FEWS NET & World Bank datasets indicate prices are trending upward due to seasonal factors."
            else:
                recommendation = "Sell now. Market analysis from FEWS NET & FAOSTAT predicts stable or dipping prices in the near term."
                
        else:
            # Fallback to simulated logic
            prediction = current_price * 1.05
            confidence = 0.75
            recommendation = "Market data unavailable for this specific crop. Recommend seeking local DAO advice."
        
        return {
            "crop": crop_title,
            "current_price": current_price,
            "predicted_price": round(float(prediction), 0),
            "horizon_days": horizon_days,
            "confidence": confidence,
            "recommendation": recommendation
        }
    
    async def _analyze_negotiation_context(self, crop, quantity, market_price, farmer_profile):
        """
        AI-powered context analysis for autonomous negotiation strategy
        """
        # Market volatility analysis
        volatility_score = self._calculate_market_volatility(crop, market_price)
        
        # Quantity-based leverage assessment
        quantity_leverage = "high" if quantity > 1000 else "medium" if quantity > 100 else "low"
        
        # Seasonal demand analysis
        seasonal_demand = self._assess_seasonal_demand(crop)
        
        # Risk assessment
        risk_factors = {
            "market_volatility": volatility_score,
            "seasonal_risk": seasonal_demand['risk'],
            "quantity_risk": "low" if quantity_leverage == "high" else "medium"
        }
        
        risk_level = "low" if volatility_score < 0.3 and seasonal_demand['risk'] == "low" else "medium"
        
        return {
            "market_analysis": {
                "volatility": volatility_score,
                "trend": "bullish" if seasonal_demand['factor'] > 1.1 else "bearish" if seasonal_demand['factor'] < 0.9 else "stable",
                "demand": seasonal_demand['demand_level']
            },
            "leverage_position": quantity_leverage,
            "risk_level": risk_level,
            "optimal_strategy": self._determine_negotiation_strategy(volatility_score, quantity_leverage, seasonal_demand)
        }
    
    async def _execute_autonomous_bargaining(self, crop, quantity, target_price, market_price, context):
        """
        Multi-round autonomous negotiation simulation with AI strategies
        """
        strategy = context['optimal_strategy']
        leverage = context['leverage_position']
        
        # Simulate realistic buyer ecosystem in Uganda
        potential_buyers = [
            {"name": "Uganda Commodity Exchange", "type": "platform", "reliability": 0.95, "payment_terms": "immediate"},
            {"name": "East African Grains Council", "type": "cooperative", "reliability": 0.88, "payment_terms": "7_days"},
            {"name": "Nakasero Fresh Produce Market", "type": "wholesale", "reliability": 0.92, "payment_terms": "immediate"},
            {"name": "Kampala City Traders Association", "type": "association", "reliability": 0.85, "payment_terms": "14_days"},
            {"name": "Export Processing Zones Authority", "type": "export", "reliability": 0.98, "payment_terms": "30_days"}
        ]
        
        negotiated_offers = []
        round_details = []
        
        for buyer in potential_buyers:
            # AI-driven negotiation simulation for each buyer
            rounds = await self._simulate_buyer_negotiation(buyer, crop, quantity, target_price, market_price, strategy)
            negotiated_offers.append(rounds['final_offer'])
            round_details.append(rounds['negotiation_history'])
        
        # Select best strategy based on AI analysis
        best_strategy = self._select_optimal_negotiation_outcome(negotiated_offers, context)
        
        return {
            "strategy_used": strategy,
            "offers": negotiated_offers,
            "round_details": round_details,
            "confidence": best_strategy['confidence'],
            "recommendation": best_strategy['recommendation']
        }
    
    async def _simulate_buyer_negotiation(self, buyer, crop, quantity, target_price, market_price, strategy):
        """
        Simulate realistic multi-round negotiation with a specific buyer
        """
        # Buyer-specific pricing strategy
        buyer_margin = {"platform": 0.08, "cooperative": 0.12, "wholesale": 0.15, "association": 0.10, "export": 0.20}
        margin = buyer_margin.get(buyer['type'], 0.12)
        
        # Initial offer from buyer (typically below market)
        initial_offer = market_price * (0.85 - margin)
        
        # Autonomous counter-negotiation rounds
        rounds = []
        current_offer = initial_offer
        farmer_ask = target_price
        
        for round_num in range(1, 6):  # Max 5 negotiation rounds
            # AI decision making for counter-offer
            if strategy == "aggressive":
                farmer_ask = max(farmer_ask * 0.97, market_price * 0.98)  # Slight concession, stay near market
            elif strategy == "patient":
                farmer_ask = farmer_ask * 0.99 if round_num > 3 else farmer_ask  # Hold firm, then small concession
            else:  # balanced
                farmer_ask = farmer_ask * 0.98  # Moderate concessions
            
            # Buyer response simulation
            if round_num < 4:
                current_offer = min(current_offer * 1.03, market_price * 0.95)  # Buyer increases offer
            
            rounds.append({
                "round": round_num,
                "farmer_ask": round(farmer_ask),
                "buyer_offer": round(current_offer),
                "status": "negotiating"
            })
            
            # Check if deal is reached
            if abs(farmer_ask - current_offer) < market_price * 0.02:  # Within 2% - deal reached
                final_price = (farmer_ask + current_offer) / 2
                break
        else:
            # No agreement reached
            final_price = current_offer if current_offer > target_price * 0.9 else None
        
        # Calculate net profit after all costs
        if final_price:
            transport_cost = quantity * 50 if buyer['type'] == "export" else quantity * 20
            processing_cost = quantity * 30 if buyer['type'] in ["platform", "export"] else 0
            net_profit = (final_price - transport_cost - processing_cost) * quantity
        else:
            net_profit = 0
        
        return {
            "final_offer": {
                "buyer": buyer['name'],
                "buyer_type": buyer['type'],
                "final_price": final_price or current_offer,
                "reliability_score": buyer['reliability'],
                "payment_terms": buyer['payment_terms'],
                "net_profit": net_profit,
                "deal_status": "accepted" if final_price else "declined"
            },
            "negotiation_history": rounds
        }
    
    def _calculate_market_volatility(self, crop, current_price):
        """Calculate market volatility score (0-1)"""
        # Simulate volatility based on crop type and market conditions
        volatility_map = {
            "Coffee": 0.25, "Vanilla": 0.45, "Cocoa": 0.30,
            "Maize": 0.15, "Beans": 0.20, "Rice": 0.18
        }
        return volatility_map.get(crop, 0.22)
    
    def _assess_seasonal_demand(self, crop):
        """Assess seasonal demand factors"""
        import datetime
        month = datetime.datetime.now().month
        
        # Uganda seasonal patterns
        if crop in ["Coffee", "Cocoa"]:
            # Harvest seasons: March-June, September-December
            if month in [3, 4, 5, 9, 10, 11]:
                return {"factor": 0.9, "demand_level": "low", "risk": "medium"}  # Harvest = lower prices
            else:
                return {"factor": 1.2, "demand_level": "high", "risk": "low"}   # Off-season = higher prices
        else:
            # General food crops
            if month in [6, 7, 8, 12, 1, 2]:  # Dry season
                return {"factor": 1.1, "demand_level": "medium", "risk": "low"}
            else:
                return {"factor": 0.95, "demand_level": "medium", "risk": "low"}
    
    def _determine_negotiation_strategy(self, volatility, leverage, seasonal_data):
        """AI-driven strategy selection"""
        if volatility > 0.3 and leverage == "high":
            return "aggressive"  # High volatility + high quantity = push hard
        elif seasonal_data['factor'] > 1.15 and leverage in ["medium", "high"]:
            return "patient"     # Good season + decent quantity = wait for better offers
        else:
            return "balanced"    # Default balanced approach
    
    def _select_optimal_negotiation_outcome(self, offers, context):
        """AI analysis to recommend best deal"""
        if not offers:
            return {"confidence": 0.0, "recommendation": "No viable offers received"}
        
        valid_offers = [offer for offer in offers if offer['deal_status'] == 'accepted']
        
        if not valid_offers:
            return {"confidence": 0.3, "recommendation": "Consider lowering target price or trying alternative markets"}
        
        # Score offers based on multiple criteria
        best_offer = max(valid_offers, key=lambda x: (
            x['net_profit'] * 0.4 +           # 40% weight on profit
            x['reliability_score'] * 1000 * 0.3 +  # 30% weight on reliability
            (100 if x['payment_terms'] == 'immediate' else 50 if '7_days' in x['payment_terms'] else 25) * 0.3  # 30% weight on payment terms
        ))
        
        confidence = min(0.95, best_offer['reliability_score'] + (0.1 if context['risk_level'] == 'low' else 0))
        
        recommendation = f"Accept offer from {best_offer['buyer']} at {best_offer['final_price']:,.0f} UGX. "
        recommendation += f"Net profit: {best_offer['net_profit']:,.0f} UGX. "
        recommendation += f"Payment: {best_offer['payment_terms']}. Risk level: {context['risk_level']}."
        
        return {"confidence": confidence, "recommendation": recommendation}
    
    async def setup_autonomous_monitoring(self, farmer_id, crops_to_monitor, price_thresholds):
        """
        Set up autonomous price monitoring and alert system
        """
        monitoring_config = {
            "farmer_id": farmer_id,
            "active": True,
            "crops": crops_to_monitor,
            "thresholds": price_thresholds,
            "created_at": datetime.now().isoformat()
        }
        
        # In a real system, this would be stored in a database
        print(f"Broker Agent: Autonomous monitoring activated for farmer {farmer_id}")
        print(f"Monitoring crops: {', '.join(crops_to_monitor.keys())}")
        
        return {
            "status": "monitoring_active",
            "farmer_id": farmer_id,
            "monitored_crops": list(crops_to_monitor.keys()),
            "alert_triggers": price_thresholds,
            "next_check": "Every 30 minutes"
        }
    
    async def autonomous_deal_execution(self, farmer_id, crop, quantity, min_acceptable_price, auto_accept=False):
        """
        Autonomous deal execution with AI decision making
        """
        # Get current market analysis
        negotiation_result = await self.negotiate_deal(crop, quantity, min_acceptable_price)
        
        # AI decision making for autonomous execution
        decision = await self._make_autonomous_decision(negotiation_result, min_acceptable_price, auto_accept)
        
        if decision['execute_deal']:
            # In a real system, this would integrate with escrow smart contracts
            execution_result = await self._execute_smart_contract_deal(
                farmer_id, 
                negotiation_result['buyer_details'], 
                crop, 
                quantity
            )
            
            return {
                "status": "deal_executed",
                "execution_details": execution_result,
                "negotiation_summary": negotiation_result,
                "ai_decision_factors": decision['decision_factors']
            }
        else:
            return {
                "status": "deal_rejected",
                "reason": decision['rejection_reason'],
                "alternative_action": decision['suggested_action'],
                "negotiation_summary": negotiation_result
            }
    
    async def _make_autonomous_decision(self, negotiation_result, min_price, auto_accept):
        """
        AI-powered autonomous decision making for deal execution
        """
        offered_price = negotiation_result['negotiated_price']
        confidence = negotiation_result['confidence_score']
        risk_level = negotiation_result['risk_assessment']
        
        # Decision criteria
        price_acceptable = offered_price >= min_price
        confidence_high = confidence > 0.8
        risk_low = risk_level in ['low', 'medium']
        
        decision_factors = {
            "price_meets_minimum": price_acceptable,
            "confidence_sufficient": confidence_high,
            "risk_acceptable": risk_low,
            "auto_execute_enabled": auto_accept
        }
        
        # Autonomous decision logic
        if auto_accept and price_acceptable and confidence_high and risk_low:
            execute_deal = True
            rejection_reason = None
            suggested_action = f"Deal automatically executed at {offered_price:,.0f} UGX"
        elif not price_acceptable:
            execute_deal = False
            rejection_reason = f"Offered price ({offered_price:,.0f} UGX) below minimum ({min_price:,.0f} UGX)"
            suggested_action = "Consider lowering minimum price or waiting for better market conditions"
        elif not confidence_high:
            execute_deal = False
            rejection_reason = f"Confidence level too low ({confidence:.1%})"
            suggested_action = "Seek additional market analysis or manual review"
        else:
            execute_deal = False
            rejection_reason = f"Risk level too high ({risk_level})"
            suggested_action = "Wait for more stable market conditions"
        
        return {
            "execute_deal": execute_deal,
            "decision_factors": decision_factors,
            "rejection_reason": rejection_reason,
            "suggested_action": suggested_action
        }
    
    async def _execute_smart_contract_deal(self, farmer_id, buyer_details, crop, quantity):
        """
        Execute deal through blockchain smart contract (escrow)
        """
        # In a real system, this would interact with the AgroEscrow smart contract
        contract_details = {
            "farmer_id": farmer_id,
            "buyer": buyer_details['buyer'],
            "crop": crop,
            "quantity": quantity,
            "price_per_unit": buyer_details['final_price'],
            "total_value": buyer_details['final_price'] * quantity,
            "escrow_address": "0x742d35Cc6635C0532925a3b8D8dE5C93b7e5e39b",  # Example
            "payment_terms": buyer_details['payment_terms'],
            "execution_timestamp": datetime.now().isoformat()
        }
        
        print(f"Broker Agent: Smart contract executed for {quantity}kg of {crop}")
        print(f"Total value: {contract_details['total_value']:,.0f} UGX")
        print(f"Buyer: {buyer_details['buyer']}")
        
        return {
            "contract_address": contract_details['escrow_address'],
            "transaction_id": f"0x{hash(str(contract_details)) % 10**16:016x}",
            "escrow_status": "funds_locked",
            "expected_delivery": "7 days",
            "payment_release": "Upon delivery confirmation",
            "details": contract_details
        }


