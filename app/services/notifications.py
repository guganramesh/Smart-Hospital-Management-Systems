from flask_mail import Message
from app.extensions import db, mail
from app.models.notification import Notification


class NotificationService:
    @staticmethod
    def create(user_id, title, message, channel="in_app", send_email=False, email=None):
        notification = Notification(user_id=user_id, title=title, message=message, channel=channel)
        db.session.add(notification)
        db.session.commit()
        if send_email and email:
            mail.send(Message(subject=title, recipients=[email], body=message))
        return notification
