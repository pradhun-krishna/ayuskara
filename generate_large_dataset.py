import pandas as pd
import numpy as np

print("Generating large synthetic dataset for onion spoilage...")

# Set random seed for reproducibility
np.random.seed(42)

# Number of samples to generate
n_samples = 500

# Initialize lists to hold data
storage_days = []
temperature = []
humidity = []
co2_ppm = []
h2s_ppm = []
ammonia_ppm = []
status = []

# Generate data
for _ in range(n_samples):
    # First, determine status (Safe, At Risk, Spoiling) with weights
    status_choice = np.random.choice(
        ['Safe', 'At Risk', 'Spoiling'],
        p=[0.4, 0.35, 0.25]
    )
    
    if status_choice == 'Safe':
        # Safe conditions: <45 days, temp 0-6°C, humidity 60-70%, low gases
        sd = np.random.randint(1, 45)
        temp = np.random.uniform(0, 6)
        hum = np.random.uniform(60, 70)
        co2 = np.random.uniform(400, 480)
        h2s = np.random.uniform(0, 0.5)
        amm = np.random.uniform(0, 2)
    elif status_choice == 'At Risk':
        # At Risk: 45-75 days, temp 6-15°C, humidity 70-80%, moderate gases
        sd = np.random.randint(45, 75)
        temp = np.random.uniform(6, 15)
        hum = np.random.uniform(70, 80)
        co2 = np.random.uniform(480, 580)
        h2s = np.random.uniform(0.5, 1)
        amm = np.random.uniform(2, 3.5)
    else:  # Spoiling
        # Spoiling: >75 days, temp >15°C, humidity >80%, high gases
        sd = np.random.randint(75, 120)
        temp = np.random.uniform(15, 25)
        hum = np.random.uniform(80, 90)
        co2 = np.random.uniform(580, 700)
        h2s = np.random.uniform(1, 2)
        amm = np.random.uniform(3.5, 6)
    
    # Add some noise
    temp += np.random.normal(0, 0.5)
    hum += np.random.normal(0, 1)
    co2 += np.random.normal(0, 10)
    h2s += np.random.normal(0, 0.05)
    amm += np.random.normal(0, 0.2)
    
    # Clip values to realistic ranges
    temp = np.clip(temp, 0, 30)
    hum = np.clip(hum, 60, 95)
    co2 = np.clip(co2, 400, 750)
    h2s = np.clip(h2s, 0, 2.5)
    amm = np.clip(amm, 0, 6.5)
    
    # Append to lists
    storage_days.append(round(sd))
    temperature.append(round(temp, 1))
    humidity.append(round(hum, 1))
    co2_ppm.append(round(co2))
    h2s_ppm.append(round(h2s, 2))
    ammonia_ppm.append(round(amm, 1))
    status.append(status_choice)

# Create DataFrame
df_large = pd.DataFrame({
    'storage_days': storage_days,
    'temperature': temperature,
    'humidity': humidity,
    'co2_ppm': co2_ppm,
    'h2s_ppm': h2s_ppm,
    'ammonia_ppm': ammonia_ppm,
    'status': status
})

# Save to CSV
df_large.to_csv('onion_dataset_large_500.csv', index=False)
print(f"Success! Generated {n_samples} samples!")
print(f"Dataset saved as 'onion_dataset_large_500.csv'")
print(f"\nStatus distribution:")
print(df_large['status'].value_counts())

# Show first 5 samples
print(f"\nFirst 5 samples:")
print(df_large.head())
