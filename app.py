import os
from flask import Flask, request, jsonify, session, send_from_directory, redirect, url_for, Response, stream_with_context
from flask_cors import CORS
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import config
from chat_handler import ChatHandler
from upload_handler import UploadHandler
from mysql_db import Database
from auth import User, bcrypt
import json
# --- CONFIGURATION ---
try:
    config.validate()
except Exception as e:
    print(f"Configuration Error: {e}")
    exit(1)

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['ENV'] = config.FLASK_ENV
app.config['DEBUG'] = config.FLASK_DEBUG

CORS(app, supports_credentials=True)
bcrypt.init_app(app)

# --- AUTH SETUP ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login_page'

@login_manager.user_loader
def load_user(user_id):
    return User.get(user_id)

# --- SERVICES ---
print("Starting TenantGuard Server...")
db = Database()
chat_handler = ChatHandler(db)
upload_handler = UploadHandler(db)

# --- PAGE ROUTES ---

@app.route('/')
def root():
    if current_user.is_authenticated:
        return redirect(url_for('chat_interface'))
    return send_from_directory('static', 'login.html')

@app.route('/login')
def login_page():
    # Allow access to reset password even if authenticated
    from flask import request
    if current_user.is_authenticated and not request.args.get('token'):
        return redirect(url_for('chat_interface'))
    return send_from_directory('static', 'login.html')

@app.route('/register')
def register_page():
    return send_from_directory('static', 'login.html')

@app.route('/reset-password')
def reset_password_page():
    return send_from_directory('static', 'login.html')

@app.route('/chat-interface')
@login_required
def chat_interface():
    return send_from_directory('static', 'chat.html')

@app.route('/profile-page')
@login_required
def profile_page():
    return send_from_directory('static', 'profile.html')

@app.route('/health', methods=['GET'])
def health_check():
    # Simple check to see if DB is responsive
    try:
        db.fetch_query("SELECT 1")
        db_status = "connected"
    except:
        db_status = "error"
        
    return jsonify({
        "status": "healthy",
        "database": db_status,
        "user": current_user.name if current_user.is_authenticated else "Guest"
    }), 200

# --- AUTH API ---

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')

    if not email or not password or not name:
        return jsonify({"error": "Missing required fields"}), 400

    user = User.create(email, name, password)
    
    if user:
        login_user(user)
        # Create session immediately to avoid 'undefined' errors
        new_session_id = user.create_session()
        return jsonify({
            "message": "Registration successful", 
            "user": user.name, 
            "session_id": new_session_id
        }), 201
    else:
        return jsonify({"error": "User with this email already exists"}), 409

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"error": "Missing email or password"}), 400

    user = User.get_by_email(email)
    
    if user and user.verify_password(password):
        login_user(user)
        # Create new session on login
        new_session_id = user.create_session()
        return jsonify({
            "message": "Login successful", 
            "user": user.name, 
            "session_id": new_session_id
        }), 200
    else:
        return jsonify({"error": "Invalid email or password"}), 401

@app.route('/api/logout', methods=['POST'])
@login_required
def logout():
    # End current session
    session_id = request.json.get('session_id') if request.json else None
    if session_id:
        current_user.end_session(session_id)
    
    logout_user()
    session.clear()
    return jsonify({"message": "Logged out successfully"}), 200

@app.route('/api/check_auth', methods=['GET'])
def check_auth():
    if current_user.is_authenticated:
        return jsonify({"is_authenticated": True, "name": current_user.name, "id": current_user.id})
    return jsonify({"is_authenticated": False}), 200
# --- PASSWORD RESET API ---

@app.route('/api/forgot-password', methods=['POST'])
def forgot_password():
    """Generate password reset token and simulate email sending."""
    data = request.json
    email = data.get('email')
    
    if not email:
        return jsonify({"error": "Email is required"}), 400
    
    user = User.get_by_email(email)
    
    if user:
        token = user.generate_reset_token()
        
        if token:
            reset_link = f"http://localhost:5000/login?token={token}"
            print(f"User: {user.name} ({user.email})")
            print(f"Reset Link: {reset_link}")
            print(f"Token: {token}")
            return jsonify({
                "message": "If an account exists with this email, a reset link has been sent.",
                "dev_token": token  # Remove this in production!
            }), 200
    
    # Always return success to prevent email enumeration
    return jsonify({
        "message": "If an account exists with this email, a reset link has been sent."
    }), 200

@app.route('/api/reset-password', methods=['POST'])
def reset_password():
    """Reset password using valid token."""
    data = request.json
    token = data.get('token')
    new_password = data.get('new_password')
    
    if not token or not new_password:
        return jsonify({"error": "Token and new password are required"}), 400
    
    if len(new_password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    
    user = User.verify_reset_token(token)
    
    if not user:
        return jsonify({"error": "Invalid or expired reset token"}), 400
    
    if user.reset_password(new_password):
        print(f"\nâœ… Password successfully reset for user: {user.email}\n")
        return jsonify({"message": "Password reset successful. You can now log in."}), 200
    else:
        return jsonify({"error": "Failed to reset password"}), 500

# --- PROFILE API ---
@app.route('/api/profile-stats', methods=['GET'])
@login_required
def profile_stats():
    # Count chats
    chats = db.fetch_query("SELECT COUNT(*) as c FROM chat_sessions WHERE user_id=%s", (current_user.id,))
    chat_count = chats[0]['c'] if chats else 0
    
    # Count docs
    docs = db.fetch_query("SELECT COUNT(*) as c FROM uploaded_documents WHERE user_id=%s", (current_user.id,))
    doc_count = docs[0]['c'] if docs else 0
    
    return jsonify({
        "name": current_user.name,
        "email": current_user.email,
        "chat_count": chat_count,
        "doc_count": doc_count
    })

@app.route('/api/delete-account', methods=['POST'])
@login_required
def delete_account():
    user_id = current_user.id
    db.execute_query("DELETE FROM users WHERE user_id=%s", (user_id,))
    logout_user()
    return jsonify({"message": "Account deleted"}), 200

# --- UPLOAD API ---

@app.route('/api/upload', methods=['POST'])
@login_required
def upload_document():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    response, status_code = upload_handler.handle_upload(file, current_user.id)
    return jsonify(response), status_code

@app.route('/api/my-sessions', methods=['GET'])
@login_required
def my_sessions():
    sessions = chat_handler.get_user_sessions(current_user.id)
    return jsonify({"sessions": sessions}), 200

@app.route('/api/new-session', methods=['POST'])
@login_required
def new_session():
    session_id = current_user.create_session()
    return jsonify({"session_id": session_id}), 201

@app.route('/api/session/<session_id>/messages', methods=['GET'])
@login_required
def get_session_messages(session_id):
    messages = chat_handler.get_chat_history(session_id, limit=100)
    return jsonify({"messages": messages}), 200

@app.route('/api/session/<session_id>/rename', methods=['POST'])
@login_required
def rename_session(session_id):
    data = request.json
    new_title = data.get('title')
    if not new_title: return jsonify({"error": "Missing title"}), 400
    chat_handler.rename_session(session_id, new_title, current_user.id)
    return jsonify({"message": "Session renamed"}), 200

@app.route('/chat', methods=['POST'])
@login_required
def chat():
    """
    Streaming chat endpoint (Day 33)
    Returns Server-Sent Events (SSE) stream
    """
    try:
        data = request.json
        user_message = data.get('message')
        session_id = data.get('session_id')
        
        if not user_message: 
            return jsonify({"error": "Message is empty"}), 400
        if not session_id or session_id == 'undefined' or not User.validate_session_ownership(session_id, current_user.id):
             session_id = current_user.create_session()
             session['active_chat_id'] = session_id

        def generate():
            """Generator function for streaming response"""
            try:
                for chunk_data in chat_handler.handle_chat_stream(user_message, session_id):
                    json_data = json.dumps(chunk_data)
                    yield f"data: {json_data}\n\n"
                
                # Send completion signal
                yield "data: [DONE]\n\n"
                
            except Exception as e:
                print(f"Stream generation error: {e}")
                error_data = json.dumps({"error": "Stream failed"})
                yield f"data: {error_data}\n\n"

        return Response(
            stream_with_context(generate()),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'X-Accel-Buffering': 'no', 
                'Connection': 'keep-alive'
            }
        )
        
    except Exception as e:
        print(f"Chat API Error: {e}")
        return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    try:
        port = int(os.environ.get("PORT", 5000))
        print(f"TenantGuard running at: http://localhost:{port}")
        app.run(host='0.0.0.0', port=port, debug=config.FLASK_DEBUG, use_reloader=False, threaded=True)
    finally:
        pass