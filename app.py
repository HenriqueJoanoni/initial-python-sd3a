# IMPORTS TO MAKE THIS APP WORK
import os

from flask import Flask, render_template, request, redirect
from flask_mysqldb import MySQL
from dotenv import load_dotenv, find_dotenv

#The line below creates an instance of the Flask application.
# It initializes the main web application object, allowing you to define routes, configure the app, and run the server.
# The `__name__` parameter helps Flask locate resources and templates relative to the current file.
app = Flask(__name__)

# Load environment variables from .env file
_ = load_dotenv(find_dotenv())

# Create a constant for the sports (we're not using them anymore, now it's all on db).
SPORTS = ['karate', 'football', 'basketball']
REGISTRANTS = {}

# Retrieve environment variables from .env file
app.config['MYSQL_HOST'] = os.environ.get('MYSQL_HOST')
app.config['MYSQL_USER'] = os.environ.get('MYSQL_USER')
app.config['MYSQL_PASSWORD'] = os.environ.get('MYSQL_PASSWORD')
app.config['MYSQL_DB'] = os.environ.get('MYSQL_DB')

# Initialize MySQL
mysql = MySQL(app)

@app.route('/') # Define the route for your method (in this case your index method)
def index():
    return render_template('index.html', sports=SPORTS)

@app.route('/register', methods=['POST']) # Define the route for your method and declare it as POST (http methods: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods)
def register():
    name = request.form.get("name")
    if not name:
        return render_template('error.html', message="Missing name")
    sport = request.form.get("sport")
    if not sport:
        return render_template('error.html', message="Sport required")
    if sport not in SPORTS:
        return render_template('error.html', message="Invalid sport")
    # Insert into database
    # The lines below are basically instantiating your database connection (in Python called cursor), executing the query, committing the changes and closing the connection.
    cursor = mysql.connection.cursor()
    cursor.execute("INSERT INTO registrant (name, sport) VALUES (%s, %s)", (name, sport))
    mysql.connection.commit()
    cursor.close()
    return redirect("/registrants-list") # Redirect your page to the list of registrants (here I'm not using a template, I'm calling my route directly, to redirect my page to the list of registrants)

@app.route('/deregister', methods=['POST'])
def deregister():
    id = request.form.get("id")
    if id:
        cursor = mysql.connection.cursor()
        cursor.execute("DELETE FROM registrant WHERE registrant_id=%s", (id,))
        mysql.connection.commit()
        cursor.close()
    return redirect("/registrants-list")

@app.route('/registrants-list')
def registrants_list():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM registrant")
    rv = cursor.fetchall()
    cursor.close()
    return render_template('registrants.html', registrants=rv) # Here I'm rendering the template and populating it with the data from the database
    # In this case 'registrants' is the name of the variable in the template. I'm passing rv, which is the result of the query, as the value of this variable.'
