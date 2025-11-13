import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from textblob import TextBlob
import nltk

# Download required NLTK data (only needs to be done once)
try:
    nltk.data.find('sentiment/vader_lexicon')
except LookupError:
    nltk.download('vader_lexicon')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

from nltk.corpus import stopwords

# Sample User Listening History Data
user_history_data = {
    'user_id': [1, 1, 1, 1, 1, 2, 2, 2, 2, 2],
    'song_id': [101, 102, 103, 104, 105, 201, 202, 203, 204, 205],
    'song_name': ['Happy Day', 'Sad Ballad', 'Energetic Pop', 'Relaxing Piano', 'Uplifting Anthem',
                  'Melancholy Song', 'Driving Beat', 'Calm Melody', 'Intense Rock', 'Peaceful Tune'],
    'artist': ['Artist A', 'Artist B', 'Artist C', 'Artist A', 'Artist D',
               'Artist E', 'Artist F', 'Artist G', 'Artist H', 'Artist I'],
    'genre': ['Pop', 'Classical', 'Pop', 'Classical', 'Pop',
              'Classical', 'Rock', 'Classical', 'Rock', 'Classical']
}

user_history_df = pd.DataFrame(user_history_data)

# Sample Social Media Sentiment Data (Simulated)
social_media_data = {
    'timestamp': ['2024-01-01 10:00:00', '2024-01-01 12:00:00', '2024-01-01 14:00:00'],
    'text': ['Feeling great today!', 'A bit down, but trying to stay positive.', 'Super excited about the weekend!']
}

social_media_df = pd.DataFrame(social_media_data)

# --- Sentiment Analysis Functions ---
def analyze_sentiment_vader(text):
    analyzer = SentimentIntensityAnalyzer()
    scores = analyzer.polarity_scores(text)
    return scores['compound']

def analyze_sentiment_textblob(text):
    analysis = TextBlob(text)
    return analysis.sentiment.polarity

# Apply sentiment analysis to social media data
social_media_df['sentiment_vader'] = social_media_df['text'].apply(analyze_sentiment_vader)
social_media_df['sentiment_textblob'] = social_media_df['text'].apply(analyze_sentiment_textblob)

# Combine sentiment scores (you can adjust weights as needed)
social_media_df['overall_sentiment'] = (social_media_df['sentiment_vader'] + social_media_df['sentiment_textblob']) / 2

# Calculate average sentiment
average_sentiment = social_media_df['overall_sentiment'].mean()

# --- Content-Based Recommendation (Simplified) ---
def content_based_recommendation(user_id, user_history_df, average_sentiment):
    user_songs = user_history_df[user_history_df['user_id'] == user_id]['song_name'].tolist()
    all_songs = user_history_df['song_name'].tolist()
    stop_words = set(stopwords.words('english'))

    tfidf_vectorizer = TfidfVectorizer(stop_words=stop_words)
    tfidf_matrix = tfidf_vectorizer.fit_transform(all_songs)

    user_song_indices = [all_songs.index(song) for song in user_songs if song in all_songs]
    user_profile = tfidf_matrix[user_song_indices].mean(axis=0)

    cosine_similarities = cosine_similarity(user_profile, tfidf_matrix).flatten()
    related_song_indices = cosine_similarities.argsort()[::-1][1:6]  # Top 5 most similar, excluding the user's own songs

    recommended_songs = user_history_df['song_name'].iloc[related_song_indices].tolist()

    # Adjust recommendations based on sentiment
    if average_sentiment > 0.2:  # Positive sentiment
        recommended_songs = [song for song in recommended_songs if 'Happy' in song or 'Uplifting' in song]
    elif average_sentiment < -0.2:  # Negative sentiment
        recommended_songs = [song for song in recommended_songs if 'Sad' in song or 'Melancholy' in song]

    return recommended_songs

# Example Usage
user_id = 1
recommendations = content_based_recommendation(user_id, user_history_df, average_sentiment)
print(f"Recommended songs for user {user_id}: {recommendations}")