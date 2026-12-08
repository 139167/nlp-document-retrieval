import torch
from torch import nn
import nltk
from nltk.stem import PorterStemmer
from nltk.corpus import stopwords
from transformers import GPT2Tokenizer, GPT2Model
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
    return tokens

def get_document_embeddings(documents):
    document_embeddings = []
    for doc in documents:
        encoded_input = tokenizer.encode(" ".join(doc), return_tensors='pt').to(device)
        with torch.no_grad():
            embeddings = model(encoded_input)[0][:, 0, :]
        document_embeddings.append(embeddings)
    return torch.cat(document_embeddings, dim=0).to(device)


class RetrievalKernel(nn.Module):
    def __init__(self, input_size, output_size):
        super(RetrievalKernel, self).__init__()
        self.linear = nn.Linear(input_size, output_size).to(device)

    def forward(self, query_vector):
        return self.linear(query_vector)

def main():
    directory = "./Files/"

    documents = read_text_files(directory)

    preprocessed_docs = [preprocess_text(doc) for doc in documents]

    document_embeddings = get_document_embeddings(preprocessed_docs).to(device)

    input_size = model.config.hidden_size
    output_size = len(documents)
    retrieval_kernel = RetrievalKernel(input_size, output_size).to(device)

    query = input("Enter your search query: ")

    preprocessed_query = preprocess_text(query)

    encoded_query = tokenizer.encode(" ".join(preprocessed_query), return_tensors='pt').to(device)

    with torch.no_grad():
        query_embedding = model(encoded_query)[0][:, 0, :]
    
    query_vector = query_embedding.repeat(document_embeddings.size(0), 1).to(device)
    scores = retrieval_kernel(query_vector)

    for i, score in enumerate(scores[0]):
        most_similar_doc = documents[i].split(":")[0].strip()
        print(f"Most similar document: {most_similar_doc}, Score: {score.item()}") # This stuff also calculate the score through Term Frequency(TF) Method

if __name__ == "__main__":
    main()
