from datetime import datetime
import os
import sys
from flask import Flask, abort, flash, render_template, redirect, request, send_file
from flask_login import current_user, login_user, logout_user, login_required, LoginManager
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.models import db, Admin, Article, ContactFormSubmission, EmailFormSubmission

load_dotenv('.env')

app = Flask(__name__)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Проверка окружения для Vercel
if os.environ.get('VERCEL_REGION'):
    # Используем SQLite для Vercel
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vercel.db'
else:
    # Локальная база данных PostgreSQL
    app.config['SQLALCHEMY_DATABASE_URI'] = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@{os.getenv('DB_HOST')}/{os.getenv('DB_NAME')}"

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default-secret-key')

UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')

db.init_app(app)

login_manager = LoginManager(app)
bcrypt = Bcrypt(app)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Admin, user_id)

@app.route('/')
@app.route('/index')
@app.route('/index.html')
def index():
    return render_template('index.html')

@app.route('/about')
@app.route('/about.html')
def about():
    return render_template('about.html')

@app.route('/contact')
@app.route('/contact.html')
def contact():
    return render_template('contact.html')

@app.route('/deals')
@app.route('/deals.html')
@app.route('/services.html')
@app.route('/services')
def deals():
    return render_template('deals.html')

@app.route('/blog')
@app.route('/blog.html')
def blog():
    articles = Article.query.all()
    return render_template('blog.html', articles=articles)

@app.route('/blog-details')
@app.route('/blog-details.html')
def blog_details():
    id = request.args.get('id')
    article = Article.query.get(id)
    return render_template('blog-details.html', article=article)

@app.route('/az')
@app.route('/index_az')
@app.route('/index_az.html')
def index_az():
    return render_template('index_az.html')

@app.route('/about_az')
@app.route('/about_az.html')
def about_az():
    return render_template('about_az.html')

@app.route('/contact_az')
@app.route('/contact_az.html')
def contact_az():
    return render_template('contact_az.html')

@app.route('/deals_az')
@app.route('/deals_az.html')
def deals_az():
    return render_template('deals_az.html')

@app.route('/blog_az')
@app.route('/blog_az.html')
def blog_az():
    articles = Article.query.all()
    return render_template('blog_az.html', articles=articles)

@app.route('/blog-details_az')
@app.route('/blog-details_az.html')
def blog_details_az():
    id = request.args.get('id')
    article = Article.query.get(id)
    return render_template('blog-details_az.html', article=article)


@app.post('/form/submit/email')
def submit_form_email():
    email = request.form['email']
    if email is None:
        return abort(400)
    submission = EmailFormSubmission(email=email)
    db.session.add(submission)
    db.session.commit()
    return redirect('/')

@app.post('/form/submit/contact')
def submit_form_contact():
    name = request.form['name']
    email = request.form['email']
    phone = request.form['phone']
    subject = request.form['subject']
    message = request.form['message']
    if name is None or email is None or phone is None or subject is None or message is None:
        return abort(400)
    submission = ContactFormSubmission(name=name, email=email, phone=phone, subject=subject, message=message)
    db.session.add(submission)
    db.session.commit()
    return redirect('/')

@app.get('/admin')
def admin():
    if not current_user.is_authenticated:
        return render_template('admin/login.html')
    return render_template('admin/admin.html')

@app.post('/admin')
def admin_post():
    if Admin.query.count() == 0:
        admin = Admin(username=os.getenv('ADMIN_LOGIN'),
                      password=bcrypt.generate_password_hash(os.getenv('ADMIN_PASS')).decode('utf-8'))
        db.session.add(admin)
        db.session.commit()
    username = request.form['username']
    password = request.form['password']
    admin = Admin.query.filter_by(username=username).first()
    if admin is None or not bcrypt.check_password_hash(admin.password, password):
        flash('Invalid username or password')
        return redirect('/admin')
    login_user(admin)
    return redirect('/admin')

@app.get('/admin/form/submissions')
@login_required
def form_submissions():
    emailSubmissions = EmailFormSubmission.query.all()
    contactSubmissions = ContactFormSubmission.query.all()

    return render_template('admin/submissions.html', emailSubmissions=emailSubmissions, contactSubmissions=contactSubmissions)

@app.post('/admin/form/email/clear/all')
@login_required
def clear_all_email_submissions():
    EmailFormSubmission.query.delete()
    db.session.commit()
    return redirect('/admin/form/submissions')

@app.post('/admin/form/contact/clear/all')
@login_required
def clear_all_contact_submissions():
    ContactFormSubmission.query.delete()
    db.session.commit()
    return redirect('/admin/form/submissions')

@app.post('/admin/form/email/clear/<int:id>')
@login_required
def clear_email_submissions(id):
    submission = EmailFormSubmission.query.get(id)
    db.session.delete(submission)
    db.session.commit()
    return redirect('/admin/form/submissions')

@app.post('/admin/form/contact/clear/<int:id>')
@login_required
def clear_contact_submissions(id):
    submission = ContactFormSubmission.query.get(id)
    db.session.delete(submission)
    db.session.commit()
    return redirect('/admin/form/submissions')

@app.get('/admin/blog')
@login_required
def admin_blog():
    articles = Article.query.all()
    return render_template('admin/blog.html', articles=articles)

@app.post('/admin/blog/create')
@login_required
def admin_blog_post():
    image = request.files['image']
    title = request.form['title']
    content = request.form['content']
    title_az = request.form['title_az']
    content_az = request.form['content_az']
    date = datetime.now().strftime('%Y-%m-%d')

    filename = secure_filename(image.filename)
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    image.save(os.path.join(UPLOAD_FOLDER, filename))

    article = Article(title=title, content=content, img_url=filename, date=date, title_az=title_az, content_az=content_az)
    db.session.add(article)
    db.session.commit()
    return redirect('/admin/blog')

@app.post('/admin/blog/delete/<int:id>')
@login_required
def admin_blog_delete(id):
    article = Article.query.get(id)
    os.remove(os.path.join(UPLOAD_FOLDER, article.img_url))
    db.session.delete(article)
    db.session.commit()
    return redirect('/admin/blog')

@app.post('/admin/blog/update/<int:id>')
@login_required
def admin_blog_put(id):
    article = Article.query.get(id)
    article.title = request.form['title']
    article.content = request.form['content']
    article.title_az = request.form['title_az']
    article.content_az = request.form['content_az']
    if 'image' in request.files:
        image = request.files['image']
        filename = secure_filename(image.filename)
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        image.save(os.path.join(UPLOAD_FOLDER, filename))
        article.img_url = filename
    db.session.commit()
    return redirect('/admin/blog')

@app.get('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    return redirect('/')

@app.get('/admin/uploads/<path:filename>')
def uploads(filename):
    return send_file(os.path.join(UPLOAD_FOLDER, filename))

@app.route("/robots.txt")
def robots():
    return os.path.join(app.root_path, "static", "robots.txt")

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(debug=True)
