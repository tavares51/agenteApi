from langchain.document_loaders import TextLoader

def load_file(file):
    path = f"/tmp/{file.filename}"
    with open(path, "wb") as f:
        f.write(file.file.read())
    loader = TextLoader(path)
    return loader.load()
