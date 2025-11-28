# ==============================================
# k_fold_train_model.py  
# Enhanced Version: Feature Engineering + CropType + Season-Climate + Deviation + OOB RF
# ==============================================

import pandas as pd
import joblib
import sklearn
import numpy as np
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report, confusion_matrix,
    f1_score, precision_score, recall_score
)

# ==============================================
# Step 1: Load Dataset
# ==============================================
df = pd.read_csv("C:\\Users\\lenovo\\Downloads\\smart-crop-recommendation-system-ml-main\\smart-crop-recommendation-system-ml-main\\final_crop_dataset.csv")

print("✅ Dataset Loaded. Shape:", df.shape)
print(df.head(2))

# ==============================================
# Step 2: Clean Text Columns
# ==============================================
df.columns = df.columns.str.strip()
for c in df.select_dtypes(include='object').columns:
    df[c] = df[c].astype(str).str.strip()

print("\nUnique crops in dataset:", df['crop'].nunique())

# ==============================================
# Step 3: Handle Missing Values
# ==============================================
num_cols = df.select_dtypes(include=['int64', 'float64']).columns
for col in num_cols:
    df[col].fillna(df[col].median(), inplace=True)

cat_cols = df.select_dtypes(include=['object']).columns
for col in cat_cols:
    df[col].fillna(df[col].mode()[0], inplace=True)

for col in ['temp_C', 'humidity_pct', 'rainfall_mm', 'ph']:
    if col in df.columns:
        df[col] = df[col].astype(float)

print("✅ Missing values handled and numeric columns converted.")

# ==============================================
# Step 4: Ordinal Encode NPK Categories
# ==============================================
npc_map = {'low': 0, 'medium': 1, 'high': 2}
for col in ['N_category', 'P_category', 'K_category']:
    df[col] = df[col].astype(str).str.lower().map(npc_map)

print("✅ Ordinal encoding applied to NPK categories.")

# ==============================================
# Step 5: Feature Engineering
# ==============================================

# Ratios
df['N_to_P'] = df['N_category'] / (df['P_category'] + 1e-6)
df['N_to_K'] = df['N_category'] / (df['K_category'] + 1e-6)
df['P_to_K'] = df['P_category'] / (df['K_category'] + 1e-6)

# Interactions
df['temp_x_humidity'] = df['temp_C'] * df['humidity_pct']
df['rainfall_x_ph'] = df['rainfall_mm'] * df['ph']

# Log transform
df['log_rainfall'] = np.log1p(df['rainfall_mm'])

# Combined columns
df['soil_season'] = df['soil_type'].astype(str) + "|" + df['season'].astype(str)
df['soil_NPK'] = df['soil_type'].astype(str) + "|" + df['N_category'].astype(str)

df['season_temp'] = df['season'].astype(str) + "|" + pd.cut(
    df['temp_C'], bins=3, labels=['lowT', 'midT', 'highT']
).astype(str)
df['season_rain'] = df['season'].astype(str) + "|" + pd.cut(
    df['rainfall_mm'], bins=3, labels=['lowR', 'midR', 'highR']
).astype(str)

# Crop-type meta-category
crop_groups = {
    'rice': 'cereal', 'wheat': 'cereal', 'maize': 'cereal', 'barley': 'cereal',
    'bajra': 'cereal', 'sorghum': 'cereal',
    'chickpea': 'pulse', 'lentil': 'pulse', 'mungbean': 'pulse',
    'blackgram': 'pulse', 'pigeonpea': 'pulse',
    'banana': 'fruit', 'mango': 'fruit', 'papaya': 'fruit', 'pomegranate': 'fruit',
    'brinjal': 'vegetable', 'tomato': 'vegetable', 'onion': 'vegetable',
    'chilli': 'vegetable', 'potato': 'vegetable', 'okra': 'vegetable',
    'cauliflower': 'vegetable', 'cabbage': 'vegetable', 'spinach': 'vegetable',
    'sugarcane': 'cash', 'coffee': 'cash', 'cotton': 'cash', 'jute': 'cash',
    'mustard': 'oilseed', 'soybean': 'oilseed', 'sunflower': 'oilseed',
    'sesame': 'oilseed', 'groundnut': 'oilseed'
}
df['crop_type'] = df['crop'].map(crop_groups)

# Relative deviation features
df['temp_dev'] = df.groupby('crop')['temp_C'].transform(lambda x: x - x.median())
df['rain_dev'] = df.groupby('crop')['rainfall_mm'].transform(lambda x: x - x.median())
df['humidity_dev'] = df.groupby('crop')['humidity_pct'].transform(lambda x: x - x.median())

print("✅ Feature engineering completed.")

# ==============================================
# Step 6: Encode Categorical Columns
# ==============================================
label_encoders = {}

crop_le = LabelEncoder()
df['crop'] = crop_le.fit_transform(df['crop'])
label_encoders['crop'] = crop_le

df = pd.get_dummies(
    df,
    columns=['soil_type', 'season', 'soil_season', 'soil_NPK',
             'season_temp', 'season_rain', 'crop_type'],
    drop_first=False
)

print("✅ One-hot encoding completed.")

# ==============================================
# Step 7: Define Features and Target
# ==============================================
features = [
    'N_category', 'P_category', 'K_category',
    'N_to_P', 'N_to_K', 'P_to_K',
    'temp_C', 'humidity_pct', 'rainfall_mm', 'ph',
    'temp_dev', 'rain_dev', 'humidity_dev',
    'temp_x_humidity', 'rainfall_x_ph', 'log_rainfall'
]

features += [c for c in df.columns if c.startswith(
    ('soil_', 'season_', 'soil_NPK_', 'soil_season_', 'season_temp_', 'season_rain_', 'crop_type_')
)]

X = df[features]
y = df['crop']

print("✅ Total features used:", len(features))

# ==============================================
# Step 8: Scale Numeric Features
# ==============================================
num_features = [
    'N_category', 'P_category', 'K_category',
    'N_to_P', 'N_to_K', 'P_to_K',
    'temp_C', 'humidity_pct', 'rainfall_mm', 'ph',
    'temp_dev', 'rain_dev', 'humidity_dev',
    'temp_x_humidity', 'rainfall_x_ph', 'log_rainfall'
]

cat_features = [c for c in X.columns if c not in num_features]

scaler = StandardScaler()
X_scaled_num = scaler.fit_transform(df[num_features])

X = pd.concat([
    pd.DataFrame(X_scaled_num, columns=num_features),
    df[cat_features].reset_index(drop=True)
], axis=1)

print("✅ Scaling completed.")

# ==============================================
# Step 9: Cross Validation Accuracy + OOB Score
# ==============================================
model = RandomForestClassifier(
    n_estimators=800,
    max_depth=18,
    min_samples_split=3,
    min_samples_leaf=2,
    class_weight='balanced_subsample',
    oob_score=True,
    n_jobs=-1,
    random_state=42
)

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(model, X, y, cv=skf, scoring='accuracy')

print("\n🌾 Baseline CV Accuracy:", round(scores.mean(), 4))

model.fit(X, y)
print("🌾 OOB Score:", round(model.oob_score_, 4))

# ==============================================
# Step 9B: OPTION 2 → TRUE K-FOLD F1, PRECISION, RECALL
# ==============================================
acc_list = []
f1_list = []
precision_list = []
recall_list = []

print("\n🔍 Running detailed 5-fold metrics...")

for train_idx, val_idx in skf.split(X, y):
    X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
    y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]

    fold_model = RandomForestClassifier(
        n_estimators=800,
        max_depth=18,
        min_samples_split=3,
        min_samples_leaf=2,
        class_weight='balanced_subsample',
        n_jobs=-1,
        random_state=42
    )

    fold_model.fit(X_train, y_train)
    y_pred = fold_model.predict(X_val)

    acc_list.append(fold_model.score(X_val, y_val))
    f1_list.append(f1_score(y_val, y_pred, average='macro'))
    precision_list.append(precision_score(y_val, y_pred, average='macro'))
    recall_list.append(recall_score(y_val, y_pred, average='macro'))

print("\n📊 **TRUE K-FOLD VALIDATION METRICS**")
print("Mean Accuracy:", round(np.mean(acc_list), 4))
print("Mean Precision:", round(np.mean(precision_list), 4))
print("Mean Recall:", round(np.mean(recall_list), 4))
print("Mean F1 Score:", round(np.mean(f1_list), 4))

# ==============================================
# Step 9C: OPTION 1 → TRAINING-SET REPORT + CONFUSION MATRIX
# ==============================================
y_pred_full = model.predict(X)

print("\n📘 **Classification Report (Training Set)**")
print(classification_report(y, y_pred_full, target_names=crop_le.classes_))

print("\n📘 **Confusion Matrix (Training Set)**")
print(confusion_matrix(y, y_pred_full))

# ==============================================
# Step 10: Save Tuned Model
# ==============================================
bundle_tuned = {
    "model": model,
    "scaler": scaler,
    "label_encoders": label_encoders,
    "feature_columns": list(X.columns),
    "sklearn_version": sklearn.__version__,
}

joblib.dump(bundle_tuned, "crop_model_bundle.pkl")
print("\n💾 Saved 'crop_model_bundle.pkl' successfully.")
