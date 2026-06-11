import os
import tempfile
import time
from flask import Flask, render_template, request, redirect, url_for
from algorithms import search_multiple
from utils import extract_text

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_DIR
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB


def load_job_descriptions():
    """Load all job descriptions from the dataset folder"""
    jd_dir = os.path.join(BASE_DIR, '..', '..', 'dataset', 'job_descriptions')
    jds = {}
    try:
        for fn in os.listdir(jd_dir):
            if fn.lower().endswith('.txt'):
                with open(os.path.join(jd_dir, fn), 'r', encoding='utf-8', errors='ignore') as f:
                    jds[fn] = f.read()
    except FileNotFoundError:
        jds = {}
    return jds

@app.route('/', methods=['GET'])
def index():
    """Home page with both single and batch analysis options"""
    job_types = {
        'Data Scientist': os.path.join(BASE_DIR, '..', '..', 'dataset', 'job_descriptions', 'data_scientist.txt'),
        'Web Developer': os.path.join(BASE_DIR, '..', '..', 'dataset', 'job_descriptions', 'web_developer.txt'),
        'Software Tester': os.path.join(BASE_DIR, '..', '..', 'dataset', 'job_descriptions', 'software_tester.txt')
    }
    
    job_descriptions = {}
    for title, path in job_types.items():
        try:
            with open(path, 'r', encoding='utf-8') as f:
                job_descriptions[title] = f.read()
        except FileNotFoundError:
            continue
            
    return render_template('index.html', job_descriptions=job_descriptions)


@app.route('/analyze', methods=['POST'])
def analyze():
    # Get keywords from textarea or uploaded JD
    raw_keywords = request.form.get('keywords', '')
    if not raw_keywords and 'jobfile' in request.files:
        jobfile = request.files['jobfile']
        if jobfile and jobfile.filename:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(jobfile.filename)[1])
            jobfile.save(tmp.name)
            try:
                raw_keywords = extract_text(tmp.name)
            finally:
                tmp.close()
                os.unlink(tmp.name)
    # split keywords by newline or comma
    patterns = [k.strip() for k in raw_keywords.replace(',', '\n').splitlines() if k.strip()]
    if not patterns:
        return redirect(url_for('index'))

    case_sensitive = request.form.get('case_sensitive') == 'on'
    algorithms = ['kmp', 'rk', 'brute']  # Run all algorithms
    
    # Handle uploaded CVs (multiple)
    files = request.files.getlist('cvs')
    all_results = {}  # filename -> algorithm -> results
    
    for f in files:
        if not f or not f.filename:
            continue
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(f.filename)[1])
        f.save(tmp.name)
        try:
            text = extract_text(tmp.name)
        finally:
            tmp.close()
            os.unlink(tmp.name)
            
        # Run all algorithms on this CV
        all_results[f.filename] = {}
        for algorithm in algorithms:
            start = time.perf_counter()
            results = search_multiple(text, patterns, algorithm=algorithm, case_sensitive=case_sensitive)
            end = time.perf_counter()
            
            # compute matched / missing
            matched = [p for p, r in results.items() if r['count'] > 0]
            missing = [p for p, r in results.items() if r['count'] == 0]
            total = len(patterns)
            score = (len(matched) / total) * 100 if total > 0 else 0.0
            
            # aggregate comparisons/time
            total_comparisons = sum(r['comparisons'] for r in results.values())
            total_time_ms = sum(r['time_ms'] for r in results.values())
            
            all_results[f.filename][algorithm] = {
                'filename': f.filename,
                'algorithm': algorithm,
                'matched': matched,
                'missing': missing,
                'score': round(score, 2),
                'comparisons': total_comparisons,
                'time_ms': round(total_time_ms, 2),
                'wall_time_ms': round((end - start) * 1000, 2),
                'details': results,
            }

    # Convert results to a flat list for template
    candidates = []
    for filename, alg_results in all_results.items():
        for algorithm, results in alg_results.items():
            candidates.append(results)
    
    # Sort by filename first, then algorithm
    candidates.sort(key=lambda c: (c['filename'], c['algorithm']))
    
    return render_template('results.html', 
                         candidates=candidates, 
                         patterns=patterns, 
                         case_sensitive=case_sensitive,
                         filenames=sorted(all_results.keys()),
                         algorithms=algorithms)


@app.route('/batch', methods=['GET'])
def batch():
    """Redirect to home with batch mode"""
    return redirect(url_for('index'))

@app.route('/batch/analyze', methods=['POST'])
def run_batch_analysis():
    """Run batch analysis on CVs"""
    file_type = request.form.get('file_type', 'pdf')
    job_desc = request.form.get('job_desc', '')
    case_sensitive = request.form.get('case_sensitive') == 'on'
    
    # Get keywords from the selected job description
    job_types = {
        'Data Scientist': os.path.join(BASE_DIR, '..', '..', 'dataset', 'job_descriptions', 'data_scientist.txt'),
        'Web Developer': os.path.join(BASE_DIR, '..', '..', 'dataset', 'job_descriptions', 'web_developer.txt'),
        'Software Tester': os.path.join(BASE_DIR, '..', '..', 'dataset', 'job_descriptions', 'software_tester.txt')
    }
    
    if job_desc not in job_types:
        return redirect(url_for('index'))
        
    try:
        with open(job_types[job_desc], 'r', encoding='utf-8') as f:
            content = f.read()
            patterns = [k.strip() for k in content.splitlines() if k.strip()]
    except FileNotFoundError:
        return redirect(url_for('index'))
    
    # Process CVs from dataset
    cv_folder = os.path.join(BASE_DIR, '..', '..', 'dataset1', 'cvs')
    results = []
    total_comparisons = {'kmp': 0, 'rk': 0, 'brute': 0}
    total_time = {'kmp': 0, 'rk': 0, 'brute': 0}
    
    # Process each CV with all three algorithms
    for filename in os.listdir(cv_folder):
        if not filename.lower().endswith(f'.{file_type}'):
            continue
            
        cv_path = os.path.join(cv_folder, filename)
        try:
            # Extract text from CV
            text = extract_text(cv_path)
            
            # Run all algorithms
            algorithms = {
                'kmp': {'score': 0, 'time': 0, 'comparisons': 0, 'matched': set(), 'missing': set()},
                'rk': {'score': 0, 'time': 0, 'comparisons': 0, 'matched': set(), 'missing': set()},
                'brute': {'score': 0, 'time': 0, 'comparisons': 0, 'matched': set(), 'missing': set()}
            }
            
            for alg in algorithms:
                start = time.perf_counter()
                search_results = search_multiple(text, patterns, algorithm=alg, case_sensitive=case_sensitive)
                end = time.perf_counter()
                
                matched = {p for p, r in search_results.items() if r['count'] > 0}
                missing = {p for p, r in search_results.items() if r['count'] == 0}
                score = (len(matched) / len(patterns)) * 100 if patterns else 0
                
                execution_time = round((end - start) * 1000, 2)
                total_comps = sum(r['comparisons'] for r in search_results.values())
                
                algorithms[alg].update({
                    'score': round(score, 2),
                    'time': execution_time,
                    'comparisons': total_comps,
                    'matched': matched,
                    'missing': missing
                })
                
                # Update totals
                total_comparisons[alg] += total_comps
                total_time[alg] += execution_time
            
            # Combine results
            results.append({
                'filename': filename,
                'scores': {alg: data['score'] for alg, data in algorithms.items()},
                'times': {alg: data['time'] for alg, data in algorithms.items()},
                'comparisons': {alg: data['comparisons'] for alg, data in algorithms.items()},
                'matched': algorithms['kmp']['matched'],  # Use KMP's matched keywords
                'missing': algorithms['kmp']['missing'],  # Use KMP's missing keywords
                'average_score': round(sum(data['score'] for data in algorithms.values()) / len(algorithms), 2)
            })
            
        except Exception as e:
            print(f"Error processing {filename}: {str(e)}")
            continue
    
    # Sort results by average score
    results.sort(key=lambda x: x['average_score'], reverse=True)
    
    return render_template('batch_results.html',
                         results=results,
                         file_type=file_type,
                         job_desc=job_desc,
                         case_sensitive=case_sensitive,
                         total_comparisons=total_comparisons,
                         total_time=total_time,
                         total_files=len(results))

if __name__ == '__main__':
    app.run(debug=True)
