from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import pytz
from sqlalchemy import select, desc

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///taskflow.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your_secret_key'
db = SQLAlchemy(app)

# Timezone for Pakistan
pk_tz = pytz.timezone('Asia/Karachi')

# Jinja filter for formatting datetime
@app.template_filter('fmt')
def datetime_format(value, format='%Y-%m-%d %H:%M:%S'):
    return value.strftime(format)

class Task(db.Model):
    sno = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    desc = db.Column(db.String(500), nullable=False)
    date_created = db.Column(db.DateTime, default=lambda: datetime.now(pk_tz))

    def __repr__(self) -> str:
        return f"Task({self.sno}, '{self.title}')"

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        title = request.form.get('title')
        task_desc = request.form.get('desc')

        if not title:
            flash('Task title cannot be empty!', 'warning')
            return redirect(url_for('index'))

        task = Task(title=title, desc=task_desc)
        db.session.add(task)
        db.session.commit()
        flash('Task added successfully!', 'success')
        
        return redirect(url_for('index'))

    stmt = select(Task).order_by(desc(Task.date_created))
    allTasks = db.session.execute(stmt).scalars().all()

    return render_template('index.html', allTasks=allTasks)

@app.route('/update/<int:sno>', methods=['GET', 'POST'])
def update(sno):
    task = db.get_or_404(Task, sno)
    
    if request.method == 'POST':
        task.title = request.form['title']
        task_desc = request.form['desc']
        task.desc = task_desc
        
        db.session.commit()
        flash(f"Task '{task.title}' updated successfully!", 'info')
        return redirect(url_for('index'))
    
    return render_template('update.html', task=task)

@app.route('/delete/<int:sno>')
def delete(sno):
    task = db.get_or_404(Task, sno)
    db.session.delete(task)
    db.session.commit()
    flash(f"Task '{task.title}' deleted.", 'danger')
    return redirect(url_for('index'))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        
    app.run(debug=True, port=8000)
