from flask import Flask, render_template, request, redirect, url_for, jsonify,session,make_response
import json
from twilio.rest import Client
from prac import make_call
from flask_babel import Babel
import os

app = Flask(__name__)

# Twilio configuration and other setup
account_sid = "AC40d6fd1169eddf937f4a4e36c6c00484"
auth_token = "e777307a36197b529b4e2c6171476b8b"
client = Client(account_sid, auth_token)
twilio_number = '+15183135102'
app.secret_key = 'AGRI'

# Sample user data
users = {
    'Tilak': 'tilak2004',
    'raghava': 'raghava'
}

# Sample JSON data for state crops and soil fertility labs
state_crops = {
    "Telangana": {
        "districts": ["Nizamabad", "Khammam", "Hyderabad", "Warangal"],
        "Nizamabad": {
            "LABNAME": "AMC BHODHAN",
            "ADDRESS": "bhondhan mandal,503185",
            "PHONE NO": "7284854951",
            "EMAIL": "bhondhan@gmail.com",
            "LAT": 18.6725,  # Latitude
            "LNG": 78.0941  # Longitude
        },
        "Khammam": {
            "LABNAME": "SOIL TESTING LAB",
            "ADDRESS": "Yellandu road,Shivayagudem",
            "PHONE NO": "7256464758",
            "EMAIL": "abccccccc@gmail.com",
            "LAT": 17.2473,
            "LNG": 80.1437
        },
        "Hyderabad": {
            "LABNAME": "VNR TESTING LAB",
            "ADDRESS": "bhachupally mandal,500085",
            "PHONE NO": "8954561238",
            "EMAIL": "vnrvjiet@gmail.com",
            "LAT": 17.3850,
            "LNG": 78.4867
        },
        "Warangal": {
            "LABNAME": "ABC LAB",
            "ADDRESS": "bhondhan mandal,503185",
            "PHONE NO": "7284854951",
            "EMAIL": "bhondhan@gmail.com",
            "LAT": 17.9781,
            "LNG": 79.5941
        }
    },
    "AndhraPradesh": {
        "districts": ["Kakinada", "EastGodavari", "Vizag"],
        "Kakinada": {
            "LABNAME": "Soil testing lab",
            "ADDRESS": "samarlakota,500340",
            "PHONE NO": "7456789541",
            "EMAIL": "kakinada@gmail.com",
            "LAT": 16.9891,
            "LNG": 82.2475
        },
        "EastGodavari": {
            "LABNAME": "AMCSTL",
            "ADDRESS": "Rajamahendravaram,533100",
            "PHONE NO": "1542367854",
            "EMAIL": "eastgov@gmail.com",
            "LAT": 17.0005,
            "LNG": 81.8040
        },
        "Vizag": {
            "LABNAME": "Mobile STL",
            "ADDRESS": "kotinamallenapalem,500041",
            "PHONE NO": "7284854951",
            "EMAIL": "vizag@gmail.com",
            "LAT": 17.6868,
            "LNG": 83.2185
        }
    }
}
state_seasons = {
    "Telangana": {
        "seasons": ["summer", "winter", "rainy", "autumn"],
        "summer": "Crops: Mangoes,\nWatermelons,\nMuskmelons,\nGroundnuts,\nChillies,\nBajra (Pearl Millet),\nMaize,\nSunflower,\n Sorghum.",
        "winter": "Crops: Wheat,\nBarley,\nChickpeas,\nSunflower,\nLinseed,\nMustard,\nCastor,\nTurmeric,\nGreen Peas.",
        "rainy": "Crops: Rice,\nMaize,\nCotton,\nJowar (Sorghum),\nGreen Gram,\nBlack Gram,\nRed Gram,\nGroundnut.",
        "autumn": "Crops: Paddy,\nSorghum,\nMaize,\nGreen Gram,\nBlack Gram,\nGroundnut,\nRed Gram,\nBengal Gram."
    },
    "AndhraPradesh": {
        "seasons": ["summer", "winter", "rainy", "autumn"],
        "summer": "Crops: Mangoes,\nWatermelons,\nMuskmelons,\nChillies,\nGroundnuts,\nBajra (Pearl Millet),\nMaize,\nSunflower,\nSorghum.",
        "winter": "Crops: Wheat,\nBarley,\nChickpeas,\nSunflower,\nLinseed, Mustard,\nCastor,\nTurmeric,\nGreen Peas.",
        "rainy": "Crops: Rice,\nMaize,\nCotton,\nJowar (Sorghum),\nGreen Gram,\nBlack Gram,\nRed Gram,\n Groundnut.",
        "autumn": "Crops: Paddy,\nSorghum,\nMaize,\nGreen Gram,\nBlack Gram,\nGroundnut,\nRed Gram,\nBengal Gram."
    }
}

state_regions = {
    "Telangana": {
        "regions": ["Khammam", "Bhadradri", "Rangareddy", "Adilabad"],
        "Khammam": "In this region Tomato=50rs perkg\nPotato=85rs perkg\nCucumber=25rs per kg",
        "Bhadradri": "In this region Tomato=50rs perkg\nPotato=85rs perkg\nCucumber=25rs per kg",
        "Rangareddy": "In this region Tomato=50rs perkg\nPotato=85rs perkg\nCucumber=25rs per kg",
        "Adilabad": "In this region Tomato=50rs perkg\nPotato=85rs perkg\nCucumber=25rs per kg"
    },
    "AndhraPradesh": {
        "regions": ["Amaravathi", "Vizag", "Rajamundry", "Vijayawada"],
        "Amaravathi": "In this region Tomato=50rs perkg\nPotato=85rs perkg\nCucumber=25rs per kg",
        "Vizag": "In this region Tomato=50rs perkg\nPotato=85rs perkg\nCucumber=25rs per kg",
        "Rajamundry": "In this region Tomato=50rs perkg\nPotato=85rs perkg\nCucumber=25rs per kg",
        "Vijayawada": "In this region Tomato=50rs perkg\nPotato=85rs perkg\nCucumber=25rs per kg"
    }
}

@app.route('/')
def index():
    session.pop('logged_in', None)
    session.pop('username', None)

    error_message = request.args.get('error_message', False)
    success_message = request.args.get('success_message', False)
    error_message_new_account = request.args.get('error_message_new_account', False)

    response = make_response(render_template('login.html', error_message=error_message, success_message=success_message, error_message_new_account=error_message_new_account))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'

    return response

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    if username in users and users[username] == password:
        session['logged_in'] = True
        session['username'] = username
        return redirect(url_for('dashboard', success_message=True, username=username))
    else:
        return redirect(url_for('index', error_message=True))

@app.route('/create_account', methods=['POST'])
def create_account():
    new_username = request.form['new_username']
    new_password = request.form['new_password']

    if new_username not in users:
        users[new_username] = new_password
        return redirect(url_for('index', success_message=True))
    else:
        return redirect(url_for('index', error_message_new_account=True))

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('index'))

    success_message = request.args.get('success_message', False)
    username = session.get('username')
    return render_template('index.html', crops=state_crops, username=username, success_message=success_message)

@app.route('/weather')
def weather():
    return render_template('weather.html')

@app.route('/soil')
def soil():
    return render_template('soil.html', labs=state_crops)

@app.route('/crops')
def crops():
    return render_template('crops.html')

@app.route('/market')
def market():
    return render_template('market.html')

@app.route('/fertilizers')
def fertilizers():
    return render_template('fertilizers.html')

@app.route('/irrigation')
def irrigation():
    return render_template('irrigation.html')

@app.route('/submit_crops', methods=['POST'])
def submit_crops():
    selected_state = request.form.get('state')
    selected_season = request.form.get('season')

    if selected_state in state_seasons and selected_season in state_seasons[selected_state]:
        seasons_info = state_seasons[selected_state][selected_season]
        seasons_info = seasons_info.replace('\n', '<br>')
    else:
        seasons_info = "No information available for this season."

    return render_template('crops_result.html', seasons_info=seasons_info)

@app.route('/get_seasons', methods=['POST'])
def get_seasons():
    selected_state = request.form.get('state')
    json_string = json.dumps(state_seasons[selected_state])
    return json_string

@app.route('/submit_soil', methods=['POST'])
def submit_soil():
    selected_state = request.form.get('state')
    selected_district = request.form.get('district')

    if selected_state in state_crops and selected_district in state_crops[selected_state]:
        district_info = state_crops[selected_state][selected_district]
        district_info = {k: v.replace('\n', '<br>') for k, v in district_info.items()}
    else:
        district_info = {"error": "No information available for this district."}

    return render_template('soil_result.html', district_info=district_info)

@app.route('/get_districts_soil', methods=['POST'])
def get_districts_soil():
    selected_state = request.form.get('state')
    districts_info = state_crops.get(selected_state, {}).get('districts', [])
    json_string = json.dumps({"districts": districts_info})
    return json_string

@app.route('/submit_regions', methods=['POST'])
def submit_regions():
    selected_state = request.form.get('state')
    selected_region = request.form.get('region')

    if selected_state in state_regions and selected_region in state_regions[selected_state]:
        region_info = state_regions[selected_state][selected_region]
        region_info = region_info.replace('\n', '<br>')
    else:
        region_info = "No information available for this district."

    return render_template('market_result.html', region_info=region_info)

@app.route('/get_regions', methods=['POST'])
def get_regions():
    selected_state = request.form.get('state')
    regions_info = state_regions.get(selected_state, {}).get('regions', [])
    json_string = json.dumps({"regions": regions_info})
    return json_string

@app.route('/users_json')
def get_users_json():
    return jsonify(users)

@app.route('/crops_json')
def get_crops_json():
    return jsonify(state_crops)

@app.route('/get_users')
def get_users():
    return render_template('users.html', users=users)

@app.route('/initiate_weather_call', methods=['POST'])
def initiate_weather_call():
    response = make_call()
    return response

if __name__ == '__main__':
    app.run(debug=True)
