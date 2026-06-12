from flask import Flask, render_template, request, jsonify
import pandas as pd
from datetime import datetime

app = Flask(__name__, template_folder='templates')  # Correct template setup
app.config['STATIC_FOLDER'] = 'static' # Enable static file serving

# Load the CSV data
df = pd.read_csv('tmr_data.csv') 
df['checkin_time'] = pd.to_datetime(df['checkin_time'])
df['checkout_time'] = pd.to_datetime(df['checkout_time'])
df['date_'] = df['checkin_time'].dt.date

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/locate', methods=['POST'])
def locate():
    tmr_wallet = request.json['tmr_wallet']
    date = request.json['date']

    # Convert date string to datetime
    search_date = datetime.strptime(date, '%Y-%m-%d').date()

    # Filter data based on TMR wallet and date
    filtered_df = df[(df['tmr_wallet'] == int(tmr_wallet)) & (df['date_'] == search_date)]

    if filtered_df.empty:
        return jsonify({'error': 'No data found for the given TMR wallet and date.'}), 404

    # Sort by check-in time
    filtered_df = filtered_df.sort_values('checkin_time')

    # Prepare data for the map and summary table
    locations = filtered_df.apply(lambda row: {
        'date_': row['date_'].strftime('%Y-%m-%d'),
        'region': row['region'],
        'dh_code': row['dh_code'],
        'distributor_house_name': row['distributor_house_name'],
        'tmr_wallet': row['tmr_wallet'],
        'tmr_name': row['tmr_name'],
        'agent_name': row['agent_name'],
        'agent_wallet': row['agent_wallet'],
        'activity_lat': row['activity_lat'],
        'activity_long': row['activity_long'],
        'checkin_time': row['checkin_time'].strftime('%Y-%m-%d %H:%M:%S'),
        'checkout_time': row['checkout_time'].strftime('%Y-%m-%d %H:%M:%S'),
        'activity_distance_in_meter': row['activity_distance_in_meter'],
        'under_distance_in_meter': row['under_distance_in_meter']
    }, axis=1).tolist()

    return jsonify(locations) 

if __name__ == '__main__':
    app.run(debug=True)
