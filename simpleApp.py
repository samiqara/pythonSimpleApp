from flask import Flask, redirect, url_for, render_template, request, jsonify, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.sqlite3'

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    active = db.Column(db.Boolean, default=True)

def checkNameAndEmail(data_name, data_email):
    if not data_name or not data_email:
        flash("Please fill in all fields!", "warning")
        return False

    if User.query.filter_by(email=data_email).first():
        flash("Email already exists!", "danger")
        return False

    return True

@app.route("/add_user", methods=['POST'])
def add_user(): 
        data_name = request.form.get("name")
        data_email = request.form.get("email")  

        if not checkNameAndEmail(data_name, data_email):
            return redirect(url_for("home"))

        data_name = data_name.strip()
        data_email = data_email.strip() 
        new_user = User(name=data_name, email=data_email, active=True)
        db.session.add(new_user)
        db.session.commit()
        flash(f"Account created succesfully, {data_name}!", "info")
        
        return redirect(url_for("home"))

@app.route("/delete_user", methods=['POST'])
def delete_user():
    user_id = request.form.get("user_id")
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash(f"Account deleted succesfully!", "info")
    return redirect(url_for("home"))

@app.route("/update_user", methods=["GET", "POST"])
def update_user():
    if request.method == "GET":
        user_id =  request.args.get("user_id")  
        user = User.query.get_or_404(user_id)  
        return render_template("update.html", user=user)
    
    user_id = request.form.get("user_id")
    data_name = request.form.get("name")   
    data_email = request.form.get("email")
    data_name = data_name.strip()
    data_email = data_email.strip() 

    if not data_name or not data_email:
        flash("Please fill in all fields!", "info")
        return redirect(url_for("update_user", user_id=user_id))

    user = User.query.get_or_404(user_id)
    existing_user = User.query.filter(
        User.email == data_email,
        User.id != user.id
    ).first()
    if existing_user:
        flash("Email already exists!", "info")
        return redirect(url_for("update_user", user_id=user_id))
        
    user.name = data_name
    user.email = data_email
    db.session.commit()
    return redirect(url_for("home"))

    users = User.query.all()
    users_list = [{"id": user.id, "name": user.name, "email": user.email, "active": user.active} for user in users]
    return jsonify(users_list)

@app.route("/", methods=['GET'])
def home():
    searchedUser = request.args.get('search', '').strip()

    if searchedUser:
        users = User.query.filter(
            (User.name.ilike(f"%{searchedUser}%")) | (User.email.ilike(f"%{searchedUser}%"))).all()
        users_list = [
            {"id": user.id, "name": user.name, "email": user.email, "active": user.active}
            for user in users
        ]
    else:
        users = User.query.all()
         
    users_list = [{"id": user.id, "name": user.name, "email": user.email, "active": user.active} for user in users]
    return render_template("index.html" , users =  users_list, searched=searchedUser)

@app.route("/admin")
def admin(): 
        return redirect(url_for("home"))

if __name__ == "__main__":
      app.secret_key = 'super secret key'
      with app.app_context():
        db.create_all()   
      app.run(debug=True)