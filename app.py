# Import required libraries
from flask import Flask, render_template, request, jsonify
from flask_mail import Mail, Message
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Flask application
app = Flask(__name__)

# Flask-Mail Configuration
# Gmail SMTP settings - aap apne email credentials use karoge
# Flask-Mail Configuration - CORRECTED VERSION
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_USERNAME')

# Debug settings - IMPORTANT!
app.config['MAIL_DEBUG'] = True  # Shows detailed errors
app.config['MAIL_SUPPRESS_SEND'] = False  # Actually send emails
app.config['TESTING'] = False  # Must be False to send emails

# Initialize Mail object
mail = Mail(app)

# Email Templates - Predefined templates (no database required)
EMAIL_TEMPLATES = {
    'selected': {
        'subject': 'Congratulations! You Have Been Selected - {position}',
        'body': '''Dear {candidate_name},

We are pleased to inform you that you have been selected for the position of {position}.

We were impressed with your qualifications and believe you will be a valuable addition to our team.

Please reply to this email to confirm your acceptance and we will send you further details regarding the joining process.

We look forward to working with you!

Best regards,
HR Team
Sparsh Innovators'''
    },
    'rejected': {
        'subject': 'Application Status Update - {position}',
        'body': '''Dear {candidate_name},

Thank you for applying for the position of {position} and taking the time to interview with us.

We regret to inform you that we have decided to move forward with other candidates whose qualifications more closely match our current needs.

We appreciate your interest in our company and wish you the best in your job search.

Best regards,
HR Team
Sparsh Innovators'''
    }
}

# Route 1: Home page - Form display karne ke liye
@app.route('/')
def index():
    """
    Main page render karta hai jaha HR form dikhai dega
    """
    return render_template('index.html')

# Route 2: Preview email - Email send karne se pehle preview dikhane ke liye
@app.route('/preview', methods=['POST'])
def preview_email():
    """
    Form data ko process karke email ka preview return karta hai
    User ko email send karne se pehle dekh sakte hai
    """
    try:
        # Form se data extract karo
        data = request.get_json()
        candidate_name = data.get('candidate_name', '').strip()
        candidate_email = data.get('candidate_email', '').strip()
        position = data.get('position', '').strip()
        status = data.get('status', '').strip()
        
        # Validation - Check if all fields are filled
        if not all([candidate_name, candidate_email, position, status]):
            return jsonify({
                'success': False,
                'message': 'सभी fields भरना जरूरी है (All fields are required)'
            }), 400
        
        # Email validation - Basic check
        if '@' not in candidate_email or '.' not in candidate_email:
            return jsonify({
                'success': False,
                'message': 'कृपया valid email address दर्ज करें (Please enter valid email)'
            }), 400
        
        # Status validation - Only 'selected' or 'rejected'
        if status not in ['selected', 'rejected']:
            return jsonify({
                'success': False,
                'message': 'Invalid status selected'
            }), 400
        
        # Get appropriate template based on status
        template = EMAIL_TEMPLATES[status]
        
        # Replace placeholders with actual data
        email_subject = template['subject'].format(position=position)
        email_body = template['body'].format(
            candidate_name=candidate_name,
            position=position
        )
        
        # Return preview to frontend
        return jsonify({
            'success': True,
            'preview': {
                'to': candidate_email,
                'subject': email_subject,
                'body': email_body
            }
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Preview generation error: {str(e)}'
        }), 500

# Route 3: Send email - Actual email sending functionality
@app.route('/send-email', methods=['POST'])
def send_email():
    """
    Email ko actually send karta hai using Flask-Mail
    Success/Error message return karta hai
    """
    try:
        # Form data extract karo
        data = request.get_json()
        candidate_name = data.get('candidate_name', '').strip()
        candidate_email = data.get('candidate_email', '').strip()
        position = data.get('position', '').strip()
        status = data.get('status', '').strip()
        
        # Validation (same as preview)
        if not all([candidate_name, candidate_email, position, status]):
            return jsonify({
                'success': False,
                'message': 'सभी fields भरना जरूरी है (All fields are required)'
            }), 400
        
        if '@' not in candidate_email or '.' not in candidate_email:
            return jsonify({
                'success': False,
                'message': 'कृपया valid email address दर्ज करें (Please enter valid email)'
            }), 400
        
        if status not in ['selected', 'rejected']:
            return jsonify({
                'success': False,
                'message': 'Invalid status selected'
            }), 400
        
        # Get template and prepare email content
        template = EMAIL_TEMPLATES[status]
        email_subject = template['subject'].format(position=position)
        email_body = template['body'].format(
            candidate_name=candidate_name,
            position=position
        )
        
        # Create email message object
        msg = Message(
            subject=email_subject,
            recipients=[candidate_email],  # Recipient email
            body=email_body  # Email content
        )
        
        # Send email using Flask-Mail
        mail.send(msg)
        
        # Return success response
        return jsonify({
            'success': True,
            'message': f'Email successfully sent to {candidate_name} ({candidate_email})'
        })
    
    except Exception as e:
        # Error handling - Agar email send nahi hua
        return jsonify({
            'success': False,
            'message': f'Email sending failed: {str(e)}'
        }), 500

# Run Flask application
if __name__ == '__main__':
    # Debug mode - Development ke liye
    # Production me debug=False rakho
    app.run(debug=True, host='0.0.0.0', port=5000)
