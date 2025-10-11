# Guide utilisateur 

Ce guide vous explique **comment utiliser Swagger UI (ou Redoc)** pour explorer et **tester l’API** du Stock Prediction Portal, sans outils externes.

> Les URLs exactes de la documentation peuvent varier selon la configuration. Voici les plus courantes :  
> - **Swagger UI (drf-yasg)** : `http://127.0.0.1:8000/swagger/`  
> - **Redoc (drf-yasg)** : `http://127.0.0.1:8000/redoc/`  
> - **DRF Spectacular – Swagger UI** : `http://127.0.0.1:8000/api/schema/swagger-ui/`  
> - **DRF Spectacular – Redoc** : `http://127.0.0.1:8000/api/schema/redoc/`

---

## 1) Accéder à la page Swagger

1. Ouvrez votre navigateur.  
2. Rendez-vous sur l’URL de la doc (ex. `http://127.0.0.1:8000/swagger/`).  
3. Vous verrez la **liste des endpoints** classés par catégories (ex. `auth`, `users`, etc.).

---

## 2) S’inscrire via Swagger (endpoint public)

- Cherchez **`POST /api/v1/register/`** puis cliquez dessus.  
- Cliquez sur **“Try it out”**.  
- Dans le **Request body**, saisissez :

```json
{
  "username": "votre_pseudo",
  "email": "vous@example.com",
  "password": "MotDePasseFort123!"
}
```

- Cliquez sur **“Execute”**.  
- La section **Responses** affiche le résultat.

> À l’inscription, le compte a le rôle **user** par défaut (sauf si un admin vous attribue d’autres rôles).

---

## 3) Obtenir un jeton JWT (connexion)

- Ouvrez **`POST /api/v1/token/`**.  
- **Try it out** → body :

```json
{
  "username": "votre_pseudo",
  "password": "MotDePasseFort123!"
}
```

- **Execute** → Copiez le champ **`access`** (et gardez **`refresh`**).

---

## 4) S’authentifier dans Swagger (“Authorize”)

1. En haut à droite, cliquez sur **Authorize** (icône cadenas).  
2. Choisissez le scheme **Bearer** s’il est proposé.  
3. Entrez :  
   ```
   Bearer <votre_access_token>
   ```
4. **Authorize** → **Close**.

> À partir de maintenant, Swagger enverra l’en-tête :  
> `Authorization: Bearer <votre_access_token>` pour les endpoints protégés.

---

## 5) Tester des endpoints protégés

Exemples :

- **Lister les utilisateurs** (réservé admin/staff) : `GET /api/v1/users/`  
- **Voir/éditer un utilisateur** : `GET/PUT/PATCH/DELETE /api/v1/users/{id}/`  
- **Ajouter/retirer un groupe** :  
  - `POST /api/v1/users/{id}/add-group/` (body : `{"group": "staff"}`)  
  - `POST /api/v1/users/{id}/remove-group/` (body : `{"group": "user"}`)

> Si vous obtenez **403 Forbidden**, votre rôle ne permet pas l’action. Demandez une élévation de rôle à un administrateur si nécessaire.

---

## 6) Rafraîchir le jeton

Quand votre access token expire :

- Ouvrez **`POST /api/v1/token/refresh/`**.  
- Body : 
```json
{ "refresh": "<votre_refresh_token>" }
```
- **Execute** → récupérez le **nouveau** `access` et refaites **Authorize**.

---

## 7) Rôles (groupes) – en bref

| Rôle | Accès /admin | Description |
|---|---|---|
| **user** | Non | Compte standard : accès aux fonctionnalités de base liées à votre profil. |
| **trader** | Non | Accès aux signaux et fonctionnalités de trading (lecture étendue). |
| **analyst** | Non | Peut créer/lancer des analyses et consulter leurs résultats. |
| **staff** | Oui (limité) | Membre du personnel : accès restreint à l’admin selon autorisations. |
| **admin** | Oui (complet) | Administration complète du système. |

> Le changement de rôle se fait par un **administrateur** (ex. via les endpoints d’administration ou l’interface /admin).

---

## 8) Erreurs fréquentes (dans Swagger)

- **401 Unauthorized** : jeton manquant/expiré → cliquez **Authorize** et entrez un access token valide.  
- **403 Forbidden** : vous êtes connecté mais **rôle insuffisant**.  
- **400 Bad Request** : données invalides (ex. mot de passe trop court).  
- **CORS** (hors Swagger) : évitez d’appeler l’API depuis un autre domaine en dev, ou demandez l’ajout de votre origine dans la configuration CORS.

---

## 9) Conseils pratiques

- Gardez vos **tokens** secrets.  
- Utilisez des **mots de passe forts** et uniques.  
- En cas de doute, fournissez à l’équipe support : **l’URL de l’endpoint**, **la méthode**, **le code d’erreur** et **l’horodatage**.

---

### Liens rapides (dev local)

- Swagger UI (drf-yasg) : `http://127.0.0.1:8000/swagger/`  
- Redoc (drf-yasg) : `http://127.0.0.1:8000/redoc/`  
- Spectacular Swagger UI : `http://127.0.0.1:8000/api/schema/swagger-ui/`  
- Spectacular Redoc : `http://127.0.0.1:8000/api/schema/redoc/`

![alt text](image.png)
