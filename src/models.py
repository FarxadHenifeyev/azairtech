from sqlalchemy import Column, Integer, String, DateTime
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Admin(db.Model, UserMixin):
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    password = Column(String(120), nullable=False)

    def __repr__(self):
        return '<Admin %r>' % self.username

class Article(db.Model):
    id = Column(Integer, primary_key=True)
    title = Column(String(80), nullable=False)
    content = Column(String(120), nullable=False)
    title_az = Column(String(80), nullable=False)
    content_az = Column(String(120), nullable=False)
    date = Column(DateTime, nullable=False, server_default=db.func.now())
    img_url = Column(String(120),nullable=False)

class EmailFormSubmission(db.Model):
    id = Column(Integer, primary_key=True)
    email = Column(String(80), nullable=False)

class ContactFormSubmission(db.Model):
    id = Column(Integer, primary_key=True)
    name = Column(String(80), nullable=False)
    email = Column(String(80), nullable=False)
    phone = Column(String(80), nullable=False)
    subject = Column(String(80), nullable=False)
    message = Column(String(120), nullable=False)
