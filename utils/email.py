from flask_mail import Message

def send_email(mail, subject, recepient, body):
    msg = Message(
        subject,
        sender=mail.username,
        recipients=[recepient]
    )

    msg.html = body  
    mail.send(msg)