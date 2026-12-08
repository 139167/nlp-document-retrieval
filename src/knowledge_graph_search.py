import pandas as pd
import os
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Defining Paper Structure
class Paper:
    def __init__(self, title, abstract, author):
        self.title = title
        self.abstract = abstract
        self.author = author

    @classmethod
    def add_paper(cls, title, abstract, author):
        paper_list.append(cls(title, abstract, author))

    def __str__(self):
        return f"Title: {self.title}\nAuthor: {self.author}\nAbstract: {self.abstract}\n"

paper_list = []

def read_txt_files(directory):
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(".txt"):
                file_path = os.path.join(root, file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    title = lines[0].strip()
                    abstract = ''.join(lines[2:]).strip()
                    author = lines[1].strip()
                    Paper.add_paper(title, abstract, author)

directory = './Files/'
read_txt_files(directory)

# Defining Init Program
def init(pth):
    df_chunk = pd.read_csv(pth, chunksize=100000)
    res_chunk = []
    cnt = 1
    for chunk in df_chunk:
        res_chunk.append(chunk)
        print("Loading Chunk " + str(cnt) + " Success!")
        cnt += 1
    res_df = pd.concat(res_chunk)
    return res_df

# This is an old Init Program
def init_un_modified(pth):
    res_df = pd.read_csv(pth)
    return res_df

# Defining Main Function
def search_graph(df, query):
    search_results = pd.DataFrame()
    if not query:
        return None
    else:
        df['实体'] = df['实体'].fillna('')
        search_results = pd.concat([search_results, df[df['实体'].str.contains(query, case=False)]])
        if search_results.empty:
            return None
        else:
            value_list = search_results['实体'].tolist()
            unique_values = list(set(value_list))
            unique_values.append(query)
            return unique_values


if __name__ == "__main__":
    dataFrame = init("./ownthink_knowledge_graph.csv")
    os.system("cls")
    while True:
        search_res = search_graph(df=dataFrame, query=input("Input Searching Query: "))
        
        query_text = " ".join(list(search_res))
        query_tokens = word_tokenize(query_text)
        paper_texts = [" ".join([paper.title, paper.abstract, paper.author]) for paper in paper_list]
        texts = [query_text] + paper_texts
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(texts)
        similarity_scores = cosine_similarity(tfidf_matrix[0], tfidf_matrix[1:]) # This one calculate the scores through TF-IDF Method within Cosine Similarity Method
        
        for i, paper in enumerate(paper_list):
            similarity = similarity_scores[0, i]
            print(f"Title: {paper.title}")
            print(f"Similarity Score: {similarity}")
            print("----------")