# train_model.py
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import joblib

def train_resume_model():
    # Example training data
    data = pd.DataFrame({
        'text': [
            'Python developer with Flask experience',
            'Data scientist skilled in machine learning',
            'Java backend engineer with Spring Boot',
            'Marketing manager with SEO expertise'
        ],
        'label': ['Python Developer', 'Data Scientist', 'Java Developer', 'Marketing Manager']
    })

    vectorizer = TfidfVectorizer()
    X = vectorizer.fit_transform(data['text'])
    y = data['label']

    model = MultinomialNB()
    model.fit(X, y)

    # Save the trained model and vectorizer
    joblib.dump(model, 'resume_model.pkl')
    joblib.dump(vectorizer, 'vectorizer.pkl')
    print("✅ Model training complete. Files saved: resume_model.pkl, vectorizer.pkl")

# Run only if executed directly
if __name__ == "__main__":
    train_resume_model()
