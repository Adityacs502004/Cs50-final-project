# Project title : Smart crops irrigation system

# Video url : https://youtu.be/fnKKzuZIU18

# Description #

In my cs50 final project , i made smart irrigation system that can help farmer/user to know much much water to irrigate based on their location , crops and last irrigate date and also the user gets to see past 2 days and upcoming 2 days forecast of temp. and humidity in bar graph.

# Full description #

1. Register page

For the the user can enter their username , email and choose their password . Then the user get an otp in their email , which is valid for 5 minutes only after that it expires. Once the user click get otp , a pop-up will show up where user can enter the otp. After successful otp verification , user will be redirected to login page.

2. Login page

Here user can login through their username and password. Once logged in successfully the user will be redirected to homepage.

3. Forget password

If in case the user forget their username or login password , then by entering their email-id the user again gets and otp for verification , upon successful verification the user get their username show up and a field to choose new password.

4. Homepage

The homepage contains a input box, where user can enter their location , crop selection dropdown box and a calendar where user can select last irrigation date. When user click submit button ,  then a card will pop up giving user that location temp. , humidity and weather condition. Below the card the user will get the irrigation recommendation.

Their is also a open graph button in the homepage , where user can click if the user has given a valid location. Once clicked it will take the user to another page where user get to see temp. and humidity bar graph of previous 2 days , today and upcoming 2 days.

This project uses two api OpenWeatherMap API and Open-meteo API , the search box of location and temp. , humidity and weather condition on homepgae data get through OpenWeatherMap API including location suggestion on location input .
The temp. and humidity data on graph get through Open-meteo API, the open-meteo api does have previous and upcoming days temp. and humidity , but for humidity it gives data in hourly format , so i have taken average of hourly humidity for a day and that's how avg. humidity for the day is calculated.

The homepage also contain logout button.

5. Logout

Once the user click logout button , it will clear session cookie and redirect the user to login page.

# Technologies Used #

- Python (Flask)
- HTML, CSS, JavaScript, Bootstrap
- SQLite
- OpenWeatherMap API
- Open-meteo API

# Libraries used #

Flask
requests
Flask-Session
python-dotenv
os
flask_mail
werkzeug.security
random
datetime
From flask_session import Session
wraps

# Files #

1. app.py — main Flask application :
contains route for (login , register , verifyotp , forget , checkotp , newpasswd , /(homepage) , graph , Show_graph , logout)


2. templates/ — HTML templates :
Contains html file (forget.html , graphs.html , homepage.html , layout.html , login.html , register.html , resetpasswd.html , and verfiy.html)
- static/ — CSS, JS, images:
COntains images and css file

3. database.db — stores user and irrigation data:
Contains two tables user_data which contains (id , username , password_has , email , is_verified) and table otp which has(otp , otp_expiry , datetime and email)

4. .env — contains your API key (not uploaded)

# Conclusion #

This project represents my journey through CS50, combining programming, problem-solving, and creativity into a single application that can make a real-world impact.

It was not just a coding project — it taught me how to think critically, debug effectively, and design systems that are useful to others.

Thank you cs50 and David j. malan.


Note :-

The amount of irrigate also depend on many factors like soil type , humus content in soil ,etc but those can only be taken on field . So i excluded that things.