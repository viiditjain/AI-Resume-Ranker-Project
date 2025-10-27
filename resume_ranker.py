import os
import re
import json
from datetime import datetime
from typing import List, Dict, Any, Tuple
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import spacy
import PyPDF2
from docx import Document
import tempfile

class ResumeRanker:
    def __init__(self):
        """Initialize the Resume Ranker with NLP models and preprocessing."""
        try:
            # Load SpaCy model (download with: python -m spacy download en_core_web_sm)
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Warning: SpaCy model not found. Please run: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Initialize TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.95
        )
        
        # Keywords for different categories
        self.skill_keywords = {
            'technical': ['python', 'java', 'javascript', 'react', 'node.js', 'sql', 'machine learning', 
                         'ai', 'data science', 'aws', 'azure', 'docker', 'kubernetes', 'git'],
            'soft_skills': ['leadership', 'communication', 'teamwork', 'problem solving', 'project management',
                           'analytical', 'creative', 'adaptable', 'detail oriented'],
            'education': ['bachelor', 'master', 'phd', 'degree', 'university', 'college', 'certification'],
            'experience': ['years', 'experience', 'senior', 'junior', 'intern', 'internship', 'full-time']
        }
    
    def extract_text_from_pdf(self, file) -> str:
        """Extract text from PDF file."""
        try:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error extracting PDF: {e}")
            return ""
    
    def extract_text_from_docx(self, file) -> str:
        """Extract text from DOCX file."""
        try:
            doc = Document(file)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            print(f"Error extracting DOCX: {e}")
            return ""
    
    def extract_text_from_txt(self, file) -> str:
        """Extract text from TXT file."""
        try:
            return file.read().decode('utf-8')
        except Exception as e:
            print(f"Error extracting TXT: {e}")
            return ""
    
    def extract_text_from_file(self, file) -> str:
        """Extract text from various file formats."""
        filename = file.filename.lower()
        
        if filename.endswith('.pdf'):
            return self.extract_text_from_pdf(file)
        elif filename.endswith('.docx'):
            return self.extract_text_from_docx(file)
        elif filename.endswith('.txt'):
            return self.extract_text_from_txt(file)
        else:
            return ""
    
    def preprocess_text(self, text: str) -> str:
        """Preprocess text using SpaCy for better analysis."""
        if not text:
            return ""
        
        # Clean the text
        text = re.sub(r'\s+', ' ', text)  # Remove extra whitespace
        text = re.sub(r'[^\w\s]', ' ', text)  # Remove special characters except spaces
        
        if self.nlp:
            # Use SpaCy for advanced preprocessing
            doc = self.nlp(text)
            # Extract lemmatized tokens, remove stop words and punctuation
            tokens = [token.lemma_.lower() for token in doc 
                     if not token.is_stop and not token.is_punct and token.is_alpha]
            return ' '.join(tokens)
        else:
            # Basic preprocessing without SpaCy
            words = text.lower().split()
            return ' '.join(words)
    
    def extract_keywords(self, text: str) -> Dict[str, List[str]]:
        """Extract relevant keywords from text."""
        text_lower = text.lower()
        found_keywords = {}
        
        for category, keywords in self.skill_keywords.items():
            found_keywords[category] = []
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    found_keywords[category].append(keyword)
        
        return found_keywords
    
    def calculate_similarity_score(self, resume_text: str, job_description: str) -> float:
        """Calculate TF-IDF based similarity score."""
        try:
            # Preprocess both texts
            processed_resume = self.preprocess_text(resume_text)
            processed_job = self.preprocess_text(job_description)
            
            if not processed_resume or not processed_job:
                return 0.0
            
            # Create TF-IDF vectors
            corpus = [processed_resume, processed_job]
            tfidf_matrix = self.vectorizer.fit_transform(corpus)
            
            # Calculate cosine similarity
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return float(similarity)
        
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.0
    
    def calculate_keyword_score(self, resume_text: str, job_description: str) -> float:
        """Calculate score based on keyword matching."""
        resume_keywords = self.extract_keywords(resume_text)
        job_keywords = self.extract_keywords(job_description)
        
        total_score = 0
        max_possible_score = 0
        
        for category in self.skill_keywords.keys():
            resume_cat_keywords = set(resume_keywords.get(category, []))
            job_cat_keywords = set(job_keywords.get(category, []))
            
            if job_cat_keywords:
                matches = len(resume_cat_keywords.intersection(job_cat_keywords))
                total_score += matches
                max_possible_score += len(job_cat_keywords)
        
        if max_possible_score == 0:
            return 0.0
        
        return total_score / max_possible_score
    
    def calculate_experience_score(self, resume_text: str) -> float:
        """Calculate experience score based on years mentioned."""
        # Look for patterns like "5 years", "3+ years", etc.
        experience_patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?(?:experience|exp)',
            r'(?:experience|exp)[:\s]*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*(?:in|of)'
        ]
        
        max_years = 0
        for pattern in experience_patterns:
            matches = re.findall(pattern, resume_text.lower())
            for match in matches:
                try:
                    years = int(match)
                    max_years = max(max_years, years)
                except ValueError:
                    continue
        
        # Normalize to 0-1 scale (assuming 10+ years is maximum)
        return min(max_years / 10.0, 1.0)
    
    def calculate_education_score(self, resume_text: str) -> float:
        """Calculate education score."""
        education_keywords = ['bachelor', 'master', 'phd', 'doctorate', 'degree', 'university', 'college']
        text_lower = resume_text.lower()
        
        score = 0
        for keyword in education_keywords:
            if keyword in text_lower:
                score += 1
        
        # Normalize to 0-1 scale
        return min(score / len(education_keywords), 1.0)
    
    def rank_resumes(self, files: List, job_description: str) -> Dict[str, Any]:
        """Rank resumes based on job description."""
        results = []
        
        for i, file in enumerate(files):
            try:
                # Extract text from file
                resume_text = self.extract_text_from_file(file)
                
                if not resume_text.strip():
                    results.append({
                        'filename': file.filename,
                        'rank': len(files),
                        'score': 0.0,
                        'similarity_score': 0.0,
                        'keyword_score': 0.0,
                        'experience_score': 0.0,
                        'education_score': 0.0,
                        'error': 'Could not extract text from file'
                    })
                    continue
                
                # Calculate various scores
                similarity_score = self.calculate_similarity_score(resume_text, job_description)
                keyword_score = self.calculate_keyword_score(resume_text, job_description)
                experience_score = self.calculate_experience_score(resume_text)
                education_score = self.calculate_education_score(resume_text)
                
                # Calculate weighted total score
                total_score = (
                    similarity_score * 0.4 +      # 40% weight for similarity
                    keyword_score * 0.3 +         # 30% weight for keyword matching
                    experience_score * 0.2 +      # 20% weight for experience
                    education_score * 0.1         # 10% weight for education
                )
                
                # Extract keywords found
                keywords_found = self.extract_keywords(resume_text)
                
                results.append({
                    'filename': file.filename,
                    'rank': 0,  # Will be set after sorting
                    'score': round(total_score, 3),
                    'similarity_score': round(similarity_score, 3),
                    'keyword_score': round(keyword_score, 3),
                    'experience_score': round(experience_score, 3),
                    'education_score': round(education_score, 3),
                    'keywords_found': keywords_found,
                    'text_preview': resume_text[:500] + "..." if len(resume_text) > 500 else resume_text
                })
                
            except Exception as e:
                results.append({
                    'filename': file.filename,
                    'rank': len(files),
                    'score': 0.0,
                    'error': str(e)
                })
        
        # Sort by score (descending) and assign ranks
        results.sort(key=lambda x: x['score'], reverse=True)
        for i, result in enumerate(results):
            result['rank'] = i + 1
        
        return {
            'job_description': job_description,
            'total_resumes': len(files),
            'processed_at': datetime.now().isoformat(),
            'results': results
        }
    
    def generate_hr_report(self, results: Dict[str, Any]) -> str:
        """Generate a comprehensive HR report."""
        report = []
        report.append("=" * 80)
        report.append("AI-POWERED RESUME RANKING REPORT")
        report.append("=" * 80)
        report.append(f"Generated on: {results['processed_at']}")
        report.append(f"Total Resumes Processed: {results['total_resumes']}")
        report.append(f"Job Description: {results['job_description']}")
        report.append("")
        
        report.append("RANKING RESULTS:")
        report.append("-" * 40)
        
        for result in results['results']:
            report.append(f"\nRank #{result['rank']}: {result['filename']}")
            report.append(f"Overall Score: {result['score']:.3f}")
            
            if 'error' in result:
                report.append(f"Error: {result['error']}")
            else:
                report.append(f"Similarity Score: {result['similarity_score']:.3f}")
                report.append(f"Keyword Score: {result['keyword_score']:.3f}")
                report.append(f"Experience Score: {result['experience_score']:.3f}")
                report.append(f"Education Score: {result['education_score']:.3f}")
                
                if 'keywords_found' in result:
                    report.append("Keywords Found:")
                    for category, keywords in result['keywords_found'].items():
                        if keywords:
                            report.append(f"  {category.title()}: {', '.join(keywords)}")
            
            report.append("-" * 40)
        
        report.append("\nRECOMMENDATIONS:")
        report.append("-" * 20)
        
        top_candidates = [r for r in results['results'] if r['rank'] <= 3 and 'error' not in r]
        if top_candidates:
            report.append("Top 3 Candidates:")
            for candidate in top_candidates:
                report.append(f"• {candidate['filename']} (Score: {candidate['score']:.3f})")
        
        report.append("\n" + "=" * 80)
        
        return "\n".join(report)
