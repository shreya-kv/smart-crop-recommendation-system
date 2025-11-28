import pandas as pd

# Load profit dataset
profit_df = pd.read_csv("C:\\Users\\lenovo\\Downloads\\smart-crop-recommendation-system-ml-main\\smart-crop-recommendation-system-ml-main\\profit_data.csv")

def calculate_profit(crop_name: str):
    """
    Fetch profit details for a given crop.
    Returns a dictionary with crop name and Net_Profit.
    """
    row = profit_df[profit_df["crop"].str.lower() == crop_name.lower()]
    if row.empty:
        return None

    row = row.iloc[0]

    # Safely convert Profit column to float
    profit_str = str(row["Profit"]).replace(",", "").strip()
    try:
        net_profit = float(profit_str)
    except ValueError:
        net_profit = 0.0

    return {
        "Crop": row["crop"],
        "Net_Profit": net_profit
    }


def get_top_crops_with_profit(top_crops):
    """
    Compare top crops (from model prediction) based on profit.
    Input:
        top_crops: list of (crop_name, probability) from model_utils
    Output:
        List of crops with profit details and highlight for the most profitable crop.
    """
    results = []

    for crop, prob in top_crops:
        profit_info = calculate_profit(crop)
        if profit_info:
            results.append({
                "Crop": crop,
                "Net_Profit": profit_info["Net_Profit"]
            })

    # Sort by Net Profit (highest first)
    results = sorted(results, key=lambda x: x["Net_Profit"], reverse=True)

    # Highlight the most profitable crop
    if results:
        results[0]["Highlight"] = "This is the most profitable crop"
    for r in results[1:]:
        r["Highlight"] = ""

    # Remove numeric Net_Profit before returning to frontend
    for r in results:
        r.pop("Net_Profit", None)

    return results

# Example usage
if __name__ == "__main__":
    test_crops = [("Wheat", 0.65), ("Rice", 0.20), ("Maize", 0.15)]
    results = get_top_crops_with_profit(test_crops)
    for r in results:
        print(r)
