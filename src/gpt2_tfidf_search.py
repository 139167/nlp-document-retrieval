import torch
from torch import nn
import nltk
from nltk.stem import PorterStemmer
from nltk.corpus import stopwords
from transformers import GPT2Tokenizer, GPT2Model
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
model = GPT2Model.from_pretrained('gpt2')

device = torch.device("cpu")

stemmer = PorterStemmer()
stop_words = set(stopwords.words('english'))

def read_text_files(directory, encodings=['utf-8', 'latin-1','utf-16','unicode','ascii','uft-32']):
    file_contents = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(".txt"):
                file_path = os.path.join(root, file)
                for encoding in encodings:
                    try:
                        with open(file_path, 'r', encoding=encoding) as f:
                            content = f.read()
                            file_contents.append(content)
                            break
                    except UnicodeDecodeError as e:
                        print(f"Error: Unable to decode file '{file_path}' with encoding '{encoding}': {str(e)}")
                        break
                    except IOError as e:
                        print(f"Error: Unable to open file '{file_path}': {str(e)}")
                        break
    return file_contents

def preprocess_text(text):
    tokens = nltk.word_tokenize(text.lower())
    tokens = [stemmer.stem(token) for token in tokens if token.isalnum()]
    tokens = [token for token in tokens if token not in stop_words]
    return " ".join(tokens)

def main():
    directory = "./Files/"

    documents = read_text_files(directory)

    preprocessed_docs = [preprocess_text(doc) for doc in documents]

    query = input("Enter your search query: ")

    preprocessed_query = preprocess_text(query)

    all_texts = preprocessed_docs + [preprocessed_query]

    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(all_texts)

    query_vector = tfidf_matrix[-1]  # The last row corresponds to the query
    document_vectors = tfidf_matrix[:-1]  # The rest are document vectors

    similarity_scores = cosine_similarity(query_vector, document_vectors)

    for i, score in enumerate(similarity_scores[0]):
        most_similar_doc = documents[i].split(":")[0].strip()
        print(f"Most similar document: {most_similar_doc}, Score: {score:.4f}") # The score is calculated through TF-IDF and Cosine Similarity

if __name__ == "__main__":
    main()
