from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
import shutil
import os
import re
import fitz  # PyMuPDF
import spacy

from .database import get_db, engine
from . import models, auth_utils
from fastapi.security import OAuth2PasswordRequestForm
from .auth_utils import verify_password, create_access_token

# --- INITIALISATION ---
# Création des tables dans la base de données
models.Base.metadata.create_all(bind=engine)

# Chargement du modèle NLP français
try:
    nlp = spacy.load("fr_core_news_sm")
except OSError:
    os.system("python -m spacy download fr_core_news_sm")
    nlp = spacy.load("fr_core_news_sm")

app = FastAPI(title="Plateforme Recrutement IA")

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)


# --- OUTILS DE TRAITEMENT ---

def get_lemmas(text: str):
    """Transforme un texte en liste de racines de mots (lemmes) pour le matching."""
    if not text:
        return []
    doc = nlp(text.lower())
    return [token.lemma_ for token in doc if token.is_alpha and not token.is_stop]


def extract_years_of_experience(text: str):
    """Extrait le plus grand nombre d'années d'expérience mentionné dans le texte."""
    matches = re.findall(r'(\d+)\s*(?:ans?|année?s?)', text.lower())
    if matches:
        return max([int(m) for m in matches])
    return 0


# --- ROUTES D'AUTHENTIFICATION ---

@app.post("/register")
def register_user(email: str, password: str, full_name: str, role: str, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.email == email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email déjà utilisé")

    new_user = models.User(
        email=email,
        password=auth_utils.hash_password(password),
        full_name=full_name,
        role=role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Création automatique du profil lié (Candidat ou Recruteur)
    if role.lower() == "candidat":
        db.add(models.Candidate(id=new_user.id, user_id=new_user.id))
    elif role.lower() == "recruteur":
        db.add(models.Recruiter(id=new_user.id, user_id=new_user.id))

    db.commit()
    return {"message": "Utilisateur créé avec succès", "id": str(new_user.id)}


@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=401, detail="Identifiants incorrects")

    access_token = create_access_token(data={"sub": user.email, "role": user.role})
    return {"access_token": access_token, "token_type": "bearer", "user_id": str(user.id)}


# --- GESTION DES CV & RECHERCHE ---

@app.post("/upload-cv/{candidate_id}")
async def upload_cv(candidate_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    candidate = db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidat non trouvé")

    file_location = f"{UPLOAD_DIR}/{candidate_id}_{file.filename}"
    with open(file_location, "wb+") as file_object:
        shutil.copyfileobj(file.file, file_object)

    # Extraction du texte du PDF
    text_content = ""
    try:
        with fitz.open(file_location) as doc:
            for page in doc:
                text_content += page.get_text()
    except Exception as e:
        text_content = f"Erreur extraction : {str(e)}"

    new_cv = models.CV(candidate_id=candidate_id, file_path=file_location, raw_text=text_content)
    db.add(new_cv)
    db.commit()
    return {"info": "CV uploadé et analysé", "extracted_text_snippet": text_content[:150]}


@app.get("/cvs/search")
def search_cvs(query: str, db: Session = Depends(get_db)):
    """Recherche plein texte dans tous les CV."""
    results = db.query(models.CV).filter(models.CV.raw_text.ilike(f"%{query}%")).all()
    return [
        {
            "cv_id": str(cv.id),
            "candidate_id": str(cv.candidate_id),
            "preview": cv.raw_text[max(0, cv.raw_text.lower().find(query.lower()) - 50):][:150] + "..."
        } for cv in results
    ]


# --- GESTION DES OFFRES & MATCHING ---

@app.post("/jobs")
def create_job(recruiter_id: str, title: str, description: str, skills: str, min_experience: int = 0,
               db: Session = Depends(get_db)):
    recruiter = db.query(models.Recruiter).filter(models.Recruiter.id == recruiter_id).first()
    if not recruiter:
        raise HTTPException(status_code=404, detail="Profil recruteur non trouvé")

    skills_list = [s.strip() for s in skills.split(",")]
    new_job = models.Job(
        recruiter_id=recruiter_id,
        title=title,
        description=description,
        required_skills=skills_list,
        min_experience=min_experience
    )
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return {"job_id": str(new_job.id)}


@app.get("/jobs/{job_id}/match")
def match_candidates(job_id: str, db: Session = Depends(get_db)):
    """Matching intelligent : Compétences (NLP) + Expérience."""
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job non trouvé")

    cvs = db.query(models.CV).all()
    rankings = []

    for cv in cvs:
        # 1. Matching des compétences avec Lemmatisation
        cv_lemmas = get_lemmas(cv.raw_text)
        matched_skills = [skill for skill in job.required_skills
                          if any(l in cv_lemmas for l in get_lemmas(skill))]

        skill_score = (len(matched_skills) / len(job.required_skills)) * 100 if job.required_skills else 0

        # 2. Vérification de l'expérience
        candidate_xp = extract_years_of_experience(cv.raw_text)
        xp_valid = candidate_xp >= (job.min_experience or 0)

        # Score final : 70% compétences + 30% bonus expérience
        final_score = (skill_score * 0.7) + (30 if xp_valid else 0)

        rankings.append({
            "candidate_id": str(cv.candidate_id),
            "final_score": round(final_score, 2),
            "detected_xp": f"{candidate_xp} ans",
            "required_xp": f"{job.min_experience} ans",
            "matched_skills": matched_skills,
            "meets_experience": xp_valid
        })

    return {
        "job_title": job.title,
        "results": sorted(rankings, key=lambda x: x['final_score'], reverse=True)
    }


@app.get("/cvs/{cv_id}/summary")
def get_cv_summary(cv_id: str, db: Session = Depends(get_db)):
    """Génère un résumé automatique des points forts du CV."""
    cv = db.query(models.CV).filter(models.CV.id == cv_id).first()
    if not cv:
        raise HTTPException(status_code=404, detail="CV non trouvé")

    # Utilisation de spaCy pour analyser les phrases
    doc = nlp(cv.raw_text)

    # Extraction des entités nommées (Organisations, Lieux, etc.)
    entities = [ent.text for ent in doc.ents if ent.label_ in ["ORG", "LOC", "MISC"]]

    # Sélection des 3 phrases les plus riches en contenu technique
    sentences = list(doc.sents)
    important_sentences = sorted(
        sentences,
        key=lambda s: len([t for t in s if t.pos_ in ["NOUN", "PROPN"]]),
        reverse=True
    )

    summary = " ".join([s.text.strip() for s in important_sentences[:3]])

    return {
        "candidate_id": cv.candidate_id,
        "experience_detectee": f"{extract_years_of_experience(cv.raw_text)} ans",
        "points_cles": list(set(entities))[:5],
        "resume_automatique": summary
    }