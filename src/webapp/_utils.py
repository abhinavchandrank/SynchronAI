from ..engine import DataEngine, RAGEngine


def populate_vectorstore(rag_engine: RAGEngine, data_engine: DataEngine):
    """Only call this during your first execution, to create your vectorstore."""
    data = []
    for x in data_engine.datastore:
        writable = f"Subject: {x.subject}\nQuestion: {x.question}\nOptions: {', '.join(x.options)}\nAnswer: {x.answer}"
        data.append(writable)
    rag_engine.add_data(data)
