from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
try:
    from flask_sqlalchemy import SQLAlchemy
except Exception as e:
    SQLAlchemy = None
    _db_import_error = e
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_swagger_ui import get_swaggerui_blueprint
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from functools import wraps
import json
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tunis-by-night-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tunis_by_night.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

if SQLAlchemy is None:
    import sys, traceback
    print("ERROR: flask_sqlalchemy could not be imported. The full app requires database support.")
    print("Cause:", _db_import_error)
    traceback.print_exc()
    print("\nFalling back to lightweight dev server (dev_app.py) so Swagger and AI endpoints remain available.")
    try:
        from dev_app import app as _dev_app
        _dev_app.run(debug=True, port=5001)
    except Exception:
        print("Failed to start dev_app; please run: python dev_app.py")
    sys.exit(0)

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ==================== SWAGGER CONFIGURATION ====================
SWAGGER_URL = '/api/docs'
API_URL = '/static/swagger.json'

swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={
        'app_name': "Tunis By Night API"
    }
)
app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

# ==================== MODELS ====================

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='user')
    budget_min = db.Column(db.Float, default=0)
    budget_max = db.Column(db.Float, default=1000)
    preferences = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'budget_min': self.budget_min,
            'budget_max': self.budget_max,
            'preferences': json.loads(self.preferences) if self.preferences else [],
            'created_at': self.created_at.isoformat()
        }

class Place(db.Model):
    __tablename__ = 'places'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    address = db.Column(db.String(300))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    google_rating = db.Column(db.Float, default=0)
    local_rating = db.Column(db.Float, default=0)
    price_level = db.Column(db.Integer, default=1)
    plan_type = db.Column(db.String(50))
    is_active = db.Column(db.Boolean, default=True)
    image_url = db.Column(db.String(300))
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'description': self.description,
            'address': self.address,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'google_rating': self.google_rating,
            'local_rating': self.local_rating,
            'price_level': self.price_level,
            'plan_type': self.plan_type,
            'is_active': self.is_active,
            'image_url': self.image_url
        }

class Event(db.Model):
    __tablename__ = 'events'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50))
    venue_id = db.Column(db.Integer, db.ForeignKey('places.id'))
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime)
    price = db.Column(db.Float, default=0)
    booking_url = db.Column(db.String(300))
    is_approved = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        venue = Place.query.get(self.venue_id) if self.venue_id else None
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'venue': venue.to_dict() if venue else None,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'price': self.price,
            'booking_url': self.booking_url,
            'is_approved': self.is_approved
        }

class Plan(db.Model):
    __tablename__ = 'plans'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    plan_type = db.Column(db.String(50))
    estimated_cost = db.Column(db.Float)
    places_order = db.Column(db.Text)
    weather_suitable = db.Column(db.String(20))
    
    def to_dict(self):
        place_ids = json.loads(self.places_order) if self.places_order else []
        places = [Place.query.get(pid).to_dict() for pid in place_ids if Place.query.get(pid)]
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'plan_type': self.plan_type,
            'estimated_cost': self.estimated_cost,
            'places': places,
            'weather_suitable': self.weather_suitable
        }

class UserPlan(db.Model):
    __tablename__ = 'user_plans'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    plan_id = db.Column(db.Integer, db.ForeignKey('plans.id'))
    saved_date = db.Column(db.DateTime, default=datetime.utcnow)
    completed_date = db.Column(db.DateTime)
    rating = db.Column(db.Integer)
    feedback = db.Column(db.Text)

class Favorite(db.Model):
    __tablename__ = 'favorites'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    place_id = db.Column(db.Integer, db.ForeignKey('places.id'))
    saved_at = db.Column(db.DateTime, default=datetime.utcnow)

class Visited(db.Model):
    __tablename__ = 'visited'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    place_id = db.Column(db.Integer, db.ForeignKey('places.id'))
    visited_date = db.Column(db.DateTime, default=datetime.utcnow)
    rating = db.Column(db.Integer)
    comment = db.Column(db.Text)

class Feedback(db.Model):
    __tablename__ = 'feedback'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    place_id = db.Column(db.Integer, db.ForeignKey('places.id'))
    rating = db.Column(db.Integer)
    comment = db.Column(db.Text)
    sentiment_score = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'place_id': self.place_id,
            'rating': self.rating,
            'comment': self.comment,
            'sentiment_score': self.sentiment_score,
            'created_at': self.created_at.isoformat()
        }

# ==================== LOGIN MANAGER ====================

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

# ==================== HELPER FUNCTIONS ====================

def get_weather_mock():
    conditions = ['Clear', 'Cloudy', 'Rainy', 'Windy']
    return {
        'condition': random.choice(conditions),
        'temperature': random.randint(15, 30),
        'suitable_for_outdoor': random.choice([True, False])
    }

def calculate_sentiment(comment):
    positive_words = ['great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'love', 'best', 'perfect']
    negative_words = ['bad', 'terrible', 'awful', 'worst', 'horrible', 'disappointed', 'poor']
    
    comment_lower = comment.lower()
    positive_count = sum(word in comment_lower for word in positive_words)
    negative_count = sum(word in comment_lower for word in negative_words)
    
    if positive_count > negative_count:
        return 1.0
    elif negative_count > positive_count:
        return -1.0
    return 0.0

def calculate_local_rating(place_id):
    feedbacks = Feedback.query.filter_by(place_id=place_id).all()
    if not feedbacks:
        return 0
    return sum(f.rating for f in feedbacks) / len(feedbacks)

def generate_indrive_link(lat, lon):
    return f"https://indrive.com/ride?to_lat={lat}&to_lon={lon}"

# ==================== REST API ENDPOINTS ====================

# ========== PLACES API ==========

@app.route('/api/places', methods=['GET'])
def api_get_places():
    """Get all places with optional filters"""
    category = request.args.get('category')
    min_rating = request.args.get('min_rating', type=float)
    price_level = request.args.get('price_level', type=int)
    
    query = Place.query.filter_by(is_active=True)
    
    if category:
        query = query.filter_by(category=category)
    if min_rating:
        query = query.filter(Place.google_rating >= min_rating)
    if price_level:
        query = query.filter_by(price_level=price_level)
    
    places = query.all()
    return jsonify({
        'success': True,
        'count': len(places),
        'data': [place.to_dict() for place in places]
    })

@app.route('/api/places/<int:place_id>', methods=['GET'])
def api_get_place(place_id):
    """Get single place by ID"""
    place = Place.query.get_or_404(place_id)
    return jsonify({
        'success': True,
        'data': place.to_dict()
    })

@app.route('/api/places', methods=['POST'])
@login_required
@admin_required
def api_create_place():
    """Create new place (Admin only)"""
    data = request.get_json()
    
    place = Place(
        name=data['name'],
        category=data['category'],
        description=data.get('description', ''),
        address=data.get('address', ''),
        latitude=data.get('latitude', 0),
        longitude=data.get('longitude', 0),
        google_rating=data.get('google_rating', 0),
        price_level=data.get('price_level', 1),
        plan_type=data.get('plan_type', 'modern')
    )
    
    db.session.add(place)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Place created successfully',
        'data': place.to_dict()
    }), 201

@app.route('/api/places/<int:place_id>', methods=['PUT'])
@login_required
@admin_required
def api_update_place(place_id):
    """Update place (Admin only)"""
    place = Place.query.get_or_404(place_id)
    data = request.get_json()
    
    for key, value in data.items():
        if hasattr(place, key):
            setattr(place, key, value)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Place updated successfully',
        'data': place.to_dict()
    })

@app.route('/api/places/<int:place_id>', methods=['DELETE'])
@login_required
@admin_required
def api_delete_place(place_id):
    """Delete place (Admin only)"""
    place = Place.query.get_or_404(place_id)
    place.is_active = False
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Place deleted successfully'
    })

# ========== EVENTS API ==========

@app.route('/api/events', methods=['GET'])
def api_get_events():
    """Get all events with optional filters"""
    category = request.args.get('category')
    date = request.args.get('date')
    
    query = Event.query.filter_by(is_approved=True)
    
    if category:
        query = query.filter_by(category=category)
    
    events = query.all()
    return jsonify({
        'success': True,
        'count': len(events),
        'data': [event.to_dict() for event in events]
    })

@app.route('/api/events/<int:event_id>', methods=['GET'])
def api_get_event(event_id):
    """Get single event by ID"""
    event = Event.query.get_or_404(event_id)
    return jsonify({
        'success': True,
        'data': event.to_dict()
    })

@app.route('/api/events', methods=['POST'])
@login_required
@admin_required
def api_create_event():
    """Create new event (Admin only)"""
    data = request.get_json()
    
    event = Event(
        title=data['title'],
        description=data.get('description', ''),
        category=data['category'],
        venue_id=data.get('venue_id'),
        start_time=datetime.fromisoformat(data['start_time']),
        end_time=datetime.fromisoformat(data['end_time']),
        price=data.get('price', 0),
        booking_url=data.get('booking_url', '')
    )
    
    db.session.add(event)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Event created successfully',
        'data': event.to_dict()
    }), 201

# ========== PLANS API ==========

@app.route('/api/plans', methods=['GET'])
def api_get_plans():
    """Get all plans"""
    plans = Plan.query.all()
    return jsonify({
        'success': True,
        'count': len(plans),
        'data': [plan.to_dict() for plan in plans]
    })

@app.route('/api/plans/<int:plan_id>', methods=['GET'])
def api_get_plan(plan_id):
    """Get single plan by ID"""
    plan = Plan.query.get_or_404(plan_id)
    return jsonify({
        'success': True,
        'data': plan.to_dict()
    })

@app.route('/api/plans/generate', methods=['POST'])
@login_required
def api_generate_plans():
    """Generate personalized plans for user"""
    data = request.get_json()
    budget_min = data.get('budget_min', current_user.budget_min)
    budget_max = data.get('budget_max', current_user.budget_max)
    
    weather = get_weather_mock()
    
    # Get plans based on budget
    plans = Plan.query.filter(
        Plan.estimated_cost >= budget_min,
        Plan.estimated_cost <= budget_max
    ).limit(3).all()
    
    return jsonify({
        'success': True,
        'weather': weather,
        'plans': [plan.to_dict() for plan in plans]
    })

# ========== USER FAVORITES API ==========

@app.route('/api/users/favorites', methods=['GET'])
@login_required
def api_get_favorites():
    """Get user's favorite places"""
    favorites = Favorite.query.filter_by(user_id=current_user.id).all()
    places = [Place.query.get(f.place_id).to_dict() for f in favorites]
    
    return jsonify({
        'success': True,
        'count': len(places),
        'data': places
    })

@app.route('/api/users/favorites/<int:place_id>', methods=['POST'])
@login_required
def api_add_favorite(place_id):
    """Add place to favorites"""
    place = Place.query.get_or_404(place_id)
    
    existing = Favorite.query.filter_by(user_id=current_user.id, place_id=place_id).first()
    if existing:
        return jsonify({
            'success': False,
            'message': 'Already in favorites'
        }), 400
    
    favorite = Favorite(user_id=current_user.id, place_id=place_id)
    db.session.add(favorite)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Added to favorites'
    }), 201

@app.route('/api/users/favorites/<int:place_id>', methods=['DELETE'])
@login_required
def api_remove_favorite(place_id):
    """Remove place from favorites"""
    favorite = Favorite.query.filter_by(user_id=current_user.id, place_id=place_id).first_or_404()
    db.session.delete(favorite)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Removed from favorites'
    })

# ========== FEEDBACK API ==========

@app.route('/api/places/<int:place_id>/feedback', methods=['GET'])
def api_get_place_feedback(place_id):
    """Get all feedback for a place"""
    feedbacks = Feedback.query.filter_by(place_id=place_id).order_by(Feedback.created_at.desc()).all()
    
    return jsonify({
        'success': True,
        'count': len(feedbacks),
        'data': [f.to_dict() for f in feedbacks]
    })

@app.route('/api/places/<int:place_id>/feedback', methods=['POST'])
@login_required
def api_create_feedback(place_id):
    """Submit feedback for a place"""
    place = Place.query.get_or_404(place_id)
    data = request.get_json()
    
    sentiment = calculate_sentiment(data.get('comment', ''))
    
    feedback = Feedback(
        user_id=current_user.id,
        place_id=place_id,
        rating=data['rating'],
        comment=data.get('comment', ''),
        sentiment_score=sentiment
    )
    
    db.session.add(feedback)
    
    # Update local rating
    place.local_rating = calculate_local_rating(place_id)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Feedback submitted successfully',
        'data': feedback.to_dict()
    }), 201

# ========== ANALYTICS API ==========

@app.route('/api/analytics/trending', methods=['GET'])
@admin_required
def api_get_trending():
    """Get trending venues (Admin only)"""
    days = request.args.get('days', 7, type=int)
    date_threshold = datetime.utcnow() - timedelta(days=days)
    
    trending = db.session.query(Place, db.func.count(Favorite.id).label('count'))\
        .join(Favorite, Place.id == Favorite.place_id)\
        .filter(Favorite.saved_at >= date_threshold)\
        .group_by(Place.id)\
        .order_by(db.desc('count'))\
        .limit(10).all()
    
    return jsonify({
        'success': True,
        'data': [{
            'place': place.to_dict(),
            'saves_count': count
        } for place, count in trending]
    })

@app.route('/api/analytics/stats', methods=['GET'])
def api_get_stats():
    """Get general statistics"""
    stats = {
        'total_users': User.query.count(),
        'total_places': Place.query.filter_by(is_active=True).count(),
        'total_events': Event.query.filter_by(is_approved=True).count(),
        'total_feedback': Feedback.query.count(),
        'avg_rating': db.session.query(db.func.avg(Feedback.rating)).scalar() or 0
    }
    
    return jsonify({
        'success': True,
        'data': stats
    })

# ========== WEATHER API ==========

@app.route('/api/weather', methods=['GET'])
def api_get_weather():
    """Get current weather for Tunis"""
    weather = get_weather_mock()
    return jsonify({
        'success': True,
        'data': weather
    })

# ========== TRANSPORT API ==========

@app.route('/api/transport/indrive', methods=['POST'])
def api_get_transport_link():
    """Generate InDrive transport link"""
    data = request.get_json()
    lat = data.get('latitude')
    lon = data.get('longitude')
    
    if not lat or not lon:
        return jsonify({
            'success': False,
            'message': 'Latitude and longitude required'
        }), 400
    
    link = generate_indrive_link(lat, lon)
    
    return jsonify({
        'success': True,
        'data': {
            'transport_link': link,
            'provider': 'InDrive'
        }
    })

# ========== AI / CHAT API ==========

@app.route('/api/ai/text', methods=['POST'])
def api_ai_text():
    """Simple AI/text endpoint for testing via Swagger

    Expected JSON: {"message": "your message here"}
    This is a lightweight mock responder so you can test the Swagger UI.
    """
    data = request.get_json() or {}
    message = data.get('message') if isinstance(data, dict) else None

    if not message:
        return jsonify({'success': False, 'error': 'Missing "message" in request body'}), 400

    # Very small deterministic mock reply to allow testing through Swagger
    user_text = message.strip().lower()
    if 'hello' in user_text or 'hi' in user_text:
        reply = 'Hello! How can I help plan your night in Tunis?'
    elif 'recommend' in user_text or 'suggest' in user_text:
        reply = 'Try the old medina area: cafes and live music around Avenue Habib Bourguiba.'
    else:
        reply = f'I received: "{message}" — this is a mock AI reply for testing.'

    return jsonify({'success': True, 'reply': reply})

# ==================== WEB ROUTES (Keep existing) ====================

@app.route('/home')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))
        
        user = User(username=username, email=email, role='user')
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please set your preferences.', 'success')
        login_user(user)
        return redirect(url_for('preferences'))
    
    return render_template('auth/register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('Welcome back!', 'success')
            return redirect(url_for('dashboard'))
        
        flash('Invalid credentials', 'danger')
    
    return render_template('auth/login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully', 'info')
    return redirect(url_for('index'))

@app.route('/preferences', methods=['GET', 'POST'])
@login_required
def preferences():
    if request.method == 'POST':
        current_user.budget_min = float(request.form.get('budget_min', 0))
        budget_max = request.form.get('budget_max')
        current_user.budget_max = float(budget_max) if budget_max != 'unlimited' else 10000
        
        prefs = request.form.getlist('preferences')
        current_user.preferences = json.dumps(prefs)
        
        db.session.commit()
        flash('Preferences saved!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('user/preferences.html')

@app.route('/dashboard')
@login_required
def dashboard():
    saved_plans = UserPlan.query.filter_by(user_id=current_user.id).count()
    favorites = Favorite.query.filter_by(user_id=current_user.id).count()
    visited = Visited.query.filter_by(user_id=current_user.id).count()
    
    return render_template('user/dashboard.html', 
                         saved_plans=saved_plans,
                         favorites=favorites,
                         visited=visited)

@app.route('/plan-my-night')
@login_required
def plan_my_night():
    weather = get_weather_mock()
    
    traditional_plan = Plan.query.filter_by(plan_type='traditional').first()
    modern_plan = Plan.query.filter_by(plan_type='modern').first()
    cultural_plan = Plan.query.filter_by(plan_type='cultural').first()
    
    plans = []
    for plan in [traditional_plan, modern_plan, cultural_plan]:
        if plan:
            place_ids = json.loads(plan.places_order)
            places = [Place.query.get(pid) for pid in place_ids]
            plans.append({
                'plan': plan,
                'places': places,
                'transport_link': generate_indrive_link(36.8065, 10.1815)
            })
    
    return render_template('user/plans.html', plans=plans, weather=weather)

@app.route('/save-plan/<int:plan_id>', methods=['POST'])
@login_required
def save_plan(plan_id):
    existing = UserPlan.query.filter_by(user_id=current_user.id, plan_id=plan_id).first()
    if not existing:
        user_plan = UserPlan(user_id=current_user.id, plan_id=plan_id)
        db.session.add(user_plan)
        db.session.commit()
        flash('Plan saved!', 'success')
    else:
        flash('Plan already saved', 'info')
    
    return redirect(url_for('my_plans'))

@app.route('/my-plans')
@login_required
def my_plans():
    user_plans = UserPlan.query.filter_by(user_id=current_user.id).all()
    plans_data = []
    
    for up in user_plans:
        plan = Plan.query.get(up.plan_id)
        if plan:
            place_ids = json.loads(plan.places_order)
            places = [Place.query.get(pid) for pid in place_ids]
            plans_data.append({
                'user_plan': up,
                'plan': plan,
                'places': places
            })
    
    return render_template('user/my_plans.html', plans_data=plans_data)

@app.route('/events')
def events():
    category = request.args.get('category', 'all')
    
    if category == 'all':
        events_list = Event.query.filter_by(is_approved=True).all()
    else:
        events_list = Event.query.filter_by(category=category, is_approved=True).all()
    
    events_with_venue = []
    for event in events_list:
        venue = Place.query.get(event.venue_id) if event.venue_id else None
        events_with_venue.append({
            'event': event,
            'venue': venue
        })
    
    return render_template('user/events.html', events=events_with_venue, selected_category=category)

@app.route('/places')
def places():
    category = request.args.get('category', 'all')
    budget = request.args.get('budget', 'all')
    
    query = Place.query.filter_by(is_active=True)
    
    if category != 'all':
        query = query.filter_by(category=category)
    
    if budget != 'all':
        budget_level = int(budget)
        query = query.filter_by(price_level=budget_level)
    
    places_list = query.filter(Place.google_rating >= 4.0).order_by(Place.google_rating.desc()).all()
    
    favorite_ids = []
    if current_user.is_authenticated:
        favorites = Favorite.query.filter_by(user_id=current_user.id).all()
        favorite_ids = [f.place_id for f in favorites]
    
    return render_template('user/places.html', 
                         places=places_list, 
                         favorite_ids=favorite_ids,
                         selected_category=category,
                         selected_budget=budget)

@app.route('/place/<int:place_id>')
def place_detail(place_id):
    place = Place.query.get_or_404(place_id)
    feedbacks = Feedback.query.filter_by(place_id=place_id).order_by(Feedback.created_at.desc()).limit(10).all()
    
    is_favorite = False
    is_visited = False
    
    if current_user.is_authenticated:
        is_favorite = Favorite.query.filter_by(user_id=current_user.id, place_id=place_id).first() is not None
        is_visited = Visited.query.filter_by(user_id=current_user.id, place_id=place_id).first() is not None
    
    return render_template('user/place_detail.html', 
                         place=place, 
                         feedbacks=feedbacks,
                         is_favorite=is_favorite,
                         is_visited=is_visited,
                         transport_link=generate_indrive_link(place.latitude, place.longitude))

@app.route('/toggle-favorite/<int:place_id>', methods=['POST'])
@login_required
def toggle_favorite(place_id):
    favorite = Favorite.query.filter_by(user_id=current_user.id, place_id=place_id).first()
    
    if favorite:
        db.session.delete(favorite)
        db.session.commit()
        return jsonify({'status': 'removed'})
    else:
        new_fav = Favorite(user_id=current_user.id, place_id=place_id)
        db.session.add(new_fav)
        db.session.commit()
        return jsonify({'status': 'added'})

@app.route('/mark-visited/<int:place_id>', methods=['POST'])
@login_required
def mark_visited(place_id):
    existing = Visited.query.filter_by(user_id=current_user.id, place_id=place_id).first()
    
    if not existing:
        visited = Visited(user_id=current_user.id, place_id=place_id)
        db.session.add(visited)
        db.session.commit()
    
    return jsonify({'status': 'success'})

@app.route('/submit-feedback/<int:place_id>', methods=['POST'])
@login_required
def submit_feedback(place_id):
    rating = int(request.form.get('rating'))
    comment = request.form.get('comment', '')
    
    sentiment = calculate_sentiment(comment)
    
    feedback = Feedback(
        user_id=current_user.id,
        place_id=place_id,
        rating=rating,
        comment=comment,
        sentiment_score=sentiment
    )
    
    db.session.add(feedback)
    
    place = Place.query.get(place_id)
    place.local_rating = calculate_local_rating(place_id)
    
    db.session.commit()
    
    flash('Feedback submitted!', 'success')
    return redirect(url_for('place_detail', place_id=place_id))

@app.route('/my-favorites')
@login_required
def my_favorites():
    favorites = Favorite.query.filter_by(user_id=current_user.id).all()
    places_list = [Place.query.get(f.place_id) for f in favorites]
    
    return render_template('user/favorites.html', places=places_list)

@app.route('/my-history')
@login_required
def my_history():
    visited_list = Visited.query.filter_by(user_id=current_user.id).order_by(Visited.visited_date.desc()).all()
    visited_data = []
    
    for v in visited_list:
        place = Place.query.get(v.place_id)
        visited_data.append({
            'visited': v,
            'place': place
        })
    
    return render_template('user/history.html', visited_data=visited_data)

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    total_users = User.query.count()
    total_places = Place.query.count()
    total_events = Event.query.count()
    total_feedbacks = Feedback.query.count()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_places=total_places,
                         total_events=total_events,
                         total_feedbacks=total_feedbacks)

@app.route('/admin/analytics')
@admin_required
def admin_analytics():
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    
    trending = db.session.query(Place, db.func.count(Favorite.id).label('count'))\
        .join(Favorite, Place.id == Favorite.place_id)\
        .filter(Favorite.saved_at >= seven_days_ago)\
        .group_by(Place.id)\
        .order_by(db.desc('count'))\
        .limit(10).all()
    
    popular_plans = db.session.query(Plan, db.func.count(UserPlan.id).label('count'))\
        .join(UserPlan, Plan.id == UserPlan.plan_id)\
        .group_by(Plan.id)\
        .order_by(db.desc('count'))\
        .limit(5).all()
    
    most_visited = db.session.query(Place, db.func.count(Visited.id).label('count'))\
        .join(Visited, Place.id == Visited.place_id)\
        .group_by(Place.id)\
        .order_by(db.desc('count'))\
        .limit(10).all()
    
    return render_template('admin/analytics.html',
                         trending=trending,
                         popular_plans=popular_plans,
                         most_visited=most_visited)

if __name__ == '__main__':

    app.run(debug=True, port=5000)