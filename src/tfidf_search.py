import torch
from torch import nn
import nltk
from nltk.stem import PorterStemmer
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os
import warnings

warnings.filterwarnings("ignore")

stemmer = PorterStemmer()
stop_words = set(stopwords.words('english'))

def preprocess_text(text):
    tokens = nltk.word_tokenize(text.lower())
    tokens = [stemmer.stem(token) for token in tokens if token.isalnum()]
    tokens = [token for token in tokens if token not in stop_words]
    return " ".join(tokens)

def explore_directory(directory):
    texts = []
    if not os.path.exists(directory):
        print(f"Error: Directory '{directory}' does not exist.")
        return texts

    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(".txt"):
                file_path = os.path.join(root, file)
                file_name = os.path.splitext(file)[0]
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        texts.append((file_name, content))
                except IOError:
                    print(f"Error: Unable to open file {file_path} with encoding 'utf-8'.")
    return texts

def main():
    directory = "./Files/"
    documents = explore_directory(directory)

    if not documents:
        print("No valid documents found.")
        return
    else:
        preprocessed_docs = [preprocess_text(doc) for _, doc in documents]
        query = input("Searching Keywords: ")

        if not query:
            print("No keywords provided.")
            return
        else:
            preprocessed_query = preprocess_text(query)

            vectorizer = TfidfVectorizer()
            tfidf_matrix = vectorizer.fit_transform(preprocessed_docs + [preprocessed_query])

            query_vector = tfidf_matrix[-1]  # The last row corresponds to the query
            document_vectors = tfidf_matrix[:-1]  # The rest are document vectors

            similarity_scores = cosine_similarity(query_vector, document_vectors)

            for i, score in enumerate(similarity_scores[0]):
                doc_name = documents[i][0]
                print(f"Document: {doc_name}, Score: {score:.4f}") # The score is calculated through TF-IDF and Cosine Similarity
                print("---------------")

if __name__ == "__main__":
    main()
