from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
from supabase import create_client, Client
from flask_mail import Mail, Message
from dotenv import load_dotenv
import os
from functools import wraps
from datetime import timedelta

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'soft-skills-secret-key-2024')
app.permanent_session_lifetime = timedelta(days=7)
CORS(app)

# ========== SUPABASE CONFIGURATION ==========
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

# Print for debugging
print(f"Supabase URL: {SUPABASE_URL}")
print(f"Supabase Key: {SUPABASE_KEY[:20] if SUPABASE_KEY else 'Not set'}...")

# Initialize Supabase client if credentials exist
supabase = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("✅ Supabase connected successfully!")
    except Exception as e:
        print(f"❌ Supabase connection error: {e}")
else:
    print("⚠️ Supabase credentials not found in .env file!")

# ========== MAIL CONFIGURATION ==========
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.environ.get("MAIL_USERNAME", "softskillsfurqan009@gmail.com")
app.config['MAIL_PASSWORD'] = os.environ.get("MAIL_PASSWORD", "")
mail = Mail(app)

# ========== ADMIN CREDENTIALS ==========
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

# ========== LOGIN DECORATOR ==========
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

# ========== ROUTES ==========

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin/login')
def admin_login_page():
    return render_template('admin_login.html')

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session.permanent = True
            session['logged_in'] = True
            return jsonify({'success': True})
        return jsonify({'success': False, 'error': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('logged_in'):
        return redirect('/admin/login')
    return render_template('admin.html')

@app.route('/api/admin/logout')
def admin_logout():
    session.clear()
    return jsonify({'success': True})

# ========== SERVICES APIs ==========

@app.route('/api/services', methods=['GET'])
def get_services():
    # Default services if Supabase not available
    default_services = [
        {"id": 1, "title": "App Development", "description": "Native iOS & Android apps, React Native, Flutter — high-performance mobile solutions.", "icon": "📱"},
        {"id": 2, "title": "Web Development", "description": "Responsive websites, React, Next.js, WordPress — fast, scalable, SEO-optimized.", "icon": "🌐"},
        {"id": 3, "title": "SEO Optimization", "description": "Boost rankings, increase traffic, keyword strategy — complete SEO solutions.", "icon": "📈"},
        {"id": 4, "title": "Digital Marketing", "description": "Social media, PPC, email campaigns, content strategy — grow your brand online.", "icon": "🚀"},
        {"id": 5, "title": "Ecommerce Solutions", "description": "WooCommerce, Shopify, payment integration — sell products seamlessly online.", "icon": "🛒"}
    ]
    
    if not supabase:
        return jsonify(default_services)
    
    try:
        response = supabase.table('services').select('*').order('id').execute()
        if response.data and len(response.data) > 0:
            return jsonify(response.data)
        else:
            # Insert default services if table is empty
            for service in default_services:
                try:
                    supabase.table('services').insert({
                        'title': service['title'],
                        'description': service['description'],
                        'icon': service['icon']
                    }).execute()
                except:
                    pass
            return jsonify(default_services)
    except Exception as e:
        print(f"Error fetching services: {e}")
        return jsonify(default_services)

@app.route('/api/services', methods=['POST'])
@login_required
def create_service():
    if not supabase:
        return jsonify({'error': 'Supabase not configured'}), 500
    try:
        data = request.json
        response = supabase.table('services').insert(data).execute()
        return jsonify(response.data[0])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/services/<int:id>', methods=['PUT'])
@login_required
def update_service(id):
    if not supabase:
        return jsonify({'error': 'Supabase not configured'}), 500
    try:
        data = request.json
        response = supabase.table('services').update(data).eq('id', id).execute()
        return jsonify(response.data[0])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/services/<int:id>', methods=['DELETE'])
@login_required
def delete_service(id):
    if not supabase:
        return jsonify({'error': 'Supabase not configured'}), 500
    try:
        supabase.table('services').delete().eq('id', id).execute()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ========== SKILLS APIs ==========

@app.route('/api/skills', methods=['GET'])
def get_skills():
    default_skills = [
        {"id": 1, "title": "Python", "percentage": 90},
        {"id": 2, "title": "JavaScript", "percentage": 85},
        {"id": 3, "title": "React", "percentage": 80},
        {"id": 4, "title": "Flask", "percentage": 85}
    ]
    
    if not supabase:
        return jsonify(default_skills)
    
    try:
        response = supabase.table('skills').select('*').order('id').execute()
        if response.data and len(response.data) > 0:
            return jsonify(response.data)
        return jsonify(default_skills)
    except Exception as e:
        return jsonify(default_skills)

@app.route('/api/skills', methods=['POST'])
@login_required
def create_skill():
    if not supabase:
        return jsonify({'error': 'Supabase not configured'}), 500
    try:
        data = request.json
        response = supabase.table('skills').insert(data).execute()
        return jsonify(response.data[0])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/skills/<int:id>', methods=['PUT'])
@login_required
def update_skill(id):
    if not supabase:
        return jsonify({'error': 'Supabase not configured'}), 500
    try:
        data = request.json
        response = supabase.table('skills').update(data).eq('id', id).execute()
        return jsonify(response.data[0])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/skills/<int:id>', methods=['DELETE'])
@login_required
def delete_skill(id):
    if not supabase:
        return jsonify({'error': 'Supabase not configured'}), 500
    try:
        supabase.table('skills').delete().eq('id', id).execute()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ========== MESSAGES APIs ==========

@app.route('/api/messages', methods=['GET'])
@login_required
def get_messages():
    if not supabase:
        return jsonify([])
    try:
        response = supabase.table('messages').select('*').order('created_at', desc=True).execute()
        return jsonify(response.data)
    except Exception as e:
        return jsonify([])

@app.route('/api/contact', methods=['POST'])
def submit_contact():
    try:
        data = request.json
        print(f"📨 Contact form submission received: {data}")
        
        name = data.get('name')
        email = data.get('email')
        phone = data.get('phone')
        message = data.get('message')
        
        # Validate required fields
        if not name or not email or not message:
            return jsonify({'success': False, 'error': 'Name, email, and message are required'}), 400
        
        # Try to save to Supabase if configured
        if supabase:
            try:
                response = supabase.table('messages').insert({
                    'name': name,
                    'email': email,
                    'phone': phone or '',
                    'message': message
                }).execute()
                print(f"✅ Message saved to Supabase: {response.data}")
            except Exception as e:
                print(f"⚠️ Supabase save error: {e}")
        
        # Try to send email notification
        try:
            if app.config['MAIL_PASSWORD']:
                msg = Message(
                    'New Contact Form Submission - Soft Skills',
                    sender=app.config['MAIL_USERNAME'],
                    recipients=[app.config['MAIL_USERNAME']]
                )
                msg.body = f"""
                📬 New message from your website!
                
                ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                
                👤 Name: {name}
                📧 Email: {email}
                📞 Phone: {phone or 'Not provided'}
                
                💬 Message:
                {message}
                
                ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                Sent from Soft Skills Website Contact Form
                """
                mail.send(msg)
                print(f"✅ Email sent to {app.config['MAIL_USERNAME']}")
            else:
                print("⚠️ Email not configured - MAIL_PASSWORD not set")
        except Exception as e:
            print(f"⚠️ Email error (non-critical): {e}")
        
        return jsonify({
            'success': True, 
            'message': 'Message sent successfully! We will get back to you soon.'
        })
        
    except Exception as e:
        print(f"❌ Contact form error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ========== HEALTH CHECK ==========

@app.route('/api/health')
def health_check():
    status = {
        'status': 'ok',
        'supabase': 'connected' if supabase else 'not configured',
        'email': 'configured' if app.config['MAIL_PASSWORD'] else 'not configured',
        'timestamp': str(datetime.now())
    }
    return jsonify(status)

# ========== RUN APP ==========

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 Soft Skills Website Server Starting...")
    print("="*50)
    print(f"📧 Email notifications: {'✅ Enabled' if app.config['MAIL_PASSWORD'] else '❌ Disabled (set MAIL_PASSWORD)'}")
    print(f"🗄️  Supabase: {'✅ Connected' if supabase else '❌ Not configured'}")
    print(f"🔐 Admin Login: /admin/login (user: {ADMIN_USERNAME})")
    print(f"🌐 Website: http://127.0.0.1:5000")
    print("="*50 + "\n")
    
    app.run(debug=True, port=5000)