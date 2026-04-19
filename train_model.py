import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
texts = [
    "I want a refund for my order",
    "Please refund my money",
    "The product is broken I want refund",
    "Cancel my order now",
    "I want to cancel my purchase",
    "Stop my order before shipping",
    "Where is my order",
    "Track my order",
    "Order not delivered yet",
    "Product is defective",
    "Item arrived damaged",
    "Received broken product",
    "I have a question about warranty",
    "Need help with product",
    "General inquiry about order"
]

labels = [
    "refund","refund","refund",
    "cancellation","cancellation","cancellation",
    "general","general","general",
    "defect","defect","defect",
    "general","general","general"
]

os.makedirs("models", exist_ok=True)

vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(texts)

model = LogisticRegression()
model.fit(X, labels)

joblib.dump(model, "models/model.pkl")
joblib.dump(vectorizer, "models/vectorizer.pkl")

print(" Model and vectorizer saved inside /models folder")