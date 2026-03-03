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

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agroagent.db")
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


def register_user(full_name: str, email: str, password: str) -> dict:
    """Register a new user. Returns result dict."""
    conn = get_db()
    cursor = conn.cursor()
    try:
        # Check if user exists
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            return {"success": False, "error": "An account with this email already exists."}

        pw_hash, salt = hash_password(password)
        cursor.execute(
            "INSERT INTO users (full_name, email, password_hash, salt) VALUES (?, ?, ?, ?)",
            (full_name, email, pw_hash, salt)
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
            "user": {"id": user_id, "full_name": full_name, "email": email}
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
