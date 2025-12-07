from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import uuid
import os
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Configure Database (SQLite)
# Database file will be created in an 'instance' folder in the current directory
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shakthi_v4.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class User(db.Model):
    id = db.Column(db.String(36), primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    aadhaarLast4 = db.Column(db.String(4))
    gender = db.Column(db.String(10))
    credits = db.Column(db.Integer, default=0)
    rating = db.Column(db.Float, default=0.0)
    reviewCount = db.Column(db.Integer, default=0)
    isVerified = db.Column(db.Boolean, default=True)
    availability = db.Column(db.String(100))
    skills_str = db.Column(db.String(500), default="[]") 

    def to_dict(self):
        skills = []
        try:
            if self.skills_str:
                s = self.skills_str.replace("'", '"')
                if "[" in s:
                    skills = json.loads(s)
        except:
             skills = []

        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'aadhaarLast4': self.aadhaarLast4,
            'gender': self.gender,
            'credits': self.credits,
            'rating': self.rating,
            'reviewCount': self.reviewCount,
            'isVerified': self.isVerified,
            'availability': self.availability,
            'skills': skills,
            'workHistory': [], # Placeholder for MVP
            'radius': 5
        }

class Job(db.Model):
    id = db.Column(db.String(36), primary_key=True)
    title = db.Column(db.String(100))
    description = db.Column(db.String(500))
    category = db.Column(db.String(50))
    min_amount = db.Column(db.Integer)
    max_amount = db.Column(db.Integer)
    location = db.Column(db.String(100))
    deliveryType = db.Column(db.String(20))
    urgency = db.Column(db.String(20))
    customerName = db.Column(db.String(100))
    customerRating = db.Column(db.Float)
    postedAt = db.Column(db.String(50))
    status = db.Column(db.String(20), default='open') 
    worker_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=True)
    # Store the creator's ID (mocking it mostly to '1' for demo if not provided)
    creator_id = db.Column(db.String(36), nullable=True) 

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'amount': {'min': self.min_amount, 'max': self.max_amount},
            'location': self.location,
            'deliveryType': self.deliveryType,
            'urgency': self.urgency,
            'customerName': self.customerName,
            'customerRating': self.customerRating,
            'postedAt': self.postedAt,
            'status': self.status,
        }

class JobApplication(db.Model):
    id = db.Column(db.String(36), primary_key=True)
    job_id = db.Column(db.String(36), db.ForeignKey('job.id'), nullable=False)
    worker_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='pending') # pending, accepted, rejected
    timestamp = db.Column(db.String(50))

    worker = db.relationship('User', backref='applications')
    job = db.relationship('Job', backref='applications')

    def to_dict(self):
        return {
            'id': self.id,
            'jobId': self.job_id,
            'workerId': self.worker_id,
            'status': self.status,
            'timestamp': self.timestamp,
            'workerName': self.worker.name,
            'workerRating': self.worker.rating,
            'jobTitle': self.job.title
        }


class Message(db.Model):
    id = db.Column(db.String(36), primary_key=True)
    job_id = db.Column(db.String(36), db.ForeignKey('job.id'), nullable=False)
    sender_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.String(1000))
    timestamp = db.Column(db.String(50))

    def to_dict(self):
        return {
            'id': self.id,
            'jobId': self.job_id,
            'senderId': self.sender_id,
            'content': self.content,
            'timestamp': self.timestamp
        }

class Notification(db.Model):
    id = db.Column(db.String(36), primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False)
    type = db.Column(db.String(50)) # request, accept, reject, info
    message = db.Column(db.String(500))
    timestamp = db.Column(db.String(50))
    related_id = db.Column(db.String(36), nullable=True) # e.g. job_id
    read = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'type': self.type,
            'message': self.message,
            'timestamp': self.timestamp,
            'relatedId': self.related_id,
            'read': self.read
        }

# Initialize Database
def init_db():
    with app.app_context():
        db.create_all()
        # Dummy data removed as per user request

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    # Support both Email/Pass and Phone/OTP
    email = data.get('email')
    phone = data.get('phone')
    
    user = None
    if email:
        user = User.query.filter_by(email=email).first()
    elif phone:
        user = User.query.filter_by(phone=phone).first()

    if user:
        return jsonify({'success': True, 'user': user.to_dict()})
    
    # User not found - create new one (Simulated Registration/Login for Demo)
    if email == 'priya@example.com':
         user = User(id='1', name='Priya Sharma', email='priya@example.com', phone='+91 98765 43210', address='Hyderabad, Telangana', aadhaarLast4='1234', gender='female', credits=2500, rating=4.8, reviewCount=47, isVerified=True, availability='9 AM - 6 PM', skills_str='["Stitching", "Tailoring", "Home Cooking"]')
    elif phone:
         # Create a demo user for this phone
         user = User(
            id=str(uuid.uuid4()),
            name='Mobile User',
            email=f'{phone}@mobile.com',
            phone=phone,
            address='Verified Address',
            aadhaarLast4='0000',
            gender='female',
            credits=50,
            rating=5.0,
            reviewCount=0,
            isVerified=True,
            skills_str="[]"
        )
    else:
        # Fallback
        user = User(id=str(uuid.uuid4()), name='Demo User', email=email or 'demo@example.com', credits=100, rating=5.0, isVerified=True, skills_str="[]")

    db.session.add(user)
    db.session.commit()
    return jsonify({'success': True, 'user': user.to_dict()})

@app.route('/api/send-otp', methods=['POST'])
def send_otp():
    data = request.json
    phone = data.get('phone')
    # In real app, send SMS via Twilio/Fast2SMS
    print(f"Sending OTP to {phone}: 123456") 
    return jsonify({'success': True, 'message': 'OTP Sent'})

@app.route('/api/verify-otp', methods=['POST'])
def verify_otp():
    data = request.json
    otp = data.get('otp')
    if otp == '123456': # Mock OTP
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'Invalid OTP'}), 400 

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    
    if User.query.filter_by(email=data.get('email')).first():
        return jsonify({'success': False, 'message': 'Email already registered'})

    new_user = User(
        id=str(uuid.uuid4()),
        name=data.get('name'),
        email=data.get('email'),
        phone=data.get('phone'),
        address=data.get('address'),
        aadhaarLast4=data.get('aadhaarLast4'),
        gender=data.get('gender'),
        credits=0,
        rating=0.0,
        reviewCount=0,
        isVerified=True,
        availability='Flexible',
        skills_str="[]"
    )
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({'success': True, 'user': new_user.to_dict()})

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    # Fetch both open and on_hold jobs so users can see the status
    jobs = Job.query.filter(Job.status.in_(['open', 'on_hold'])).all()
    # Also check if current user has applied? (Frontend handles this by fetching applications)
    return jsonify([job.to_dict() for job in jobs])

@app.route('/api/jobs/<job_id>/apply', methods=['POST'])
def apply_job(job_id):
    data = request.json
    print(f"Apply Job Request: {data}")
    worker_id = data.get('workerId')
    
    job = Job.query.get(job_id)
    if not job:
        return jsonify({'success': False, 'message': 'Job not found'}), 404
        
    if job.status != 'open':
        return jsonify({'success': False, 'message': 'Job no longer open'}), 400

    # Check existence
    existing = JobApplication.query.filter_by(job_id=job_id, worker_id=worker_id).first()
    if existing:
        return jsonify({'success': False, 'message': 'Already applied'}), 400

    # Ensure worker exists to prevent FK violation (Auto-heal ghost sessions)
    worker = User.query.get(worker_id)
    if not worker:
        # Create a placeholder user if this ID doesn't exist (e.g. from old session)
        worker = User(
            id=worker_id,
            name='Recovered User',
            email=f'recovered_{worker_id[:8]}@example.com',
            rating=5.0,
            reviewCount=0,
            isVerified=True,
            skills_str="[]"
        )
        db.session.add(worker)
        db.session.commit() # Commit user first

    job_application = JobApplication(
        id=str(uuid.uuid4()),
        job_id=job_id,
        worker_id=worker_id,
        status='pending',
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M")
    )
    db.session.add(job_application)
    
    # Notify Customer via Chat
    worker = User.query.get(worker_id)
    worker_name = worker.name if worker else "A Worker"
    msg = Message(
        id=str(uuid.uuid4()),
        job_id=job_id,
        sender_id=worker_id,
        content=f"EXT_SYSTEM: {worker_name} has requested to work on the task: {job.title}",
        timestamp=datetime.now().strftime("%I:%M %p")
    )
    db.session.add(msg)
    
    # Send Notification to Creator
    if job.creator_id:
        notif = Notification(
            id=str(uuid.uuid4()),
            user_id=job.creator_id,
            type='request',
            message=f"{worker_name} requested to work on '{job.title}'",
            timestamp=datetime.now().strftime("%Y-%m-%d %I:%M %p"),
            related_id=job_id
        )
        db.session.add(notif)
    
    # User Request: "if one worker request... make it hold"
    job.status = 'on_hold'
    db.session.commit()
    
    return jsonify({
        'success': True, 
        'message': 'Application sent. Job is now On Hold.',
        'job': job.to_dict(),
        'application': job_application.to_dict()
    })

@app.route('/api/jobs/<job_id>', methods=['GET'])
def get_job(job_id):
    job = Job.query.get(job_id)
    if not job:
        return jsonify({'success': False, 'message': 'Job not found'}), 404
    return jsonify({'success': True, 'job': job.to_dict()})

@app.route('/api/my-postings', methods=['POST'])
def get_my_postings():
    # In a real app we get user from token, here we accept userId in body for MVP simplicity
    user_id = request.json.get('userId')
    # For demo, match all jobs or filter by creator_id if we implemented it fully. 
    # Let's assume the Demo User (id=2) created the sample jobs for the sake of the workflow.
    # Update sample jobs to have creator_id='2' if not set.
    
    jobs = Job.query.filter((Job.creator_id == user_id) | (Job.creator_id == None)).all()
    
    result = []
    for job in jobs:
        j_dict = job.to_dict()
        # Get applications
        apps = JobApplication.query.filter_by(job_id=job.id).all()
        j_dict['applications'] = [a.to_dict() for a in apps]
        result.append(j_dict)
        
    return jsonify(result)

@app.route('/api/my-applications', methods=['POST'])
def get_my_applications():
    user_id = request.json.get('userId')
    apps = JobApplication.query.filter_by(worker_id=user_id).all()
    
    results = []
    for app in apps:
        job = Job.query.get(app.job_id)
        if job:
            job_data = job.to_dict()
            job_data['myApplicationStatus'] = app.status  # pending, accepted, rejected
            job_data['myApplicationId'] = app.id
            results.append(job_data)
            
    return jsonify(results)

@app.route('/api/applications/<app_id>/accept', methods=['POST'])
def accept_application(app_id):
    application = JobApplication.query.get(app_id)
    if not application:
        return 404
        
    # 2a. If Customer ACCEPTS: Set job_status = "LOCKED" (alias 'locked' or 'accepted')
    application.status = 'accepted'
    
    job = Job.query.get(application.job_id)
    job.status = 'locked' 
    job.worker_id = application.worker_id # Set approved_worker
    
    # Reject other applications (cleanup)
    others = JobApplication.query.filter(JobApplication.job_id == job.id, JobApplication.id != app_id).all()
    for o in others:
        o.status = 'rejected'

    # Notify Worker: "Your request has been approved."
    notif = Notification(
        id=str(uuid.uuid4()),
        user_id=application.worker_id,
        type='accept',
        message=f"Your request has been approved.",
        timestamp=datetime.now().strftime("%Y-%m-%d %I:%M %p"),
        related_id=job.id
    )
    db.session.add(notif)
        
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/applications/<app_id>/reject', methods=['POST'])
def reject_application(app_id):
    application = JobApplication.query.get(app_id)
    if not application:
        return 404
        
    application.status = 'rejected'
    
    # 2b. If Customer REJECTS: Set job_status = "OPEN"
    job = Job.query.get(application.job_id)
    # Reset to OPEN only if it was holding
    if job.status == 'on_hold' or job.status == 'hold':
        job.status = 'open'
        job.worker_id = None # Clear approved worker if any

    # Notify Worker: "Your request has been rejected."
    notif = Notification(
        id=str(uuid.uuid4()),
        user_id=application.worker_id,
        type='reject',
        message=f"Your request has been rejected.",
        timestamp=datetime.now().strftime("%Y-%m-%d %I:%M %p"),
        related_id=job.id
    )
    db.session.add(notif)

    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/jobs', methods=['POST'])
def create_job():
    data = request.json
    amount = data.get('amount', {})
    
    new_job = Job(
        id=str(uuid.uuid4()),
        title=data.get('title'),
        description=data.get('description'),
        category=data.get('category'),
        min_amount=int(amount.get('min', 0)),
        max_amount=int(amount.get('max', 0)),
        location=data.get('location', 'Online'),
        deliveryType=data.get('deliveryType'),
        urgency=data.get('urgency'),
        customerName=data.get('customerName'),
        customerRating=0.0,
        postedAt=datetime.now().strftime("%Y-%m-%d %I:%M %p"),
        status='open',
        creator_id=data.get('creatorId') # Store creator
    )
    db.session.add(new_job)
    db.session.commit()
    
    return jsonify({'success': True, 'job': new_job.to_dict()})

@app.route('/api/messages/<job_id>', methods=['GET'])
def get_messages(job_id):
    messages = Message.query.filter_by(job_id=job_id).order_by(Message.timestamp).all()
    return jsonify([m.to_dict() for m in messages])

@app.route('/api/jobs/<job_id>/complete', methods=['POST'])
def complete_job(job_id):
    data = request.json
    rating = data.get('rating')
    review = data.get('review')
    
    job = Job.query.get(job_id)
    if job:
        job.status = 'completed'
        job.rating = rating
        job.review = review
        
        # Update worker rating
        worker = User.query.get(job.worker_id)
        if worker:
            worker.rating = (worker.rating * worker.reviewCount + rating) / (worker.reviewCount + 1)
            worker.reviewCount += 1
            worker.credits += 500 # Reward
            
            # Notify Worker
            notif = Notification(
                id=str(uuid.uuid4()),
                user_id=worker.id,
                type='info',
                message=f"Job '{job.title}' completed! You received {rating} stars.",
                timestamp=datetime.now().strftime("%Y-%m-%d %I:%M %p"),
                related_id=job_id
            )
            db.session.add(notif)
            
        db.session.commit()
        return jsonify({'success': True})
    return jsonify({'success': False}), 404

@app.route('/api/notifications', methods=['GET'])
def get_notifications():
    user_id = request.args.get('userId')
    if not user_id:
        return jsonify([])
    
    notifs = Notification.query.filter_by(user_id=user_id).order_by(Notification.timestamp.desc()).all()
    return jsonify([{
        'id': n.id,
        'message': n.message,
        'type': n.type,
        'read': n.read,
        'timestamp': n.timestamp,
        'relatedId': n.related_id
    } for n in notifs])

@app.route('/api/notifications/<n_id>/read', methods=['POST'])
def mark_notification_read(n_id):
    notif = Notification.query.get(n_id)
    if notif:
        notif.read = True
        db.session.commit()
    return jsonify({'success': True})
@app.route('/api/jobs/<job_id>', methods=['DELETE'])
def delete_job(job_id):
    job = Job.query.get(job_id)
    if not job:
        return jsonify({'success': False}), 404
        
    # Cascade delete applications? or keep them?
    # For now simple delete
    JobApplication.query.filter_by(job_id=job_id).delete()
    db.session.delete(job)
    db.session.commit()
    return jsonify({'success': True})
    try:
        job = Job.query.get(job_id)
        if not job:
            return jsonify({'success': False, 'message': 'Job not found'}), 404
        
        # Delete associated data
        JobApplication.query.filter_by(job_id=job_id).delete()
        Message.query.filter_by(job_id=job_id).delete()
        
        db.session.delete(job)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/messages', methods=['POST'])
def send_message():
    data = request.json
    print(f"Message attempt: {data}")
    try:
        sender_id = data.get('senderId')
        # Auto-heal sender if missing
        if sender_id:
             sender = User.query.get(sender_id)
             if not sender:
                 sender = User(id=sender_id, name='Recovered Sender', email=f'sender_{sender_id[:6]}@example.com', credits=0, rating=0.0, reviewCount=0, isVerified=True, skills_str="[]")
                 db.session.add(sender)
                 db.session.commit()

        new_msg = Message(
            id=str(uuid.uuid4()),
            job_id=data.get('jobId'),
            sender_id=sender_id,
            content=data.get('content'),
            timestamp=datetime.now().strftime("%I:%M %p")
        )
        db.session.add(new_msg)
        db.session.commit()
        return jsonify({'success': True, 'message': new_msg.to_dict()})
    except Exception as e:
        print(f"Error sending message: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    if not os.path.exists('instance'):
        os.makedirs('instance')
    init_db()
    app.run(debug=True, port=5000)
