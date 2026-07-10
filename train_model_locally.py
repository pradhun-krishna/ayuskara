import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

print("=" * 50)
print("Onion Guardian Model Training (with Ethylene)")
print("=" * 50)

# ------------------- Step 1: Generate Large Dataset with Ethylene -------------------
print("\n[1/5] Generating synthetic dataset...")
n_samples = 500

storage_days = []
temperature = []
humidity = []
co2_ppm = []
h2s_ppm = []
ammonia_ppm = []
ethylene_ppm = []
status = []

for _ in range(n_samples):
    status_choice = np.random.choice(['Safe', 'At Risk', 'Spoiling'], p=[0.4, 0.35, 0.25])
    
    if status_choice == 'Safe':
        sd = np.random.randint(1, 45)
        temp = np.random.uniform(0, 6)
        hum = np.random.uniform(60, 70)
        co2 = np.random.uniform(400, 480)
        h2s = np.random.uniform(0, 0.5)
        ammonia = np.random.uniform(0, 2)
        ethylene = np.random.uniform(0, 0.1)  # Safe: <0.1 ppm
    elif status_choice == 'At Risk':
        sd = np.random.randint(45, 75)
        temp = np.random.uniform(6, 15)
        hum = np.random.uniform(70, 80)
        co2 = np.random.uniform(480, 580)
        h2s = np.random.uniform(0.5, 1)
        ammonia = np.random.uniform(2, 3.5)
        ethylene = np.random.uniform(0.1, 0.5)  # At Risk: 0.1-0.5 ppm
    else:
        sd = np.random.randint(75, 120)
        temp = np.random.uniform(15, 25)
        hum = np.random.uniform(80, 90)
        co2 = np.random.uniform(580, 700)
        h2s = np.random.uniform(1, 2)
        ammonia = np.random.uniform(3.5, 6)
        ethylene = np.random.uniform(0.5, 1)  # Spoiling: >0.5 ppm

    # Add small noise to make it realistic
    temp += np.random.normal(0, 0.3)
    hum += np.random.normal(0, 0.8)
    co2 += np.random.normal(0, 8)
    h2s += np.random.normal(0, 0.03)
    ammonia += np.random.normal(0, 0.15)
    ethylene += np.random.normal(0, 0.02)

    # Clip values to valid ranges
    temp = np.clip(temp, 0, 30)
    hum = np.clip(hum, 60, 95)
    co2 = np.clip(co2, 400, 750)
    h2s = np.clip(h2s, 0, 2.5)
    ammonia = np.clip(ammonia, 0, 6.5)
    ethylene = np.clip(ethylene, 0, 1.2)

    # Append to lists
    storage_days.append(int(sd))
    temperature.append(round(temp, 1))
    humidity.append(round(hum, 1))
    co2_ppm.append(int(round(co2)))
    h2s_ppm.append(round(h2s, 2))
    ammonia_ppm.append(round(ammonia, 1))
    ethylene_ppm.append(round(ethylene, 2))
    status.append(status_choice)

# Create DataFrame
df = pd.DataFrame({
    'storage_days': storage_days,
    'temperature': temperature,
    'humidity': humidity,
    'co2_ppm': co2_ppm,
    'h2s_ppm': h2s_ppm,
    'ammonia_ppm': ammonia_ppm,
    'ethylene_ppm': ethylene_ppm,
    'status': status
})

# Save dataset
dataset_filename = 'onion_dataset_large_with_ethylene.csv'
df.to_csv(dataset_filename, index=False)
print(f"[1/5] Dataset saved as {dataset_filename} ({len(df)} samples)")

# ------------------- Step 2: Prepare Data for Training -------------------
print("\n[2/5] Preparing data...")
status_map = {'Safe': 0, 'At Risk': 1, 'Spoiling': 2}
inverse_status_map = {0: 'Safe', 1: 'At Risk', 2: 'Spoiling'}
df['status_encoded'] = df['status'].map(status_map)

features = [
    'storage_days', 'temperature', 'humidity',
    'co2_ppm', 'h2s_ppm', 'ammonia_ppm', 'ethylene_ppm'
]
X = df[features]
y = df['status_encoded']

# Split into train/test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"[2/5] Training samples: {len(X_train)}, Test samples: {len(X_test)}")

# ------------------- Step 3: Train Random Forest Model -------------------
print("\n[3/5] Training Random Forest Classifier...")
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
print("[3/5] Model trained successfully!")

# ------------------- Step 4: Evaluate Model -------------------
print("\n[4/5] Evaluating model...")
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"Accuracy: {accuracy * 100:.2f}%")
print("\nClassification Report:")
print(classification_report(
    y_test, y_pred,
    target_names=['Safe', 'At Risk', 'Spoiling']
))

# ------------------- Step 5: Save Model & Mapping -------------------
print("\n[5/5] Saving model files...")
joblib.dump(model, 'onion_model_with_ethylene.joblib')
joblib.dump(inverse_status_map, 'status_mapping_with_ethylene.joblib')
print("[5/5] Model saved as:")
print("  - onion_model_with_ethylene.joblib")
print("  - status_mapping_with_ethylene.joblib")

print("\n" + "=" * 50)
print("Training Complete!")
print("=" * 50)
