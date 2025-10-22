import os
import re
import logging
from typing import List

import docx2txt
import PyPDF2

logger = logging.getLogger(__name__)

# Simple skill/keyword lists for demo (replace with real data or ML model)
SKILL_KEYWORDS = [
    'python', 'java', 'c++', 'javascript', 'react', 'node', 'sql', 'aws', 'azure', 'docker', 'kubernetes',
    'machine learning', 'deep learning', 'data science', 'nlp', 'pandas', 'numpy', 'django', 'flask',
    'project management', 'leadership', 'communication', 'teamwork', 'git', 'linux', 'html', 'css',
]

EDU_KEYWORDS = [
    'bachelor', 'master', 'phd', 'b.sc', 'm.sc', 'b.tech', 'm.tech', 'mba', 'university', 'college', 'school'
]

EXPERIENCE_KEYWORDS = [
    'experience', 'worked', 'intern', 'project', 'role', 'position', 'company', 'years', 'months', 'employment'
]

def extract_text_from_pdf(file_path: str) -> str:
    text = ""
    with open(file_path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() or ""
    return text

def extract_text_from_docx(file_path: str) -> str:
    return docx2txt.process(file_path)

def extract_skills(text: str) -> List[str]:
    found = set()
    for skill in SKILL_KEYWORDS:
        if re.search(rf'\\b{re.escape(skill)}\\b', text, re.IGNORECASE):
            found.add(skill)
    return list(found)

def extract_education(text: str) -> List[str]:
    found = set()
    for edu in EDU_KEYWORDS:
        if re.search(rf'\\b{re.escape(edu)}\\b', text, re.IGNORECASE):
            found.add(edu)
    return list(found)

def extract_experience(text: str) -> List[str]:
    found = set()
    for exp in EXPERIENCE_KEYWORDS:
        if re.search(rf'\\b{re.escape(exp)}\\b', text, re.IGNORECASE):
            found.add(exp)
    return list(found)

async def parse_resume_file(file_path: str, user_id: str):
    """
    Parse resume file, extract skills, education, experience, and store in user profile.
    """
    try:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.pdf':
            text = extract_text_from_pdf(file_path)
        elif ext in {'.doc', '.docx'}:
            text = extract_text_from_docx(file_path)
        else:
            logger.error(f"Unsupported resume file type: {ext}")
            return
        skills = extract_skills(text)
        education = extract_education(text)
        experience = extract_experience(text)
        # Store in user profile (update fields as needed)
        from app.services.user_profile_service import get_user_profile_service
        from app.models.user_profile import UserProfileUpdate
        
        profile_service_gen = get_user_profile_service()
        profile_service = await profile_service_gen.__anext__()
        
        update_data = UserProfileUpdate(
            resume_skills=skills,
            resume_education=education,
            resume_experience=experience
        )
        await profile_service.update_profile(user_id, update_data)
        logger.info(f"Parsed resume for user {user_id}: skills={skills}, education={education}, experience={experience}")
    except Exception as e:
        logger.error(f"Failed to parse resume for user {user_id}: {e}")
