"""
Authentication module for AgroAgent Uganda.
Handles user registration, login, password reset, and settings.
Uses SQLite for user storage and JWT for session tokens.
"""

import sqlite3
import hashlib
import secrets
import json
import os
import time
from datetime import datetime, timedelta

# On Render, use the persistent disk mounted at /data; local dev uses the backend dir
_data_dir = "/data" if os.path.isdir("/data") else os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(_data_dir, "agroagent.db")
JWT_SECRET = os.getenv("JWT_SECRET", "agroagent-uganda-secret-key-2026")
TOKEN_EXPIRY_HOURS = 24


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database with required tables."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            role TEXT DEFAULT 'farmer',
            email_notifications INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS password_resets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            token TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            used INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS buyer_contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id TEXT NOT NULL,
            buyer_id TEXT NOT NULL,
            name TEXT NOT NULL,
            contact_person TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            preferred_crops TEXT NOT NULL,
            payment_terms TEXT DEFAULT '7_days',
            minimum_quantity INTEGER DEFAULT 10,
            quality_bonus INTEGER DEFAULT 0,
            notes TEXT,
            priority TEXT DEFAULT 'high',
            active INTEGER DEFAULT 1,
            added_date TEXT DEFAULT (datetime('now')),
            UNIQUE(farmer_id, buyer_id)
        );
        CREATE TABLE IF NOT EXISTS marketplace_listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id TEXT NOT NULL,
            crop_type TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit TEXT DEFAULT 'kg',
            price_per_unit REAL NOT NULL,
            location TEXT DEFAULT '',
            description TEXT DEFAULT '',
            state TEXT DEFAULT 'LISTED',
            blockchain_tx TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS marketplace_trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL,
            buyer_id TEXT NOT NULL,
            farmer_id TEXT NOT NULL,
            crop_type TEXT NOT NULL,
            quantity REAL NOT NULL,
            total_price REAL NOT NULL,
            state TEXT DEFAULT 'PENDING',
            blockchain_tx TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(listing_id) REFERENCES marketplace_listings(id)
        );
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            type TEXT DEFAULT 'info',
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            data TEXT DEFAULT '{}',
            read INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS platform_stats (
            key TEXT PRIMARY KEY,
            value INTEGER DEFAULT 0,
            updated_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS auto_dealer_rules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            crop_type TEXT DEFAULT '',
            max_price REAL DEFAULT 0,
            max_quantity REAL DEFAULT 0,
            auto_accept INTEGER DEFAULT 0,
            enabled INTEGER DEFAULT 1,
            updated_at TEXT DEFAULT (datetime('now'))
        );
    """)
    conn.commit()
    conn.close()


def hash_password(password: str, salt: str = None) -> tuple:
    """Hash a password with a salt. Returns (hash, salt)."""
    if salt is None:
        salt = secrets.token_hex(16)
    pw_hash = hashlib.sha256((password + salt).encode()).hexdigest()
    return pw_hash, salt


def create_token(user_id: int, email: str) -> str:
    """Create a simple base64 token encoding user info and expiry."""
    import base64
    payload = {
        "user_id": user_id,
        "email": email,
        "exp": (datetime.utcnow() + timedelta(hours=TOKEN_EXPIRY_HOURS)).isoformat(),
        "secret": hashlib.sha256((str(user_id) + JWT_SECRET).encode()).hexdigest()[:16]
    }
    token_str = base64.b64encode(json.dumps(payload).encode()).decode()
    return token_str


def verify_token(token: str) -> dict:
    """Verify and decode a token. Returns user info or None."""
    import base64
    try:
        payload = json.loads(base64.b64decode(token).decode())
        # Check expiry
        exp = datetime.fromisoformat(payload["exp"])
        if datetime.utcnow() > exp:
            return None
        # Verify secret
        expected_secret = hashlib.sha256(
            (str(payload["user_id"]) + JWT_SECRET).encode()
        ).hexdigest()[:16]
        if payload["secret"] != expected_secret:
            return None
        return payload
    except Exception:
        return None


def register_user(full_name: str, email: str, password: str, role: str = "farmer") -> dict:
    """Register a new user. Returns result dict."""
    if role not in ("farmer", "buyer"):
        return {"success": False, "error": "Invalid role. Must be 'farmer' or 'buyer'."}
    conn = get_db()
    cursor = conn.cursor()
    try:
        # Ensure role column exists (migration for existing DBs)
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'farmer'")
            conn.commit()
        except Exception:
            pass  # Column already exists

        # Check if user exists
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            return {"success": False, "error": "An account with this email already exists."}

        pw_hash, salt = hash_password(password)
        cursor.execute(
            "INSERT INTO users (full_name, email, password_hash, salt, role) VALUES (?, ?, ?, ?, ?)",
            (full_name, email, pw_hash, salt, role)
        )
        conn.commit()
        user_id = cursor.lastrowid
        token = create_token(user_id, email)

        # Send Welcome Email
        subject = "Welcome to AgroAgent Uganda!"
        html_content = f"""
        <div style="font-family: 'Space Grotesk', sans-serif; max-width: 600px; margin: auto; padding: 20px; border: 1px solid #00ffcc; border-radius: 15px;">
            <h2 style="color: #00ffcc;">Welcome to the Ecosystem, {full_name}!</h2>
            <p>Your on-chain identity has been initialized. You now have access to:</p>
            <ul>
                <li><strong>Linguist Hub:</strong> Direct AI support in Luganda & Swahili.</li>
                <li><strong>Sentinel Vision:</strong> Real-time satellite field monitoring.</li>
                <li><strong>Broker Agent:</strong> Autonomous market price negotiation.</li>
            </ul>
            <p>Start your agricultural journey with us at <a href="http://localhost:8000" style="color: #00ffcc; text-decoration: none;">AgroAgent Uganda</a>.</p>
            <hr style="border: 0; border-top: 1px solid #64748b; margin: 20px 0;">
            <p style="font-size: 12px; color: #64748b;">Autonomous Agri-Blockchain Ecosystem &copy; 2026</p>
        </div>
        """
        send_email(email, subject, html_content)

        return {
            "success": True,
            "token": token,
            "user": {"id": user_id, "full_name": full_name, "email": email, "role": role}
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        conn.close()


def login_user(email: str, password: str) -> dict:
    """Authenticate a user. Returns result dict."""
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        if not user:
            return {"success": False, "error": "No account found with this email."}

        pw_hash, _ = hash_password(password, user["salt"])
        if pw_hash != user["password_hash"]:
            return {"success": False, "error": "Incorrect password. Please try again."}

        token = create_token(user["id"], user["email"])
        # Send New Login Alert Email
        if bool(user["email_notifications"]):
            subject = "New Login Alert - AgroAgent Uganda"
            html_content = f"""
            <div style="font-family: 'Space Grotesk', sans-serif; max-width: 600px; margin: auto; padding: 20px; border: 1px solid #00ffcc; border-radius: 15px;">
                <h2 style="color: #00ffcc;">Login Alert</h2>
                <p>Hello {user['full_name']},</p>
                <p>A new login to your AgroAgent Uganda account was just detected on <strong>{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC</strong>.</p>
                <p>If this was you, no further action is required.</p>
                <p>If you did not authorize this login, please <a href="http://localhost:8000/login" style="color: #00ffcc;">reset your password immediately</a>.</p>
                <hr style="border: 0; border-top: 1px solid #64748b; margin: 20px 0;">
                <p style="font-size: 12px; color: #64748b;">Autonomous Agri-Blockchain Ecosystem &copy; 2026</p>
            </div>
            """
            from email_utils import send_email
            send_email(user["email"], subject, html_content)

        return {
            "success": True,
            "token": token,
            "user": {
                "id": user["id"],
                "full_name": user["full_name"],
                "email": user["email"],
                "role": user["role"] if "role" in user.keys() else "farmer",
                "email_notifications": bool(user["email_notifications"])
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        conn.close()


def get_user_by_token(token: str) -> dict:
    """Get user info from token."""
    payload = verify_token(token)
    if not payload:
        return None
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM users WHERE id = ?", (payload["user_id"],))
        user = cursor.fetchone()
        if not user:
            return None
        return {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
            "role": user["role"] if "role" in user.keys() else "farmer",
            "email_notifications": bool(user["email_notifications"]),
            "created_at": user["created_at"]
        }
    finally:
        conn.close()


def update_email(token: str, new_email: str, password: str) -> dict:
    """Update user email after password verification."""
    user_info = verify_token(token)
    if not user_info:
        return {"success": False, "error": "Session expired. Please log in again."}

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_info["user_id"],))
        user = cursor.fetchone()
        if not user:
            return {"success": False, "error": "User not found."}

        pw_hash, _ = hash_password(password, user["salt"])
        if pw_hash != user["password_hash"]:
            return {"success": False, "error": "Current password is incorrect."}

        # Check if new email is already taken
        cursor.execute("SELECT id FROM users WHERE email = ? AND id != ?", (new_email, user["id"]))
        if cursor.fetchone():
            return {"success": False, "error": "This email is already in use."}

        cursor.execute("UPDATE users SET email = ?, updated_at = datetime('now') WHERE id = ?",
                       (new_email, user["id"]))
        conn.commit()
        new_token = create_token(user["id"], new_email)
        return {"success": True, "token": new_token, "message": "Email updated successfully."}
    finally:
        conn.close()


def update_password(token: str, current_password: str, new_password: str) -> dict:
    """Update user password."""
    user_info = verify_token(token)
    if not user_info:
        return {"success": False, "error": "Session expired. Please log in again."}

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_info["user_id"],))
        user = cursor.fetchone()
        if not user:
            return {"success": False, "error": "User not found."}

        pw_hash, _ = hash_password(current_password, user["salt"])
        if pw_hash != user["password_hash"]:
            return {"success": False, "error": "Current password is incorrect."}

        new_hash, new_salt = hash_password(new_password)
        cursor.execute(
            "UPDATE users SET password_hash = ?, salt = ?, updated_at = datetime('now') WHERE id = ?",
            (new_hash, new_salt, user["id"])
        )
        conn.commit()
        return {"success": True, "message": "Password updated successfully."}
    finally:
        conn.close()


def toggle_notifications(token: str, enabled: bool) -> dict:
    """Toggle email notifications."""
    user_info = verify_token(token)
    if not user_info:
        return {"success": False, "error": "Session expired. Please log in again."}

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE users SET email_notifications = ?, updated_at = datetime('now') WHERE id = ?",
            (1 if enabled else 0, user_info["user_id"])
        )
        conn.commit()
        return {"success": True, "message": f"Email notifications {'enabled' if enabled else 'disabled'}."}
    finally:
        conn.close()


from email_utils import send_email

def request_password_reset(email: str) -> dict:
    """Generate a password reset token and send email."""
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT full_name FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        if not user:
            # Don't reveal if email exists or not for security
            return {"success": True, "message": "If an account with this email exists, a reset link has been sent."}

        reset_token = secrets.token_urlsafe(32)
        expires_at = (datetime.utcnow() + timedelta(hours=1)).isoformat()
        cursor.execute(
            "INSERT INTO password_resets (email, token, expires_at) VALUES (?, ?, ?)",
            (email, reset_token, expires_at)
        )
        conn.commit()

        # Generate Reset Link (In production this would be your base URL)
        reset_link = f"http://localhost:8000/api/auth/reset-password?token={reset_token}"
        
        subject = "Reset Your AgroAgent Uganda Password"
        html_content = f"""
        <div style="font-family: 'Space Grotesk', sans-serif; max-width: 600px; margin: auto; padding: 20px; border: 1px solid #00ffcc; border-radius: 15px;">
            <h2 style="color: #00ffcc;">AgroAgent Uganda</h2>
            <p>Hello {user['full_name']},</p>
            <p>We received a request to reset your password. Click the button below to set a new password:</p>
            <div style="text-align: center; margin: 30px 0;">
                <a href="{reset_link}" style="background: linear-gradient(135deg, #00ffcc 0%, #0ea5e9 100%); color: #020617; padding: 12px 25px; text-decoration: none; border-radius: 10px; font-weight: bold;">Reset Password</a>
            </div>
            <p>If you did not request this, please ignore this email.</p>
            <hr style="border: 0; border-top: 1px solid #64748b; margin: 20px 0;">
            <p style="font-size: 12px; color: #64748b;">Autonomous Agri-Blockchain Ecosystem &copy; 2026</p>
        </div>
        """
        
        send_email(email, subject, html_content, text_content=f"Reset link: {reset_link}")

        return {
            "success": True,
            "message": "If an account with this email exists, a reset link has been sent.",
            "reset_token": reset_token  # Keeping for demo/testing convenience
        }
    finally:
        conn.close()


def reset_password(reset_token: str, new_password: str) -> dict:
    """Reset password using a reset token."""
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT * FROM password_resets WHERE token = ? AND used = 0",
            (reset_token,)
        )
        reset = cursor.fetchone()
        if not reset:
            return {"success": False, "error": "Invalid or expired reset link."}

        exp = datetime.fromisoformat(reset["expires_at"])
        if datetime.utcnow() > exp:
            return {"success": False, "error": "This reset link has expired. Please request a new one."}

        new_hash, new_salt = hash_password(new_password)
        cursor.execute(
            "UPDATE users SET password_hash = ?, salt = ?, updated_at = datetime('now') WHERE email = ?",
            (new_hash, new_salt, reset["email"])
        )
        cursor.execute("UPDATE password_resets SET used = 1 WHERE id = ?", (reset["id"],))
        conn.commit()
        return {"success": True, "message": "Password has been reset successfully. You can now log in."}
    finally:
        conn.close()


# Initialize database on import
init_db()


# ==================== BUYER CONTACT DB HELPERS ====================

def add_buyer_db(farmer_id: str, buyer_info: dict) -> dict:
    """Persist a buyer contact to the database."""
    import json as _json
    conn = get_db()
    cursor = conn.cursor()
    try:
        buyer_id = buyer_info['name'].lower().replace(' ', '_').replace('.', '_')
        preferred_crops = _json.dumps(buyer_info.get('preferred_crops', []))
        cursor.execute("""
            INSERT OR REPLACE INTO buyer_contacts
            (farmer_id, buyer_id, name, contact_person, email, phone,
             preferred_crops, payment_terms, minimum_quantity,
             quality_bonus, notes, priority, active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
        """, (
            farmer_id,
            buyer_id,
            buyer_info['name'],
            buyer_info['contact_person'],
            buyer_info['email'],
            buyer_info['phone'],
            preferred_crops,
            buyer_info.get('payment_terms', '7_days'),
            int(buyer_info.get('minimum_quantity', 10)),
            1 if buyer_info.get('quality_bonus') else 0,
            buyer_info.get('notes', ''),
            buyer_info.get('priority', 'high'),
        ))
        conn.commit()
        return {"success": True, "buyer_id": buyer_id}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        conn.close()


def get_buyers_db(farmer_id: str) -> list:
    """Return all active buyer contacts for a farmer."""
    import json as _json
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT * FROM buyer_contacts WHERE farmer_id = ? AND active = 1",
            (farmer_id,)
        )
        rows = cursor.fetchall()
        buyers = []
        for row in rows:
            b = dict(row)
            b['preferred_crops'] = _json.loads(b['preferred_crops'])
            b['quality_bonus'] = bool(b['quality_bonus'])
            buyers.append(b)
        return buyers
    finally:
        conn.close()


def get_all_buyer_emails(crop_type: str = "") -> list:
    """Return all unique active buyer emails from buyer_contacts and registered buyer users."""
    import json as _json
    conn = get_db()
    cursor = conn.cursor()
    try:
        seen = set()
        results = []
        # 1. Buyer contacts (with optional crop filter)
        cursor.execute("SELECT DISTINCT email, preferred_crops FROM buyer_contacts WHERE active = 1")
        for row in cursor.fetchall():
            email = row["email"]
            if email in seen:
                continue
            if crop_type:
                prefs = _json.loads(row["preferred_crops"])
                if not any(crop_type.lower() in p.lower() for p in prefs):
                    continue
            seen.add(email)
            results.append(email)
        # 2. Registered users with role='buyer'
        cursor.execute("SELECT email FROM users WHERE role = 'buyer'")
        for row in cursor.fetchall():
            email = row["email"]
            if email not in seen:
                seen.add(email)
                results.append(email)
        return results
    finally:
        conn.close()


# ==================== MARKETPLACE DB ====================

def db_create_listing(farmer_id, crop_type, quantity, unit, price_per_unit, location="", description="", blockchain_tx=""):
    conn = get_db()
    try:
        cur = conn.execute(
            "INSERT INTO marketplace_listings (farmer_id, crop_type, quantity, unit, price_per_unit, location, description, blockchain_tx) VALUES (?,?,?,?,?,?,?,?)",
            (farmer_id, crop_type, quantity, unit, price_per_unit, location, description, blockchain_tx)
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def db_get_listings(crop_type="", farmer_id="", state="LISTED"):
    conn = get_db()
    try:
        q = "SELECT * FROM marketplace_listings WHERE state = ?"
        params = [state]
        if crop_type:
            q += " AND LOWER(crop_type) = LOWER(?)"
            params.append(crop_type)
        if farmer_id:
            q += " AND farmer_id = ?"
            params.append(farmer_id)
        q += " ORDER BY created_at DESC"
        rows = conn.execute(q, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def db_update_listing_state(listing_id, new_state):
    conn = get_db()
    try:
        conn.execute("UPDATE marketplace_listings SET state = ? WHERE id = ?", (new_state, listing_id))
        conn.commit()
    finally:
        conn.close()


def db_create_trade(listing_id, buyer_id, farmer_id, crop_type, quantity, total_price, blockchain_tx=""):
    conn = get_db()
    try:
        cur = conn.execute(
            "INSERT INTO marketplace_trades (listing_id, buyer_id, farmer_id, crop_type, quantity, total_price, blockchain_tx) VALUES (?,?,?,?,?,?,?)",
            (listing_id, buyer_id, farmer_id, crop_type, quantity, total_price, blockchain_tx)
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def db_get_trades(farmer_id="", buyer_id=""):
    conn = get_db()
    try:
        q = "SELECT * FROM marketplace_trades"
        params = []
        conditions = []
        if farmer_id:
            conditions.append("farmer_id = ?")
            params.append(farmer_id)
        if buyer_id:
            conditions.append("buyer_id = ?")
            params.append(buyer_id)
        if conditions:
            q += " WHERE " + " AND ".join(conditions)
        q += " ORDER BY created_at DESC"
        rows = conn.execute(q, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def db_update_trade_state(trade_id, new_state):
    conn = get_db()
    try:
        conn.execute("UPDATE marketplace_trades SET state = ? WHERE id = ?", (new_state, trade_id))
        conn.commit()
    finally:
        conn.close()


# ==================== NOTIFICATIONS DB ====================

def db_create_notification(user_email, title, message, notif_type="info", data="{}"):
    conn = get_db()
    try:
        cur = conn.execute(
            "INSERT INTO notifications (user_email, type, title, message, data) VALUES (?,?,?,?,?)",
            (user_email, notif_type, title, message, data)
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def db_get_notifications(user_email, unread_only=False, limit=50):
    conn = get_db()
    try:
        q = "SELECT * FROM notifications WHERE user_email = ?"
        params = [user_email]
        if unread_only:
            q += " AND read = 0"
        q += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        rows = conn.execute(q, params).fetchall()
        notifs = [dict(r) for r in rows]
        for n in notifs:
            n['read'] = bool(n['read'])
            try:
                n['data'] = json.loads(n['data'])
            except Exception:
                n['data'] = {}
        unread = conn.execute("SELECT COUNT(*) as c FROM notifications WHERE user_email = ? AND read = 0", (user_email,)).fetchone()['c']
        return notifs, unread
    finally:
        conn.close()


def db_mark_notifications_read(user_email, notification_ids=None):
    conn = get_db()
    try:
        if notification_ids:
            placeholders = ','.join('?' * len(notification_ids))
            conn.execute(f"UPDATE notifications SET read = 1 WHERE user_email = ? AND id IN ({placeholders})", [user_email] + list(notification_ids))
        else:
            conn.execute("UPDATE notifications SET read = 1 WHERE user_email = ?", (user_email,))
        conn.commit()
    finally:
        conn.close()


def db_clear_read_notifications(user_email):
    conn = get_db()
    try:
        conn.execute("DELETE FROM notifications WHERE user_email = ? AND read = 1", (user_email,))
        conn.commit()
    finally:
        conn.close()


# ==================== PLATFORM STATS DB ====================

def db_increment_stat(key, amount=1):
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO platform_stats (key, value, updated_at) VALUES (?, ?, datetime('now')) ON CONFLICT(key) DO UPDATE SET value = value + ?, updated_at = datetime('now')",
            (key, amount, amount)
        )
        conn.commit()
    finally:
        conn.close()


def db_get_stat(key, default=0):
    conn = get_db()
    try:
        row = conn.execute("SELECT value FROM platform_stats WHERE key = ?", (key,)).fetchone()
        return row['value'] if row else default
    finally:
        conn.close()


def db_get_all_stats():
    conn = get_db()
    try:
        rows = conn.execute("SELECT key, value FROM platform_stats").fetchall()
        return {r['key']: r['value'] for r in rows}
    finally:
        conn.close()


def db_count_users(role=None):
    conn = get_db()
    try:
        if role:
            row = conn.execute("SELECT COUNT(*) as c FROM users WHERE role = ?", (role,)).fetchone()
        else:
            row = conn.execute("SELECT COUNT(*) as c FROM users").fetchone()
        return row['c']
    finally:
        conn.close()


def update_buyer_db(farmer_id: str, buyer_id: str, updates: dict) -> dict:
    """Update an existing buyer contact."""
    import json as _json
    conn = get_db()
    cursor = conn.cursor()
    try:
        # Build SET clause dynamically for provided fields
        allowed = {
            'name', 'contact_person', 'email', 'phone',
            'preferred_crops', 'payment_terms', 'minimum_quantity',
            'quality_bonus', 'notes', 'priority'
        }
        set_parts = []
        values = []
        for key, val in updates.items():
            if key not in allowed:
                continue
            if key == 'preferred_crops':
                val = _json.dumps(val)
            if key == 'quality_bonus':
                val = 1 if val else 0
            set_parts.append(f"{key} = ?")
            values.append(val)

        if not set_parts:
            return {"success": False, "error": "No valid fields to update"}

        values.extend([farmer_id, buyer_id])
        cursor.execute(
            f"UPDATE buyer_contacts SET {', '.join(set_parts)} WHERE farmer_id = ? AND buyer_id = ?",
            values
        )
        conn.commit()
        if cursor.rowcount == 0:
            return {"success": False, "error": "Buyer not found"}
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        conn.close()


def remove_buyer_db(farmer_id: str, buyer_id: str) -> dict:
    """Soft-delete a buyer contact (mark inactive)."""
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE buyer_contacts SET active = 0 WHERE farmer_id = ? AND buyer_id = ?",
            (farmer_id, buyer_id)
        )
        conn.commit()
        if cursor.rowcount == 0:
            return {"success": False, "error": "Buyer not found"}
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        conn.close()


def db_save_auto_rule(email: str, crop_type: str, max_price: float, max_quantity: float, auto_accept: bool, enabled: bool) -> dict:
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO auto_dealer_rules (email, crop_type, max_price, max_quantity, auto_accept, enabled, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            ON CONFLICT(email) DO UPDATE SET
                crop_type=excluded.crop_type,
                max_price=excluded.max_price,
                max_quantity=excluded.max_quantity,
                auto_accept=excluded.auto_accept,
                enabled=excluded.enabled,
                updated_at=datetime('now')
            """,
            (email, crop_type, max_price, max_quantity, 1 if auto_accept else 0, 1 if enabled else 0)
        )
        conn.commit()
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "error": str(e)}
    finally:
        conn.close()


def db_get_auto_rule(email: str) -> dict:
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT crop_type, max_price, max_quantity, auto_accept, enabled FROM auto_dealer_rules WHERE email = ?",
            (email,)
        ).fetchone()
        if row:
            return {
                "crop_type": row["crop_type"],
                "max_price": row["max_price"],
                "max_quantity": row["max_quantity"],
                "auto_accept": bool(row["auto_accept"]),
                "enabled": bool(row["enabled"])
            }
        return None
    finally:
        conn.close()


def db_delete_auto_rule(email: str) -> dict:
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM auto_dealer_rules WHERE email = ?", (email,))
        conn.commit()
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "error": str(e)}
    finally:
        conn.close()
