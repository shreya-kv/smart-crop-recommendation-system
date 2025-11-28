# ==============================================
# model_utils.py  (Updated – No Range Columns)
# ==============================================
import joblib
import pandas as pd
import numpy as np

# ==============================================
# Load the trained model bundle
# ==============================================
# Make sure to update this path to your NEW model trained without range columns
bundle = joblib.load(
    "C:\\Users\\lenovo\\Downloads\\smart-crop-recommendation-system-ml-main\\smart-crop-recommendation-system-ml-main\\crop_model_bundle.pkl"
)

model = bundle["model"]
scaler = bundle["scaler"]
label_encoders = bundle["label_encoders"]
feature_columns = bundle["feature_columns"]

# ==============================================
# Step 1: Preprocess farmer input
# ==============================================
def preprocess_input(farmer_input: dict):
    """
    Preprocesses the farmer input to match the trained model’s expected feature structure.
    (Range columns removed; NPK categories + soil + season encoded; scaling applied)
    """
    processed = farmer_input.copy()

    # --- Map N, P, K categories to ordinal values ---
    npc_map = {'low': 0, 'medium': 1, 'high': 2}
    for col in ['N_category', 'P_category', 'K_category']:
        if col in processed:
            processed[col] = npc_map.get(str(processed[col]).lower(), 1)

    # --- One-hot encode soil_type and season dynamically ---
    # Initialize all soil_*/season_* columns to 0
    for col in feature_columns:
        if col.startswith('soil_') or col.startswith('season_'):
            processed[col] = 0

    # Activate matching soil and season columns (if present in feature set)
    soil_col = f"soil_{processed.get('soil_type', '').lower()}"
    season_col = f"season_{processed.get('season', '').lower()}"
    if soil_col in feature_columns:
        processed[soil_col] = 1
    if season_col in feature_columns:
        processed[season_col] = 1

    # Remove text columns
    processed.pop('soil_type', None)
    processed.pop('season', None)

    # --- Build DataFrame with exact training columns ---
    df = pd.DataFrame(columns=feature_columns)
    for col in feature_columns:
        df.at[0, col] = processed.get(col, 0)

    # --- Scale numeric columns only ---
    numeric_cols = [c for c in df.columns if c in getattr(scaler, "feature_names_in_", df.columns)]
    df[numeric_cols] = scaler.transform(df[numeric_cols])

    # Fill missing values (safety)
    df = df.fillna(0)

    return df


# ==============================================
# Step 2: Predict top N crops (with seasonal filtering)
# ==============================================
def predict_top_crops(farmer_input: dict, top_n=3):
    """
    Predicts top N suitable crops for the given farmer input,
    applying season-based filtering.
    """
    # Step 1: preprocess and predict probabilities
    scaled_input = preprocess_input(farmer_input)
    probs = model.predict_proba(scaled_input)[0]
    crops = list(label_encoders["crop"].classes_)
    top_indices = np.argsort(probs)[::-1]
    top_crops = [(crops[i], float(probs[i])) for i in top_indices]

    # Step 2: get season from input
    season = farmer_input.get("season", "").lower()

    # Step 3: Define valid crops per season
    season_map = {
        "kharif": {
            "rice", "cotton", "groundnut", "maize", "soybean",
            "pomegranate", "sunflower", "tomato", "brinjal",
            "chilli", "jute", "sorghum", "mungbean", "blackgram", "pigeonpea"
        },
        "rabi": {
            "wheat", "barley", "mustard", "chickpea", "lentil",
            "potato", "onion", "pomegranate", "sugarcane"
        },
        "zaid": {
            "rice", "maize", "sunflower", "tomato", "onion",
            "mungbean", "blackgram"
        },
        "year-round": {
            "banana", "papaya", "coffee", "pomegranate", "sugarcane",
            "mango"
        }
    }

    # Step 4: Filter crops that are valid for this season
    valid_crops = season_map.get(season, set())
    filtered = [(c, p) for (c, p) in top_crops if c.lower() in valid_crops]

    # Step 5: Return filtered top crops if any, else fallback to model output
    return filtered[:top_n] if filtered else top_crops[:top_n]
