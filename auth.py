import uuid
import secrets
from datetime import datetime, timedelta
from flask_bcrypt import Bcrypt
from flask_login import UserMixin
from mysql_db import Database

bcrypt = Bcrypt()

class User(UserMixin):
    def __init__(self, user_id, email, name, is_admin=False):
        self.id = int(user_id)
        self.email = email
        self.name = name
        self.is_admin = is_admin

    @staticmethod
    def get(user_id):
        db = Database()
        sql = "SELECT user_id, email, name, is_admin FROM users WHERE user_id = %s"
        result = db.fetch_query(sql, (user_id,))
        if result:
            data = result[0]
            is_admin = bool(data.get('is_admin', 0))
            return User(data['user_id'], data['email'], data['name'], is_admin)
        return None
    @staticmethod
    def validate_session_ownership(session_id, user_id):
        """Checks if a session exists and belongs to the user."""
        if not session_id: return False
        db = Database()
        sql = "SELECT 1 FROM chat_sessions WHERE session_id = %s AND user_id = %s"
        result = db.fetch_query(sql, (session_id, user_id))
        return len(result) > 0

    @staticmethod
    def get_by_email(email):
        db = Database()
        sql = "SELECT user_id, email, name, is_admin, password_hash FROM users WHERE email = %s"
        result = db.fetch_query(sql, (email,))
        if result:
            data = result[0]
            user = User(data['user_id'], data['email'], data['name'], bool(data.get('is_admin', 0)))
            user.password_hash = data['password_hash']
            return user
        return None

    @staticmethod
    def create(email, name, password):
        if User.get_by_email(email):
            return None
            
        pw_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        db = Database()
        sql = "INSERT INTO users (email, name, password_hash) VALUES (%s, %s, %s)"
        try:
            new_id = db.execute_query(sql, (email, name, pw_hash))
            return User(new_id, email, name)
        except Exception as e:
            print(f"Error creating user: {e}")
            return None

    def verify_password(self, password):
        if not hasattr(self, 'password_hash'):
            return False
        return bcrypt.check_password_hash(self.password_hash, password)

    def create_session(self):
        """Generates a new session with a Date-based title and marks it as active."""
        db = Database()
        new_session_id = str(uuid.uuid4())
        
        # End all previous active sessions for this user
        end_sql = "UPDATE chat_sessions SET is_active = FALSE WHERE user_id = %s AND is_active = TRUE"
        db.execute_query(end_sql, (self.id,))
        
        # Auto-generate title: "Chat on Feb 02, 2026"
        date_str = datetime.now().strftime("%b %d, %Y")
        default_title = f"Chat on {date_str}"
        
        # Create new active session
        sql = "INSERT INTO chat_sessions (session_id, user_id, title, is_active) VALUES (%s, %s, %s, TRUE)"
        try:
            db.execute_query(sql, (new_session_id, self.id, default_title))
            return new_session_id
        except Exception as e:
            print(f"Error creating session: {e}")
            return None

    def end_session(self, session_id):
        """Mark a session as inactive (logout/switch session)."""
        db = Database()
        sql = "UPDATE chat_sessions SET is_active = FALSE WHERE session_id = %s AND user_id = %s"
        try:
            db.execute_query(sql, (session_id, self.id))
        except Exception as e:
            print(f"Error ending session: {e}")

    def generate_reset_token(self):
        """Generate a secure password reset token that expires in 1 hour."""
        db = Database()
        token = secrets.token_urlsafe(32)
        expiry = datetime.now() + timedelta(hours=1)
        
        sql = "UPDATE users SET reset_token = %s, reset_token_expiry = %s WHERE user_id = %s"
        try:
            db.execute_query(sql, (token, expiry, self.id))
            return token
        except Exception as e:
            print(f"Error generating reset token: {e}")
            return None

    @staticmethod
    def verify_reset_token(token):
        """Verify a password reset token and return the user if valid."""
        db = Database()
        sql = """
            SELECT user_id, email, name, is_admin 
            FROM users 
            WHERE reset_token = %s AND reset_token_expiry > NOW()
        """
        result = db.fetch_query(sql, (token,))
        
        if result:
            data = result[0]
            return User(data['user_id'], data['email'], data['name'], bool(data.get('is_admin', 0)))
        return None

    def reset_password(self, new_password):
        """Reset user password and clear the reset token."""
        db = Database()
        pw_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
        
        sql = """
            UPDATE users 
            SET password_hash = %s, reset_token = NULL, reset_token_expiry = NULL 
            WHERE user_id = %s
        """
        try:
            db.execute_query(sql, (pw_hash, self.id))
            return True
        except Exception as e:
            print(f"Error resetting password: {e}")
            return False