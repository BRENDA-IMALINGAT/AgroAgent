from fastapi import FastAPI, UploadFile, File, Request, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import os

app = FastAPI(title="AgroAgent Uganda API")

# Mount frontend
frontend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")

# ==================== PAGE ROUTES ====================

@app.get("/")
async def serve_landing():
    return FileResponse(os.path.join(frontend_path, "home.html"))

@app.get("/home")
async def serve_home():
    return FileResponse(os.path.join(frontend_path, "home.html"))

@app.get("/about")
async def serve_about():
    return FileResponse(os.path.join(frontend_path, "about.html"))

@app.get("/login")
async def serve_login():
    return FileResponse(os.path.join(frontend_path, "login.html"))

@app.get("/signup")
async def serve_signup():
    return FileResponse(os.path.join(frontend_path, "signup.html"))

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

@app.get("/trust")
async def serve_trust():
    return FileResponse(os.path.join(frontend_path, "trust.html"))

@app.get("/sentinel")
async def serve_sentinel():
    return FileResponse(os.path.join(frontend_path, "sentinel.html"))

@app.get("/broker")
async def serve_broker():
    return FileResponse(os.path.join(frontend_path, "broker.html"))

@app.get("/impact")
async def serve_impact():
    return FileResponse(os.path.join(frontend_path, "impact.html"))

@app.get("/linguist")
async def serve_linguist():
    return FileResponse(os.path.join(frontend_path, "linguist.html"))

@app.get("/chat")
async def serve_chat():
    return FileResponse(os.path.join(frontend_path, "chat.html"))

# ==================== CORS ====================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== AUTH ROUTES ====================

from auth import (
    register_user, login_user, get_user_by_token,
    update_email, update_password, toggle_notifications,
    request_password_reset, reset_password,
    add_buyer_db, get_buyers_db, update_buyer_db, remove_buyer_db
)

class RegisterRequest(BaseModel):
    full_name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

class UpdateEmailRequest(BaseModel):
    new_email: str
    password: str

class UpdatePasswordRequest(BaseModel):
    current_password: str
    new_password: str

class NotificationToggleRequest(BaseModel):
    enabled: bool

def get_token(authorization: Optional[str] = Header(None)) -> Optional[str]:
    if authorization and authorization.startswith("Bearer "):
        return authorization[7:]
    return None

@app.post("/api/auth/register")
async def api_register(req: RegisterRequest):
    if len(req.password) < 6:
        return JSONResponse(status_code=400, content={"success": False, "error": "Password must be at least 6 characters."})
    if not req.full_name.strip():
        return JSONResponse(status_code=400, content={"success": False, "error": "Full name is required."})
    if "@" not in req.email:
        return JSONResponse(status_code=400, content={"success": False, "error": "Invalid email address."})
    result = register_user(req.full_name.strip(), req.email.strip().lower(), req.password)
    if not result["success"]:
        return JSONResponse(status_code=400, content=result)
    return result

@app.post("/api/auth/login")
async def api_login(req: LoginRequest):
    result = login_user(req.email.strip().lower(), req.password)
    if not result["success"]:
        return JSONResponse(status_code=401, content=result)
    return result

@app.get("/api/auth/me")
async def api_me(authorization: Optional[str] = Header(None)):
    token = get_token(authorization)
    if not token:
        return JSONResponse(status_code=401, content={"error": "Not authenticated."})
    user = get_user_by_token(token)
    if not user:
        return JSONResponse(status_code=401, content={"error": "Session expired."})
    return {"success": True, "user": user}

@app.post("/api/auth/forgot-password")
async def api_forgot_password(req: ForgotPasswordRequest):
    result = request_password_reset(req.email.strip().lower())
    return result

@app.post("/api/auth/reset-password")
async def api_reset_password(req: ResetPasswordRequest):
    if len(req.new_password) < 6:
        return JSONResponse(status_code=400, content={"success": False, "error": "Password must be at least 6 characters."})
    result = reset_password(req.token, req.new_password)
    if not result["success"]:
        return JSONResponse(status_code=400, content=result)
    return result

@app.put("/api/settings/email")
async def api_update_email(req: UpdateEmailRequest, authorization: Optional[str] = Header(None)):
    token = get_token(authorization)
    if not token:
        return JSONResponse(status_code=401, content={"error": "Not authenticated."})
    result = update_email(token, req.new_email.strip().lower(), req.password)
    if not result["success"]:
        return JSONResponse(status_code=400, content=result)
    return result

@app.put("/api/settings/password")
async def api_update_password(req: UpdatePasswordRequest, authorization: Optional[str] = Header(None)):
    token = get_token(authorization)
    if not token:
        return JSONResponse(status_code=401, content={"error": "Not authenticated."})
    if len(req.new_password) < 6:
        return JSONResponse(status_code=400, content={"success": False, "error": "Password must be at least 6 characters."})
    result = update_password(token, req.current_password, req.new_password)
    if not result["success"]:
        return JSONResponse(status_code=400, content=result)
    return result

@app.put("/api/settings/notifications")
async def api_toggle_notifications(req: NotificationToggleRequest, authorization: Optional[str] = Header(None)):
    token = get_token(authorization)
    if not token:
        return JSONResponse(status_code=401, content={"error": "Not authenticated."})
    result = toggle_notifications(token, req.enabled)
    return result

# ==================== AGENT MODELS ====================

class NegotiationRequest(BaseModel):
    crop_type: str
    quantity: float
    target_price: float
    farmer_profile: dict = None
    farmer_id: str = "farmer_001"
    farmer_contact: dict = None

class ContactBuyersRequest(BaseModel):
    farmer_id: str
    crop_details: dict
    farmer_contact: dict

class AddBuyerContactRequest(BaseModel):
    farmer_id: str
    buyer_info: dict

class UpdateBuyerRequest(BaseModel):
    farmer_id: str
    buyer_id: str
    updates: dict

class RemoveBuyerRequest(BaseModel):
    farmer_id: str
    buyer_id: str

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

@app.get("/api/health")
async def root():
    return {"message": "Welcome to AgroAgent Uganda API - Serving Autonomous Agri-Blockchain Ecosystem"}

from agents.linguist import LinguistAgent
from agents.sentinel import SentinelAgent
from agents.broker import BrokerAgent
from agents.trust import TrustAgent
from agents.impact import ImpactAgent
from agents.dao import DAOAgent
from agents.chat import ChatAgent

linguist = LinguistAgent()
sentinel = SentinelAgent()
broker = BrokerAgent()
impact = ImpactAgent()
dao = DAOAgent()
chat = ChatAgent({"broker": broker, "sentinel": sentinel, "dao": dao, "linguist": linguist})

rpc_url = os.getenv("RPC_URL", "http://127.0.0.1:8545")
identity_contract = os.getenv("IDENTITY_CONTRACT", "0x0000000000000000000000000000000000000000")
trust = TrustAgent(rpc_url, identity_contract)

@app.post("/linguist/voice-note")
async def process_voice_note(lang: str = "Luganda", session_id: str = "default", file: UploadFile = File(...)):
    audio_content = await file.read()
    transcription = await linguist.transcribe(audio_content, language=lang)
    result = await linguist.process_inquiry(transcription, session_id=session_id)
    return {
        "status": "completed",
        "transcription": transcription,
        "results": result
    }

@app.post("/linguist/text-query")
async def process_text_query(query: str, session_id: str = "default", lang: Optional[str] = None):
    result = await linguist.process_inquiry(query, session_id=session_id, forced_lang=lang)
    return {
        "status": "completed",
        "results": result
    }

@app.post("/sentinel/detect")
async def detect_disease(file: UploadFile = File(...)):
    image_content = await file.read()
    results = await sentinel.analyze_crop_image(image_content)
    return {
        "status": "completed",
        "analysis": results
    }

@app.post("/broker/negotiate")
async def start_negotiation(req: NegotiationRequest):
    # Run AI negotiation analysis
    result = await broker.negotiate_deal(req.crop_type, req.quantity, req.target_price, req.farmer_profile)

    # Also send real emails to buyers — build crop_details & farmer_contact from request
    farmer_id = req.farmer_id or "farmer_001"
    crop_details = {
        "crop_type": req.crop_type,
        "quantity": req.quantity,
        "target_price": req.target_price,
        "farmer_profile": req.farmer_profile or {}
    }
    farmer_contact = req.farmer_contact or {"name": "Farmer", "phone": "+256 700 000 000", "location": "Uganda"}

    # Load custom buyers from DB and feed them into the agent
    db_buyers = get_buyers_db(farmer_id)
    for b in db_buyers:
        broker.add_farmer_buyer_contact(farmer_id, b)

    # Fire real emails in background (do NOT await failure)
    try:
        await broker.contact_buyers_via_email(farmer_id, crop_details, farmer_contact)
    except Exception as e:
        print(f"⚠️ Email send warning: {e}")

    return {
        "status": "completed",
        "negotiation_results": result
    }


@app.post("/broker/contact-buyers")
async def contact_buyers(req: ContactBuyersRequest):
    """AI contacts all relevant buyers via real email."""
    farmer_id = req.farmer_id

    # Load DB buyers into broker memory
    db_buyers = get_buyers_db(farmer_id)
    for b in db_buyers:
        broker.add_farmer_buyer_contact(farmer_id, b)

    result = await broker.contact_buyers_via_email(
        farmer_id, req.crop_details, req.farmer_contact
    )
    return result


@app.post("/broker/add-buyer-contact")
async def add_buyer_contact(req: AddBuyerContactRequest):
    """Add a custom buyer contact (persisted to SQLite)."""
    # Validate required fields
    required = ['name', 'contact_person', 'email', 'phone', 'preferred_crops']
    for field in required:
        if field not in req.buyer_info or not req.buyer_info[field]:
            return JSONResponse(status_code=400, content={"success": False, "message": f"Missing required field: {field}"})

    # Save to DB
    db_result = add_buyer_db(req.farmer_id, req.buyer_info)
    if not db_result["success"]:
        return JSONResponse(status_code=500, content={"success": False, "message": db_result.get("error", "DB error")})

    # Also load into broker in-memory store for immediate use
    broker.add_farmer_buyer_contact(req.farmer_id, req.buyer_info)
    return {"success": True, "buyer_id": db_result["buyer_id"], "message": f"Buyer '{req.buyer_info['name']}' added successfully."}


@app.get("/broker/my-buyers")
async def get_my_buyers(farmer_id: str = "farmer_001"):
    """Return all custom buyer contacts for a farmer."""
    buyers = get_buyers_db(farmer_id)
    return {"success": True, "buyers": buyers, "total": len(buyers)}


@app.put("/broker/update-buyer")
async def update_buyer(req: UpdateBuyerRequest):
    """Update an existing buyer contact."""
    result = update_buyer_db(req.farmer_id, req.buyer_id, req.updates)
    if not result["success"]:
        return JSONResponse(status_code=404, content=result)
    return {"success": True, "message": "Buyer updated successfully."}


@app.delete("/broker/remove-buyer")
async def remove_buyer(farmer_id: str, buyer_id: str):
    """Soft-delete a buyer contact."""
    result = remove_buyer_db(farmer_id, buyer_id)
    if not result["success"]:
        return JSONResponse(status_code=404, content=result)
    return {"success": True, "message": "Buyer removed successfully."}

@app.post("/broker/setup-monitoring")
async def setup_autonomous_monitoring(req: MonitoringSetupRequest):
    result = await broker.setup_autonomous_monitoring(req.farmer_id, req.crops_to_monitor, req.price_thresholds)
    return {
        "status": "monitoring_configured",
        "config": result
    }

@app.post("/broker/autonomous-deal")
async def execute_autonomous_deal(req: AutonomousDealRequest):
    result = await broker.autonomous_deal_execution(
        req.farmer_id, req.crop, req.quantity, req.min_acceptable_price, req.auto_accept
    )
    return {
        "status": "autonomous_execution_completed",
        "results": result
    }

@app.get("/trust/credit-score/{farmer_id}")
async def get_credit_score(farmer_id: str):
    score = await trust.update_credit_score(farmer_id, True)
    return {
        "farmer_id": farmer_id,
        "on_chain_score": score["new_score"],
        "status": "verified"
    }

@app.post("/broker/predict")
async def predict_price(crop: str, horizon_days: int = 30):
    result = await broker.get_price_prediction(crop, horizon_days=horizon_days)
    return {
        "status": "completed",
        "prediction": result
    }

class PriceAlertRequest(BaseModel):
    email: str
    crop: str

@app.post("/broker/alert")
async def price_alert(req: PriceAlertRequest):
    result = await broker.get_price_prediction(req.crop)
    
    # Send Price Fluctuation Email
    from email_utils import send_email
    subject = f"Price Fluctuation Alert: {result['crop']} - AgroAgent Uganda"
    
    direction = "upward" if result["predicted_price"] > result["current_price"] else ("downward" if result["predicted_price"] < result["current_price"] else "stable")
    color = "#00ffcc" if direction == "upward" else "#ef4444" 
    
    html_content = f"""
    <div style="font-family: 'Space Grotesk', sans-serif; max-width: 600px; margin: auto; padding: 20px; border: 1px solid {color}; border-radius: 15px;">
        <h2 style="color: {color};">Market Price Alert</h2>
        <p>We detected a <strong>{direction}</strong> trend in the market for <strong>{result['crop']}</strong>.</p>
        <div style="background: rgba(0,0,0,0.05); padding: 15px; border-radius: 10px; margin: 20px 0;">
            <p><strong>Current Price:</strong> {result['current_price']} UGX</p>
            <p><strong>Predicted Price ({result['horizon_days']} days):</strong> {result['predicted_price']} UGX</p>
            <p><strong>Confidence:</strong> {result['confidence']*100}%</p>
        </div>
        <p><strong>Recommendation:</strong> {result['recommendation']}</p>
        <hr style="border: 0; border-top: 1px solid #64748b; margin: 20px 0;">
        <p style="font-size: 12px; color: #64748b;">Autonomous Agri-Blockchain Ecosystem &copy; 2026</p>
    </div>
    """
    send_email(req.email, subject, html_content)
    
    return {
        "status": "completed",
        "message": "Alert sent successfully",
        "prediction": result
    }

@app.post("/chat/query")
async def chat_query(query: str, farmer_id: str):
    response = await chat.orchestrate(query, farmer_id)
    return {"status": "completed", "response": response}

@app.post("/dao/propose")
async def create_proposal(farmer_id: str, title: str, desc: str):
    result = await dao.create_proposal(farmer_id, title, desc)
    return {"status": "completed", "proposal": result}

@app.get("/dao/proposals")
async def get_proposals():
    result = await dao.fetch_proposals()
    return {"status": "completed", "proposals": result}

@app.post("/dao/vote")
async def cast_vote(proposal_id: int, farmer_id: str, support: bool = True):
    result = await dao.cast_vote(proposal_id, farmer_id, support)
    return {"status": "completed", "result": result}

@app.get("/impact/stats")
async def get_global_impact():
    stats = await impact.get_sdg_impact(5000000, 120)
    carbon = await impact.calculate_carbon_credits(2.5, ["agroforestry"])
    return {
        "status": "completed",
        "sdg_impact": stats,
        "carbon_credits": carbon
    }

@app.get("/impact/yield-risk")
async def get_yield_risk(crop: str, location: str = "Uganda"):
    result = await impact.predict_yield_risk(crop, location)
    return result

# --- Chart Data Endpoints ---

@app.get("/api/charts/sentinel/ndvi")
async def get_ndvi_history():
    # Realistically these would come from Sentinel Hub / NASA API
    return {
        "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
        "data": [0.65, 0.72, 0.80, 0.78, 0.85, 0.82]
    }

@app.get("/api/charts/broker/demand")
async def get_market_demand():
    return {
        "labels": ["Local Hubs", "Regional Trade", "Export"],
        "data": [40, 35, 25]
    }

@app.get("/api/charts/impact/sdg")
async def get_sdg_distribution():
    return {
        "labels": ["Production", "Negotiation", "Reputation"],
        "data": [300, 50, 100]
    }

@app.get("/api/charts/overview/activity")
async def get_overview_activity():
    return {
        "labels": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "data": [65, 59, 80, 81, 56, 55, 40]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
