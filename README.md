# smart-crop-recommendation-system 🌾
A web-based application that helps farmers get crop recommendations based on soil, weather, and field data, with an option to view results in multiple languages. This project is built using **Python**, **Flask**, **Machine Learning**, and **CSV-based storage**.

---

# Overview

* This project is a machine learning–based smart crop system that recommends the top 3 most suitable crops based on soil parameters and   real-time weather conditions.
* Internally calculates profit and finalizes the most profitable crop.
* Recommends an irrigation method (Drip, Sprinkler, Subsurface Drip, Conventional) for each of the top 3 crops.
* Uses real-time weather API integration(not manual testing) for more accurate recommendations.

# Motivation

Farmers often struggle to decide which crop will give them the best yield and profit under uncertain weather conditions. This system provides data-driven crop recommendations, ensuring better productivity, profitability, and efficient resource usage.

# Features

### Farmer Module
- Farmers can submit their **name, phone number and location**.
- The system checks if a **tester has submitted field data**.
  - If **submitted**, displays a detailed **crop recommendation report**.
  - If **not yet submitted**, shows a **pending result message**.
- Displays:
  - Most profitable crop with estimated profit.
  - Other suggested crops with irrigation types.
  - Weather information for the location.

### Tester Module
- Testers can submit **soil and field data** for farmers:
  - N, P, K values
  - Soil type, season
  - Temperature, humidity, rainfall, pH
- System predicts **top 3 suitable crops**.
- Calculates **profit and irrigation suggestions** for each crop.
- Stores tester submissions in a CSV file for farmer access.

### Feedback Module
- Users can submit feedback via a **feedback form**.

---

# Tech Stack

* Languages: Python
* Frameworks/Tools: Flask
* Libraries: pandas, joblib, scikit-learn, requests (for API)
* APIs: OpenWeatherMap API
* Version Control: Git & GitHub

---

# Dataset

1)Crop dataset
  * Crop
  * Season
  * N category
  * P category
  * K category
  * Soil type
  * Temperature
  * Humidity
  * Rainfall
  * PH
    
2) Profit dataset
  * Crop
  * Cost of Cultivation
  * Yield per Hectare
  * Market Price (MSP)
  * Revenue
  * Profit

---

# How It Works

1. User provides soil parameters.
2. System fetches real-time weather data from API.
3. ML model predicts top 3 crops.
4. Profit is calculated internally → system picks the most profitable crop.
5. Displays irrigation suggestions for all top 3 crops along with the predicted 3 crops and the calculated most profitable crop on the     web app.

--- 

# Results

* Mean CV Accuracy: 0.9364
* Real-time weather integration improved recommendation reliability.

---

# 🖼️ Screenshot
### 🌾 Home Page
![Home Page](https://github.com/raveenakumari24/smart-crop-recommendation-system-main/blob/master/static/homepage.png)

### 👨‍🌾 Generated Report
![Generated Report](https://github.com/raveenakumari24/smart-crop-recommendation-system-main/blob/master/static/report.png)

---

# Authors
1. Raveena Kumari
2. Shreya KV
3. Shristi

---
## How to Run

1. **Clone the repository**

```bash
git clone https://github.com/your-username/your-repo.git
cd smart-crop-recommendation
```
2. Create and activate virtual environment
```
python -m venv venv
# Windows
venv\Scripts\activate
# Linux / Mac
source venv/bin/activate
```

3. Install dependencies
```
pip install -r requirements.txt
```

5. Run the application
```
python app.py
```

7. Open your browser and visit: http://127.0.0.1:5000/

### **requirements.txt**

```txt
Flask==2.3.3
pandas==2.1.1
joblib==1.3.2
requests==2.32.0
deep-translator==1.11.1
