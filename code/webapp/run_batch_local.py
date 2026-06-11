import os
import time
from algorithms import search_multiple
from utils import extract_text

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
cv_folder = os.path.join(BASE_DIR, '..', '..', 'dataset1', 'cvs')
job_types = {
    'Data Scientist': os.path.join(BASE_DIR, '..', '..', 'dataset', 'job_descriptions', 'data_scientist.txt'),
    'Web Developer': os.path.join(BASE_DIR, '..', '..', 'dataset', 'job_descriptions', 'web_developer.txt'),
    'Software Tester': os.path.join(BASE_DIR, '..', '..', 'dataset', 'job_descriptions', 'software_tester.txt')
}

JOB = 'Data Scientist'
FILE_TYPE = 'pdf'
MAX_FILES = 100

if JOB not in job_types:
    print('Job not found')
    raise SystemExit(1)

with open(job_types[JOB], 'r', encoding='utf-8') as f:
    patterns = [k.strip() for k in f.read().splitlines() if k.strip()]

print(f"Running batch analysis for job '{JOB}' on .{FILE_TYPE} files in: {cv_folder}")
print(f"Using {len(patterns)} patterns. Processing up to {MAX_FILES} files.")

files = sorted([fn for fn in os.listdir(cv_folder) if fn.lower().endswith('.' + FILE_TYPE)])
files = files[:MAX_FILES]

results = []

for filename in files:
    path = os.path.join(cv_folder, filename)
    try:
        text = extract_text(path)
    except Exception as e:
        print(f"Skipping {filename}: extract_text error: {e}")
        continue

    algorithms = {}
    for alg in ('kmp','rk','brute'):
        start = time.perf_counter()
        res = search_multiple(text, patterns, algorithm=alg, case_sensitive=False)
        end = time.perf_counter()
        matched = {p for p,r in res.items() if r['count']>0}
        score = (len(matched)/len(patterns))*100 if patterns else 0
        comparisons = sum(r['comparisons'] for r in res.values())
        time_ms = sum(r['time_ms'] for r in res.values())
        algorithms[alg] = {'score': round(score,2), 'comparisons': comparisons, 'time_ms': round(time_ms,2)}

    average_score = round(sum(d['score'] for d in algorithms.values())/len(algorithms),2)
    results.append({'filename': filename, 'algorithms': algorithms, 'average_score': average_score})

# sort
results.sort(key=lambda x: x['average_score'], reverse=True)

print('\nBatch Analysis Summary')
print('=' * 50)
print(f'Total Files Processed: {len(results)}')
print(f'File Type: {FILE_TYPE.upper()}')
print(f'Job Type: {JOB}')
print(f'Number of Keywords: {len(patterns)}')

# Calculate total comparisons for each algorithm
total_comparisons = {
    'kmp': sum(r['algorithms']['kmp']['comparisons'] for r in results),
    'rk': sum(r['algorithms']['rk']['comparisons'] for r in results),
    'brute': sum(r['algorithms']['brute']['comparisons'] for r in results)
}

# Calculate total time for each algorithm
total_time = {
    'kmp': sum(r['algorithms']['kmp']['time_ms'] for r in results),
    'rk': sum(r['algorithms']['rk']['time_ms'] for r in results),
    'brute': sum(r['algorithms']['brute']['time_ms'] for r in results)
}

print('\nAlgorithm Performance')
print('-' * 50)
print(f'KMP Total Comparisons: {total_comparisons["kmp"]:,}')
print(f'Rabin-Karp Total Comparisons: {total_comparisons["rk"]:,}')
print(f'Brute Force Total Comparisons: {total_comparisons["brute"]:,}')

print('\nExecution Time (ms)')
print('-' * 50)
print(f'KMP Total Time: {total_time["kmp"]:.2f} ms')
print(f'Rabin-Karp Total Time: {total_time["rk"]:.2f} ms')
print(f'Brute Force Total Time: {total_time["brute"]:.2f} ms')

print('\nTop 10 Results by Average Score')
print('-' * 50)
for r in results[:10]:
    print(f"{r['filename']}: avg={r['average_score']} | kmp={r['algorithms']['kmp']['score']} rk={r['algorithms']['rk']['score']} brute={r['algorithms']['brute']['score']}")

print(f"\nProcessed {len(results)} files from {cv_folder}")
