# VinoPredict - Wine Quality Prediction App

This is a full-stack machine learning web application built with Flask, HTML, CSS, MySQL, and scikit-learn. It predicts the quality of red wine based on 11 user-inputted physicochemical features.

## Team-Based Structure
- **Student A** — Machine Learning & Data Preparation
- **Student B** — Backend Flask Application
- **Student C** — Frontend & UI Design

## Features
- **User Authentication:** Simple admin login (admin/admin123).
- **Machine Learning Integration:** Uses Logistic Regression trained on the Red Wine Quality Dataset to classify wine quality into Low (<=4), Medium (5-6), and High (>=7).
- **Database Integration (MySQL):** Stores user inputs and prediction results, allowing the user to view, search, and delete past records.
- **Frontend Design:** Clean, dynamic, purple-themed UI with a responsive glassmorphism aesthetic.
- **Bonus Features Included:** Dashboard statistics showing total predictions and prediction quality distributions.

## Tech Stack
- **Backend:** Python, Flask
- **Machine Learning:** scikit-learn, pandas, numpy
- **Database:** MySQL
- **Frontend:** HTML5, CSS3 (Vanilla)
- **Styling:** Custom Purple-themed UI, Google Fonts (Inter)

## Prerequisites
- Python 3.8+
- MySQL Server (e.g., XAMPP, WAMP, or standalone MySQL instance)

## Setup and Installation

### 1. Clone the repository
```bash
git clone <your-repository-url>
cd wine-app
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Database Setup
Ensure your local MySQL server is running. By default, the app expects to connect using the root user with no password on `localhost`. The `app.py` script will automatically create the database `wine_app_db` and the required `predictions` table upon startup.
*If your MySQL requires a password, please update `db_config` in `app.py`.*

### 4. Train the Machine Learning Model
Run the following script to download the dataset, train the logistic regression model, and export the model and scaler `.pkl` files:
```bash
python train_model.py
```

### 5. Run the Application
Start the Flask development server:
```bash
python app.py
```
Open your web browser and navigate to `http://127.0.0.1:5000/`.

## Login Credentials
- **Username:** `admin`
- **Password:** `admin123`

## Directory Structure
```
wine-app/
├── app.py                 # Main Flask application
├── train_model.py         # Script to train ML model
├── model.pkl              # Exported ML model (generated after running train_model.py)
├── scaler.pkl             # Exported Scaler (generated after running train_model.py)
├── requirements.txt       # Python dependencies
├── .gitignore             # Git ignore file
├── static/
│   └── style.css          # Purple-themed Stylesheet
└── templates/             # HTML Templates
    ├── base.html
    ├── login.html
    ├── dashboard.html
    ├── form.html
    ├── result.html
    ├── view.html
    ├── search.html
    └── delete.html
```
