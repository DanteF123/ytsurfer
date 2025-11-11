from flask import Flask, jsonify
from flask_cors import CORS
import os
import dotenv
from mysql_helper import MySQLHelper

# Load environment variables
dotenv.load_dotenv()

# Create Flask application instance
app = Flask(__name__)

# Enable CORS (Cross-Origin Resource Sharing) so frontend can call the API
CORS(app)

# Basic route to test if Flask is working
@app.route('/')
def hello():
    return jsonify({"message": "Flask server is running!"})

# Health check endpoint
@app.route('/api/health')
def health():
    return jsonify({"status": "healthy"})

# Endpoint to get a random video ID from the database
@app.route('/api/videos/random', methods=['GET'])
def get_random_video():
    mysql = MySQLHelper()
    try:
        # Connect to the database
        mysql.connect()
        
        # Query to get a random video_id from the video table
        query = "SELECT video_id FROM video ORDER BY RAND() LIMIT 1"
        result = mysql.execute(query)
        
        # Close the connection
        mysql.close()
        
        # Check if we got a result
        if result and len(result) > 0:
            video_id = result[0][0]  # result is a tuple, get the first element
            return jsonify({"video_id": video_id})
        else:
            return jsonify({"error": "No videos found in database"}), 404
            
    except Exception as e:
        # Make sure to close connection even if there's an error
        try:
            mysql.close()
        except:
            pass
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Run the Flask app
    # debug=True enables auto-reload on code changes
    app.run(debug=True, port=5000)

