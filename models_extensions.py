"""
Extended Models for Activity Logging and Audit Trail
"""
from models import db
from datetime import datetime

class ActivityLog(db.Model):
    """Track all user actions for audit trail"""
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    user_name = db.Column(db.String(150))  # Cache name for deleted users
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=True)
    action_type = db.Column(db.String(50), nullable=False)  # create, update, delete, approve, reject, etc.
    entity_type = db.Column(db.String(50), nullable=False)  # customer, application, invoice, etc.
    entity_id = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    old_value = db.Column(db.Text)  # JSON of old values
    new_value = db.Column(db.Text)  # JSON of new values
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = db.relationship('User', foreign_keys=[user_id], backref='activity_logs', lazy=True)
    
    def __repr__(self):
        return f'<ActivityLog {self.user_name} {self.action_type} {self.entity_type}>'


class SystemNotification(db.Model):
    """System-wide notifications for users"""
    __tablename__ = 'system_notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(30), default='info')  # info, warning, success, error
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    read_at = db.Column(db.DateTime)
    
    # Relationships
    user = db.relationship('User', foreign_keys=[user_id], backref='notifications', lazy=True)
