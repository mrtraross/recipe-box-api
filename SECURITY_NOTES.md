\# Security baseline – open API



Date: 2026-12-03



As an anonymous requester (no auth, no token), I can:



\- `GET /recipes` → returns all recipes, including `"Secret family hot sauce"` with a secret ingredient.

\- `POST /recipes` → creates a new recipe with title `"Hacked by anonymous"`, which then appears in `GET /recipes`.

\- `DELETE /recipes/4` → deletes the recipe I just created; it no longer appears in `GET /recipes`.



Conclusion: the current API is functionally correct but not secure. Any anonymous caller can read, create, and delete recipes.

