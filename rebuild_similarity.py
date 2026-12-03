
import pickle
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load the processed movie dataset
movies = pickle.load(open('movies.pkl', 'rb'))

print("Movie dataset loaded successfully!")
print("Total movies:", len(movies))

# Convert movie tags into numerical vectors
cv = CountVectorizer(max_features=5000, stop_words='english')

vectors = cv.fit_transform(movies['tags']).toarray()

print("Movie vectors generated successfully!")

# Calculate cosine similarity
similarity = cosine_similarity(vectors)

print("Similarity matrix generated successfully!")
print("Matrix shape:", similarity.shape)

# Save the similarity matrix
pickle.dump(similarity, open('similarity.pkl', 'wb'))

print("similarity.pkl created successfully!")
