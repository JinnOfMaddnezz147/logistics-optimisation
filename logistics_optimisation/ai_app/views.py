# ai_app/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
import joblib
import os
from django.conf import settings
import pandas as pd

# Preset login credentials (hard-coded for demo)
PRESET_USERNAME = "admin"
PRESET_PASSWORD = "logistics123"

# Model paths (adjust if your file names or folder differ)
MODEL_DIR = os.path.join(settings.BASE_DIR, 'ai_app', 'ml_models')

STOCKOUT_MODEL_PATH = os.path.join(MODEL_DIR, 'stockout_predictor.pkl')
FEATURES_PATH = os.path.join(MODEL_DIR, 'feature_columns.pkl')

# Load stockout model (once at startup)
try:
    stockout_model = joblib.load(STOCKOUT_MODEL_PATH)
    stockout_features = joblib.load(FEATURES_PATH)
except Exception as e:
    stockout_model = None
    stockout_features = []
    print("Warning: Stockout model failed to load:", str(e))

# Hard-coded best profit combo (from your rule-based analysis)
PROFIT_RULE = {
    'best_carrier': 'Carrier C',
    'best_mode': 'Road',
    'best_supplier': 'Supplier 3',
    'avg_profit': 8605.26,
    'note': 'Reliable (≥2 orders)'
}

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if username == PRESET_USERNAME and password == PRESET_PASSWORD:
            request.session['logged_in'] = True
            request.session['username'] = username
            request.session.modified = True  # <-- Force session to save
            messages.success(request, "Login successful!")
            return redirect('home')  # Must redirect to home
        else:
            messages.error(request, "Invalid credentials.")
    return render(request, 'ai_app/login.html')

def home(request):
    # Debug print (remove later)
    print("Home view - logged_in:", request.session.get('logged_in', False))

    if not request.session.get('logged_in'):
        messages.warning(request, "Please login first.")
        return redirect('login')

    return render(request, 'ai_app/home.html')

def logout_view(request):
    """Logout – clear session"""
    request.session.flush()
    messages.info(request, "Logged out successfully.")
    return redirect('login')

def optimise_logistics(request):
    if not request.session.get('logged_in'):
        messages.warning(request, "Please login first.")
        return redirect('login')

    context = {'result': None, 'input_data': {}}

    # Define defaults BEFORE any conditional logic
    prob = 0.0
    risk = 'Unknown'
    recs = []
    safety_suggestion = 'N/A'

    if request.method == 'POST':
        # Collect form data (your existing code)
        input_data = {
            'order_qty': float(request.POST.get('order_qty', 70)),
            'prod_volume': float(request.POST.get('prod_volume', 600)),
            'price': float(request.POST.get('price', 60.0)),
            'defect_rate': float(request.POST.get('defect_rate', 1.8)),
            'total_lead_time_days': float(request.POST.get('lead_time_days', 55)),
            'product_type': request.POST.get('product_type'),
            'carrier': request.POST.get('carrier'),
            'transport_mode': request.POST.get('transport_mode'),
            'routes': request.POST.get('routes'),
            'supplier_name': request.POST.get('supplier_name'),
            'location': request.POST.get('location'),
        }

        context['input_data'] = input_data

        if stockout_model is None:
            context['result'] = {'error': "Stockout model not loaded. Check file paths or model files."}
        else:
            # Prepare input row for model (your existing code)
            row = {}
            row['order_qty'] = input_data['order_qty']
            row['prod_volume'] = input_data['prod_volume']
            row['price'] = input_data['price']
            row['defect_rate'] = input_data['defect_rate']
            row['total_lead_time_days'] = input_data['total_lead_time_days']

            # One-hot encoding (your existing code)
            for pt in ['haircare', 'skincare', 'cosmetics']:
                row[f'product_type_{pt}'] = 1 if input_data['product_type'] == pt else 0

            for c in ['Carrier A', 'Carrier B', 'Carrier C']:
                row[f'carrier_{c}'] = 1 if input_data['carrier'] == c else 0

            for m in ['Road', 'Rail', 'Sea', 'Air']:
                row[f'transport_mode_{m}'] = 1 if input_data['transport_mode'] == m else 0

            for r in ['Route A', 'Route B', 'Route C']:
                row[f'routes_{r}'] = 1 if input_data['routes'] == r else 0

            for s in ['Supplier 1', 'Supplier 2', 'Supplier 3', 'Supplier 4', 'Supplier 5']:
                row[f'supplier_name_{s}'] = 1 if input_data['supplier_name'] == s else 0

            for loc in ['Mumbai', 'Kolkata', 'Delhi', 'Chennai', 'Bangalore']:
                row[f'location_{loc}'] = 1 if input_data['location'] == loc else 0

            df_input = pd.DataFrame([row]).reindex(columns=stockout_features, fill_value=0)

            # Predict
            prob = stockout_model.predict_proba(df_input)[0][1] * 100
            risk = 'High' if prob > 65 else 'Medium' if prob > 35 else 'Low'

            # Safety stock calculation
            extra_pct = max(20, int(prob - 35))
            suggested_qty = int(input_data['order_qty'] * (1 + prob / 100))
            safety_suggestion = f"Add {extra_pct}% buffer → suggested qty: {suggested_qty}"

            # Recommendations
            recs = []
            if prob > 35:
                recs.append(f"Stockout risk {risk} ({prob:.1f}%) → {safety_suggestion}")

            if input_data['transport_mode'] != 'Road':
                recs.append("Switch to **Road** (lowest historical stockout risk)")

            if input_data['carrier'] != 'Carrier C':
                recs.append("Consider **Carrier C** (highest historical profit)")

            recs.append(f"Profit suggestion: Use **Carrier C + Road + Supplier 3** → ~8605 avg profit")

            context['result'] = {
                'stockout_probability': round(prob, 1),
                'stockout_risk': risk,
                'safety_stock_suggestion': safety_suggestion,
                'combined_recommendations': recs,
                'profit_recommendation': PROFIT_RULE
            }

    return render(request, 'ai_app/optimise.html', context)
