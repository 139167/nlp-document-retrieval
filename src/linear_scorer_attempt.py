import torch
from torch import nn
from torch.autograd import Variable
import nltk
from nltk.stem import PorterStemmer
from nltk.corpus import stopwords
import os
import warnings

warnings.filterwarnings("ignore")

stemmer = PorterStemmer()
stop_words = set(stopwords.words('english'))

def preprocess_text(text):
    tokens = nltk.word_tokenize(text.lower())
    tokens = [stemmer.stem(token) for token in tokens if token.isalnum()]
    tokens = [token for token in tokens if token not in stop_words]
    return tokens

def explore_directory(directory, encodings=['utf-8', 'latin-1','utf-16','ansi','unicode']):
    texts = []
    if not os.path.exists(directory):
        print(f"Error: Directory '{directory}' does not exist.")
        return texts

    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(".txt"):
                file_path = os.path.join(root, file)
                file_name = os.path.splitext(file)[0]
                for encoding in encodings:
                    try:
                        with open(file_path, 'r', encoding=encoding) as f:
                            content = f.read()
                            texts.append((file_name, content))
                            break
                    except IOError:
                        print(f"Error: Unable to open file {file_path} with encoding '{encoding}'.")
    return texts

def explore_documents(directory):
    directory_path = "./"+str(directory)+"/"
    return explore_directory(directory_path)

def main():
    documents = explore_documents("Files")

    if not documents:
        print("No valid documents found.")
        return
    else:
        preprocessed_docs = [(name, preprocess_text(doc)) for name, doc in documents]

        class RetrievalKernel(nn.Module):
            def __init__(self, input_size, output_size):
                super(RetrievalKernel, self).__init__()
                self.linear = nn.Linear(input_size, output_size)

            def forward(self, query_vector):
                return self.linear(query_vector)

        input_size = len(set([token for _, doc in preprocessed_docs for token in doc]))
        output_size = len(set([name for name, _ in documents]))
        retrieval_kernel = RetrievalKernel(input_size, output_size)

        query = input("Searching Keywords: ")

        if not query:
            print("No keywords provided.")
            return
        else:
            preprocessed_query = preprocess_text(query)
            query_keywords = set(preprocessed_query)

            query_vector = torch.zeros(input_size)
            for i, (_, doc) in enumerate(preprocessed_docs):
                for token in doc:
                    if token in query_keywords:
                        query_vector[i] += 1

            query_vector = Variable(query_vector.view(1, -1).type(torch.FloatTensor))

            scores = retrieval_kernel(query_vector)
            scores_list = scores.squeeze().tolist()
            for i, score in enumerate(scores_list):
                doc_name = documents[i][0]
                print(f"Document: {doc_name}, Score: {score}") # The score is calculated through Term Frequency(TF) Method
                print("---------------")

if __name__=="__main__":
    main()
