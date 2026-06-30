# Extraction Emissions — NSIA Vie DERA

Application Streamlit pour l'extraction des emissions depuis NSIACIF (SQL Server).

---

## Installation locale

### 1. Prerequis

- Python 3.11+
- Driver ODBC installe sur le poste Windows :
  **ODBC Driver 17 for SQL Server**
  → https://learn.microsoft.com/fr-fr/sql/connect/odbc/download-odbc-driver-for-sql-server

### 2. Installer les dependances

```bash
pip install -r requirements.txt
```

### 3. Lancer l'application

```bash
streamlit run app.py
```

L'application s'ouvre automatiquement sur http://localhost:8501

---

## Parametres de connexion par defaut

| Parametre   | Valeur                        |
|-------------|-------------------------------|
| Serveur     | 10.8.3.9\SUNCOTEDIVOIRE       |
| Base        | SUN_COTEDIVOIRE               |
| Utilisateur | reportdata                    |
| Mot de passe| reportdata$2025               |
| Driver      | ODBC Driver 17 for SQL Server |
| Timeout     | 600s                          |

---

## Filtres disponibles

| Filtre date              | Colonne SQL               |
|--------------------------|---------------------------|
| Date comptable           | DATE COMPTABLE CALCULEE   |
| Date effet quittance     | DEBUT PERIODE QUITTANCE   |
| Date creation quittance  | DATE CREATION QUITTANCE   |

---

## Deploiement Streamlit Community Cloud (gratuit)

1. Pousser ce dossier sur GitHub (repo public ou prive)
2. Aller sur https://share.streamlit.io
3. Connecter le repo → selectionner `app.py`
4. Cliquer Deploy

> Note : le driver ODBC et l'acces reseau au serveur 10.8.3.9
> doivent etre disponibles depuis le serveur de deploiement.
> Pour un deploiement interne, utiliser un serveur Windows/Linux
> avec le driver ODBC installe.

---

## Deploiement serveur interne (recommande pour NSIA)

### Option A — Windows Server avec Python

```bat
pip install -r requirements.txt
streamlit run app.py --server.port=8501 --server.address=0.0.0.0
```

### Option B — Docker (Linux, driver ODBC inclus)

```dockerfile
FROM python:3.11-slim
RUN apt-get update && apt-get install -y unixodbc-dev curl gnupg
RUN curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add -
RUN curl https://packages.microsoft.com/config/debian/11/prod.list > /etc/apt/sources.list.d/mssql-release.list
RUN apt-get update && ACCEPT_EULA=Y apt-get install -y msodbcsql17
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

```bash
docker build -t nsia-extraction .
docker run -p 8501:8501 nsia-extraction
```

Acceder via http://[ip-serveur]:8501

---

## Structure des fichiers

```
nsia_extraction/
├── app.py              # Application principale
├── requirements.txt    # Dependances Python
├── runtime.txt         # Version Python
├── Procfile            # Pour Heroku/Railway/Render
├── setup.sh            # Pour Heroku
├── README.md           # Ce fichier
└── .streamlit/
    └── config.toml     # Theme et configuration serveur
```

---

*NSIA Vie Assurances · DERA · Abidjan*
