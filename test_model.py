import joblib
import pandas as pd

print("--- Loading Model ---")
# Load the model and status mapping (our new trained one)
model = joblib.load('onion_model_gas_sensors.joblib')
# Try loading the mapping (if it exists)
try:
    status_map = joblib.load('status_mapping_gas_sensors.joblib')
    print("Status mapping loaded!")
    print(f"Status mapping: {status_map}")
except:
    print("No status mapping found - using default: {0: 'Safe', 1: 'At Risk', 2: 'Spoiling'}")
    status_map = {0: 'Safe', 1: 'At Risk', 2: 'Spoiling'}

print("\n--- Testing Model Predictions ---")
# Test some sample inputs
# First let's check what features the model expects!
if hasattr(model, 'feature_names_in_'):
    print(f"Model expects features: {list(model.feature_names_in_)}")

# test_cases = [
#     {"storage_days": 7, "temperature": 3.5, "humidity": 65.2},
#     {"storage_days": 45, "temperature": 12.1, "humidity": 72.5},
#     {"storage_days": 90, "temperature": 18.9, "humidity": 85.0},
# ]

# Model expects all 6 features (including gases)
test_cases = [
    {"storage_days": 7, "temperature": 3.5, "humidity": 65.2, "co2_ppm": 420, "h2s_ppm": 0.1, "ammonia_ppm": 0.9},
    {"storage_days": 45, "temperature": 12.1, "humidity": 72.5, "co2_ppm": 530, "h2s_ppm": 0.6, "ammonia_ppm": 2.2},
    {"storage_days": 90, "temperature": 18.9, "humidity": 85.0, "co2_ppm": 650, "h2s_ppm": 1.4, "ammonia_ppm": 4.8},
]

for i, case in enumerate(test_cases, 1):
    # Convert to DataFrame
    input_data = pd.DataFrame([case])
    try:
        # Predict
        prediction_encoded = model.predict(input_data)[0]
        prediction = status_map[prediction_encoded]
        # Get probabilities
        probabilities = model.predict_proba(input_data)[0]
        prob_percent = [f"{prob*100:.1f}%" for prob in probabilities]
        
        print(f"\nTest Case {i}: {case}")
        print(f"  Prediction: {prediction}")
        print(f"  Probabilities: {list(zip(status_map.values(), prob_percent))}")
    except Exception as e:
        print(f"\nTest Case {i} ERROR: {e}")

print("\n--- Model Test Complete ---")
