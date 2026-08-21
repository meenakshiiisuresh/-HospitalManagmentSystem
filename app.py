from flask import Flask, send_from_directory
import os

app = Flask(__name__)

@app.route('/')
def login():
    return send_from_directory('.', 'index.html')

@app.route('/dashboard.html')
def dashboard():
    return send_from_directory('.', 'dashboard.html')

@app.route('/patients.html')
def patients():
    return send_from_directory('.', 'patients.html')

@app.route('/appointments.html')
def appointments():
    return send_from_directory('.', 'appointments.html')

@app.route('/settings.html')
def settings():
    return send_from_directory('.', 'settings.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('.', filename)

if __name__ == '__main__':
    print("=" * 50)
    print("🏥 MediCare Hospital System is running!")
    print("=" * 50)
    print("Open your browser and go to: http://127.0.0.1:5000")
    print("Login with: admin / admin123")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=False)