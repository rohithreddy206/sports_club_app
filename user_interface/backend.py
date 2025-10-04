from flask import Flask, request, jsonify, session, redirect
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import random
import string
import smtplib
import os
import re
from twilio.rest import Client
from dotenv import load_dotenv

# Change: configure static folder so style.css, script.js, index.html are served
app = Flask(__name__, static_folder='.', static_url_path='')
app.secret_key = os.urandom(24)
CORS(app)

# Load .env file
load_dotenv()

# Twilio configuration (read from environment, not hardcoded)
TWILIO_SID = os.environ.get('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_FROM_NUMBER')
twilio_client = Client(TWILIO_SID, TWILIO_AUTH_TOKEN)

# In-memory stores (for demo)
users = {}
otp_store = {}
captcha_store = {}

# Helper: Generate OTP
def generate_otp():
    return ''.join(random.choices(string.digits, k=6))

# Helper: Generate Captcha
def generate_captcha():
    chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
    return ''.join(random.choices(chars, k=6))

# Helper: Send SMS via Twilio
def send_sms(to, body):
    try:
        message = twilio_client.messages.create(
            to=f"+91{to}",  # Change +91 if you need a different country code
            from_=TWILIO_PHONE_NUMBER,  # Must be a Twilio SMS-enabled number
            body=body
        )
        print(f"Twilio SID: {message.sid}")  # Optional: log message SID for debugging
        return True
    except Exception as e:
        print(f"Error sending SMS: {e}")
        return False

@app.route('/send_otp', methods=['POST'])
def send_otp():
    data = request.json
    contact = data.get('contact')
    # Added validation: must start 5-9 and be 10 digits
    if not contact or not re.fullmatch(r'[5-9]\d{9}', contact):
        return jsonify({'success': False, 'message': 'Invalid mobile number.'}), 400
    method = data.get('method', 'email')
    otp = generate_otp()
    otp_store[contact] = otp
    # Remove demo print, send OTP via SMS using Twilio only
    sms_sent = send_sms(contact, f"Your OTP for Sports Club registration is: {otp}")
    if sms_sent:
        return jsonify({'success': True, 'message': 'OTP sent.'})
    else:
        return jsonify({'success': False, 'message': 'Failed to send OTP.'}), 500

@app.route('/verify_otp', methods=['POST'])
def verify_otp():
    data = request.json
    contact = data.get('contact')
    # Added validation
    if not contact or not re.fullmatch(r'[5-9]\d{9}', contact):
        return jsonify({'success': False, 'message': 'Invalid mobile number.'}), 400
    otp = data.get('otp')
    if otp_store.get(contact) == otp:
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'Invalid OTP.'}), 400

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    email = data.get('email')
    password = data.get('password', '')
    confirm_password = data.get('confirm_password') or data.get('confirmPassword')  # supports both keys
    # Password length validation
    if len(password) < 8:
        return jsonify({
            'success': False,
            'message': 'Password must be at least 8 characters.',
            'field': 'password'
        }), 400
    # Password match validation (only if confirm provided)
    if confirm_password is not None and password != confirm_password:
        return jsonify({
            'success': False,
            'message': 'Passwords do not match.',
            'field': 'confirmPassword'
        }), 400
    captcha = data.get('captcha')
    captcha_id = data.get('captcha_id')
    if not captcha_store.get(captcha_id) or captcha_store[captcha_id].upper() != captcha.upper():
        return jsonify({'success': False, 'message': 'Invalid captcha.'}), 400
    if email in users:
        return jsonify({'success': False, 'message': 'User already exists.'}), 400
    hashed = generate_password_hash(password)
    users[email] = hashed
    return jsonify({'success': True, 'message': 'Registered successfully.'})

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    hashed = users.get(email)
    if not hashed or not check_password_hash(hashed, password):
        return jsonify({'success': False, 'message': 'Invalid credentials.'}), 400
    return jsonify({'success': True, 'message': 'Login successful.'})

@app.route('/generate_captcha', methods=['GET'])
def get_captcha():
    captcha = generate_captcha()
    captcha_id = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
    captcha_store[captcha_id] = captcha
    return jsonify({'captcha': captcha, 'captcha_id': captcha_id})

# Add route to serve the UI root page
@app.route('/')
def serve_index():
    return app.send_static_file('index.html')     # changed: redirect to dedicated register page

@app.route('/register')
def serve_register():
    return app.send_static_file('register.html')

@app.route('/login')
def serve_login():
    return app.send_static_file('login.html')

if __name__ == '__main__':
    # Now visiting /register or /login shows separate pages
    app.run(debug=True)
