import os
from flask import Flask , render_template , request ,jsonify , redirect ,session
from dotenv import load_dotenv
from flask_mail import Mail , Message 
from werkzeug.security import check_password_hash , generate_password_hash
import random
import sqlite3
import datetime
from flask_session import Session
from functools import wraps

def get_db():
      conn = sqlite3.connect("users.db")
      conn.row_factory = sqlite3.Row
      return conn


app = Flask(__name__)

load_dotenv()

app.config['SECRET_KEY'] = os.getenv("SECRET_KEY", "dev-secret-key-12345")


# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)


Email = os.getenv("Email")
Passwd = os.getenv("passwd")

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.getenv("EMAIL")
app.config['MAIL_PASSWORD'] = os.getenv("PASSWD")

mail = Mail(app)

# Login required
def login_required(func):
     @wraps(func)
     def user(*args , **kwargs):
          id = session.get("user_id")
          if id is None:
               return redirect("/login")
          else:
               return func(*args , **kwargs)
     return user
     

@app.route("/login" , methods = ['POST' , 'GET'])
def login():
    session.clear()
    if request.method == 'POST':
        conn = get_db()
        cursor = conn.cursor()
        data = request.get_json()
        name = data.get("name")
        password = data.get("passwd")
        cursor.execute("SELECT id , password_hash FROM user_data WHERE username = ?" , (name,))
        gotpasswd = cursor.fetchone()

        if gotpasswd is None:
              return jsonify(status = "error" , message = "Username not found")
        elif check_password_hash (gotpasswd['password_hash']  , password):
              session["user_id"] = gotpasswd['id']
              session["username"] = name
              return jsonify(status = "ok")
        else:
              return jsonify(status = "error" , message = "Wrong password")

              
    else:
        return render_template("Login.html")


@app.route("/register" , methods=["POST" , "GET"])
def register():
    if request.method == 'POST':
        conn = get_db()
        cursor = conn.cursor()

        random_otp = random.randint(100000 , 999999)
        expiry_time = datetime.datetime.now() + datetime.timedelta(minutes=5)
        data = request.get_json()
        username = data.get("username")
        password1 = data.get("password1")
        password2 = data.get("password2")
        useremail = data.get("useremail")


        hash_password = generate_password_hash(password1)

        
        session['email'] =  useremail
        session['username'] = username
        session['password_hash'] = hash_password
        cursor.execute("DELETE FROM otp")
     

        cursor.execute("INSERT INTO otp(otp , otp_expiry  , email) VALUES (? , ? , ?)" , (random_otp , expiry_time  , useremail))


        conn.commit()
        conn.close()
        

        otp = Message("OTP" , 
                      sender= os.getenv("EMAIL") ,
                      recipients=[useremail])
        otp.body = f"Your OTP (Valid for 5 minutes) is {random_otp}"
        mail.send(otp)

        return jsonify(status = "ok")
    
    else:
          return render_template("Register.html")


@app.route("/verifyotp" , methods=["POST"])
def verify():
    conn = get_db()
    cursor = conn.cursor()
    otp = request.get_json()
    useremail = session.get('email')
    username = session.get('username')
    hash_passwd = session.get("password_hash")
    enteredotp = int(otp.get("otpinput"))
    cursor.execute("SELECT otp FROM otp WHERE email = ?",  (useremail,))
    object_random_otp = cursor.fetchone()

    if not object_random_otp:
         conn.close()
         return jsonify(status = "error" , message = "OTP not found.")


    random_otp  = (object_random_otp['otp'])
    cursor.execute("SELECT otp_expiry FROM otp WHERE email = ?", (useremail,))
    object_expiry_time = cursor.fetchone()
    str_expiry_time = object_expiry_time['otp_expiry']
    expiry_time = datetime.datetime.fromisoformat(str_expiry_time)

    if datetime.datetime.now() > expiry_time :
         conn.close()
         return jsonify (status = "error" , message = "Otp expired , request a new otp.")


    if (enteredotp == random_otp):
            cursor.execute("INSERT INTO user_data (username , password_hash , email , is_verified) VALUES (? , ? , ? ,? )", (username , hash_passwd , useremail , True))

            cursor.execute("DELETE FROM otp WHERE email = ?", (useremail,))

            session.clear()
            conn.commit()
            conn.close()
    
            return jsonify(status = "ok" , message = "Registered successfully")
    else:
         conn.close()
         return jsonify(status = "error" , message = "Incorrect otp")
    


@app.route("/forget" , methods = ['POST' , 'GET'])
def forget():
     if request.method == 'POST':
          conn = get_db()
          cursor = conn.cursor()
          data_sent = request.get_json()
          email = data_sent.get('enteredemail')
          session['useremail'] = email
          cursor.execute("SELECT username FROM user_data WHERE email = ?" , (email,)) 
          object_existing_users = cursor.fetchone()
          if object_existing_users is None:
               return jsonify(status = "error" , message = "User not found")
          existing_users = object_existing_users['username']
          session['username'] = existing_users
          if existing_users is None:
               return jsonify(status = "error" , message = "User not found")
          else:
            random_otp = random.randint(100000 , 999999)
            expiry_time = datetime.datetime.now() + datetime.timedelta(minutes=5)
            sent_otp = Message("Otp" ,
                                sender= os.getenv("EMAIL") ,
                                recipients= [email])
            sent_otp.body = f"Your otp (valid for 5 minutes is : {random_otp})"
            mail.send(sent_otp)
            cursor.execute ("DELETE FROM otp WHERE email = ?", (email,))
            cursor.execute("INSERT INTO otp(otp , otp_expiry  , email) VALUES (? , ? , ?)" , (random_otp , expiry_time  , email))
            conn.commit()
            conn.close()
            return jsonify(status = "ok")
     else:
          return render_template("forget.html")

@app.route("/checkotp" , methods = ['POST'])
def checkotp():
     conn = get_db()
     cursor =conn.cursor()
     data = request.get_json()
     entered_otp = int(data.get('enteredotp'))
     useremail = session.get('useremail')

     if not useremail:  
        conn.close()
        return jsonify(status="error", message="Invalid session - no email found")

     print(f"DEBUG /checkotp: Session email: '{repr(useremail)}'")  # repr shows spaces/escapes
     cursor.execute("SELECT otp FROM otp WHERE email = ?" , (useremail ,))
     object_sent_otp = cursor.fetchone()
     if object_sent_otp is None :
          conn.close()
          return jsonify(status="error", message="No OTP found for this email")
     
     sent_otp = object_sent_otp['otp']
     
     cursor.execute("SELECT otp_expiry FROM otp WHERE email = ?" , (useremail ,))
     object_expiry_time = cursor.fetchone()
     str_expiry_time = object_expiry_time['otp_expiry']
     expiry_time = datetime.datetime.fromisoformat(str_expiry_time)
     if (sent_otp != entered_otp):
          return jsonify(status = "error"  , message = "Otp didn't match")
     elif (datetime.datetime.now() > expiry_time):
          cursor.execute("DELETE FROM otp WHERE email = ?", (useremail,))
          conn.commit()
          conn.close()
          return jsonify(status = "error" , message = "Otp expired")
     else:
          username = session.get('username')
          session['user_name'] = username
          cursor.execute("DELETE FROM otp WHERE email = ?", (useremail,))
          conn.commit()
          conn.close()
          return jsonify(status="ok", message="OTP verified!")
     
     
@app.route("/newpasswd" , methods = ['POST' , 'GET'])
def newpasswd():
     username = session.get('username')
     if request.method == 'POST':
          conn = get_db()
          cursor = conn.cursor()
          data = request.get_json()
          newpasswd = data.get('selected_passwd')
          hash_new_password = generate_password_hash(newpasswd)
          useremail = session.get('useremail')
          if not useremail:
               conn.close()
               return jsonify(status="error", message="Invalid session")
          cursor.execute("UPDATE user_data SET password_hash = ? WHERE email = ?" , (hash_new_password , useremail))
          conn.commit()
          conn.close()
          session.pop('useremail', None)
          session.pop('username', None)
          session.pop('user_name', None)
          return jsonify(status="ok", message="Password updated successfully")
     
     else:
          if not username:
               return redirect("/login")
          
          return render_template("resetpasswd.html" , name = username)


    # return render_template("Register.html")




@app.route("/" , methods = ['POST' , 'GET'])
@login_required
def homepage():
     if request.method == 'POST':

          data = request.get_json()
          temp_str = data.get('temp')
          humidity_str = data.get('humidity')
          condition = data.get('condition')
          crop = data.get('crop')
          irrigation_date = data.get('day_gap')
          last_irrigation = float(irrigation_date)

          temp = float(temp_str)
          humidity = float(humidity_str)

          temp_low = 0
          temp_high = 0

          humidity_max = 0
          humidity_min = 0

          temp_score = 0
          humidity_score = 0

          last_irrigation = irrigation_date
          recommended_irrigation = 0

          def temp_points():
               if temp <= temp_low:
                    temp_score = 0
               elif temp > temp_high:
                    temp_score = 1
               else:
                    temp_score = 0.4
               return temp_score

          def humidity_points():
               if humidity >= humidity_max:
                    humidity_score = 0
               elif humidity < humidity_min:
                    humidity_score = 1
               else:
                    humidity_score = 0.5
               return humidity_score

          def get_weather_score(temp_sco , humidity_sco):
               wea_score = (0.6 * temp_sco) + (0.4 * humidity_sco)
               return wea_score
          
          def get_time_score():
               if recommended_irrigation == 0:
                    return 0
               tm_score = (last_irrigation / recommended_irrigation)
               return tm_score
          
          def final_score(weather_score , time_score):
               finl_score = (0.6  * weather_score) + (0.4 * time_score)
               return finl_score
          
          def decision(final_score):
               if final_score >= 0.75 :
                    return jsonify(status = "ok" , response = "Heavy irrigation required (apply 50 mm)")
               elif final_score >= 0.50 and final_score < 0.75 :
                    return jsonify(status = "ok" , response = "Moderate irrigation required (apply 30 mm)")
               else:
                    return jsonify(status = "ok" , response = "Light irrigation or Skip (apply 15 mm or 0 mm)")

          if (not temp or not humidity or not crop):
               return jsonify(status = "error" , message = "Didn't get all required information")
          else:
               if crop == 'Wheat':
                    temp_low = 15
                    temp_high = 30
                    humidity_max = 70
                    humidity_min = 50
                    recommended_irrigation = 7
                    

                    T_points = temp_points()
                    H_points = humidity_points()
                    
                    Time_score = get_time_score()
                    W_score = get_weather_score(T_points , H_points)

                    F_score = final_score(W_score , Time_score)

                    return decision(F_score)
               
               elif crop == 'Rice':
                    temp_low = 28
                    temp_high = 35
                    humidity_max = 60
                    humidity_min = 40
                    recommended_irrigation = 2
                    

                    T_points = temp_points()
                    H_points = humidity_points()
                    
                    Time_score = get_time_score()
                    W_score = get_weather_score(T_points , H_points)

                    F_score = final_score(W_score , Time_score)

                    return decision(F_score)
               
               elif crop == 'cotton':
                    temp_low = 20
                    temp_high = 35
                    humidity_max = 70
                    humidity_min = 50
                    recommended_irrigation = 7
                    

                    T_points = temp_points()
                    H_points = humidity_points()
                    
                    Time_score = get_time_score()
                    W_score = get_weather_score(T_points , H_points)

                    F_score = final_score(W_score , Time_score)

                    return decision(F_score)
 

     else:
          return render_template("homepage.html")
     



@app.route("/graph" , methods = ['POST'])
def charts():
     coords = request.get_json()
     lat = coords.get('lat')
     lon = coords.get('lon')
     session['lat'] = lat
     session['lon'] = lon
     return jsonify(status = "ok")

@app.route("/Show_graph" , methods = ['POST' , 'GET'])
@login_required
def show_graph():
     lat = session.get('lat')
     lon = session.get('lon')
     return render_template("graphs.html" , lat = lat , lon = lon)

 


@app.route("/logout" , methods = ['POST' , 'GET'])
@login_required
def logout():
     session.clear()
     return redirect("/")


if __name__ == '__main__':
    app.run(debug=True)