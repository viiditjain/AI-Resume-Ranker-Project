# 🚀 Quick Start Guide

## ⚡ Super Quick Setup (3 Steps)

### 1. Install Dependencies
```bash
python setup.py
```

### 2. Start the Application
```bash
python run.py
```

### 3. Open Your Browser
Go to: `http://localhost:5000`

That's it! 🎉

---

## 📋 Detailed Step-by-Step Instructions

### Prerequisites Check
- ✅ Python 3.8+ installed
- ✅ pip package manager
- ✅ Internet connection (for downloading models)

### Step 1: Environment Setup
```bash
# Navigate to project directory
cd "Vidit ai project"

# Verify Python version
python --version
```

### Step 2: Install Everything
```bash
# Run the automated setup
python setup.py
```

This will:
- Install all Python packages
- Download SpaCy English model
- Create necessary directories
- Verify everything is working

### Step 3: Start the Application
```bash
# Start the web server
python run.py
```

### Step 4: Test the Application
1. Open browser: `http://localhost:5000`
2. You should see the AI Resume Ranker interface
3. Try uploading the sample files from `sample_data/` folder

---

## 🧪 Testing with Sample Data

### Sample Files Included:
- `sample_data/sample_job_description.txt` - Example job posting
- `sample_data/sample_resume_1.txt` - Full-stack developer resume
- `sample_data/sample_resume_2.txt` - Frontend developer resume  
- `sample_data/sample_resume_3.txt` - Data scientist resume

### Test Process:
1. Copy the job description from `sample_job_description.txt`
2. Upload the 3 sample resumes
3. Click "Rank Resumes"
4. View the AI-powered rankings
5. Download the HR report

---

## 🛠️ Troubleshooting

### Common Issues & Solutions

**❌ "SpaCy model not found"**
```bash
python -m spacy download en_core_web_sm
```

**❌ "Permission denied"**
```bash
chmod +x setup.py run.py
```

**❌ "Port 5000 already in use"**
- Change port in `app.py`: `app.run(port=5001)`
- Or kill process using port 5000

**❌ "Module not found"**
```bash
pip install -r requirements.txt
```

**❌ "File upload fails"**
- Check file size (max 16MB)
- Verify file format (PDF, DOCX, TXT only)
- Ensure file is not corrupted

---

## 📊 Expected Results

### Sample Ranking (for Full-Stack Developer job):
1. **John Doe** (87.5%) - Perfect match with Python, React, AWS experience
2. **Michael Johnson** (72.3%) - Good technical skills but data science focus
3. **Jane Smith** (68.1%) - Frontend specialist, limited backend experience

### Scoring Breakdown:
- **Similarity Score**: TF-IDF cosine similarity with job description
- **Keyword Score**: Matching of required skills and technologies
- **Experience Score**: Years of relevant experience
- **Education Score**: Educational background assessment

---

## 🎯 Next Steps

### For Beginners:
1. Try the sample data first
2. Experiment with different job descriptions
3. Upload your own resume files
4. Download and review the HR reports

### For Advanced Users:
1. Modify scoring weights in `resume_ranker.py`
2. Add custom keyword categories
3. Extend file format support
4. Integrate with databases

### For Production Use:
1. Deploy to cloud platform (Heroku, AWS, etc.)
2. Add user authentication
3. Implement database storage
4. Set up monitoring and logging

---

## 🆘 Need Help?

### Quick Fixes:
- **Restart**: Stop server (Ctrl+C) and run `python run.py` again
- **Reinstall**: Delete virtual environment and run `python setup.py`
- **Check Logs**: Look for error messages in terminal

### Getting Support:
1. Check the main README.md for detailed documentation
2. Review error messages carefully
3. Ensure all dependencies are installed
4. Verify file formats and sizes

---

**Happy Resume Ranking! 🎉**
