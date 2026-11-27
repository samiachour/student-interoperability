# Student Interoperability

Application pédagogique Python démontrant REST, gRPC et GraphQL sur les mêmes données,
modèles, règles métier et services. La base est SQLite et le frontend est HTML/Bootstrap.

## Architecture

```
Frontend / REST / gRPC / GraphQL
               ↓
         Couche Service
               ↓
         Repository
               ↓
           SQLite
```

REST, gRPC et GraphQL utilisent tous les classes `StudentService`, `SubjectService`,
`GradeService` et `ResultService`. Seules les couches de transport diffèrent.

## Installation

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python scripts/generate_grpc.py
python scripts/seed.py
```

## Lancer l'application

REST, GraphQL et interface web :

```powershell
python -m uvicorn app.main:app --reload
```

Ouvrir <http://127.0.0.1:8000>, Swagger sur <http://127.0.0.1:8000/docs> et GraphQL
sur <http://127.0.0.1:8000/graphql>.

Serveur gRPC dans un autre terminal :

```powershell
python app/grpc/server.py
python app/grpc/client.py
```

Docker :

```powershell
docker compose up --build
```

## Exemples REST

```bash
curl http://127.0.0.1:8000/api/students
curl http://127.0.0.1:8000/api/students/1
curl http://127.0.0.1:8000/api/students/1/results

curl -X POST http://127.0.0.1:8000/api/students \
  -H "Content-Type: application/json" \
  -d '{"matricule":"2026-099","nom":"Dupont","prenom":"Jean","email":"jean@example.com","classe":"L3"}'
```

## Exemples GraphQL

```graphql
query {
  students { id matricule nom prenom }
}
```

```graphql
query {
  studentResult(id: 1) {
    student { nom prenom }
    average
    weightedAverage
    credits
    validatedSubjects { code name }
  }
}
```

Le nom GraphQL utilise `name` dans les exemples du sujet ; l'implémentation exposée utilise
`nom`, conforme au modèle français.

## Tests

```powershell
pytest -q
```

## Comparaison pédagogique

| REST | gRPC | GraphQL |
|---|---|---|
| HTTP/JSON, ressources | HTTP/2, Protobuf, appels RPC | HTTP/JSON, graphe de données |
| Contrats endpoints | Contrats `.proto` fortement typés | Schéma requête/réponse |
| Simple pour le web | Efficace pour les services | Champs sélectionnés par le client |
| Découverte par URL/OpenAPI | Découverte via `.proto` | Introspection |

REST convient aux APIs publiques, gRPC aux communications entre services et GraphQL aux
frontends qui ont besoin de requêtes flexibles. Les tailles de payload et performances
dépendent du matériel, du réseau et du scénario.
