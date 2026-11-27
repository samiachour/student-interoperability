from fastapi.testclient import TestClient
from app.main import app
from app.database import engine, Base


client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_graphql_query_and_mutation():
    mutation = client.post("/graphql", json={"query":
        'mutation { createStudent(matricule:"GQL-001", nom:"Graph", prenom:"QL", email:"gql@test.example", classe:"L3") { id nom } }'})
    assert mutation.status_code == 200
    assert "errors" not in mutation.json()
    query = client.post("/graphql", json={"query": "{ students { matricule nom prenom } }"})
    assert "Graph" in query.text
