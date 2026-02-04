# 🚀 Plateforme Recrutement IA : Matching Intelligent de Talents

## 📝 Présentation du Projet
Ce projet est une application web de recrutement automatisé qui utilise l'Intelligence Artificielle (NLP) pour faire correspondre des CV (PDF) avec des offres d'emploi. L'objectif est d'aider les recruteurs à identifier instantanément les meilleurs profils grâce à un score de pertinence multicritères.

## ✨ Fonctionnalités Clés
- **Gestion des Rôles :** Inscription et authentification (JWT) pour Candidats et Recruteurs.
- **Analyse de CV (NLP) :** Extraction automatique du texte depuis les fichiers PDF via `PyMuPDF`.
- **Matching Intelligent :** Algorithme utilisant `spaCy` pour la lemmatisation (compréhension des racines de mots).
- **Scoring Multicritères :** Le score final est calculé sur :
    - Les compétences techniques (70%)
    - Les années d'expérience détectées par Regex (30%)
- **Moteur de Recherche :** Recherche plein texte dans la base de données de CV.
- **Résumé IA :** Génération automatique de synthèses des points forts du candidat.

## 🛠️ Stack Technique
- **Backend :** FastAPI (Python 3.11)
- **Base de données :** PostgreSQL
- **IA/NLP :** spaCy (Modèle `fr_core_news_sm`), Re (Regex)
- **Parsing PDF :** PyMuPDF (fitz)
- **Containerisation :** Docker & Docker Compose

## 📂 Structure du Projet
.
├── backend/
│   ├── app/
│   │   ├── main.py          # Logique métier, API et Matching
│   │   ├── models.py        # Modèles de données SQLAlchemy
│   │   ├── database.py      # Configuration de la base de données
│   │   └── auth_utils.py    # Sécurité et JWT
│   ├── Dockerfile           # Recette Docker pour le backend
│   └── requirements.txt     # Dépendances Python
├── docker-compose.yml       # Orchestration des services (API + DB)
└── README.md 

## 🚀 Installation et Lancement
**Prérequis :** Avoir [Docker Desktop](https://www.docker.com/products/docker-desktop/) installé et lancé.

1. **Cloner le projet**
   ```bash
   git clone <url-du-repo>
   cd plateforme_recrutement
Lancer l'application avec DockerBashdocker compose up --build
Accéder à la documentationUne fois lancé, rendez-vous sur :Swagger UI : http://localhost:8000/docsRedoc : http://localhost:8000/redoc
📊 Algorithme de MatchingLe calcul du score de compatibilité repose sur la formule suivante:
Score = (Compétences \times 0.7) + (Bonus Experience \times 0.3)
Compétences : Comparaison des lemmes (racines) entre les mots-clés de l'offre et le texte du CV via spaCy
Expérience : Extraction via expressions régulières (Regex) pour vérifier si le candidat atteint le seuil d'années requis.
👥 Auteurs
khemiri malek : Backend & IA
Ayari iness : Frontend / UX & IA