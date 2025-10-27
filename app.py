from flask import Flask, render_template, request, jsonify, send_file
import os
import json
from datetime import datetime
from resume_ranker import ResumeRanker
import tempfile
import zipfile
from io import BytesIO

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['RESULTS_FOLDER'] = 'results'

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESULTS_FOLDER'], exist_ok=True)

# Initialize the resume ranker
ranker = ResumeRanker()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_resumes():
    try:
        if 'job_description' not in request.form:
            return jsonify({'error': 'Job description is required'}), 400
        
        job_description = request.form['job_description']
        if not job_description.strip():
            return jsonify({'error': 'Job description cannot be empty'}), 400
        
        if 'resumes' not in request.files:
            return jsonify({'error': 'No resume files uploaded'}), 400
        
        files = request.files.getlist('resumes')
        if not files or all(file.filename == '' for file in files):
            return jsonify({'error': 'No files selected'}), 400
        
        # Validate file types
        allowed_extensions = {'.pdf', '.docx', '.txt'}
        valid_files = []
        
        for file in files:
            if file.filename:
                _, ext = os.path.splitext(file.filename.lower())
                if ext in allowed_extensions:
                    valid_files.append(file)
                else:
                    return jsonify({'error': f'Invalid file type: {file.filename}. Only PDF, DOCX, and TXT files are allowed.'}), 400
        
        if not valid_files:
            return jsonify({'error': 'No valid files uploaded'}), 400
        
        # Process resumes
        results = ranker.rank_resumes(valid_files, job_description)
        
        # Save results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        results_file = os.path.join(app.config['RESULTS_FOLDER'], f'results_{timestamp}.json')
        
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        return jsonify({
            'success': True,
            'results': results,
            'results_file': results_file
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    try:
        file_path = os.path.join(app.config['RESULTS_FOLDER'], filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download_report/<timestamp>')
def download_report(timestamp):
    try:
        results_file = os.path.join(app.config['RESULTS_FOLDER'], f'results_{timestamp}.json')
        
        if not os.path.exists(results_file):
            return jsonify({'error': 'Results file not found'}), 404
        
        with open(results_file, 'r') as f:
            results = json.load(f)
        
        # Create a comprehensive report
        report_content = ranker.generate_hr_report(results)
        
        # Create a temporary file for the report
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
            temp_file.write(report_content)
            temp_file_path = temp_file.name
        
        return send_file(temp_file_path, as_attachment=True, download_name=f'resume_ranking_report_{timestamp}.txt')
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
