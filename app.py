from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
import pickle
import numpy as np

app = Flask(__name__)
# Secret key for session management
app.secret_key = 'super_secret_purple_wine_key'

# MySQL Configuration
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '', # Default XAMPP/WAMP or unconfigured local MySQL
    # We will create and use `wine_app_db`
}

def init_db():
    try:
        # Connect without database to create it
        conn = mysql.connector.connect(host=db_config['host'], user=db_config['user'], password=db_config['password'])
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS wine_app_db")
        conn.commit()
        cursor.close()
        conn.close()

        # Connect to the database to create tables
        db_config['database'] = 'wine_app_db'
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        # Users table (though we hardcode admin/admin123 per requirements, we can create it anyway or just rely on hardcode)
        # We will create a predictions table as required
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                fixed_acidity FLOAT,
                volatile_acidity FLOAT,
                citric_acid FLOAT,
                residual_sugar FLOAT,
                chlorides FLOAT,
                free_sulfur_dioxide FLOAT,
                total_sulfur_dioxide FLOAT,
                density FLOAT,
                pH FLOAT,
                sulphates FLOAT,
                alcohol FLOAT,
                predicted_quality VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
        print("Database initialized successfully!")
    except Exception as e:
        print("Database initialization error:", e)

# Initialize the db on startup
init_db()
db_config['database'] = 'wine_app_db'

def get_db_connection():
    return mysql.connector.connect(**db_config)

# Load ML Model and Scaler
try:
    with open('model.pkl', 'rb') as f:
        model = pickle.load(f)
    with open('scaler.pkl', 'rb') as f:
        scaler = pickle.load(f)
except Exception as e:
    print("Error loading model or scaler. Ensure train_model.py has been run.", e)
    model = None
    scaler = None

def get_quality_label(prediction_class):
    labels = {0: 'Low (<=4)', 1: 'Medium (5-6)', 2: 'High (>=7)'}
    return labels.get(prediction_class, "Unknown")

@app.route('/')
def home():
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Hardcoded requirement: admin / admin123
        if username == 'admin' and password == 'admin123':
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Please try again.', 'error')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'logged_in' not in session: return redirect(url_for('login'))
    
    # Optional Bonus: Get some stats for dashboard
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) as count FROM predictions")
    total_preds = cursor.fetchone()['count']
    
    cursor.execute("SELECT predicted_quality, COUNT(*) as count FROM predictions GROUP BY predicted_quality")
    dist = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('dashboard.html', total_preds=total_preds, dist=dist)

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if 'logged_in' not in session: return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            # Extract features from form
            features = [
                float(request.form.get('fixed_acidity', 0)),
                float(request.form.get('volatile_acidity', 0)),
                float(request.form.get('citric_acid', 0)),
                float(request.form.get('residual_sugar', 0)),
                float(request.form.get('chlorides', 0)),
                float(request.form.get('free_sulfur_dioxide', 0)),
                float(request.form.get('total_sulfur_dioxide', 0)),
                float(request.form.get('density', 0)),
                float(request.form.get('pH', 0)),
                float(request.form.get('sulphates', 0)),
                float(request.form.get('alcohol', 0))
            ]
            
            # Predict
            features_array = np.array([features])
            scaled_features = scaler.transform(features_array)
            prediction = model.predict(scaled_features)[0]
            quality_label = get_quality_label(prediction)
            
            # Store to DB
            conn = get_db_connection()
            cursor = conn.cursor()
            query = """
                INSERT INTO predictions (
                    fixed_acidity, volatile_acidity, citric_acid, residual_sugar, chlorides,
                    free_sulfur_dioxide, total_sulfur_dioxide, density, pH, sulphates, alcohol, predicted_quality
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (*features, quality_label))
            conn.commit()
            cursor.close()
            conn.close()
            
            return render_template('result.html', features=features, quality_label=quality_label)
            
        except Exception as e:
            flash(f"An error occurred: {str(e)}", "error")
            return redirect(url_for('predict'))
            
    return render_template('form.html')

@app.route('/view')
def view_records():
    if 'logged_in' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM predictions ORDER BY created_at DESC")
    records = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('view.html', records=records)

@app.route('/search', methods=['GET', 'POST'])
def search_records():
    if 'logged_in' not in session: return redirect(url_for('login'))
    
    records = []
    if request.method == 'POST':
        search_query = request.form.get('search_query', '')
        search_type = request.form.get('search_type', 'quality') # quality or id
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        if search_type == 'quality':
            cursor.execute("SELECT * FROM predictions WHERE predicted_quality LIKE %s", ('%' + search_query + '%',))
        elif search_type == 'id':
            try:
                # To handle if user inputs non-integer
                int_query = int(search_query)
                cursor.execute("SELECT * FROM predictions WHERE id = %s", (int_query,))
            except:
                pass
        records = cursor.fetchall()
        cursor.close()
        conn.close()
        
    return render_template('search.html', records=records)

@app.route('/delete/<int:record_id>', methods=['GET', 'POST'])
def delete_record(record_id):
    if 'logged_in' not in session: return redirect(url_for('login'))
    
    if request.method == 'POST':
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM predictions WHERE id = %s", (record_id,))
        conn.commit()
        cursor.close()
        conn.close()
        flash("Record deleted successfully.", "success")
        return redirect(url_for('view_records'))
        
    return render_template('delete.html', record_id=record_id)


if __name__ == '__main__':
    # Using python app.py -> debug enabled
    app.run(debug=True, port=5000)
