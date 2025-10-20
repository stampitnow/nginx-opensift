from flask import Flask, jsonify, render_template_string
import os

app = Flask(__name__)

# HTML template for the home page
HOME_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>OpenShift Flask Sample</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 {
            color: #ee0000;
        }
        .info {
            background-color: #f0f0f0;
            padding: 15px;
            border-radius: 4px;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>OpenShift Flask Sample Application</h1>
        <p>This is a sample Flask application running on OpenShift!</p>
        <div class="info">
            <h3>Environment Information:</h3>
            <p><strong>Hostname:</strong> {{ hostname }}</p>
            <p><strong>Port:</strong> {{ port }}</p>
        </div>
        <h3>Available Endpoints:</h3>
        <ul>
            <li><a href="/">/ - Home page (this page)</a></li>
            <li><a href="/health">/health - Health check endpoint</a></li>
            <li><a href="/api/info">/api/info - JSON API endpoint</a></li>
        </ul>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    """Home page"""
    hostname = os.environ.get('HOSTNAME', 'localhost')
    port = os.environ.get('PORT', '8080')
    return render_template_string(HOME_TEMPLATE, hostname=hostname, port=port)

@app.route('/health')
def health():
    """Health check endpoint for OpenShift"""
    return jsonify({
        'status': 'healthy',
        'service': 'flask-sample-app'
    }), 200

@app.route('/api/info')
def info():
    """API endpoint returning application info"""
    return jsonify({
        'application': 'OpenShift Flask Sample',
        'version': '1.0.0',
        'environment': os.environ.get('ENVIRONMENT', 'development'),
        'hostname': os.environ.get('HOSTNAME', 'localhost')
    })

if __name__ == '__main__':
    # Get port from environment variable or default to 8080
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)
