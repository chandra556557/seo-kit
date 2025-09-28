from flask import Flask
from swagger_config import api_bp, api

# Create a minimal test app to verify Swagger setup
app = Flask(__name__)
app.config['DEBUG'] = True

# Register the Swagger blueprint
app.register_blueprint(api_bp)

# Simple test route
@app.route('/')
def home():
    return "Test Flask app with Swagger"

if __name__ == '__main__':
    print("Available routes:")
    for rule in app.url_map.iter_rules():
        print(f"  {rule.rule} -> {rule.endpoint}")
    
    app.run(host='0.0.0.0', port=5001, debug=True)