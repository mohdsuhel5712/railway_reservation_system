# this is all about the backend for my mini projecct  
from flask import Flask , render_template,redirect,session,url_for,request  
import mysql.connector
import random

app = Flask(__name__)
app.secret_key = 'railway_secret_key'

# mysql connector 
db = mysql.connector.connect(
    host = 'localhost',
    user = 'root',
    password = 'Mdsuhail@123',
    database = 'railway_db',
    port=3306
)

cursor = db.cursor(dictionary=True)

# home

@app.route('/')
def home():
    return render_template('register.html')


# __registration__
@app.route('/registor',methods=['GET','POST'])
def registor():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO users (name,email,password) VALUES(%s,%s,%s)",(name,email,password)
        )
        db.commit()
        return render_template('login.html')
    return render_template('register.html')

# login
from flask import request, render_template, redirect, url_for, session, flash

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # safely get form data
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            flash("Email and password are required", "danger")
            return redirect(url_for('login'))

        # use dictionary cursor
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM users WHERE email = %s AND password = %s",
            (email, password)
        )
        user = cursor.fetchone()

        if user:
            # use dictionary keys, NOT numeric indexes
            session['user_id'] = user['id']
            session['name'] = user['name']
            return render_template('index.html')  # redirect to index.html

        flash("Invalid email or password", "danger")
        return redirect(url_for('login'))

    return render_template('login.html')

# book ticket 
@app.route('/book', methods=['GET', 'POST'])
def book():
    try:
        if request.method == 'POST':
            train_no = int(request.form['train_no'])
            journey_date = request.form['date']
            seats = int(request.form['seats'])

            user_id = session.get('user_id')
            if not user_id:
                return redirect('/login')

            cursor = db.cursor()
            cursor.execute(
                'SELECT * FROM trains WHERE train_no=%s',
                (train_no,)
            )
            train = cursor.fetchone()

            if not train:
                return "Train not found"

            if train[6] < seats:
                return "Not enough seats"

            pnr = random.randint(1000000000, 9999999999)

            cursor.execute(
                'INSERT INTO bookings (pnr,user_id,train_no,journey_date,seats_booked,status) '
                'VALUES (%s,%s,%s,%s,%s,%s)',
                (pnr, user_id, train_no, journey_date, seats, 'CONFIRM')
            )

            cursor.execute(
                'UPDATE trains SET seats = seats - %s WHERE train_no = %s',
                (seats, train_no)
            )

            db.commit()
            return f"✅ Ticket booked. PNR: {pnr}"

        return render_template('book_ticket.html')

    except Exception as e:
        return f"🔥 Server Error: {str(e)} "



# PNR STATUS
@app.route('/pnr', methods=['GET', 'POST'])
def pnr():
    result = None

    if request.method == 'POST':
        pnr = request.form['pnr']

        cursor = db.cursor()
        cursor.execute(
            'SELECT status, train_no FROM bookings WHERE pnr=%s',
            (pnr,)
        )
        result = cursor.fetchone()

    return render_template('pnr_status.html', result=result)


# train schedule 
@app.route('/schedule')
def schedule():
    
    cursor = db.cursor(dictionary=True)
    
    cursor.execute('SELECT * FROM  trains')
    
    trains = cursor.fetchall()
    return render_template('schedule.html',trains= trains)


# seat available 
@app.route('/seats',methods=['GET','POST'])
def seats():
    seat = None
    if request.method == 'POST':
        train_no = int(request.form['train_no'])
        
        cursor = db.cursor()
        cursor.execute('SELECT seats FROM trains WHERE train_no=%s',(train_no,))
        result =  cursor.fetchone()
        if result:
            seat = result[0]
        
        return render_template('seats.html',seat = seat)
    return render_template('seats.html')

# ---------------- FARE ENQUIRY ----------------
@app.route("/fare", methods=["GET", "POST"])
def fare_enquiry():
    fare = None
    if request.method == "POST":
        train_no = int(request.form["train_no"])
        
        cursor = db.cursor()
        
        cursor.execute("SELECT fare FROM trains WHERE train_no=%s", (train_no,))
        result = cursor.fetchone()
        if result:
            fare = result[0]
        return render_template("fare.html",fare = fare)
    return render_template("fare.html")


# ---------------- CANCEL TICKET ----------------
@app.route("/cancel", methods=["GET", "POST"])
def cancel_ticket():
    if request.method == "POST":
        pnr = request.form["pnr"]

        cursor = db.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM bookings WHERE pnr=%s", (pnr,))
        booking = cursor.fetchone()

        if booking:
            cursor.execute(
                "UPDATE trains SET seats = seats + %s WHERE train_no=%s",
                (booking["seats_booked"], booking["train_no"])
            )
            cursor.execute("DELETE FROM bookings WHERE pnr=%s", (pnr,))
            db.commit()
            return "Ticket Cancelled Successfully"
    return render_template("cancel.html")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))
            
if __name__ == '__main__':
    app.run(debug=True)
        
    
    