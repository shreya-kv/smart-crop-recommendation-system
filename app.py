from flask import Flask, request, render_template, redirect, url_for
import os, csv
import joblib
import pandas as pd
import requests
from flask import session
from deep_translator import GoogleTranslator
from model_utils import predict_top_crops
from profit_utils import calculate_profit, get_top_crops_with_profit
from irrigation_utils import suggest_irrigation_for_top_crops

app = Flask(__name__)

# ========== Paths & config ==========
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "C:\\Users\\lenovo\\Downloads\\smart-crop-recommendation-system-ml-main\\smart-crop-recommendation-system-ml-main\\crop_model_bundle.pkl")
PROFIT_PATH = os.path.join(BASE_DIR, "C:\\Users\\lenovo\\Downloads\\smart-crop-recommendation-system-ml-main\\smart-crop-recommendation-system-ml-main\\profit_data.csv")
LINKED_TESTER_FILE = os.path.join(BASE_DIR, "C:\\Users\\lenovo\\Downloads\\smart-crop-recommendation-system-ml-main\\smart-crop-recommendation-system-ml-main\\linked_tester_data.csv")
FEEDBACK_FILE = os.path.join(BASE_DIR, "C:\\Users\\lenovo\\Downloads\\smart-crop-recommendation-system-ml-main\\smart-crop-recommendation-system-ml-main\\feedback.csv")
FARMER_REQUESTS_FILE = os.path.join(BASE_DIR, "C:\\Users\\lenovo\\Downloads\\smart-crop-recommendation-system-ml-main\\smart-crop-recommendation-system-ml-main\\farmer_requests.csv")

if os.path.exists(PROFIT_PATH):
    profit_df = pd.read_csv(PROFIT_PATH, encoding="utf-8")
else:
   # profit_df = pd.DataFrame(columns=["crop", "estimated_profit"])
   profit_df = None



OPENWEATHER_API_KEY = "eba7a9462af4cfa2bd8c3de9fbd5e887"


# ---------- Utilities ----------
def fetch_weather_for_location(location: str):
    default = (25.0, 60.0, 0.0)
    if not OPENWEATHER_API_KEY:
        return default
    try:
        url = (
            f"http://api.openweathermap.org/data/2.5/weather"
            f"?q={requests.utils.quote(location)}&appid={OPENWEATHER_API_KEY}&units=metric"
        )
        resp = requests.get(url, timeout=6)
        resp.raise_for_status()
        data = resp.json()
        main = data.get("main", {})
        temp = main.get("temp", default[0])
        hum = main.get("humidity", default[1])
        rain = data.get("rain", {})
        rainfall = rain.get("1h", rain.get("3h", 0.0))
        return float(temp), float(hum), float(rainfall)
    except Exception:
        return default

#--------language---------
app.secret_key="4d760f22493d0e0df77aa8f4375ff517"

def translate_text(text, lang):
    if not lang or lang == "en":
        return text
    try:
        return GoogleTranslator(source="en", target=lang).translate(text)
    except Exception:
        return text

@app.template_filter('translate')
def translate_filter(text):
    lang = session.get('language', 'en')
    return translate_text(text, lang)

def translate_crop_name(crop_name: str, dest_lang: str):
    try:
        if not dest_lang or dest_lang == "en":
            return crop_name
        return GoogleTranslator(source="en", target=dest_lang).translate(crop_name)
    except Exception:
        return crop_name

def save_csv_row(filepath, header, row):
    file_exists = os.path.isfile(filepath)
    with open(filepath, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(header)
        writer.writerow(row)

# ---------- Routes ----------
@app.route("/")
def index():
    return render_template("index.html")

#-------------farmer flow----------
def save_farmer_request(name, location, phone):
    header = ['Name', 'Location', 'Phone', 'Status']
    row = [name, location, phone, 'Pending']

    # Check if CSV exists
    if os.path.exists(FARMER_REQUESTS_FILE) and os.path.getsize(FARMER_REQUESTS_FILE) > 0:
        df = pd.read_csv(FARMER_REQUESTS_FILE)
        df['Name'] = df['Name'].astype(str).str.strip().str.lower()
        df['Phone'] = df['Phone'].astype(str).str.strip()
        df['Location'] = df['Location'].astype(str).str.strip().str.lower()

        # Check for duplicate
        duplicate = df[
            (df['Name'] == name.lower()) &
            (df['Phone'] == phone) &
            (df['Location'] == location.lower())
        ]
        if not duplicate.empty:
            return False  # Already exists

    # Save new row
    save_csv_row(FARMER_REQUESTS_FILE, header, row)
    return True

@app.route('/farmer', methods=['GET', 'POST'])
def farmer():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        location = request.form.get('location', '').strip()
        phone = request.form.get('phone', '').strip()
        

    #     header = ['Name', 'Location', 'Phone','Status']
    #     row = [name, location, phone, 'Pending']
    #     save_csv_row(FARMER_REQUESTS_FILE, header, row)

    #     # Check if report exists
    #     report_exists = os.path.exists(os.path.join("templates", "result.html")) 
    #     return render_template(
    #         "thankyou.html",
    #         name=name,
    #         location=location,
    #         phone=phone,
    #         report_exists=report_exists
    #     )
    # return render_template("farmer.html")

     # Save farmer request only if not duplicate
    #     new_entry = save_farmer_request(name, location, phone)

    #     if not new_entry:
    #         # Render the separate duplicate request page
    #         return render_template(
    #             "duplicate_request.html",
    #             name=name,
    #             location=location,
    #             phone=phone
    #         )

    #     # Render normal thankyou page
    #     return render_template(
    #         "thankyou.html",
    #         name=name
    #     )

    # return render_template("farmer.html")
    # Check if farmer already exists
        if os.path.exists(FARMER_REQUESTS_FILE) and os.path.getsize(FARMER_REQUESTS_FILE) > 0:
            df = pd.read_csv(FARMER_REQUESTS_FILE)
            df['Name'] = df['Name'].astype(str).str.strip().str.lower()
            df['Phone'] = df['Phone'].astype(str).str.strip()
            df['Location'] = df['Location'].astype(str).str.strip().str.lower()

            matched = df[
                (df['Name'] == name.lower()) &
                (df['Phone'] == phone) &
                (df['Location'] == location.lower())
            ]

            if not matched.empty:
                status = matched.iloc[-1]['Status']
                if status.lower() == 'pending':
                    # Tester hasn't submitted report yet
                    return render_template('check_result.html',
                                           name=name,
                                           location=location,
                                           phone=phone,
                                           pending=True)
                elif status.lower() == 'completed':
                    # Redirect to result page
                    return redirect(url_for('result', name=name, phone=phone, location=location))

        # Otherwise, new request
        save_farmer_request(name, location, phone)
        return render_template('thankyou.html', name=name)

    return render_template('farmer.html')
    


@app.route('/result')
def result():
    name = request.args.get('name').strip()
    phone = request.args.get('phone').strip()
    location = request.args.get('location').strip()

    try:
        df = pd.read_csv(LINKED_TESTER_FILE, encoding='utf-8', quotechar='"', skipinitialspace=True, on_bad_lines='skip')
        df.columns = df.columns.str.strip().str.lower()

        #  Normalize tester data also
        df['name'] = df['name'].astype(str).str.strip().str.lower()
        df['phone'] = df['phone'].astype(str).str.strip()
        df['location'] = df['location'].astype(str).str.strip().str.lower()

        # check if this farmer exists in tester data
        matched = df[
            (df['name'].astype(str).str.lower() == name.lower()) &
            (df['phone'].astype(str).str.lower() == phone.lower()) &
            (df['location'].astype(str).str.lower() == location.lower())
        ]

        if matched.empty:
                #show check_result.html
                return render_template("check_result.html", name=name, phone=phone, location=location)

        #  show result.html
        last_entry = matched.iloc[-1].to_dict()

        # Step 1: Get top 3 crops predicted by the model
        top_crops = predict_top_crops(last_entry, top_n=3)

        # Step 2: Use the existing profit utility to rank them by profit
        profit_ranked = get_top_crops_with_profit(top_crops)

        # Step 3: Add irrigation info
        crop_report = []
        # Prepare user input for irrigation function
        user_input = {
            "soil_type": last_entry.get("soil_type", ""),
            "season": last_entry.get("season", ""),
            "rainfall_mm": float(last_entry.get("rainfall_mm", 0)),
            "temp_C": float(last_entry.get("temp_C", 0)),
            "humidity_pct": float(last_entry.get("humidity_pct", 0))
        }

        # Get irrigation suggestions for top crops
        # Convert profit_ranked (list of dicts) into (crop, prob) tuples
        crop_list = [(item["Crop"], 1.0) for item in profit_ranked]
        irrigation_suggestions = suggest_irrigation_for_top_crops(crop_list, user_input)

        # Combine with profit info
        crop_report = []
        for item in irrigation_suggestions:
            crop_name = item["crop"]
            irrigation_type = item["irrigation_type"]
            # find the same crop in profit_ranked to get its highlight (if any)
            highlight = next((p["Highlight"] for p in profit_ranked if p["Crop"] == crop_name), "")
            crop_report.append({
                "crop": crop_name,
                "irrigation": irrigation_type,
                "highlight": highlight
            })
        print(crop_report)
        # Step 4: Render template with the clean list
        return render_template(
            "result.html",
            name=name,
            phone=phone,
            location=location,
            crops=crop_report
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"Error generating report: {e}"   

# ---------------- FEEDBACK FLOW ----------------
@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form['message']
        # Save feedback to CSV or database here
        return redirect(url_for('feedback_submit'))
    return render_template('feedback.html')


@app.route('/feedback_submit')
def feedback_submit():
    return render_template('feedback_submit.html')


# -------- Tester Flow --------
@app.route('/tester', methods=['GET', 'POST'])
def tester():
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            phone = request.form.get('phone', '').strip()
            location = request.form.get('location', '').strip()
            language = request.form.get('language', 'en').strip()
            session['language'] = language

            # Farmer input values
            N_category = request.form.get('N_category', '')
            P_category = request.form.get('P_category', '')
            K_category = request.form.get('K_category', '')
            soil_type = request.form.get('soil_type', '')
            season = request.form.get('season', '')
            #  Fetch weather info for tester
            temp_C, humidity_pct, rainfall_mm = fetch_weather_for_location(location)
            ph = float(request.form.get('ph', 0))

            # Predict using ML model (through model_utils)
            user_input = {
                "N_category": N_category,
                "P_category": P_category,
                "K_category": K_category,
                "soil_type": soil_type,
                "season": season,
                "temp_C": temp_C,
                "humidity_pct": humidity_pct,
                "rainfall_mm": rainfall_mm,
                "ph": ph
                
            }

            # --- Handle Kharif season rainfall correction ---
            if user_input["season"].lower() == "kharif" and float(user_input.get("rainfall_mm", 0)) == 0:
                user_input["rainfall_mm"] = 150.0  # assume moderate monsoon rainfall

            # Get top 3 recommended crops
            top_crops = predict_top_crops(user_input, top_n=3)

            # Evaluate profit + irrigation for each
            results = []
            for crop, prob in top_crops:
                profit_info = calculate_profit(crop)
                user_input = {
                "soil_type": soil_type,
                "season": season,
                "rainfall_mm": rainfall_mm,
                "temp_C": temp_C,
                "humidity_pct": humidity_pct
            }
            # For each crop, get irrigation type
            irrigation_suggestion = suggest_irrigation_for_top_crops([(crop, prob)], user_input)
            irrigation_type = irrigation_suggestion[0]["irrigation_type"] if irrigation_suggestion else "N/A"
            results.append({
                "Crop": crop,
                "Irrigation": irrigation_type,
                "Profit": profit_info["Net_Profit"] if profit_info else "N/A"
            })
            #  Convert all Profit values to float safely before sorting
            for r in results:
                try:
                    r["Profit"] = float(str(r["Profit"]).replace(",", "").strip())
                except Exception:
                    r["Profit"] = 0.0
            print("DEBUG RESULTS:", results)
            # Sort crops by profit
            results = sorted(
                results,
                key=lambda x: x["Profit"],
                reverse=True
            )
            most_profitable_crop = results[0]["Crop"] if results else "N/A"

            #  Save submission to CSV
            header = [
                'name', 'phone', 'location',
                'N_category', 'P_category', 'K_category',
                'temp_C', 'humidity_pct', 'ph', 'rainfall_mm',
                'crop', 'soil_type', 'season'
            ]
            row = [
                name, phone, location,
                N_category, P_category, K_category,
                temp_C, humidity_pct, ph, rainfall_mm,
                most_profitable_crop, soil_type, season,
            ]
            save_csv_row(LINKED_TESTER_FILE, header, row)

            # Mark farmer request as completed
            try:
                if os.path.exists(FARMER_REQUESTS_FILE) :
                    df = pd.read_csv(FARMER_REQUESTS_FILE)
                    mask = (
                        (df['Name'].astype(str).str.lower() == name.lower()) &
                        (df['Phone'].astype(str).str.lower() == phone.lower()) &
                        (df['Location'].astype(str).str.lower() == location.lower())
                    )
                    df.loc[mask, 'Status'] = 'Completed'
                    df.to_csv(FARMER_REQUESTS_FILE, index=False)
            except Exception as e:
                print("Error updating farmer request:", e)


            # Render success page
            return render_template(
                "tester_success.html",
                name=name,
                phone=phone,
                location=location,
                temperature=temp_C,
                humidity=humidity_pct,
                rainfall=rainfall_mm,
                top_crops=results,
                most_profitable_crop=most_profitable_crop
            )

        except Exception as e:
            import traceback
            print("========= DEBUG START =========")
            traceback.print_exc()
            print("========= DEBUG END =========")
            return f"⚠️ Error processing tester form: {e}"

    return render_template("tester.html")


@app.route('/tester_report', methods=['GET'])
def tester_report():
    last_entry = {}
    try:
        name = request.args.get('name', '').strip()
        phone = request.args.get('phone', '').strip()
        location = request.args.get('location', '').strip()
        language = request.args.get('language', 'en').strip()
        session['language'] = language
         
    
        df = pd.read_csv(LINKED_TESTER_FILE, encoding='utf-8',quotechar='"',skipinitialspace=True,on_bad_lines='skip')
        df.columns = df.columns.str.strip().str.lower()
        # Find the matching tester entry
        matched = df[
            (df['name'].astype(str).str.lower() == name.lower()) &
            (df['phone'].astype(str).str.lower() == phone.lower()) &
            (df['location'].astype(str).str.lower() == location.lower())
        ]

        if matched.empty:
            return "⚠️ No tester report found."
        else:
            last_entry = matched.iloc[-1].to_dict()

        
        temperature, humidity, rainfall= fetch_weather_for_location(last_entry.get('location', ''))
       
       
        crop= last_entry.get('crop', 'Unknown')
        profit_info = calculate_profit(crop)
        soil = last_entry.get('soil_type', '')
        user_input = {
            "soil_type": soil,
            "season": last_entry.get("season", ""),
            "rainfall_mm": float(last_entry.get("rainfall_mm", 0)),
            "temp_C": float(temperature),
            "humidity_pct": float(humidity)
        }

        irrigation_suggestion = suggest_irrigation_for_top_crops([(crop, 1.0)], user_input)
        irrigation_type = irrigation_suggestion[0]["irrigation_type"] if irrigation_suggestion else "N/A"
        tester_report_msg = f"Predicted most suitable crop: {crop} (Estimated profit: {profit_info}) (Suggested irrigation type: {irrigation_type})"

        N_category = last_entry.get('n_category')
        P_category = last_entry.get('p_category')
        K_category = last_entry.get('k_category')
    

        return render_template("tester_report.html",
                            name=last_entry.get('name'),
                            Phno=last_entry.get('phone'),
                            location=last_entry.get('location'),
                            N_category=N_category,
                            P_category=P_category,
                            K_category=K_category,
                            temp_C=temperature,
                            humidity_pct=humidity,
                            ph=last_entry.get('ph'),
                            rainfall_mm=rainfall,
                            crop=crop,
                            soil_type=last_entry.get('soil_type'),
                            season=last_entry.get('season'),
                            profit=profit_info,
                            irrigation_type=irrigation_type,
                            tester_report_msg=tester_report_msg,
                            )
    except Exception as e:
        return f"Error generating tester report: {e}"
    
@app.route('/tester_requests')
def tester_requests():
    try:
        pending_requests = []
        completed_requests = []

        if os.path.exists(FARMER_REQUESTS_FILE) and os.path.getsize(FARMER_REQUESTS_FILE) > 0:
            df = pd.read_csv(FARMER_REQUESTS_FILE)

            # Clean up status column
            df['Status'] = df['Status'].astype(str).str.strip()

            # Separate pending and completed
            pending_df = df[df['Status'].str.lower() == 'pending']
            completed_df = df[df['Status'].str.lower() == 'completed']

            # Convert to list of dicts with lowercase keys
            pending_requests = [
                {k.lower(): v for k, v in item.items()} for item in pending_df.to_dict(orient='records')
            ]
            completed_requests = [
                {k.lower(): v for k, v in item.items()} for item in completed_df.to_dict(orient='records')
            ]

        return render_template(
            'tester_requests.html',
            pending_requests=pending_requests,
            completed_requests=completed_requests
        )

    except Exception as e:
        return f"Error loading farmer requests: {e}"

# ---------- Run ----------
if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0", port=5000)
