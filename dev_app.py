from flask import Flask, jsonify, request
from flask_swagger_ui import get_swaggerui_blueprint

app = Flask(__name__, static_folder='static')
app.config['SECRET_KEY'] = 'dev-server-for-swagger'
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 31536000
try:
    from flask_compress import Compress
    Compress().init_app(app)
except Exception:
    pass

# Swagger config
SWAGGER_URL = '/api/docs'
API_URL = '/static/swagger.json'

swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={'app_name': 'Tunis By Night (dev)'}
)
app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

@app.route('/')
def index():
    return '<a href="/api/docs">Open Swagger UI</a>'

@app.route('/api/ai/text', methods=['POST'])
def api_ai_text():
    data = request.get_json() or {}
    message = data.get('message') if isinstance(data, dict) else None
    if not message:
        return jsonify({'success': False, 'error': 'Missing "message" in request body'}), 400
    user_text = message.strip().lower()
    if 'hello' in user_text or 'hi' in user_text:
        reply = 'Hello! How can I help plan your night in Tunis?'
    elif 'recommend' in user_text or 'suggest' in user_text:
        reply = 'Try the old medina area: cafes and live music around Avenue Habib Bourguiba.'
    else:
        reply = f'I received: "{message}" — this is a mock AI reply for testing.'
    return jsonify({'success': True, 'reply': reply})

if __name__ == '__main__':
    app.run(debug=True, port=5001)
