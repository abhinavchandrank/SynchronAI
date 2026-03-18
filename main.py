from src.webapp import WebAppUI

if __name__ == "__main__":
    webapp = WebAppUI(
        embedding_model="nomic-embed-text:137m-v1.5-fp16",
        language_model="llama3.2:3b",
    )
    webapp.run()
