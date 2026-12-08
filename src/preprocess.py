import os
import zipfile
from docx import Document
import magic
import win32com.client

class LiteratureManager:
    def __init__(self, root_dir):
        self.root_dir = root_dir

    def explore_directory(self, directory):
        file_paths = []
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.endswith(".txt"):
                    file_path = os.path.join(root, file)
                    file_paths.append(file_path)
        return file_paths

    def search_files(self, query):
        if not query:
            print("No search query provided.")
            return []

        matching_files = []
        for root, dirs, files in os.walk(self.root_dir):
            for file in files:
                if file.endswith(".txt"):
                    file_path = os.path.join(root, file)
                    file_name = os.path.splitext(file)[0]
                    if query.lower() in file_name.lower():
                        matching_files.append(file_path)

        if not matching_files:
            print("No matching files found.")

        return matching_files

    def convert_doc_to_docx(self, doc_file):
        docx_file = os.path.splitext(doc_file)[0] + ".docx"
        try:
            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False
            doc = word.Documents.Open(doc_file)
            doc.SaveAs2(docx_file, FileFormat=16)  # FileFormat=16 for DOCX format
            doc.Close()
            word.Quit()
            return docx_file
        except Exception as e:
            print(f"Error occurred while converting '{doc_file}' to DOCX: {str(e)}")
            return None

    def create_txt_from_docx(self, docx_file):
        txt_file = os.path.splitext(docx_file)[0] + ".txt"
        try:
            doc = Document(docx_file)
            content = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            with open(txt_file, 'w', encoding='utf-8') as f:
                f.write(content)
            return txt_file
        except Exception as e:
            print(f"Error occurred while processing '{docx_file}': {str(e)}")
            return None

    def preprocess_documents(self):
        doc_files = []
        docx_files = []

        for root, dirs, files in os.walk(self.root_dir):
            for file in files:
                if file.endswith(".doc"):
                    doc_file = os.path.join(root, file)
                    docx_file = self.convert_doc_to_docx(doc_file)
                    if docx_file:
                        docx_files.append(docx_file)
                elif file.endswith(".docx"):
                    docx_file = os.path.join(root, file)
                    docx_files.append(docx_file)

        for docx_file in docx_files:
            txt_file = self.create_txt_from_docx(docx_file)
            if txt_file:
                doc_files.append(txt_file)

        return doc_files

manager = LiteratureManager('./Files/')
files = manager.explore_directory(manager.root_dir)
doc_files = manager.preprocess_documents()

if doc_files:
    files.extend(doc_files)

query = input("Enter your search query: ")
results = manager.search_files(query)
if results:
    print("Matching files:")
    for result in results:
        print(result)
