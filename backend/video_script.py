from googleapiclient.discovery import build
from random import shuffle
import os
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import random
from datetime import datetime, timedelta
import traceback
import json
import re
import dotenv
import wonderwords

# Remove the API_KEY constant and add these instead
SCOPES = ['https://www.googleapis.com/auth/youtube.force-ssl']

video_ids = set()
dotenv.load_dotenv()

API_KEY = os.getenv('YOUTUBE_API_KEY')

def get_random_datetime():
    start_date = datetime(2009, 1, 1)
    end_date = datetime.now()
    random_days = random.randint(0, (end_date - start_date).days)
    random_time = timedelta(
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
        seconds=random.randint(0, 59)
    )
    random_date = start_date + timedelta(days=random_days) + random_time
    return random_date.strftime('%Y-%m-%dT%H:%M:%SZ')

def get_credentials():
    print("Please authenticate in the browser window that will open...")
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
    credentials = flow.run_local_server(port=0)
    print("Authentication successful!")
    return credentials

def parse_duration(duration):
    """
    Parse YouTube ISO 8601 duration format (e.g., PT23M49S, PT1H23M49S, PT49S)
    Returns tuple (hours, minutes, seconds)
    """
    # Remove PT prefix
    duration = duration.replace('PT', '')
    
    hours = 0
    minutes = 0
    seconds = 0
    
    # Extract hours if present
    if 'H' in duration:
        hours_match = re.search(r'(\d+)H', duration)
        if hours_match:
            hours = int(hours_match.group(1))
    
    # Extract minutes if present
    if 'M' in duration:
        minutes_match = re.search(r'(\d+)M', duration)
        if minutes_match:
            minutes = int(minutes_match.group(1))
    
    # Extract seconds if present
    if 'S' in duration:
        seconds_match = re.search(r'(\d+)S', duration)
        if seconds_match:
            seconds = int(seconds_match.group(1))
    
    return hours, minutes, seconds


def get_videos():
    try:
        while True:
            global video_ids

            # print("Getting credentials...")
            # credentials = get_credentials()
            print("Building YouTube client...")
            youtube = build('youtube', 'v3',  developerKey = API_KEY)
            print("YouTube client built successfully!")
                    # Connect to MySQL only when needed, after YouTube API setup

            # Generate random date between 2009 and now
            start_date = datetime(2013, 1, 1)  # YouTube launch date
            end_date = datetime.now()
            time_between_dates = end_date - start_date
            days_between_dates = time_between_dates.days
            random_days = random.randrange(days_between_dates)
            random_date = start_date + timedelta(days=random_days)
            random_word = wonderwords.RandomWord()
            search_params = {
                        'part': 'id',
                        'maxResults': 50,
                        'type': 'video',
                        'safeSearch': 'none',
                        'relevanceLanguage': 'en',
                        'eventType': 'none',
                        'order': 'date',
                        'q':random_word.word(),
                        'publishedBefore': get_random_datetime(),
                        'videoEmbeddable':'true'
                    }
            print("search params", search_params)
                
            search_request = youtube.search().list(**search_params)
            search_response = search_request.execute()

            print("search response", search_response)
            # Get all video IDs from search
            batch_video_ids = [item['id']['videoId'] for item in search_response.get('items', [])]
            print("batch video ids", batch_video_ids)

            # Get video details including category and channel info
            if batch_video_ids:
                video_request = youtube.videos().list(
                    part='snippet,status,contentDetails',
                    id=','.join(batch_video_ids)
                )
                video_response = video_request.execute()
                
                # Import MySQL only when we actually have videos to insert
                from mysql_helper import MySQLHelper
                mysql = MySQLHelper()
                mysql.connect()
                
                # Filter videos
                for video in video_response.get('items', []):

                    if (video['snippet'].get('liveBroadcastContent', 'none') == 'none' and video['status'].get('embeddable', True)):  # Exclude licensed content
                        print("video", video)
                        video_ids.add(video['id'])
                        tags = video['snippet'].get('tags', [])
                        title = video['snippet'].get('title', '')
                        video_id = video['id']
                        category_id = video['snippet'].get('categoryId', '')
                        embeddable = video['status'].get('embeddable', True)
                        channel_title = video['snippet'].get('channelTitle', '')

                        duration = video['contentDetails'].get('duration', '')
                        hours, minutes, seconds = parse_duration(duration)
                        duration = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
                        uploaded_at = datetime.strptime(video['snippet'].get('publishedAt', ''), '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d %H:%M:%S')
                        
                        query = "INSERT INTO video (video_id, title, tags, category_id, channel_title, duration, uploaded_at) VALUES (%s, %s, %s, %s, %s, %s, %s)"
                        params = (video_id, title, json.dumps(tags), int(category_id), channel_title, duration, uploaded_at)
                        
                        try:
                            mysql.execute(query, params)
                            mysql.commit()
                        except Exception as e:
                            print(f"Error inserting video -{str(e)}")
                            continue
                
                mysql.close()
            
            
    except Exception as e:
        print(f"Error in script -{str(e)}")

get_videos()