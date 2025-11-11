
// Global variable to store YouTube player instance
let ytPlayer = null;
let set = new Set()

// This function is called automatically by YouTube IFrame API when it's ready
function onYouTubeIframeAPIReady() {
  // If DOM is already loaded, initialize immediately
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializePlayer);
  } else {
    // DOM is already ready
    initializePlayer();
  }
}

// Function to fetch a random video ID from the Flask API
async function getRandomVideoIdFromAPI() {
  const API_URL = CONFIG.getApiUrl(CONFIG.API_ENDPOINTS.RANDOM_VIDEO);
  
  try {
    const response = await fetch(API_URL);
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const data = await response.json();

    if (data.video_id in set){
        return getRandomVideoIdFromAPI()
    }

    else{
        set.add(data.video_id)

        console.log(set);
        return data.video_id;
    }

  } catch (error) {
    console.error('Error fetching video from API:', error);
    // Return null to indicate API call failed
    return null;
  }
}

// Function to reroll video (accessible globally for event handlers)
async function rerollVideo() {
  // Get video ID from API
  const videoId = await getRandomVideoIdFromAPI();
  
  if (!videoId) {
    console.error('Failed to fetch video from API');
    alert('Unable to fetch video. Please make sure the Flask server is running.');
    return;
  }
  
  // Load the new video into the player
  if (ytPlayer && ytPlayer.loadVideoById) {
    ytPlayer.loadVideoById(videoId);
  }
}

// Initialize the YouTube player and set up event listeners
function initializePlayer() {
  const rerollButton = document.getElementById('play-btn');

  // Create YouTube player instance
  ytPlayer = new YT.Player('youtube-player', {
    height: 600,
    width: 1200,
    playerVars: {
      autoplay: 1,
      controls: 1,
      rel: 0,
      modestbranding: 1
    },
    events: {
      'onStateChange': onPlayerStateChange,
      'onReady': onPlayerReady
    }
  });

  // Add event listener to the button
  rerollButton.addEventListener('click', rerollVideo);
}

// Called when the YouTube player is ready
function onPlayerReady(event) {
  // Load initial random video once player is ready
  rerollVideo();
}

// Called when the player's state changes (playing, paused, ended, etc.)
function onPlayerStateChange(event) {
  // YT.PlayerState.ENDED = 0 (video has finished playing)
  if (event.data === YT.PlayerState.ENDED) {
    console.log('Video ended, loading next random video...');
    // Automatically reroll when video ends
    rerollVideo();
  }
}
