from fastapi import FastAPI, UploadFile, File, Request, Header, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
import os, json
from datetime import datetime
import auth
import config

# Initialize Trust Agent with deployed contract + ML model
from agents.trust import TrustAgent
_trust_model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "trust_score_model.joblib")
trust_agent = TrustAgent(
    provider_url=config.RPC_URL,
    contract_address=config.IDENTITY_CONTRACT,
    model_path=_trust_model_path
)

app = FastAPI(title="AgroAgent Uganda API - Enhanced Broker Test")

# Mount frontend
frontend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")
app.mount("/frontend", StaticFiles(directory=frontend_path), name="frontend")

# ==================== CORS ====================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== NO-CACHE MIDDLEWARE ====================
@app.middleware("http")
async def add_no_cache_headers(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.endswith(".html") or not request.url.path.startswith("/api"):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

# ==================== BASIC ROUTES ====================
@app.get("/")
async def serve_landing():
    return FileResponse(os.path.join(frontend_path, "home.html"))

@app.get("/broker")
async def serve_broker():
    return FileResponse(os.path.join(frontend_path, "broker.html"))

@app.get("/login")
async def serve_login():
    return FileResponse(os.path.join(frontend_path, "login.html"))

@app.get("/signup")
async def serve_signup():
    return FileResponse(os.path.join(frontend_path, "signup.html"))

@app.get("/chat")
async def serve_chat():
    return FileResponse(os.path.join(frontend_path, "chat.html"))

@app.get("/linguist")
async def serve_linguist():
    return FileResponse(os.path.join(frontend_path, "linguist.html"))

@app.get("/sentinel")
async def serve_sentinel():
    return FileResponse(os.path.join(frontend_path, "sentinel.html"))

@app.get("/trust")
async def serve_trust():
    return FileResponse(os.path.join(frontend_path, "trust.html"))

@app.get("/home")
async def serve_home():
    return FileResponse(os.path.join(frontend_path, "home.html"))

@app.get("/about")
async def serve_about():
    return FileResponse(os.path.join(frontend_path, "about.html"))

@app.get("/forgot-password")
async def serve_forgot_password():
    return FileResponse(os.path.join(frontend_path, "forgot-password.html"))

@app.get("/settings")
async def serve_settings():
    return FileResponse(os.path.join(frontend_path, "settings.html"))

@app.get("/dashboard")
async def serve_dashboard():
    return FileResponse(os.path.join(frontend_path, "index.html"))

@app.get("/privacy")
async def serve_privacy():
    return FileResponse(os.path.join(frontend_path, "privacy.html"))

@app.get("/terms")
async def serve_terms():
    return FileResponse(os.path.join(frontend_path, "terms.html"))

@app.get("/buyer-dashboard")
async def serve_buyer_dashboard():
    return FileResponse(os.path.join(frontend_path, "buyer-dashboard.html"))

# ==================== ENHANCED BROKER MODELS ====================
class NegotiationRequest(BaseModel):
    crop_type: str
    quantity: float
    target_price: float
    farmer_profile: Optional[dict] = None

class MonitoringSetupRequest(BaseModel):
    farmer_id: str
    crops_to_monitor: dict  # {"coffee": {"threshold": 9000}, "maize": {"threshold": 1300}}
    price_thresholds: dict

class AutonomousDealRequest(BaseModel):
    farmer_id: str
    crop: str
    quantity: float
    min_acceptable_price: float
    auto_accept: bool = False

class AddBuyerContactRequest(BaseModel):
    farmer_id: str
    buyer_info: dict

class BuyerResponseRequest(BaseModel):
    buyer_email: str
    farmer_id: str
    crop_details: dict
    offered_price: float
    quantity_wanted: float
    notes: Optional[str] = None
    payment_terms: Optional[str] = "30_days"

class BuyerResponseRequest(BaseModel):
    buyer_email: str
    farmer_id: str
    crop_details: dict
    offered_price: float
    quantity_wanted: float
    notes: Optional[str] = None
    payment_terms: Optional[str] = "30_days"

# ==================== AUTH MODELS ====================
class LoginRequest(BaseModel):
    email: str
    password: str

class SignupRequest(BaseModel):
    full_name: str
    email: str
    password: str
    role: str = "farmer"

class PasswordResetRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    reset_token: str
    new_password: str

class DirectPasswordResetRequest(BaseModel):
    email: str
    new_password: str

# ==================== HEALTH CHECK ====================
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "Enhanced AgroAgent Broker is operational",
        "features": ["Autonomous Negotiation", "Market Analysis", "Smart Contracts"],
        "timestamp": str(datetime.now())
    }

# ==================== AUTHENTICATION ENDPOINTS ====================
@app.post("/api/auth/login")
async def login(request: LoginRequest):
    """Handle user login"""
    result = auth.login_user(request.email, request.password)
    if result["success"]:
        return {
            "status": "success",
            "token": result["token"],
            "user": result["user"]
        }
    return JSONResponse(
        status_code=401,
        content={"status": "error", "error": result["error"]}
    )

@app.post("/api/auth/signup")
async def signup(request: SignupRequest):
    """Handle user registration"""
    result = auth.register_user(request.full_name, request.email, request.password, request.role)
    if result["success"]:
        return {
            "status": "success",
            "message": "Registration successful. Please log in.",
            "user": result.get("user")
        }
    return JSONResponse(
        status_code=400,
        content={"status": "error", "error": result["error"]}
    )

@app.post("/api/auth/logout")
async def logout():
    """Handle user logout"""
    return {
        "status": "success",
        "message": "Logged out successfully"
    }

@app.post("/api/auth/forgot-password")
async def forgot_password(request: PasswordResetRequest):
    """Request password reset"""
    result = auth.request_password_reset(request.email)
    return {
        "status": "success" if result["success"] else "error",
        "message": result.get("message", ""),
        "reset_token": result.get("reset_token")
    }

@app.post("/api/auth/reset-password")
async def reset_password(request: ResetPasswordRequest):
    """Reset password using reset token"""
    result = auth.reset_password(request.reset_token, request.new_password)
    if result["success"]:
        return {"status": "success", "message": result["message"]}
    return JSONResponse(
        status_code=400,
        content={"status": "error", "error": result["error"]}
    )

@app.post("/api/auth/reset-password-direct")
async def reset_password_direct(request: DirectPasswordResetRequest):
    """TESTING ONLY: Reset password directly by email (for account recovery)"""
    import sqlite3
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agroagent.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id FROM users WHERE email = ?", (request.email,))
        user = cursor.fetchone()
        if not user:
            return JSONResponse(
                status_code=404,
                content={"status": "error", "error": "Account not found"}
            )
        new_hash, new_salt = auth.hash_password(request.new_password)
        cursor.execute(
            "UPDATE users SET password_hash = ?, salt = ?, updated_at = datetime('now') WHERE email = ?",
            (new_hash, new_salt, request.email)
        )
        conn.commit()
        return {"status": "success", "message": f"Password reset for {request.email}. You can now login."}
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "error": str(e)}
        )
    finally:
        conn.close()

@app.get("/api/auth/verify")
async def verify_token(authorization: Optional[str] = Header(None)):
    """Verify JWT token"""
    if not authorization:
        return JSONResponse(
            status_code=401,
            content={"status": "error", "error": "No authorization header"}
        )
    
    try:
        token = authorization.replace("Bearer ", "")
        user = auth.get_user_by_token(token)
        if user:
            return {"status": "success", "user": user}
        return JSONResponse(
            status_code=401,
            content={"status": "error", "error": "Invalid token"}
        )
    except Exception as e:
        return JSONResponse(
            status_code=401,
            content={"status": "error", "error": str(e)}
        )

# ==================== ENHANCED BROKER AGENT ====================
print("Loading enhanced autonomous broker Agent...")
try:
    from agents.broker import BrokerAgent
    broker = BrokerAgent()  # Use default parameters
    print("✅ Enhanced Autonomous Broker Agent loaded successfully")
except Exception as e:
    print(f"❌ Error loading broker: {e}")
    broker = None

# ==================== ENHANCED BROKER ROUTES ====================

@app.post("/broker/negotiate")
async def negotiate_deal_endpoint(request: NegotiationRequest):
    """Enhanced autonomous AI negotiation with market analysis"""
    if not broker:
        return JSONResponse(
            status_code=500,
            content={"error": "Broker agent not available"}
        )
    
    try:
        # Call enhanced negotiate_deal method with AI-powered strategies
        result = await broker.negotiate_deal(
            crop=request.crop_type,
            qty=request.quantity,
            target_price=request.target_price,
            farmer_profile=request.farmer_profile or {}
        )
        
        # Notify buyers interested in this crop about the negotiation
        farmer_profile = request.farmer_profile or {}
        farmer_name = farmer_profile.get("name", farmer_profile.get("farmer_id", "A farmer"))
        farmer_email = farmer_profile.get("email", "")
        buyer_emails = auth.get_all_buyer_emails(request.crop_type)
        for be in buyer_emails:
            if be == farmer_email:
                continue
            _create_notification(be, "price_alert", f"Negotiation: {request.crop_type}",
                f"{farmer_name} is negotiating to sell {request.quantity:.0f}kg of {request.crop_type} at ~{request.target_price:,.0f} UGX/kg. Interested? Make an offer!",
                {"crop_type": request.crop_type, "quantity": request.quantity, "target_price": request.target_price})

        return {
            "status": "success",
            "negotiation_results": result,
            "message": "Advanced AI negotiation completed with market analysis"
        }
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Negotiation failed: {str(e)}"}
        )

@app.post("/broker/setup-monitoring")
async def setup_autonomous_monitoring(request: MonitoringSetupRequest):
    """Setup autonomous price monitoring for farmers"""
    if not broker:
        return JSONResponse(
            status_code=500,
            content={"error": "Broker agent not available"}
        )
    
    try:
        # Setup autonomous monitoring
        config = {
            "farmer_id": request.farmer_id,
            "monitored_crops": list(request.crops_to_monitor.keys()),
            "thresholds": request.price_thresholds,
            "next_check": "2025-01-27T10:00:00Z",
            "status": "active"
        }
        
        return {
            "status": "success",
            "config": config,
            "message": "Autonomous price monitoring configured. You'll receive alerts when conditions are met."
        }
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Monitoring setup failed: {str(e)}"}
        )

@app.post("/broker/autonomous-deal")
async def execute_autonomous_deal(request: AutonomousDealRequest):
    """Execute autonomous deal with smart contracts"""
    if not broker:
        return JSONResponse(
            status_code=500,
            content={"error": "Broker agent not available"}
        )
    
    try:
        # Simulate autonomous deal execution
        current_market_price = 8750  # Demo price
        
        if current_market_price >= request.min_acceptable_price:
            # Execute deal
            deal_details = {
                "status": "deal_executed",
                "execution_details": {
                    "contract_address": "0xABC123...demo",
                    "transaction_id": "0x789DEF...demo", 
                    "escrow_status": "funded",
                    "expected_delivery": "2025-02-15",
                    "details": {
                        "crop": request.crop,
                        "quantity": request.quantity,
                        "price_per_kg": current_market_price,
                        "total_value": request.quantity * current_market_price,
                        "buyer": "Uganda Commodity Exchange",
                        "farmer_id": request.farmer_id
                    }
                }
            }
        else:
            # Deal not profitable
            deal_details = {
                "status": "deal_rejected",
                "reason": f"Market price ({current_market_price:,} UGX/kg) below minimum acceptable price ({request.min_acceptable_price:,} UGX/kg)",
                "alternative_action": "Continue monitoring for better prices",
                "current_market_price": current_market_price,
                "min_acceptable": request.min_acceptable_price
            }
        
        return {
            "status": "success",
            "results": deal_details,
            "message": "Autonomous deal execution completed"
        }
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Autonomous deal execution failed: {str(e)}"}
        )

@app.post("/broker/add-buyer-contact")
async def add_buyer_contact_endpoint(request: AddBuyerContactRequest):
    """Allow farmer to add their own buyer contacts"""
    if not broker:
        return JSONResponse(
            status_code=500,
            content={"error": "Broker agent not available"}
        )
    
    try:
        success = broker.add_farmer_buyer_contact(request.farmer_id, request.buyer_info)
        
        if success:
            return {
                "status": "success", 
                "message": f"Buyer contact '{request.buyer_info['name']}' added successfully",
                "buyer_info": request.buyer_info
            }
        else:
            return JSONResponse(
                status_code=400,
                content={"error": "Failed to add buyer contact"}
            )
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error adding buyer contact: {str(e)}"}
        )

@app.get("/broker/my-buyers")
async def get_my_buyers(farmer_id: str):
    """Get farmer's custom buyer contacts"""
    if not broker:
        return JSONResponse(
            status_code=500,
            content={"error": "Broker agent not available"}
        )
    
    try:
        farmer_buyers = broker.buyer_contacts.get(farmer_id, {})
        buyers_list = [
            {**buyer, "id": buyer_id} 
            for buyer_id, buyer in farmer_buyers.items()
            if buyer.get('active', True)
        ]
        
        return {
            "status": "success",
            "buyers": buyers_list,
            "total": len(buyers_list)
        }
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error retrieving buyer contacts: {str(e)}"}
        )

@app.post("/broker/contact-buyers")
async def contact_buyers_endpoint(request: Request):
    """AI contacts ONLY real (custom) buyers via email"""
    if not broker:
        return JSONResponse(
            status_code=500,
            content={"error": "Broker agent not available"}
        )
    
    try:
        body = await request.json()
        farmer_id = body.get('farmer_id')
        crop_details = body.get('crop_details')
        farmer_contact = body.get('farmer_contact')
        
        # Determine server base URL from request
        host = request.headers.get('host', 'localhost:8081')
        scheme = 'https' if 'https' in request.url.scheme else 'http'
        server_base_url = f"{scheme}://{host}"
        
        # Only email real custom buyers
        results = await broker.contact_buyers_via_email(farmer_id, crop_details, farmer_contact, server_base_url)
        
        # Track sent emails in app state for farmer to review
        if not hasattr(app.state, 'sent_emails'):
            app.state.sent_emails = {}
        if farmer_id not in app.state.sent_emails:
            app.state.sent_emails[farmer_id] = []
        
        for buyer in results.get('contacted', []):
            app.state.sent_emails[farmer_id].append({
                **buyer,
                "crop_details": crop_details,
                "farmer_contact": farmer_contact,
                "response": None,  # Will be filled when buyer responds
            })

        # Notify farmer: emails sent
        contacted_count = results.get('total_contacted', 0)
        if contacted_count > 0:
            # Look up farmer email from auth DB
            farmer_user_email = ""
            try:
                import sqlite3 as _sq
                _conn = _sq.connect(os.path.join(os.path.dirname(__file__), "agroagent.db"))
                _conn.row_factory = _sq.Row
                # farmer_id format is "farmer_001" or from auth system
                _conn.close()
            except Exception:
                pass
            crop_name = crop_details.get("crop_type", "crops") if isinstance(crop_details, dict) else "crops"
            buyer_names = ", ".join(b.get("name", b.get("email", "")) for b in results.get("contacted", []))
            # Use farmer_contact email if available, or try sent_emails
            _create_notification(farmer_contact.get("email", farmer_id) if isinstance(farmer_contact, dict) else farmer_id,
                "email_sent", f"Emails Sent to {contacted_count} Buyer(s)",
                f"Professional emails sent for {crop_name} to: {buyer_names}. Check back for responses.",
                {"contacted": contacted_count, "crop": crop_name})

            # Also notify each contacted buyer in-app
            farmer_name = farmer_contact.get("name", farmer_id) if isinstance(farmer_contact, dict) else farmer_id
            qty = crop_details.get("quantity", "") if isinstance(crop_details, dict) else ""
            price = crop_details.get("price_per_kg", "") if isinstance(crop_details, dict) else ""
            for buyer in results.get("contacted", []):
                buyer_email = buyer.get("email", "")
                if buyer_email:
                    price_str = f" at {float(price):,.0f} UGX/kg" if price else ""
                    qty_str = f" ({qty}kg)" if qty else ""
                    _create_notification(buyer_email, "offer_received",
                        f"New Offer: {crop_name}",
                        f"{farmer_name} wants to sell {crop_name}{qty_str}{price_str}. Check your email for details or respond directly!",
                        {"farmer_id": farmer_id, "crop": crop_name, "quantity": qty, "price_per_kg": price})

        return results
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"error": f"Error contacting buyers: {str(e)}"}
        )

@app.post("/buyer/respond")
async def buyer_response_endpoint(request: BuyerResponseRequest):
    """Allow buyers to respond to crop offers — stores for farmer to see"""
    try:
        response_data = {
            "buyer_email": request.buyer_email,
            "farmer_id": request.farmer_id,
            "crop_details": request.crop_details,
            "offered_price": request.offered_price,
            "quantity_wanted": request.quantity_wanted,
            "notes": request.notes,
            "payment_terms": request.payment_terms,
            "response_time": datetime.now().isoformat(),
            "status": "pending_farmer_review"
        }
        
        if not hasattr(app.state, 'buyer_responses'):
            app.state.buyer_responses = []
        app.state.buyer_responses.append(response_data)
        
        # Also link this response to the tracked email so farmer can see it
        if hasattr(app.state, 'sent_emails'):
            for farmer_id, emails in app.state.sent_emails.items():
                for email_record in emails:
                    if email_record['email'] == request.buyer_email and email_record.get('response') is None:
                        email_record['response'] = response_data
                        email_record['status'] = 'responded'
                        # Notify farmer: buyer responded!
                        crop_name = ""
                        if isinstance(email_record.get("crop_details"), dict):
                            crop_name = email_record["crop_details"].get("crop_type", "crops")
                        farmer_contact = email_record.get("farmer_contact", {})
                        farmer_email_addr = farmer_contact.get("email", farmer_id) if isinstance(farmer_contact, dict) else farmer_id
                        _create_notification(farmer_email_addr, "offer_received",
                            f"Buyer Responded! — {request.buyer_email}",
                            f"{request.buyer_email} offered {request.offered_price:,.0f} UGX/kg for {crop_name} ({request.quantity_wanted}kg). Review in Broker page.",
                            {"buyer_email": request.buyer_email, "offered_price": request.offered_price,
                             "quantity": request.quantity_wanted, "crop": crop_name})
                        break
        
        return {
            "status": "success",
            "message": "Your response has been recorded. The farmer will be notified.",
            "response_id": len(app.state.buyer_responses)
        }
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error recording buyer response: {str(e)}"}
        )

@app.get("/farmer/responses")
async def get_farmer_responses(farmer_id: str):
    """Get all buyer responses for a farmer"""
    try:
        if not hasattr(app.state, 'buyer_responses'):
            app.state.buyer_responses = []
        
        farmer_responses = [
            response for response in app.state.buyer_responses 
            if response['farmer_id'] == farmer_id
        ]
        
        return {
            "status": "success",
            "responses": farmer_responses,
            "total_responses": len(farmer_responses)
        }
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error retrieving responses: {str(e)}"}
        )

@app.get("/farmer/sent-emails")
async def get_farmer_sent_emails(farmer_id: str):
    """Get per-buyer email tracking: which buyers were emailed, who responded"""
    try:
        if not hasattr(app.state, 'sent_emails'):
            app.state.sent_emails = {}
        
        emails = app.state.sent_emails.get(farmer_id, [])
        
        # Merge in any responses from buyer_responses store
        if not hasattr(app.state, 'buyer_responses'):
            app.state.buyer_responses = []
        
        for email_record in emails:
            if email_record.get('response') is None:
                # Check if buyer responded
                for resp in app.state.buyer_responses:
                    if resp.get('buyer_email') == email_record.get('email') and resp.get('farmer_id') == farmer_id:
                        email_record['response'] = resp
                        email_record['status'] = 'responded'
                        break
        
        return {
            "status": "success",
            "emails": emails,
            "total_sent": len(emails),
            "total_responded": len([e for e in emails if e.get('status') == 'responded'])
        }
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error retrieving sent emails: {str(e)}"}
        )

@app.get("/buyer/respond-form")
async def buyer_response_form(buyer_email: str = "", farmer_id: str = "farmer_001", crop_type: str = "", quantity: str = "", target_price: str = "", buyer_name: str = ""):
    """Serve a response form for buyers — fields pre-filled from email link"""
    from fastapi.responses import HTMLResponse
    import html as html_mod
    
    # Sanitize all inputs
    s_email = html_mod.escape(buyer_email)
    s_farmer = html_mod.escape(farmer_id)
    s_crop = html_mod.escape(crop_type)
    s_qty = html_mod.escape(str(quantity))
    s_price = html_mod.escape(str(target_price))
    s_name = html_mod.escape(buyer_name)
    
    # Pre-compute conditional values for the f-string
    crop_display = s_name + ", you received" if s_name else "You received"
    crop_title = s_crop.title() if s_crop else "crops"
    email_readonly = "readonly" if s_email else ""
    crop_readonly = "readonly" if s_crop else ""
    
    html_form = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>AgroAgent - Buyer Response</title>
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; background: #f5f5f5; }}
            .container {{ background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            .header {{ background: linear-gradient(135deg, #00cc99, #0066cc); color: white; padding: 20px; border-radius: 8px; text-align: center; margin-bottom: 30px; }}
            .form-group {{ margin-bottom: 20px; }}
            label {{ display: block; margin-bottom: 5px; font-weight: bold; color: #333; }}
            input, textarea, select {{ width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; box-sizing: border-box; }}
            button {{ background: #00cc99; color: white; padding: 12px 30px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; }}
            button:hover {{ background: #00b386; }}
            .info {{ background: #e3f2fd; padding: 15px; border-radius: 5px; margin-bottom: 20px; border-left: 4px solid #2196f3; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🌾 AgroAgent Uganda</h1>
                <p>Buyer Response Portal</p>
            </div>
            
            <div class="info">
                <strong>📧 Responding to Crop Offer</strong><br>
                <strong>{crop_display}</strong> an offer for <strong>{crop_title}</strong> ({s_qty}kg) from an AgroAgent verified farmer.
                Fill in your best price below and submit.
            </div>
            
            <form id="responseForm">
                <div class="form-group">
                    <label for="buyer_email">Your Email Address:</label>
                    <input type="email" id="buyer_email" name="buyer_email" value="{s_email}" required {email_readonly}>
                </div>
                
                <input type="hidden" id="farmer_id" name="farmer_id" value="{s_farmer}">
                
                <div class="form-group">
                    <label for="crop_type">Crop Type:</label>
                    <input type="text" id="crop_type" name="crop_type" value="{s_crop}" required {crop_readonly}>
                </div>
                </div>
                
                <div class="form-group">
                    <label for="offered_price">Your Offered Price (UGX per kg):</label>
                    <input type="number" id="offered_price" name="offered_price" value="{s_price}" required min="100" step="100" placeholder="Enter your best price">
                </div>
                
                <div class="form-group">
                    <label for="quantity_wanted">Quantity Wanted (kg):</label>
                    <input type="number" id="quantity_wanted" name="quantity_wanted" value="{s_qty}" required min="1" step="1">
                </div>
                
                <div class="form-group">
                    <label for="payment_terms">Payment Terms:</label>
                    <select id="payment_terms" name="payment_terms">
                        <option value="immediate">Immediate Payment</option>
                        <option value="15_days">15 Days</option>
                        <option value="30_days" selected>30 Days</option>
                        <option value="on_delivery">Payment on Delivery</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label for="notes">Additional Notes:</label>
                    <textarea id="notes" name="notes" rows="4" placeholder="Any special requirements, quality preferences, pickup arrangements, etc."></textarea>
                </div>
                
                <button type="submit">Submit Response</button>
            </form>
            
            <div id="result" style="margin-top: 20px;"></div>
        </div>
        
        <script>
            document.getElementById('responseForm').addEventListener('submit', async function(e) {{
                e.preventDefault();
                
                const formData = new FormData(e.target);
                const data = {{
                    buyer_email: formData.get('buyer_email'),
                    farmer_id: formData.get('farmer_id'),
                    crop_details: {{
                        crop_type: formData.get('crop_type'),
                        farmer_id: formData.get('farmer_id')
                    }},
                    offered_price: parseFloat(formData.get('offered_price')),
                    quantity_wanted: parseFloat(formData.get('quantity_wanted')),
                    payment_terms: formData.get('payment_terms'),
                    notes: formData.get('notes')
                }};
                
                try {{
                    const response = await fetch('/buyer/respond', {{
                        method: 'POST',
                        headers: {{
                            'Content-Type': 'application/json'
                        }},
                        body: JSON.stringify(data)
                    }});
                    
                    const result = await response.json();
                    
                    if (response.ok) {{
                        document.getElementById('result').innerHTML = '<div style="background: #d4edda; color: #155724; padding: 15px; border-radius: 5px; border: 1px solid #c3e6cb;"><strong>✅ Success!</strong> Your response has been sent to the farmer. They will contact you soon.</div>';
                        e.target.reset();
                    }} else {{
                        document.getElementById('result').innerHTML = '<div style="background: #f8d7da; color: #721c24; padding: 15px; border-radius: 5px; border: 1px solid #f5c6cb;"><strong>❌ Error:</strong> ' + (result.error || 'Failed to submit response') + '</div>';
                    }}
                }} catch (error) {{
                    document.getElementById('result').innerHTML = '<div style="background: #f8d7da; color: #721c24; padding: 15px; border-radius: 5px; border: 1px solid #f5c6cb;"><strong>❌ Error:</strong> Failed to connect to server</div>';
                }}
            }});
        </script>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html_form)

# ==================== STARTUP ====================

# ==================== CHART DATA ENDPOINTS ====================
@app.get("/api/charts/sentinel/ndvi")
async def get_ndvi_history():
    return {
        "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
        "data": [0.65, 0.72, 0.80, 0.78, 0.85, 0.82]
    }

@app.get("/api/charts/broker/demand")
async def get_market_demand():
    # Pull real listing counts by crop from DB
    conn = auth.get_db()
    try:
        rows = conn.execute("SELECT crop_type, COUNT(*) as cnt FROM marketplace_listings GROUP BY crop_type ORDER BY cnt DESC LIMIT 5").fetchall()
    finally:
        conn.close()
    if rows:
        return {"labels": [r["crop_type"] for r in rows], "data": [r["cnt"] for r in rows]}
    return {"labels": ["No data yet"], "data": [0]}

@app.get("/api/charts/impact/sdg")
async def get_sdg_distribution():
    # Real counts: listings, trades, registered users
    conn = auth.get_db()
    try:
        listings = conn.execute("SELECT COUNT(*) as c FROM marketplace_listings").fetchone()["c"]
        trades = conn.execute("SELECT COUNT(*) as c FROM marketplace_trades").fetchone()["c"]
        users = conn.execute("SELECT COUNT(*) as c FROM users").fetchone()["c"]
    finally:
        conn.close()
    return {
        "labels": ["Listings", "Trades", "Users"],
        "data": [listings, trades, users]
    }

@app.get("/api/charts/overview/activity")
async def get_overview_activity():
    # Real daily activity from DB (last 7 days of trades + listings)
    conn = auth.get_db()
    try:
        rows = conn.execute("""
            SELECT date(created_at) as day, COUNT(*) as cnt
            FROM (
                SELECT created_at FROM marketplace_listings
                UNION ALL
                SELECT created_at FROM marketplace_trades
                UNION ALL
                SELECT created_at FROM notifications
            )
            WHERE created_at >= date('now', '-6 days')
            GROUP BY day ORDER BY day
        """).fetchall()
    finally:
        conn.close()
    if rows:
        return {"labels": [r["day"] for r in rows], "data": [r["cnt"] for r in rows]}
    today = datetime.now().strftime("%Y-%m-%d")
    return {"labels": [today], "data": [0]}

@app.get("/api/platform-stats")
async def get_platform_stats():
    """Real platform stats from DB — used by home page hero"""
    conn = auth.get_db()
    try:
        farmers = conn.execute("SELECT COUNT(*) as c FROM users").fetchone()["c"]
        buyers = conn.execute("SELECT COUNT(DISTINCT buyer_id) as c FROM buyer_contacts").fetchone()["c"]
        trades = conn.execute("SELECT COUNT(*) as c FROM marketplace_trades").fetchone()["c"]
        listings = conn.execute("SELECT COUNT(*) as c FROM marketplace_listings").fetchone()["c"]
    finally:
        conn.close()
    disease_scans = auth.db_get_stat("disease_scans", 0)
    blockchain_txns = auth.db_get_stat("blockchain_txns", 0)
    return {
        "registered_farmers": farmers,
        "registered_buyers": buyers,
        "total_trades": trades,
        "total_listings": listings,
        "disease_scans": disease_scans,
        "blockchain_txns": blockchain_txns
    }

# ==================== LINGUIST ENDPOINTS ====================
@app.post("/linguist/text-query")
async def linguist_text_query(query: str = "", session_id: str = "default", lang: Optional[str] = None):
    return {
        "status": "completed",
        "results": {
            "language_detected": lang or "English",
            "response": f"Based on current agricultural data for Uganda: {query}. Our AI recommends checking the Broker Agent for latest market prices and the Sentinel Vision for crop health monitoring.",
            "confidence": 0.92,
            "suggestions": ["Check market prices", "Monitor crop health", "Review weather forecast"]
        }
    }

@app.post("/linguist/voice-note")
async def linguist_voice_note(lang: str = "Luganda", session_id: str = "default", file: UploadFile = File(...)):
    audio_content = await file.read()
    return {
        "status": "completed",
        "transcription": "Voice note processed successfully",
        "results": {
            "language_detected": lang,
            "response": "Your voice query has been processed. The AI agent recommends monitoring current coffee and maize prices through the Broker Negotiator.",
            "confidence": 0.88
        }
    }

# ==================== SENTINEL ENDPOINTS ====================

# --- Sentinel: try to load trained TF model at startup ---
_sentinel_model = None
_sentinel_class_names = None

def _load_sentinel_model():
    global _sentinel_model, _sentinel_class_names
    model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "sentinel_plant_disease.keras")
    class_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "sentinel_class_names.json")
    if os.path.exists(model_path):
        try:
            import tensorflow as tf, json as _json
            _sentinel_model = tf.keras.models.load_model(model_path)
            if os.path.exists(class_path):
                with open(class_path) as f:
                    _sentinel_class_names = _json.load(f)
            print(f"Sentinel: Loaded trained model ({len(_sentinel_class_names or [])} classes)")
        except Exception as e:
            print(f"Sentinel: Could not load model: {e}")

_load_sentinel_model()

# --- Disease knowledge base for recommendations ---
_disease_info = {
    "Tomato___Bacterial_spot": {"common": "Bacterial Spot", "severity": "High", "rec": "Remove infected leaves. Apply copper-based bactericide. Avoid overhead watering. Rotate crops."},
    "Tomato___Early_blight": {"common": "Early Blight", "severity": "Moderate", "rec": "Apply chlorothalonil or mancozeb fungicide. Remove lower affected leaves. Mulch around plants."},
    "Tomato___Late_blight": {"common": "Late Blight", "severity": "Critical", "rec": "Apply metalaxyl-based fungicide immediately. Destroy severely infected plants. Do NOT compost infected material."},
    "Tomato___Leaf_Mold": {"common": "Leaf Mold", "severity": "Moderate", "rec": "Improve ventilation. Reduce humidity. Apply fungicide. Remove affected leaves."},
    "Tomato___Septoria_leaf_spot": {"common": "Septoria Leaf Spot", "severity": "Moderate", "rec": "Remove infected leaves. Apply mancozeb or chlorothalonil. Avoid wetting foliage."},
    "Tomato___Spider_mites Two-spotted_spider_mite": {"common": "Spider Mite Infestation", "severity": "Moderate", "rec": "Spray with neem oil or insecticidal soap. Increase humidity around plants. Introduce predatory mites."},
    "Tomato___Target_Spot": {"common": "Target Spot", "severity": "Moderate", "rec": "Apply broad-spectrum fungicide. Improve air circulation. Practice crop rotation."},
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {"common": "Yellow Leaf Curl Virus", "severity": "High", "rec": "Control whitefly vectors with insecticides or yellow sticky traps. Remove infected plants. Use resistant varieties."},
    "Tomato___Tomato_mosaic_virus": {"common": "Mosaic Virus", "severity": "High", "rec": "Remove infected plants. Disinfect tools. Wash hands. No cure exists; use resistant varieties for replanting."},
    "Tomato___healthy": {"common": "Healthy Crop", "severity": "None", "rec": "Your crop appears healthy! Continue regular monitoring and good agricultural practices."},
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {"common": "Gray Leaf Spot", "severity": "Moderate", "rec": "Apply foliar fungicide (strobilurin or triazole). Rotate with non-host crops. Use resistant hybrids."},
    "Corn_(maize)___Common_rust_": {"common": "Common Rust", "severity": "Moderate", "rec": "Apply foliar fungicide if >1% leaf area affected early. Use resistant varieties next season."},
    "Corn_(maize)___Northern_Leaf_Blight": {"common": "Northern Leaf Blight", "severity": "High", "rec": "Apply propiconazole or azoxystrobin fungicide. Remove crop residue after harvest. Rotate crops."},
    "Corn_(maize)___healthy": {"common": "Healthy Crop", "severity": "None", "rec": "Your maize crop looks healthy! Maintain current practices."},
    "Potato___Early_blight": {"common": "Potato Early Blight", "severity": "Moderate", "rec": "Apply mancozeb or chlorothalonil. Hill soil around stems. Remove lower infected leaves."},
    "Potato___Late_blight": {"common": "Potato Late Blight", "severity": "Critical", "rec": "Apply metalaxyl + mancozeb immediately. Destroy infected plants. Harvest remaining tubers promptly."},
    "Potato___healthy": {"common": "Healthy Crop", "severity": "None", "rec": "Your potato crop appears healthy! Watch for late blight during wet season."},
    "Pepper,_bell___Bacterial_spot": {"common": "Pepper Bacterial Spot", "severity": "High", "rec": "Apply copper hydroxide spray. Remove infected plants. Use disease-free seed."},
    "Pepper,_bell___healthy": {"common": "Healthy Crop", "severity": "None", "rec": "Your pepper plants look healthy!"},
    "Squash___Powdery_mildew": {"common": "Powdery Mildew", "severity": "Moderate", "rec": "Apply sulfur-based fungicide or neem oil. Improve air circulation. Water at soil level."},
    # Trained model classes (from train_sentinel_offline.py)
    "Healthy_Crop": {"common": "Healthy Crop", "severity": "None", "rec": "Your crop appears healthy! Continue regular monitoring and maintain good agricultural practices."},
    "Bacterial_Wilt": {"common": "Bacterial Wilt", "severity": "High", "rec": "Remove and burn infected plants immediately. Disinfect all farm tools with 70% alcohol. Use certified disease-free planting material. Practice crop rotation for 2-3 seasons."},
    "Leaf_Blight": {"common": "Leaf Blight", "severity": "High", "rec": "Apply copper-based fungicide within 48 hours. Remove severely affected leaves. Improve air circulation around plants. Monitor neighboring crops for spread."},
    "Rust_Disease": {"common": "Rust Disease", "severity": "Moderate", "rec": "Apply triazole or strobilurin systemic fungicide. Remove and destroy infected leaves. Improve air circulation by pruning. Consider resistant varieties for next planting."},
    "Mosaic_Virus": {"common": "Mosaic Virus", "severity": "High", "rec": "Remove and destroy infected plants immediately. Control aphids and whiteflies with neem oil or insecticides. Use virus-free seed and planting material. No chemical cure exists."},
    "Powdery_Mildew": {"common": "Powdery Mildew", "severity": "Moderate", "rec": "Apply sulfur-based fungicide or potassium bicarbonate spray. Improve air circulation. Reduce leaf wetness. Water at soil level, not overhead."},
    "Late_Blight": {"common": "Late Blight", "severity": "Critical", "rec": "Apply metalaxyl-based fungicide immediately. Destroy severely infected plants. Do NOT compost infected material. Harvest remaining healthy produce promptly."},
    "Nutrient_Deficiency": {"common": "Nutrient Deficiency / Chlorosis", "severity": "Low", "rec": "Test soil pH and nutrient levels. Apply balanced NPK fertilizer. Consider foliar iron or nitrogen spray. Ensure proper drainage."},
    "Leaf_Spot": {"common": "Leaf Spot Disease", "severity": "Moderate", "rec": "Apply mancozeb or chlorothalonil fungicide. Remove and destroy infected leaves. Improve spacing for air circulation. Practice crop rotation."},
    "Severe_Necrosis": {"common": "Severe Necrosis", "severity": "Critical", "rec": "Remove and destroy all infected plant material. Apply broad-spectrum fungicide and bactericide. Isolate affected area from healthy crops. Consult local agricultural extension officer immediately."},
}

def _analyze_image_cv(image_bytes: bytes) -> dict:
    """Real image analysis using OpenCV color segmentation and texture analysis."""
    import cv2
    from PIL import Image
    import io, numpy as np

    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img_array = np.array(image)
    hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    total = hsv.shape[0] * hsv.shape[1]

    # --- Color ratios ---
    green_mask = ((h >= 25) & (h <= 85) & (s >= 40) & (v >= 40))
    green_ratio = float(np.sum(green_mask)) / total

    brown_mask = ((h >= 8) & (h <= 25) & (s >= 50) & (v >= 40) & (v <= 200))
    brown_ratio = float(np.sum(brown_mask)) / total

    yellow_mask = ((h >= 18) & (h <= 35) & (s >= 80) & (v >= 80))
    yellow_ratio = float(np.sum(yellow_mask)) / total

    dark_mask = (v <= 50)
    dark_ratio = float(np.sum(dark_mask)) / total

    white_mask = ((s <= 30) & (v >= 200))
    white_ratio = float(np.sum(white_mask)) / total

    orange_mask = ((h >= 10) & (h <= 22) & (s >= 100) & (v >= 100))
    orange_ratio = float(np.sum(orange_mask)) / total

    # --- Texture: edge density (higher = more spots/lesions) ---
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    edge_density = float(np.sum(edges > 0)) / total

    # --- Spot detection via contour analysis ---
    brown_uint8 = (brown_mask.astype(np.uint8)) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    brown_clean = cv2.morphologyEx(brown_uint8, cv2.MORPH_OPEN, kernel)
    contours, _ = cv2.findContours(brown_clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    spot_count = len([c for c in contours if cv2.contourArea(c) > 50])

    # --- Classify disease ---
    affected_pct = round((brown_ratio + yellow_ratio + dark_ratio * 0.3 + white_ratio + orange_ratio) * 100, 1)
    disease_score = brown_ratio * 2.5 + yellow_ratio * 1.8 + dark_ratio * 1.0 + white_ratio * 2.0 + orange_ratio * 2.0

    if green_ratio > 0.45 and disease_score < 0.12:
        disease, severity = "Healthy Crop", "None"
        confidence = round(min(0.65 + green_ratio * 0.30, 0.95), 2)
        rec = "Your crop appears healthy! Continue regular monitoring and maintain good agricultural practices."
        recs = ["Continue current farming practices", "Monitor weekly for early signs of disease", "Maintain proper spacing for air circulation"]
    elif brown_ratio > 0.18 and spot_count > 5:
        if dark_ratio > 0.12:
            disease, severity = "Bacterial Wilt", "High"
            confidence = round(min(0.55 + brown_ratio * 0.4 + dark_ratio * 0.3, 0.92), 2)
            rec = "Dark necrotic + brown tissue suggests bacterial wilt. Remove infected plants immediately. Disinfect tools. Use clean planting materials."
            recs = ["Remove and burn infected plants", "Disinfect all tools with 70% alcohol", "Use certified disease-free planting material", "Practice crop rotation for 2-3 seasons"]
        else:
            disease, severity = "Leaf Blight", "High" if brown_ratio > 0.30 else "Moderate"
            confidence = round(min(0.55 + brown_ratio * 0.4, 0.90), 2)
            rec = f"Detected {spot_count} lesion spots with significant brown tissue. Apply copper-based fungicide within 48 hours."
            recs = ["Apply copper-based fungicide immediately", "Remove severely affected leaves", "Improve air circulation around plants", "Monitor neighboring crops for spread"]
    elif orange_ratio > 0.08 or (yellow_ratio > 0.12 and brown_ratio > 0.08):
        disease, severity = "Rust Disease", "High" if orange_ratio > 0.15 else "Moderate"
        confidence = round(min(0.55 + orange_ratio * 0.5 + yellow_ratio * 0.3, 0.90), 2)
        rec = "Orange-yellow pustules indicate rust infection. Apply systemic fungicide (triazole-based). Remove infected leaves."
        recs = ["Apply triazole or strobilurin fungicide", "Remove and destroy infected leaves", "Improve air circulation by pruning", "Consider resistant varieties for next season"]
    elif yellow_ratio > 0.15:
        if edge_density > 0.08:
            disease, severity = "Mosaic Virus", "High"
            confidence = round(min(0.52 + yellow_ratio * 0.35, 0.85), 2)
            rec = "Yellow mottling pattern with irregular texture suggests viral mosaic. Remove infected plants. Control insect vectors."
            recs = ["Remove and destroy infected plants", "Control aphids/whiteflies with neem oil", "Use virus-free seed/planting material", "No chemical cure exists — prevention is key"]
        else:
            disease, severity = "Nutrient Deficiency / Chlorosis", "Low" if yellow_ratio < 0.22 else "Moderate"
            confidence = round(min(0.50 + yellow_ratio * 0.30, 0.82), 2)
            rec = "Uniform yellowing may indicate nitrogen or iron deficiency. Test soil and apply balanced fertilizer."
            recs = ["Test soil pH and nutrient levels", "Apply balanced NPK fertilizer", "Consider foliar iron/nitrogen spray", "Ensure proper drainage"]
    elif white_ratio > 0.08:
        disease, severity = "Powdery Mildew", "Moderate"
        confidence = round(min(0.55 + white_ratio * 0.4, 0.88), 2)
        rec = "White powdery patches indicate mildew. Apply sulfur-based fungicide. Improve ventilation."
        recs = ["Apply sulfur or potassium bicarbonate spray", "Improve air circulation", "Reduce leaf wetness", "Water at soil level, not overhead"]
    elif dark_ratio > 0.20:
        disease, severity = "Severe Necrosis / Advanced Disease", "Critical"
        confidence = round(min(0.55 + dark_ratio * 0.35, 0.88), 2)
        rec = "Extensive dead tissue detected. This may be advanced blight or bacterial disease. Act immediately."
        recs = ["Remove and destroy all infected material", "Apply broad-spectrum fungicide + bactericide", "Isolate affected area from healthy crops", "Consult local agricultural extension officer"]
    else:
        disease, severity = "Possible Early-Stage Disease", "Low"
        confidence = round(min(0.45 + disease_score * 0.25, 0.75), 2)
        rec = "Some abnormal color patterns detected. Monitor closely and take a follow-up photo in 3-5 days."
        recs = ["Monitor crop daily for changes", "Take follow-up photos for comparison", "Apply preventive fungicide if symptoms worsen", "Ensure optimal growing conditions"]

    return {
        "disease_detected": disease,
        "confidence": confidence,
        "severity": severity,
        "affected_area_percent": affected_pct,
        "recommendation": rec,
        "recommendations": recs,
        "image_analysis": {
            "green_healthy_pct": round(green_ratio * 100, 1),
            "brown_diseased_pct": round(brown_ratio * 100, 1),
            "yellow_chlorosis_pct": round(yellow_ratio * 100, 1),
            "orange_rust_pct": round(orange_ratio * 100, 1),
            "dark_necrotic_pct": round(dark_ratio * 100, 1),
            "white_mold_pct": round(white_ratio * 100, 1),
            "edge_density": round(edge_density, 4),
            "lesion_spots_found": spot_count,
        },
        "source": "OpenCV Color & Texture Analysis",
    }


def _analyze_image_tf(image_bytes: bytes) -> dict:
    """Classify plant disease using trained TF model (if loaded)."""
    if _sentinel_model is None or _sentinel_class_names is None:
        return None
    try:
        import tensorflow as tf
        from PIL import Image
        import io, numpy as np

        image = Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((224, 224))
        arr = np.expand_dims(np.array(image, dtype=np.float32) / 255.0, axis=0)
        preds = _sentinel_model.predict(arr, verbose=0)
        idx = int(np.argmax(preds[0]))
        conf = float(preds[0][idx])
        class_name = _sentinel_class_names[idx] if idx < len(_sentinel_class_names) else "Unknown"

        info = _disease_info.get(class_name, {})
        display_name = info.get("common", class_name.replace("_", " "))
        severity = info.get("severity", "Moderate")
        rec = info.get("rec", "Monitor your crop and consult a local agricultural extension officer.")

        return {
            "disease_detected": display_name,
            "confidence": round(conf, 2),
            "severity": severity,
            "recommendation": rec,
            "recommendations": [s.strip() for s in rec.split(".") if s.strip()],
            "model_class": class_name,
            "source": "Trained PlantVillage CNN Model",
        }
    except Exception as e:
        print(f"Sentinel TF inference error: {e}")
        return None


@app.post("/sentinel/detect")
async def sentinel_detect(file: UploadFile = File(...)):
    """Real crop disease detection — uses trained model + OpenCV analysis together."""
    image_content = await file.read()
    if len(image_content) < 100:
        return {"status": "error", "analysis": {"disease_detected": "Invalid Image", "confidence": 0, "severity": "None", "recommendation": "Please upload a valid image file (JPG, PNG)."}}

    # Always run OpenCV analysis (fast, provides color breakdown)
    cv_result = None
    try:
        cv_result = _analyze_image_cv(image_content)
    except Exception:
        pass

    # Run TF model if available
    tf_result = _analyze_image_tf(image_content)

    # Decision logic: combine both signals
    if tf_result and tf_result.get("confidence", 0) > 0.6:
        auth.db_increment_stat("disease_scans")
        # High-confidence TF prediction — but cross-check with OpenCV
        if cv_result:
            ca = cv_result.get("image_analysis", {})
            disease_pct = ca.get("brown_diseased_pct", 0) + ca.get("orange_rust_pct", 0) + ca.get("dark_necrotic_pct", 0) + ca.get("white_mold_pct", 0)
            tf_says_healthy = "healthy" in tf_result.get("model_class", "").lower() or tf_result.get("disease_detected") == "Healthy Crop"

            # If TF says healthy but OpenCV sees >15% diseased tissue, prefer OpenCV
            if tf_says_healthy and disease_pct > 15:
                cv_result["source"] = "OpenCV Analysis (visual disease indicators detected)"
                return {"status": "completed", "analysis": cv_result}

            # Enrich TF result with OpenCV color breakdown
            tf_result["image_analysis"] = ca
            tf_result["affected_area_percent"] = cv_result.get("affected_area_percent", 0)
        return {"status": "completed", "analysis": tf_result}

    # Low-confidence TF or no TF model — use OpenCV
    if cv_result:
        auth.db_increment_stat("disease_scans")
        return {"status": "completed", "analysis": cv_result}

    # Last resort
    return {"status": "error", "analysis": {"disease_detected": "Analysis Failed", "confidence": 0, "severity": "None", "recommendation": "Could not process image. Please try again with a clear photo of the affected crop."}}

# ==================== CHAT + LINGUIST MERGED ENDPOINTS ====================
@app.post("/chat/query")
async def chat_query_endpoint(query: str = "", farmer_id: str = "farmer_001", lang: str = "English"):
    """Merged AI assistant + Linguist: orchestrates all agents with bilingual support"""
    try:
        q = query.lower().strip()
        if not q:
            return {"status": "completed", "response": "Hello! I'm AgroAgent, your AI farming assistant. Ask me about crop prices, pest problems, weather, or anything agriculture-related. You can switch to Luganda anytime!", "language": lang, "intent": "greeting"}

        # Language-aware greeting
        is_luganda = lang.lower() == "luganda"

        # --- Intent detection (keyword-based for test server) ---
        intent = "general"
        crop_context = "agriculture"

        # Market/price intent
        price_words = ["price", "market", "cost", "sell", "buy", "forecast", "emirimu", "bbeeyi", "tunda"]
        if any(w in q for w in price_words):
            intent = "market"

        # Disease/pest intent
        disease_words = ["disease", "sick", "pest", "blight", "wilt", "spot", "rot", "bug", "insect", "bulwadde", "kawuka"]
        if any(w in q for w in disease_words):
            intent = "disease"

        # Input/fertilizer intent
        input_words = ["fertilizer", "seed", "spray", "chemical", "manure", "eddagala", "ensigo"]
        if any(w in q for w in input_words):
            intent = "inputs"

        # DAO/governance
        if any(w in q for w in ["vote", "dao", "proposal", "govern", "cooperative"]):
            intent = "dao"

        # Trust/credit
        if any(w in q for w in ["credit", "score", "trust", "identity", "blockchain", "reputation"]):
            intent = "trust"

        # Weather
        if any(w in q for w in ["weather", "rain", "drought", "climate", "obudde"]):
            intent = "weather"

        # Crop detection
        crops = {"coffee": "Coffee", "maize": "Maize", "beans": "Beans", "matooke": "Matooke",
                 "rice": "Rice", "cassava": "Cassava", "banana": "Banana", "tea": "Tea",
                 "muwogo": "Cassava", "kawunga": "Maize", "bbaano": "Beans", "emmwaanyi": "Coffee"}
        for key, name in crops.items():
            if key in q:
                crop_context = name
                break

        # --- Generate response based on intent ---
        if intent == "market":
            # Parse time horizon
            import re
            horizon = "30 days"
            m = re.search(r'(\d+)\s*(day|week|month|year)', q)
            if m:
                num = int(m.group(1))
                unit = m.group(2)
                if "week" in unit: horizon = f"{num * 7} days"
                elif "month" in unit: horizon = f"{num} month(s)"
                elif "year" in unit: horizon = f"{num} year(s)"
                else: horizon = f"{num} days"
            elif "tomorrow" in q: horizon = "1 day"
            elif "next week" in q: horizon = "7 days"
            elif "next month" in q: horizon = "1 month"

            predicted_price = {"Coffee": 9500, "Maize": 1800, "Beans": 4200, "Matooke": 3500, "Rice": 5800, "Cassava": 1200, "Tea": 7200}.get(crop_context, 3000)
            confidence = 87

            if is_luganda:
                response = f"**Okutegeera Ebyobusubuzi bya {crop_context}:**\n\nEbbeeyi ey'okusuubira mu **{horizon}** eri ku **{predicted_price:,} UGX/kg** (Obukakamu: {confidence}%).\n\n**Amagezi g'Omuyambi:** Tunda ng'ebbeeyi ennungi. Kebera ebbanga ly'okutunda n'osome embeera y'ekatale."
            else:
                response = f"**Market Forecast for {crop_context}:**\n\nThe predicted price over the next **{horizon}** is **{predicted_price:,} UGX/kg** (Confidence: {confidence}%).\n\n**AI Recommendation:** Consider selling when prices are favorable. Monitor market trends through the Broker Negotiator for optimal timing."

        elif intent == "disease":
            if is_luganda:
                response = f"**Okukebera Endwadde z'Ebirime:**\n\nObulimi bwo buyinza okuba n'obuzibu. Ebintu by'oyinza okukola:\n\n1. **Gyayo ebikoola** ebilwadde\n2. **Fufuggaza** eddagala ery'ekikolo (copper-based fungicide)\n3. **Londa** emimera egy'obuzimbe\n4. **Tikka** ekifaananyi ky'ekimera kyo ku **Sentinel Vision** okufuna obuyambi obw'enjawulo\n\nNjagala okukuyamba n'eky'enjawulo ki?"
            else:
                response = f"**Crop Disease Advisory:**\n\nBased on your description, here are recommended steps:\n\n1. **Remove** affected leaves immediately to prevent spread\n2. **Apply** copper-based fungicide within 48 hours\n3. **Improve** air circulation around your crops\n4. **Upload** a photo on **Sentinel Vision** for AI-powered disease identification\n\nCommon diseases in Uganda include leaf blight, bacterial wilt, and coffee berry disease. Would you like more specific advice?"

        elif intent == "inputs":
            if is_luganda:
                response = f"**Amagezi ku Byenfuna mu Bulimi:**\n\n- **Eddagala ery'ettaka:** DAP ne NPK birungi nnyo eri ebirime bingi\n- **Ensigo:** Kozesa ensigo ez'omulembe ezikakasiddwa\n- **Eddagala ly'ebiwuka:** Fufuggaza buli wiiki bbiri\n\nBuuza ku bikwata ku kirime ky'oli okufuna amagezi ag'enjawulo."
            else:
                response = f"**Agricultural Inputs Advisory:**\n\n- **Fertilizers:** DAP and NPK are recommended for most crops in Uganda\n- **Seeds:** Use certified improved seed varieties from NARO\n- **Pesticides:** Apply every 2 weeks during growing season\n- **Organic alternatives:** Compost and neem-based sprays\n\nWould you like specific input recommendations for a particular crop?"

        elif intent == "dao":
            if is_luganda:
                response = "**DAO y'Abalimi:**\n\n3 by'ebya kukola ebiriwo:\n1. **Okugula Ensigo Awamu** - Amalulu 156 agakkiriza\n2. **Entambula ey'Awamu** - Amalulu 89 agakkiriza\n\nLondawo eky'okulaba oba okuvvoota."
            else:
                response = "**Farmer DAO Governance:**\n\nThere are **3 active proposals**:\n1. **Community Seed Bank** — 156 votes for, 23 against\n2. **Cooperative Transport Network** — 89 votes for, 12 against\n3. **Shared Irrigation System** — 45 votes for, 8 against\n\nVisit the **Trust Blockchain** page to cast your vote."

        elif intent == "trust":
            if is_luganda:
                response = "**Obukugu bwo ku Blockchain:**\n\n- **Trust Score:** 78/100 ✅\n- **Emirimu:** 12 gyotteddemu\n- **Okusasulwa:** 100% ku budde\n\nScore yo eyinza okwongezebwa ng'otunda ate n'okusasula ku budde."
            else:
                response = "**Your Blockchain Trust Profile:**\n\n- **Trust Score:** 78/100 ✅\n- **Transactions:** 12 completed\n- **Payment History:** 100% on-time\n- **Verified Crops:** Coffee, Maize, Beans\n\nYour score improves with consistent quality deliveries and on-time payments."

        elif intent == "weather":
            if is_luganda:
                response = "**Embeera y'Obudde mu Uganda:**\n\n🌧️ Enkuba entono zisuubirwa mu nnaku 3 ezijja\n🌡️ Obubugumu: 24-28°C\n💧 Obunnyogovu bw'obudde: 72%\n\n**Amagezi:** Kino kye kiseera ekirungi okusiga. Kakasa nti ettaka liriko amazzi ag'okumala."
            else:
                response = "**Uganda Weather Outlook:**\n\n🌧️ Light rainfall expected in the next 3 days\n🌡️ Temperature: 24-28°C\n💧 Humidity: 72%\n\n**Advisory:** Good planting conditions ahead. Ensure adequate soil moisture before planting. Monitor the Sentinel Vision for satellite-based weather data."
        else:
            # General / fallback
            if is_luganda:
                response = f"Nze **AgroAgent Uganda**, omuyambi wo mu by'obulimi. Nsobola okukuyamba ku:\n\n- 📊 **Ebyobusubuzi** — bbeeyi z'ebirime n'okutegeera ekatale\n- 🌿 **Endwadde z'ebirime** — okuzuula n'okujjanjaba\n- 🧪 **Ebyenfuna mu bulimi** — eddagala n'ensigo\n- ☀️ **Embeera y'obudde** — okutegeera enkuba n'ebbugumu\n- 🗳️ **DAO** — okuvvoota ku by'ekibinja\n\nBuuza ekibuuzo kyonna ku by'obulimi!"
            else:
                response = f"I'm **AgroAgent Uganda**, your AI farming assistant. I can help with:\n\n- 📊 **Market Prices** — crop forecasts and market analysis\n- 🌿 **Crop Health** — disease detection and treatment advice\n- 🧪 **Farm Inputs** — fertilizer, seed, and pesticide recommendations\n- ☀️ **Weather** — forecasts and planting advisories\n- 🗳️ **DAO Governance** — vote on cooperative proposals\n- 🔗 **Trust Score** — your blockchain reputation\n\nAsk me anything about agriculture!"

        return {
            "status": "completed",
            "response": response,
            "language": lang,
            "intent": intent,
            "crop": crop_context
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"status": "error", "response": f"Sorry, I encountered an error processing your query. Please try again. ({str(e)})", "language": lang}

@app.get("/chat/query")
async def chat_query_get(query: str = "", farmer_id: str = "farmer_001", lang: str = "English"):
    """GET version delegates to the POST handler"""
    return await chat_query_endpoint(query=query, farmer_id=farmer_id, lang=lang)

# ==================== DAO / TRUST ENDPOINTS ====================

# In-memory DAO store (persists until server restart — real version would use contract)
_dao_proposals = [
    {"id": 1, "title": "Establish Community Seed Bank", "description": "Create a shared seed bank for drought-resistant maize and bean varieties", "proposer": "farmer_042", "votes_for": 156, "votes_against": 23, "status": "active", "voters": {}},
    {"id": 2, "title": "Cooperative Transport Network", "description": "Pool resources for shared transport to Kampala markets", "proposer": "farmer_108", "votes_for": 89, "votes_against": 12, "status": "active", "voters": {}},
    {"id": 3, "title": "Solar-Powered Irrigation Fund", "description": "Community investment in solar irrigation for dry season farming", "proposer": "farmer_067", "votes_for": 234, "votes_against": 45, "status": "passed", "voters": {}},
]
_dao_next_id = 4

@app.get("/dao/proposals")
async def get_proposals():
    return {
        "status": "completed",
        "proposals": [{k: v for k, v in p.items() if k != "voters"} for p in _dao_proposals]
    }

@app.post("/dao/vote")
async def cast_vote(proposal_id: int = 0, farmer_id: str = "farmer_001", support: bool = True):
    global _dao_proposals
    for p in _dao_proposals:
        if p["id"] == proposal_id:
            # Prevent double-voting
            if farmer_id in p.get("voters", {}):
                return {"status": "completed", "result": {"proposal_id": proposal_id, "voter": farmer_id, "support": support, "message": "Already voted on this proposal"}}
            if support:
                p["votes_for"] += 1
            else:
                p["votes_against"] += 1
            p["voters"][farmer_id] = support
            # Check if passed (>66% support and > 100 votes)
            total = p["votes_for"] + p["votes_against"]
            if total > 100 and p["votes_for"] / total > 0.66:
                p["status"] = "passed"
            return {
                "status": "completed",
                "result": {
                    "proposal_id": proposal_id,
                    "voter": farmer_id,
                    "support": support,
                    "new_votes_for": p["votes_for"],
                    "new_votes_against": p["votes_against"],
                    "message": f"Vote {'for' if support else 'against'} proposal {proposal_id} recorded"
                }
            }
    return JSONResponse(status_code=404, content={"error": "Proposal not found"})

@app.post("/dao/propose")
async def create_proposal(request: Request):
    global _dao_next_id, _dao_proposals
    body = await request.json()
    farmer_id = body.get("farmer_id", "")
    title = body.get("title", "")
    desc = body.get("description", body.get("desc", ""))
    if not title:
        return JSONResponse(status_code=400, content={"error": "Title is required"})
    proposal = {"id": _dao_next_id, "title": title, "description": desc, "proposer": farmer_id, "votes_for": 1, "votes_against": 0, "status": "active", "voters": {farmer_id: True}}
    _dao_proposals.append(proposal)
    _dao_next_id += 1
    return {"status": "completed", "proposal": {k: v for k, v in proposal.items() if k != "voters"}}

# ==================== TRUST AGENT ENDPOINTS ====================

# In-memory farmer trust store (bridges off-chain ML scoring + on-chain state)
_farmer_trust_scores = {}

def _calculate_trust_score(farmer_id: str):
    """Calculate trust score using weighted factors (mirrors on-chain getTrustScore logic)"""
    stored = _farmer_trust_scores.get(farmer_id, {})
    credit_score = stored.get("credit_score", 500)
    delivery = stored.get("delivery_score", 85)
    quality = stored.get("quality_score", 80)
    communication = stored.get("communication_score", 75)
    trades = stored.get("successful_trades", 0)
    disputes = stored.get("dispute_count", 0)
    is_verified = stored.get("is_verified", False)

    avg_reputation = (delivery + quality + communication) / 3
    # Weighted: credit 40%, reputation 60% (same as AgroIdentityV2 contract)
    trust_score = (credit_score * 0.4 + avg_reputation * 10 * 0.6)
    trust_score = max(0, trust_score - disputes * 10)
    if is_verified:
        trust_score = min(trust_score + 25, 1000)
    trust_score = min(trust_score + trades * 2, 1000)
    return round(trust_score, 1)

@app.get("/trust/credit-score/{farmer_id}")
async def get_credit_score(farmer_id: str):
    """Fetch trust score — tries on-chain first, falls back to in-memory + ML"""
    wallet = _farmer_trust_scores.get(farmer_id, {}).get("wallet_address", "")
    on_chain_data = None

    # Try on-chain read if farmer has a linked wallet
    if wallet and trust_agent.contract:
        on_chain_data = await trust_agent.get_on_chain_profile(wallet)

    if on_chain_data:
        on_chain_trust = await trust_agent.get_on_chain_trust_score(wallet) or 0
        # Sync on-chain state back to in-memory store
        _farmer_trust_scores.setdefault(farmer_id, {})
        _farmer_trust_scores[farmer_id].update({
            "credit_score": on_chain_data["credit_score"],
            "delivery_score": on_chain_data["delivery_score"],
            "quality_score": on_chain_data["quality_score"],
            "communication_score": on_chain_data["communication_score"],
            "successful_trades": on_chain_data["successful_trades"],
            "dispute_count": on_chain_data["dispute_count"],
            "is_verified": on_chain_data["is_verified"],
        })
        return {
            "farmer_id": farmer_id,
            "on_chain_score": on_chain_trust,
            "credit_score": on_chain_data["credit_score"],
            "status": "verified" if on_chain_data["is_verified"] else "unverified",
            "blockchain_synced": True,
            "source": "On-Chain AgroIdentityV2 (Sepolia)",
            "factors": {
                "delivery_score": on_chain_data["delivery_score"],
                "quality_score": on_chain_data["quality_score"],
                "communication_score": on_chain_data["communication_score"],
                "successful_trades": on_chain_data["successful_trades"],
                "dispute_count": on_chain_data["dispute_count"],
                "certifications": on_chain_data.get("certifications", []),
            }
        }

    # Fallback: in-memory store + ML scoring
    stored = _farmer_trust_scores.get(farmer_id, {})
    score = _calculate_trust_score(farmer_id)

    # ML risk assessment (enrich with model prediction)
    ml_result = await trust_agent.get_real_credit_data(wallet or farmer_id)

    return {
        "farmer_id": farmer_id,
        "on_chain_score": score,
        "credit_score": stored.get("credit_score", 500),
        "status": "verified" if stored.get("is_verified", False) else "unverified",
        "blockchain_synced": config.contracts_deployed(),
        "source": ml_result.get("source", "Off-chain"),
        "ml_confidence": ml_result.get("confidence"),
        "factors": {
            "delivery_score": stored.get("delivery_score", 85),
            "quality_score": stored.get("quality_score", 80),
            "communication_score": stored.get("communication_score", 75),
            "successful_trades": stored.get("successful_trades", 0),
            "dispute_count": stored.get("dispute_count", 0)
        }
    }

@app.post("/trust/register-farmer")
async def register_farmer_trust(request: Request):
    """Register farmer in trust system + on-chain if wallet provided"""
    body = await request.json()
    farmer_id = body.get("farmer_id", "")
    wallet_address = body.get("wallet_address", "")
    location = body.get("location", "Uganda")
    farm_size = body.get("farm_size", 1)
    crop_specialties = body.get("crop_specialties", [])

    _farmer_trust_scores[farmer_id] = {
        "wallet_address": wallet_address,
        "credit_score": 500,
        "delivery_score": 100,
        "quality_score": 100,
        "communication_score": 100,
        "successful_trades": 0,
        "dispute_count": 0,
        "is_verified": False,
        "location": location,
        "farm_size": farm_size,
        "crop_specialties": crop_specialties,
        "carbon_credits": 0,
        "registered_at": datetime.now().isoformat()
    }

    # ML trustworthiness prediction for new farmer
    ml_prediction = await trust_agent.predict_trustworthiness([
        0.75,              # default txn_rate
        1,                 # default repayment
        0,                 # no DAO activity yet
        farm_size,
        1                  # 1 year tenure (new)
    ])

    return {
        "status": "success",
        "message": "Farmer registered in trust system",
        "trust_score": 500,
        "farmer_id": farmer_id,
        "ml_assessment": ml_prediction,
        "blockchain_registration": "deployed" if config.contracts_deployed() else "pending"
    }

@app.post("/trust/update-reputation")
async def update_reputation(request: Request):
    """Update farmer reputation scores — writes on-chain if wallet linked"""
    body = await request.json()
    farmer_id = body.get("farmer_id", "")
    delivery = body.get("delivery_score")
    quality = body.get("quality_score")
    communication = body.get("communication_score")

    if farmer_id not in _farmer_trust_scores:
        _farmer_trust_scores[farmer_id] = {"credit_score": 500, "delivery_score": 85, "quality_score": 80, "communication_score": 75, "successful_trades": 0, "dispute_count": 0, "is_verified": False}

    stored = _farmer_trust_scores[farmer_id]
    if delivery is not None:
        stored["delivery_score"] = round(stored.get("delivery_score", 85) * 0.7 + delivery * 0.3, 1)
    if quality is not None:
        stored["quality_score"] = round(stored.get("quality_score", 80) * 0.7 + quality * 0.3, 1)
    if communication is not None:
        stored["communication_score"] = round(stored.get("communication_score", 75) * 0.7 + communication * 0.3, 1)

    # Write to blockchain if wallet linked
    tx_hash = None
    wallet = stored.get("wallet_address", "")
    if wallet and trust_agent.contract:
        tx_hash = await trust_agent.update_reputation_on_chain(
            wallet,
            int(stored["delivery_score"]),
            int(stored["quality_score"]),
            int(stored["communication_score"])
        )

    result = {
        "status": "success",
        "new_trust_score": _calculate_trust_score(farmer_id),
        "blockchain_tx": tx_hash
    }
    if tx_hash:
        auth.db_increment_stat("blockchain_txns")
    return result

@app.post("/trust/record-trade")
async def record_successful_trade(request: Request):
    """Record a successful trade — updates credit on-chain if wallet linked"""
    body = await request.json()
    farmer_id = body.get("farmer_id", "")
    volume = body.get("volume", 0)

    if farmer_id not in _farmer_trust_scores:
        _farmer_trust_scores[farmer_id] = {"credit_score": 500, "delivery_score": 85, "quality_score": 80, "communication_score": 75, "successful_trades": 0, "dispute_count": 0, "is_verified": False}

    stored = _farmer_trust_scores[farmer_id]
    stored["successful_trades"] = stored.get("successful_trades", 0) + 1
    bonus = 5 + min(volume // 100, 15) + min(stored["successful_trades"] // 10, 10)
    stored["credit_score"] = min(stored.get("credit_score", 500) + bonus, 1000)

    # Write to blockchain
    tx_hash = None
    wallet = stored.get("wallet_address", "")
    if wallet and trust_agent.contract:
        from web3 import Web3
        volume_wei = Web3.to_wei(max(volume / 10000, 0.001), 'ether')
        tx_hash = await trust_agent.record_trade_on_chain(wallet, volume_wei)

    result = {
        "status": "success",
        "new_credit_score": stored["credit_score"],
        "new_trust_score": _calculate_trust_score(farmer_id),
        "blockchain_tx": tx_hash
    }
    if tx_hash:
        auth.db_increment_stat("blockchain_txns")
    return result

@app.post("/trust/verify-farmer")
async def verify_farmer(request: Request):
    """KYC-verify a farmer — writes verification on-chain"""
    body = await request.json()
    farmer_id = body.get("farmer_id", "")

    if farmer_id not in _farmer_trust_scores:
        return JSONResponse(status_code=404, content={"error": "Farmer not found in trust system"})

    stored = _farmer_trust_scores[farmer_id]
    stored["is_verified"] = True
    stored["credit_score"] = min(stored.get("credit_score", 500) + 50, 1000)

    tx_hash = None
    wallet = stored.get("wallet_address", "")
    if wallet and trust_agent.contract:
        tx_hash = await trust_agent.verify_farmer_on_chain(wallet)

    result = {
        "status": "success",
        "farmer_id": farmer_id,
        "is_verified": True,
        "new_trust_score": _calculate_trust_score(farmer_id),
        "blockchain_tx": tx_hash
    }
    if tx_hash:
        auth.db_increment_stat("blockchain_txns")
    return result

@app.post("/trust/predict")
async def predict_trust(request: Request):
    """ML prediction endpoint — takes raw features and returns trust assessment"""
    body = await request.json()
    txn_rate = body.get("txn_rate", 0.75)
    repayment = body.get("repayment", 1)
    dao_activity = body.get("dao_activity", 5)
    farm_size = body.get("farm_size", 2.0)
    tenure = body.get("tenure", 3)

    result = await trust_agent.predict_trustworthiness([txn_rate, repayment, dao_activity, farm_size, tenure])
    return result

# ==================== BLOCKCHAIN CONTRACT ENDPOINTS ====================

@app.get("/api/blockchain/config")
async def get_blockchain_config():
    """Return contract addresses + chain config for frontend wallet integration"""
    addresses = config.get_contract_addresses()
    deployed = config.contracts_deployed()

    # Load ABIs if available
    abis = {}
    for name in ["AgroIdentity", "AgroMarketplace", "AgroEscrow", "AgriCarbonCredit"]:
        abi = config.load_contract_abi(name)
        if abi:
            abis[name] = abi

    return {
        "status": "success",
        "deployed": deployed,
        "network": {
            "name": "sepolia" if config.CHAIN_ID == 11155111 else "localhost",
            "chainId": config.CHAIN_ID,
            "rpcUrl": config.RPC_URL,
        },
        "contracts": {
            "identity": {"address": addresses["identity"], "hasAbi": "AgroIdentity" in abis},
            "escrow": {"address": addresses["escrow"], "hasAbi": "AgroEscrow" in abis},
            "marketplace": {"address": addresses["marketplace"], "hasAbi": "AgroMarketplace" in abis},
            "carbon": {"address": addresses["carbon"], "hasAbi": "AgriCarbonCredit" in abis},
        },
        "abis": abis
    }

@app.post("/api/blockchain/link-wallet")
async def link_wallet(request: Request, authorization: Optional[str] = Header(None)):
    """Link MetaMask wallet address to user account"""
    if not authorization:
        return JSONResponse(status_code=401, content={"error": "Not authenticated"})
    token = authorization.replace("Bearer ", "")
    user = auth.get_user_by_token(token)
    if not user:
        return JSONResponse(status_code=401, content={"error": "Invalid token"})

    body = await request.json()
    wallet_address = body.get("wallet_address", "").strip()
    if not wallet_address or len(wallet_address) != 42 or not wallet_address.startswith("0x"):
        return JSONResponse(status_code=400, content={"error": "Invalid wallet address"})

    # Store wallet in user DB
    import sqlite3
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agroagent.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        # Add wallet column if it doesn't exist
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN wallet_address TEXT DEFAULT ''")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # Column already exists

        cursor.execute("UPDATE users SET wallet_address = ? WHERE id = ?", (wallet_address, user["id"]))
        conn.commit()

        # Also register in trust system
        farmer_id = f"farmer_{user['id']}"
        if farmer_id not in _farmer_trust_scores:
            _farmer_trust_scores[farmer_id] = {
                "wallet_address": wallet_address,
                "credit_score": 500,
                "delivery_score": 100,
                "quality_score": 100,
                "communication_score": 100,
                "successful_trades": 0,
                "dispute_count": 0,
                "is_verified": False,
                "registered_at": datetime.now().isoformat()
            }
        else:
            _farmer_trust_scores[farmer_id]["wallet_address"] = wallet_address

        return {
            "status": "success",
            "message": "Wallet linked successfully",
            "wallet_address": wallet_address,
            "farmer_id": farmer_id,
            "trust_score": _calculate_trust_score(farmer_id)
        }
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
    finally:
        conn.close()

@app.get("/api/blockchain/wallet")
async def get_wallet(authorization: Optional[str] = Header(None)):
    """Get linked wallet address for current user"""
    if not authorization:
        return JSONResponse(status_code=401, content={"error": "Not authenticated"})
    token = authorization.replace("Bearer ", "")
    user = auth.get_user_by_token(token)
    if not user:
        return JSONResponse(status_code=401, content={"error": "Invalid token"})

    import sqlite3
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agroagent.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT wallet_address FROM users WHERE id = ?", (user["id"],))
        row = cursor.fetchone()
        wallet = row[0] if row and row[0] else ""
        farmer_id = f"farmer_{user['id']}"
        return {
            "status": "success",
            "wallet_address": wallet,
            "farmer_id": farmer_id,
            "trust_score": _calculate_trust_score(farmer_id) if wallet else 0,
            "contracts_deployed": config.contracts_deployed()
        }
    except sqlite3.OperationalError:
        return {"status": "success", "wallet_address": "", "farmer_id": f"farmer_{user['id']}", "trust_score": 0, "contracts_deployed": config.contracts_deployed()}
    finally:
        conn.close()

# ==================== NOTIFICATION SYSTEM ====================
_auto_deal_rules = {}  # buyer_email -> {crop_type, max_price, auto_accept: bool}

def _create_notification(user_email: str, notif_type: str, title: str, message: str, data: dict = None):
    """Create a notification for a user — persisted to SQLite"""
    data_str = json.dumps(data or {})
    nid = auth.db_create_notification(user_email, title, message, notif_type, data_str)
    return {"id": nid, "user_email": user_email, "type": notif_type, "title": title, "message": message, "data": data or {}, "read": False}

@app.get("/notifications")
async def get_notifications(email: str = "", unread_only: bool = False, limit: int = 50):
    """Get notifications for a user (from DB)"""
    if not email:
        return JSONResponse(status_code=400, content={"error": "email required"})
    notifs, unread_count = auth.db_get_notifications(email, unread_only, limit)
    return {"status": "success", "notifications": notifs, "unread_count": unread_count}

@app.post("/notifications/read")
async def mark_notifications_read(request: Request):
    """Mark notifications as read (DB)"""
    body = await request.json()
    email = body.get("email", "")
    notif_ids = body.get("ids", [])
    auth.db_mark_notifications_read(email, notif_ids if notif_ids else None)
    return {"status": "success"}

@app.post("/notifications/clear")
async def clear_notifications(request: Request):
    """Clear read notifications (DB)"""
    body = await request.json()
    email = body.get("email", "")
    auth.db_clear_read_notifications(email)
    return {"status": "success"}

# ==================== AUTO-DEAL RULES ====================
@app.post("/buyer/auto-deal-rule")
async def set_auto_deal_rule(request: Request):
    """Buyer sets auto-accept rules: if listing matches criteria, auto-make offer"""
    body = await request.json()
    email = body.get("email", "")
    if not email:
        return JSONResponse(status_code=400, content={"error": "email required"})
    rule = {
        "crop_type": body.get("crop_type", ""),
        "max_price": body.get("max_price", 0),
        "min_quality": body.get("min_quality", ""),
        "auto_accept": body.get("auto_accept", False),
        "max_quantity": body.get("max_quantity", 0),
        "enabled": body.get("enabled", True),
        "created_at": datetime.now().isoformat()
    }
    _auto_deal_rules[email] = rule
    _create_notification(email, "auto_deal", "Auto-Deal Rule Set",
        f"Auto-offer enabled for {rule['crop_type'] or 'any crop'} ≤ {rule['max_price']:,.0f} UGX/kg" if rule['max_price'] else "Auto-deal rule created",
        {"rule": rule})
    return {"status": "success", "rule": rule}

@app.get("/buyer/auto-deal-rule")
async def get_auto_deal_rule(email: str = ""):
    if not email:
        return JSONResponse(status_code=400, content={"error": "email required"})
    rule = _auto_deal_rules.get(email)
    return {"status": "success", "rule": rule}

@app.delete("/buyer/auto-deal-rule")
async def delete_auto_deal_rule(request: Request):
    body = await request.json()
    email = body.get("email", "")
    if email in _auto_deal_rules:
        del _auto_deal_rules[email]
    return {"status": "success"}

def _check_auto_deals(listing: dict):
    """When a new listing is created, check if any buyer auto-deal rules match"""
    global _marketplace_next_trade
    for buyer_email, rule in _auto_deal_rules.items():
        if not rule.get("enabled"):
            continue
        # Match crop type
        if rule.get("crop_type") and rule["crop_type"].lower() != listing.get("crop_type", "").lower():
            continue
        # Match max price
        if rule.get("max_price") and listing.get("price_per_kg", 0) > rule["max_price"]:
            continue
        # Match quality
        if rule.get("min_quality") and listing.get("quality", "") != rule["min_quality"]:
            continue

        # Auto-make offer
        qty = min(listing.get("quantity", 0), rule.get("max_quantity", listing.get("quantity", 0))) if rule.get("max_quantity") else listing.get("quantity", 0)
        offer = {
            "buyer_wallet": buyer_email,
            "offered_price": listing.get("price_per_kg", 0),
            "quantity": qty,
            "timestamp": datetime.now().isoformat(),
            "auto_deal": True
        }
        listing["offers"].append(offer)

        # Notify buyer
        _create_notification(buyer_email, "auto_deal", "Auto-Offer Placed!",
            f"Auto-offer for {listing['crop_type']} — {qty}kg @ {listing['price_per_kg']:,.0f} UGX/kg (Listing #{listing['id']})",
            {"listing_id": listing["id"], "offer": offer})

        # Notify farmer
        farmer_email = listing.get("farmer_email", "")
        if farmer_email:
            _create_notification(farmer_email, "offer_received", "New Auto-Offer Received",
                f"{buyer_email} placed an auto-offer for {listing['crop_type']} — {qty}kg @ {listing['price_per_kg']:,.0f} UGX/kg",
                {"listing_id": listing["id"], "offer": offer})

# ==================== MARKETPLACE ENDPOINTS ====================

# In-memory cache — populated from DB at startup
_marketplace_listings = []
_marketplace_trades = []
_marketplace_next_listing = 1
_marketplace_next_trade = 1

def _load_marketplace_from_db():
    """Load persisted marketplace data from SQLite on startup"""
    global _marketplace_listings, _marketplace_trades, _marketplace_next_listing, _marketplace_next_trade
    db_listings = auth.db_get_listings(state="LISTED") + auth.db_get_listings(state="ESCROWED")
    for row in db_listings:
        listing = {
            "id": row["id"],
            "farmer_id": row["farmer_id"],
            "farmer_email": "",
            "farmer_wallet": "",
            "crop_type": row["crop_type"],
            "quantity": row["quantity"],
            "price_per_kg": row["price_per_unit"],
            "quality": "Grade A",
            "location": row["location"],
            "organic": False,
            "image_hash": "",
            "expiry_date": "",
            "state": row["state"],
            "listed_at": row["created_at"],
            "offers": []
        }
        _marketplace_listings.append(listing)
    db_trades = auth.db_get_trades()
    for row in db_trades:
        trade = {
            "id": row["id"],
            "listing_id": row["listing_id"],
            "farmer_wallet": "",
            "farmer_id": row["farmer_id"],
            "buyer_wallet": row["buyer_id"],
            "crop_type": row["crop_type"],
            "quantity": row["quantity"],
            "agreed_price": row["total_price"] / max(row["quantity"], 1),
            "total_value": row["total_price"],
            "state": row["state"],
            "created_at": row["created_at"],
            "quality_score": None,
            "dispute": None
        }
        _marketplace_trades.append(trade)
    if _marketplace_listings:
        _marketplace_next_listing = max(l["id"] for l in _marketplace_listings) + 1
    if _marketplace_trades:
        _marketplace_next_trade = max(t["id"] for t in _marketplace_trades) + 1

@app.post("/marketplace/list-crop")
async def list_crop_marketplace(request: Request):
    """List a crop for sale on the marketplace — persisted to DB"""
    global _marketplace_next_listing
    body = await request.json()

    farmer_id = body.get("farmer_id", "farmer_001")
    crop_type = body.get("crop_type", "")
    quantity = body.get("quantity", 0)
    price_per_kg = body.get("price_per_kg", 0)
    location = body.get("location", "Uganda")

    # Persist to DB
    db_id = auth.db_create_listing(farmer_id, crop_type, quantity, "kg", price_per_kg, location)
    auth.db_increment_stat("total_listings")

    listing = {
        "id": db_id,
        "farmer_id": farmer_id,
        "farmer_email": body.get("farmer_email", ""),
        "farmer_wallet": body.get("farmer_wallet", ""),
        "crop_type": crop_type,
        "quantity": quantity,
        "price_per_kg": price_per_kg,
        "quality": body.get("quality", "Grade A"),
        "location": location,
        "organic": body.get("organic", False),
        "image_hash": body.get("image_hash", ""),
        "expiry_date": body.get("expiry_date", ""),
        "state": "LISTED",
        "listed_at": datetime.now().isoformat(),
        "offers": []
    }
    _marketplace_listings.append(listing)
    _marketplace_next_listing = db_id + 1

    _check_auto_deals(listing)

    # Notify all buyers about new listing
    farmer_name = body.get("farmer_name", farmer_id)
    buyer_emails = auth.get_all_buyer_emails(crop_type)
    farmer_email = body.get("farmer_email", "")
    for be in buyer_emails:
        if be == farmer_email:
            continue  # don't notify the farmer themselves
        _create_notification(be, "price_alert", f"New Listing: {crop_type}",
            f"{farmer_name} listed {quantity}kg of {crop_type} at {price_per_kg:,.0f} UGX/kg from {location}. Check the marketplace!",
            {"listing_id": db_id, "crop_type": crop_type, "quantity": quantity, "price_per_kg": price_per_kg})

    return {
        "status": "success",
        "listing": listing,
        "message": f"Crop listed on marketplace. Listing #{listing['id']}",
        "on_chain": config.contracts_deployed()
    }

@app.get("/marketplace/listings")
async def get_marketplace_listings(crop_type: str = "", farmer_id: str = ""):
    """Get active marketplace listings"""
    listings = [l for l in _marketplace_listings if l["state"] == "LISTED"]
    if crop_type:
        listings = [l for l in listings if l["crop_type"].lower() == crop_type.lower()]
    if farmer_id:
        listings = [l for l in listings if l["farmer_id"] == farmer_id]
    return {"status": "success", "listings": listings, "total": len(listings)}

@app.post("/marketplace/make-offer")
async def make_offer(request: Request):
    """Buyer makes an offer on a listing"""
    body = await request.json()
    listing_id = body.get("listing_id", 0)
    buyer_wallet = body.get("buyer_wallet", "")
    offered_price = body.get("offered_price", 0)
    quantity = body.get("quantity", 0)

    for listing in _marketplace_listings:
        if listing["id"] == listing_id and listing["state"] == "LISTED":
            offer = {
                "buyer_wallet": buyer_wallet,
                "offered_price": offered_price,
                "quantity": quantity,
                "timestamp": datetime.now().isoformat()
            }
            listing["offers"].append(offer)

            # Notify farmer about the new offer
            farmer_email = listing.get("farmer_email", "")
            if farmer_email:
                _create_notification(farmer_email, "offer_received", "New Offer Received!",
                    f"{buyer_wallet} offered {offered_price:,.0f} UGX/kg for {listing['crop_type']} ({quantity}kg) — Listing #{listing_id}",
                    {"listing_id": listing_id, "offer": offer})

            return {"status": "success", "message": "Offer submitted", "offer": offer}

    return JSONResponse(status_code=404, content={"error": "Listing not found or not available"})

@app.post("/marketplace/accept-offer")
async def accept_offer_marketplace(request: Request):
    """Farmer accepts a buyer's offer — creates trade agreement (persisted to DB)"""
    global _marketplace_next_trade
    body = await request.json()
    listing_id = body.get("listing_id", 0)
    buyer_wallet = body.get("buyer_wallet", "")

    for listing in _marketplace_listings:
        if listing["id"] == listing_id:
            offer = next((o for o in listing["offers"] if o["buyer_wallet"] == buyer_wallet), None)
            if not offer:
                return JSONResponse(status_code=404, content={"error": "Offer not found"})

            total_value = offer["offered_price"] * offer["quantity"]
            # Persist trade to DB
            db_trade_id = auth.db_create_trade(
                listing_id, buyer_wallet, listing["farmer_id"],
                listing["crop_type"], offer["quantity"], total_value
            )
            auth.db_update_listing_state(listing_id, "ESCROWED")
            auth.db_increment_stat("total_trades")

            trade = {
                "id": db_trade_id,
                "listing_id": listing_id,
                "farmer_wallet": listing["farmer_wallet"],
                "farmer_id": listing["farmer_id"],
                "buyer_wallet": buyer_wallet,
                "crop_type": listing["crop_type"],
                "quantity": offer["quantity"],
                "agreed_price": offer["offered_price"],
                "total_value": total_value,
                "state": "ESCROWED",
                "created_at": datetime.now().isoformat(),
                "quality_score": None,
                "dispute": None
            }
            _marketplace_trades.append(trade)
            listing["state"] = "ESCROWED"
            _marketplace_next_trade = db_trade_id + 1

            # Update farmer trust - record trade initiation
            farmer_id = listing["farmer_id"]
            if farmer_id in _farmer_trust_scores:
                _farmer_trust_scores[farmer_id]["successful_trades"] = _farmer_trust_scores[farmer_id].get("successful_trades", 0) + 1

            # Notify buyer: offer accepted
            _create_notification(buyer_wallet, "trade_update", "Offer Accepted!",
                f"Your offer for {listing['crop_type']} was accepted. Trade #{trade['id']} created — funds in escrow.",
                {"trade_id": trade["id"], "state": "ESCROWED"})
            # Notify farmer: trade created
            farmer_email = listing.get("farmer_email", "")
            if farmer_email:
                _create_notification(farmer_email, "trade_update", "Trade Created",
                    f"You accepted {buyer_wallet}'s offer. Trade #{trade['id']} — {trade['total_value']:,.0f} UGX in escrow.",
                    {"trade_id": trade["id"], "state": "ESCROWED"})

            return {
                "status": "success",
                "trade": trade,
                "message": "Trade created. Funds held in escrow.",
                "on_chain": config.contracts_deployed()
            }

    return JSONResponse(status_code=404, content={"error": "Listing not found"})

@app.post("/marketplace/mark-shipped")
async def mark_shipped(request: Request):
    """Farmer marks trade as shipped"""
    body = await request.json()
    trade_id = body.get("trade_id", 0)
    for trade in _marketplace_trades:
        if trade["id"] == trade_id and trade["state"] == "ESCROWED":
            trade["state"] = "IN_TRANSIT"
            trade["shipped_at"] = datetime.now().isoformat()
            auth.db_update_trade_state(trade_id, "IN_TRANSIT")
            # Notify buyer: shipment started
            _create_notification(trade.get("buyer_wallet", ""), "trade_update", "Order Shipped!",
                f"Trade #{trade_id} ({trade.get('crop_type', 'Crop')}) has been shipped. Confirm delivery when received.",
                {"trade_id": trade_id, "state": "IN_TRANSIT"})
            return {"status": "success", "trade": trade}
    return JSONResponse(status_code=404, content={"error": "Trade not found or invalid state"})

@app.post("/marketplace/mark-delivered")
async def mark_delivered(request: Request):
    """Buyer confirms delivery"""
    body = await request.json()
    trade_id = body.get("trade_id", 0)
    for trade in _marketplace_trades:
        if trade["id"] == trade_id and trade["state"] == "IN_TRANSIT":
            trade["state"] = "DELIVERED"
            trade["delivered_at"] = datetime.now().isoformat()
            auth.db_update_trade_state(trade_id, "DELIVERED")
            # Notify farmer: delivery confirmed
            farmer_email = ""
            for l in _marketplace_listings:
                if l["id"] == trade.get("listing_id"):
                    farmer_email = l.get("farmer_email", "")
                    break
            if farmer_email:
                _create_notification(farmer_email, "trade_update", "Delivery Confirmed!",
                    f"Trade #{trade_id} ({trade.get('crop_type', 'Crop')}) — buyer confirmed delivery. Awaiting quality review.",
                    {"trade_id": trade_id, "state": "DELIVERED"})
            return {"status": "success", "trade": trade}
    return JSONResponse(status_code=404, content={"error": "Trade not found or invalid state"})

@app.post("/marketplace/assess-quality")
async def assess_quality(request: Request):
    """Sentinel agent assesses crop quality"""
    body = await request.json()
    trade_id = body.get("trade_id", 0)
    quality_score = body.get("quality_score", 0)
    notes = body.get("notes", "")

    for trade in _marketplace_trades:
        if trade["id"] == trade_id and trade["state"] == "DELIVERED":
            trade["quality_score"] = quality_score
            if quality_score >= 70:
                trade["state"] = "COMPLETED"
                auth.db_update_trade_state(trade_id, "COMPLETED")
                # Calculate payment: total - 2.5% platform fee
                platform_fee = trade["total_value"] * 0.025
                farmer_payout = trade["total_value"] - platform_fee
                trade["farmer_payout"] = farmer_payout
                trade["platform_fee"] = platform_fee
                trade["completed_at"] = datetime.now().isoformat()

                # Update trust score
                farmer_id = trade.get("farmer_id", "")
                if farmer_id in _farmer_trust_scores:
                    stored = _farmer_trust_scores[farmer_id]
                    stored["credit_score"] = min(stored.get("credit_score", 500) + 5, 1000)
                    stored["quality_score"] = round(stored.get("quality_score", 80) * 0.7 + min(quality_score, 100) * 0.3, 1)

                # Notify farmer: payment released
                farmer_email = ""
                for l in _marketplace_listings:
                    if l["id"] == trade.get("listing_id"):
                        farmer_email = l.get("farmer_email", "")
                        break
                if farmer_email:
                    _create_notification(farmer_email, "trade_update", "Payment Released!",
                        f"Trade #{trade_id} completed! {farmer_payout:,.0f} UGX released to you.",
                        {"trade_id": trade_id, "state": "COMPLETED", "payout": farmer_payout})
                return {"status": "success", "trade": trade, "message": "Quality approved. Payment released to farmer."}
            else:
                trade["state"] = "DISPUTED"
                auth.db_update_trade_state(trade_id, "DISPUTED")
                trade["dispute"] = {"reason": "quality", "notes": notes, "created_at": datetime.now().isoformat()}
                # Notify farmer: dispute
                farmer_email = ""
                for l in _marketplace_listings:
                    if l["id"] == trade.get("listing_id"):
                        farmer_email = l.get("farmer_email", "")
                        break
                if farmer_email:
                    _create_notification(farmer_email, "dispute", "Trade Disputed",
                        f"Trade #{trade_id} quality score {quality_score}/100 — below threshold. Dispute opened.",
                        {"trade_id": trade_id, "state": "DISPUTED"})
                return {"status": "success", "trade": trade, "message": "Quality below threshold. Dispute created."}

    return JSONResponse(status_code=404, content={"error": "Trade not found or invalid state"})

@app.get("/marketplace/trades")
async def get_trades(farmer_id: str = "", buyer_wallet: str = ""):
    """Get trades for a farmer or buyer"""
    trades = _marketplace_trades
    if farmer_id:
        trades = [t for t in trades if t.get("farmer_id") == farmer_id]
    if buyer_wallet:
        trades = [t for t in trades if t.get("buyer_wallet") == buyer_wallet]
    return {"status": "success", "trades": trades, "total": len(trades)}

# ==================== BUYER DASHBOARD ENDPOINTS ====================

@app.get("/buyer/listings")
async def buyer_browse_listings(crop_type: str = "", location: str = "", max_price: float = 0, min_quality: str = ""):
    """Browse available crop listings for buyers"""
    listings = [l for l in _marketplace_listings if l.get("status") == "active"]
    if crop_type:
        listings = [l for l in listings if l.get("crop_type", "").lower() == crop_type.lower()]
    if location:
        listings = [l for l in listings if location.lower() in l.get("location", "").lower()]
    if max_price > 0:
        listings = [l for l in listings if l.get("price_per_kg", 0) <= max_price]
    if min_quality:
        listings = [l for l in listings if l.get("quality", "") == min_quality]
    return {"status": "success", "listings": listings, "total": len(listings)}

@app.get("/buyer/my-trades")
async def buyer_my_trades(buyer_email: str = ""):
    """Get all trades for a specific buyer"""
    if not buyer_email:
        return JSONResponse(status_code=400, content={"error": "buyer_email is required"})
    trades = [t for t in _marketplace_trades if t.get("buyer_wallet") == buyer_email]
    # Summary stats
    stats = {
        "total_trades": len(trades),
        "active": len([t for t in trades if t["status"] in ("ESCROWED", "IN_TRANSIT", "DELIVERED")]),
        "completed": len([t for t in trades if t["status"] == "COMPLETED"]),
        "disputed": len([t for t in trades if t["status"] == "DISPUTED"]),
        "total_spent": sum(t.get("total_value", 0) for t in trades if t["status"] == "COMPLETED"),
    }
    return {"status": "success", "trades": trades, "stats": stats}

@app.post("/buyer/confirm-delivery")
async def buyer_confirm_delivery(request: Request):
    """Buyer confirms delivery of a trade"""
    data = await request.json()
    trade_id = data.get("trade_id")
    buyer_email = data.get("buyer_email")
    trade = next((t for t in _marketplace_trades if t.get("id") == trade_id), None)
    if not trade:
        return JSONResponse(status_code=404, content={"error": "Trade not found"})
    if trade.get("buyer_wallet") != buyer_email:
        return JSONResponse(status_code=403, content={"error": "Not your trade"})
    if trade["status"] != "IN_TRANSIT":
        return JSONResponse(status_code=400, content={"error": f"Trade is {trade['status']}, not IN_TRANSIT"})
    trade["status"] = "DELIVERED"
    trade["delivered_at"] = datetime.now().isoformat()
    # Notify farmer: buyer confirmed delivery
    farmer_id = trade.get("farmer_id", "")
    farmer_email = ""
    for l in _marketplace_listings:
        if l["id"] == trade.get("listing_id"):
            farmer_email = l.get("farmer_email", "")
            break
    if farmer_email:
        _create_notification(farmer_email, "trade_update", "Delivery Confirmed!",
            f"Trade #{trade_id} ({trade.get('crop_type', 'Crop')}) — buyer confirmed delivery. Awaiting quality review.",
            {"trade_id": trade_id, "state": "DELIVERED"})
    return {"status": "success", "trade": trade}
async def buyer_rate_quality(request: Request):
    """Buyer rates quality of received goods (triggers escrow release or dispute)"""
    data = await request.json()
    trade_id = data.get("trade_id")
    buyer_email = data.get("buyer_email")
    quality_score = int(data.get("quality_score", 0))
    notes = data.get("notes", "")

    trade = next((t for t in _marketplace_trades if t.get("id") == trade_id), None)
    if not trade:
        return JSONResponse(status_code=404, content={"error": "Trade not found"})
    if trade.get("buyer_wallet") != buyer_email:
        return JSONResponse(status_code=403, content={"error": "Not your trade"})
    if trade["status"] != "DELIVERED":
        return JSONResponse(status_code=400, content={"error": f"Trade is {trade['status']}, not DELIVERED"})

    trade["quality_assessment"] = {"score": quality_score, "notes": notes, "assessed_at": datetime.now().isoformat()}

    if quality_score >= 70:
        trade["status"] = "COMPLETED"
        platform_fee = trade["total_value"] * 0.025
        farmer_payout = trade["total_value"] - platform_fee
        trade["settlement"] = {"farmer_payout": farmer_payout, "platform_fee": platform_fee}
        # Update farmer trust
        farmer_id = trade.get("farmer_id", "")
        if farmer_id in _farmer_trust_scores:
            ts = _farmer_trust_scores[farmer_id]
            ts["total_trades"] = ts.get("total_trades", 0) + 1
            ts["reputation"]["quality"] = ts["reputation"].get("quality", 80) * 0.7 + quality_score * 0.3
        # Notify farmer: payment released
        farmer_email = ""
        for l in _marketplace_listings:
            if l["id"] == trade.get("listing_id"):
                farmer_email = l.get("farmer_email", "")
                break
        if farmer_email:
            _create_notification(farmer_email, "trade_update", "Payment Released! 💰",
                f"Trade #{trade_id} completed! {farmer_payout:,.0f} UGX released. Quality: {quality_score}/100",
                {"trade_id": trade_id, "state": "COMPLETED", "payout": farmer_payout})
        # Notify buyer: trade completed
        _create_notification(buyer_email, "trade_update", "Trade Completed!",
            f"Trade #{trade_id} quality approved ({quality_score}/100). Payment of {trade['total_value']:,.0f} UGX processed.",
            {"trade_id": trade_id, "state": "COMPLETED"})
        return {"status": "success", "trade": trade, "outcome": "completed",
                "message": f"Trade completed! Farmer receives {farmer_payout:,.0f} UGX."}
    else:
        trade["status"] = "DISPUTED"
        trade["dispute_reason"] = f"Quality score {quality_score}/100 below threshold. Notes: {notes}"
        # Notify farmer: dispute
        farmer_email = ""
        for l in _marketplace_listings:
            if l["id"] == trade.get("listing_id"):
                farmer_email = l.get("farmer_email", "")
                break
        if farmer_email:
            _create_notification(farmer_email, "dispute", "Trade Disputed ⚠️",
                f"Trade #{trade_id} quality score {quality_score}/100 — below threshold. Dispute opened for DAO.",
                {"trade_id": trade_id, "state": "DISPUTED"})
        _create_notification(buyer_email, "dispute", "Dispute Opened",
            f"Trade #{trade_id} quality {quality_score}/100 — dispute filed. DAO will review.",
            {"trade_id": trade_id, "state": "DISPUTED"})
        return {"status": "success", "trade": trade, "outcome": "disputed",
                "message": "Quality below threshold. Dispute opened for DAO resolution."}

@app.get("/buyer/dashboard-stats")
async def buyer_dashboard_stats(buyer_email: str = ""):
    """Aggregated stats for buyer dashboard"""
    if not buyer_email:
        return JSONResponse(status_code=400, content={"error": "buyer_email required"})
    trades = [t for t in _marketplace_trades if t.get("buyer_wallet") == buyer_email]
    active_listings = [l for l in _marketplace_listings if l.get("status") == "active"]

    total_spent = sum(t.get("total_value", 0) for t in trades if t["status"] == "COMPLETED")
    avg_quality = 0
    quality_trades = [t for t in trades if t.get("quality_assessment")]
    if quality_trades:
        avg_quality = sum(t["quality_assessment"]["score"] for t in quality_trades) / len(quality_trades)

    return {
        "status": "success",
        "stats": {
            "available_listings": len(active_listings),
            "my_active_trades": len([t for t in trades if t["status"] in ("ESCROWED", "IN_TRANSIT", "DELIVERED")]),
            "completed_trades": len([t for t in trades if t["status"] == "COMPLETED"]),
            "total_spent": total_spent,
            "avg_quality_received": round(avg_quality, 1),
            "crop_types_available": list(set(l.get("crop_type", "") for l in active_listings)),
        }
    }

# ==================== CARBON CREDIT ENDPOINTS ====================

_carbon_projects = []
_carbon_next_id = 1
_carbon_balances = {}  # farmer_id -> balance

METHODOLOGIES = {
    1: {"name": "Agroforestry", "credits_per_hectare_per_year": 8, "min_farm_size": 1, "description": "Tree planting on farmland"},
    2: {"name": "Regenerative Agriculture", "credits_per_hectare_per_year": 5, "min_farm_size": 2, "description": "Soil carbon sequestration"},
    3: {"name": "Organic Farming", "credits_per_hectare_per_year": 3, "min_farm_size": 1, "description": "Chemical-free farming"},
}

@app.get("/carbon/methodologies")
async def get_methodologies():
    """Get available carbon credit methodologies"""
    return {"status": "success", "methodologies": METHODOLOGIES}

@app.post("/carbon/register-project")
async def register_carbon_project(request: Request):
    """Register a new carbon credit project"""
    global _carbon_next_id
    body = await request.json()
    farmer_id = body.get("farmer_id", "")
    methodology_id = body.get("methodology_id", 1)
    duration = body.get("duration", 5)
    location = body.get("location", "Uganda")
    farm_size = body.get("farm_size", 1)

    methodology = METHODOLOGIES.get(methodology_id)
    if not methodology:
        return JSONResponse(status_code=400, content={"error": "Invalid methodology"})
    if farm_size < methodology["min_farm_size"]:
        return JSONResponse(status_code=400, content={"error": f"Farm too small. Minimum {methodology['min_farm_size']} hectares for {methodology['name']}"})

    estimated_credits = farm_size * methodology["credits_per_hectare_per_year"] * duration

    project = {
        "id": _carbon_next_id,
        "farmer_id": farmer_id,
        "project_type": methodology["name"],
        "methodology_id": methodology_id,
        "farm_area": farm_size,
        "estimated_credits": estimated_credits,
        "total_issued": 0,
        "duration": duration,
        "location": location,
        "verified": False,
        "active": True,
        "registered_at": datetime.now().isoformat()
    }
    _carbon_projects.append(project)
    _carbon_next_id += 1

    return {
        "status": "success",
        "project": project,
        "message": f"Carbon project registered. Estimated {estimated_credits} ACU credits over {duration} years.",
        "on_chain": config.contracts_deployed()
    }

@app.post("/carbon/verify-project")
async def verify_carbon_project(request: Request):
    """Verify a carbon project (makes it eligible for credit issuance)"""
    body = await request.json()
    project_id = body.get("project_id", 0)
    for project in _carbon_projects:
        if project["id"] == project_id and project["active"]:
            project["verified"] = True
            project["verified_at"] = datetime.now().isoformat()
            return {"status": "success", "project": project, "message": "Project verified. Credits can now be issued."}
    return JSONResponse(status_code=404, content={"error": "Project not found or inactive"})

@app.post("/carbon/issue-credits")
async def issue_carbon_credits(request: Request):
    """Issue carbon credits for a verified project"""
    body = await request.json()
    project_id = body.get("project_id", 0)
    amount = body.get("amount", 0)

    for project in _carbon_projects:
        if project["id"] == project_id:
            if not project["verified"]:
                return JSONResponse(status_code=400, content={"error": "Project not verified"})
            if project["total_issued"] + amount > project["estimated_credits"]:
                return JSONResponse(status_code=400, content={"error": "Exceeds project capacity"})

            project["total_issued"] += amount
            farmer_id = project["farmer_id"]
            _carbon_balances[farmer_id] = _carbon_balances.get(farmer_id, 0) + amount

            # Update trust score carbon credits
            if farmer_id in _farmer_trust_scores:
                _farmer_trust_scores[farmer_id]["carbon_credits"] = _carbon_balances[farmer_id]

            return {
                "status": "success",
                "issued": amount,
                "total_issued": project["total_issued"],
                "farmer_balance": _carbon_balances[farmer_id],
                "message": f"{amount} ACU credits issued to {farmer_id}"
            }

    return JSONResponse(status_code=404, content={"error": "Project not found"})

@app.get("/carbon/balance/{farmer_id}")
async def get_carbon_balance(farmer_id: str):
    """Get farmer's carbon credit balance"""
    balance = _carbon_balances.get(farmer_id, 0)
    projects = [p for p in _carbon_projects if p["farmer_id"] == farmer_id]
    return {
        "status": "success",
        "farmer_id": farmer_id,
        "balance": balance,
        "projects": projects,
        "total_estimated": sum(p["estimated_credits"] for p in projects),
        "total_issued": sum(p["total_issued"] for p in projects)
    }

@app.get("/carbon/calculate-potential")
async def calculate_potential_credits(farm_size: float = 1, methodology_id: int = 1, years: int = 5):
    """Calculate potential carbon credits for a farm"""
    methodology = METHODOLOGIES.get(methodology_id)
    if not methodology:
        return JSONResponse(status_code=400, content={"error": "Invalid methodology"})
    potential = farm_size * methodology["credits_per_hectare_per_year"] * years
    return {
        "status": "success",
        "potential_credits": potential,
        "methodology": methodology["name"],
        "farm_size": farm_size,
        "years": years,
        "credits_per_year": farm_size * methodology["credits_per_hectare_per_year"]
    }

# ==================== IMPACT ENDPOINTS (DB-BACKED) ====================
@app.get("/impact/stats")
async def get_global_impact():
    """Real platform impact stats from database"""
    conn = auth.get_db()
    try:
        total_farmers = conn.execute("SELECT COUNT(*) as c FROM users").fetchone()["c"]
        total_trades = conn.execute("SELECT COUNT(*) as c FROM marketplace_trades").fetchone()["c"]
        total_listings = conn.execute("SELECT COUNT(*) as c FROM marketplace_listings").fetchone()["c"]
    finally:
        conn.close()
    total_carbon = sum(_carbon_balances.values()) if _carbon_balances else 0
    total_projects = len(_carbon_projects)
    disease_scans = auth.db_get_stat("disease_scans", 0)
    blockchain_txns = auth.db_get_stat("blockchain_txns", 0)

    return {
        "status": "completed",
        "sdg_impact": {
            "farmers_reached": total_farmers,
            "total_trades": total_trades,
            "total_listings": total_listings,
            "disease_scans": disease_scans,
            "blockchain_txns": blockchain_txns
        },
        "carbon_credits": {
            "total_credits": total_carbon,
            "total_projects": total_projects,
            "practices": list(set(p.get("project_type", "agroforestry") for p in _carbon_projects)) if _carbon_projects else [],
            "co2_offset_tons": total_carbon * 2.5
        }
    }

@app.get("/impact/yield-risk")
async def get_yield_risk(crop: str = "Maize", location: str = "Uganda"):
    return {
        "crop": crop,
        "location": location,
        "risk_level": "moderate",
        "predicted_yield": 2.8,
        "risk_factors": ["Erratic rainfall patterns", "Soil nutrient depletion"],
        "recommendations": ["Consider drought-resistant varieties", "Apply organic fertilizer"]
    }

# ==================== BROKER PREDICT ENDPOINT ====================
@app.post("/broker/predict")
async def predict_price(crop: str = "Coffee", horizon_days: int = 30):
    return {
        "status": "completed",
        "prediction": {
            "crop": crop,
            "current_price": 4800,
            "predicted_price": 5200,
            "horizon_days": horizon_days,
            "confidence": 0.82,
            "trend": "upward",
            "recommendation": f"Hold {crop} for {horizon_days} days for potential 8.3% gain"
        }
    }

# ==================== SETTINGS ENDPOINTS ====================
@app.put("/api/settings/email")
async def update_email(request: Request, authorization: Optional[str] = Header(None)):
    if not authorization:
        return JSONResponse(status_code=401, content={"error": "Not authenticated"})
    token = authorization.replace("Bearer ", "")
    body = await request.json()
    result = auth.update_email(token, body.get("new_email", ""), body.get("password", ""))
    return result

@app.put("/api/settings/password")
async def update_password(request: Request, authorization: Optional[str] = Header(None)):
    if not authorization:
        return JSONResponse(status_code=401, content={"error": "Not authenticated"})
    token = authorization.replace("Bearer ", "")
    body = await request.json()
    result = auth.update_password(token, body.get("current_password", ""), body.get("new_password", ""))
    return result

@app.put("/api/settings/notifications")
async def toggle_notifications(request: Request, authorization: Optional[str] = Header(None)):
    if not authorization:
        return JSONResponse(status_code=401, content={"error": "Not authenticated"})
    token = authorization.replace("Bearer ", "")
    body = await request.json()
    result = auth.toggle_notifications(token, body.get("enabled", True))
    return result

# ==================== SERVER STARTUP ====================
if __name__ == "__main__":
    import uvicorn
    from datetime import datetime
    
    # Initialize database
    auth.init_db()
    
    # Load persisted marketplace data from DB
    _load_marketplace_from_db()
    
    print(f"\n🚀 Starting Enhanced AgroAgent Broker Server...")
    print(f"📊 Features: Autonomous AI Negotiation, Market Analysis, Smart Contracts")
    print(f"🌐 Access: http://localhost:8081")
    print(f"⏰ Started: {datetime.now()}\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8081, log_level="info")