# ==============================================
# irrigation_utils.py
# ==============================================

def suggest_irrigation_type(crop, soil_type, season, rainfall, temperature, humidity):
    """
    Rule-based irrigation type suggestion based on crop, soil type, and weather conditions.
    Returns one of: 'Drip', 'Sprinkler', 'Flood', or 'Furrow'.
    """

    crop = crop.lower()
    soil_type = soil_type.lower()
    season = season.lower()

    # --- Step 1: Crop-based base rule ---
    if crop in ["rice", "paddy"]:
        irrigation_type = "Flood irrigation"
    elif crop in ["sugarcane", "cotton"]:
        irrigation_type = "Furrow irrigation"
    elif crop in ["tomato", "onion", "chili", "banana", "brinjal", "papaya"]:
        irrigation_type = "Drip irrigation"
    elif crop in ["wheat", "maize", "barley", "millet", "soybean"]:
        irrigation_type = "Sprinkler irrigation"
    else:
        irrigation_type = None  # will decide later by soil/weather rules

    # --- Step 2: Adjust based on soil type ---
    if irrigation_type is None:
        if soil_type in ["sandy", "sandy_loam"]:
            irrigation_type = "Drip irrigation"  # retains moisture efficiently
        elif soil_type in ["clay", "clay_loam"]:
            irrigation_type = "Furrow irrigation"  # allows proper drainage
        elif soil_type in ["loam", "alluvial"]:
            irrigation_type = "Sprinkler irrigation"  # balanced moisture
        elif soil_type in ["red", "lateritic"]:
            irrigation_type = "Drip irrigation"  # low water retention
        elif soil_type in ["black"]:
            irrigation_type = "Furrow irrigation"  # sticky, deep cracks
        else:
            irrigation_type = "Sprinkler irrigation"  # fallback

    # --- Step 3: Adjust for weather conditions ---
    # If very high temperature and low humidity → prefer drip (to reduce evaporation)
    if temperature > 35 and humidity < 40:
        irrigation_type = "Drip irrigation"
    # If heavy rainfall → sprinkler (avoid waterlogging)
    elif rainfall > 150:
        irrigation_type = "Sprinkler irrigation"
    # If moderate conditions → keep as is

    # --- Step 4: Seasonal adjustment ---
    if season in ["kharif"]:
        if rainfall > 100:
            irrigation_type = "Sprinkler irrigation"
    elif season in ["rabi"]:
        if soil_type in ["sandy", "loam"]:
            irrigation_type = "Drip irrigation"
    elif season in ["zaid"]:
        irrigation_type = "Drip irrigation"
    return irrigation_type


# ==============================================
# Helper: Suggest irrigation for top 3 crops
# ==============================================
def suggest_irrigation_for_top_crops(top_crops, user_input):
    """
    Given the top 3 crops and farmer input (soil_type, season, rainfall, temperature, humidity),
    returns a dictionary mapping each crop to its irrigation type.
    """

    soil_type = user_input.get("soil_type")
    season = user_input.get("season")
    rainfall = float(user_input.get("rainfall_mm", 0))
    temperature = float(user_input.get("temp_C", 0))
    humidity = float(user_input.get("humidity_pct", 0))

    irrigation_suggestions = []

    for crop, _ in top_crops:
        irrigation_type = suggest_irrigation_type(
            crop=crop,
            soil_type=soil_type,
            season=season,
            rainfall=rainfall,
            temperature=temperature,
            humidity=humidity
        )

        irrigation_suggestions.append({
            "crop": crop,
            "irrigation_type": irrigation_type
        })

    return irrigation_suggestions
