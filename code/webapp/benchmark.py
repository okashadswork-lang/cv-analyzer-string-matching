import os
import time
import csv
from typing import List, Dict
import matplotlib.pyplot as plt
import pandas as pd

from utils import extract_text
from algorithms import search_multiple


def run_single_cv(cv_path, patterns, algorithm, case_sensitive=False):
    text = extract_text(cv_path)
    start = time.perf_counter()
    results = search_multiple(text, patterns, algorithm=algorithm, case_sensitive=case_sensitive)
    end = time.perf_counter()
    total_time_ms = sum(r['time_ms'] for r in results.values())
    total_comparisons = sum(r['comparisons'] for r in results.values())
    total_matches = sum(r['count'] for r in results.values())
    return {
        'cv': os.path.basename(cv_path),
        'algorithm': algorithm,
        'num_patterns': len(patterns),
        'matched_count': total_matches,
        'total_comparisons': total_comparisons,
        'total_time_ms': total_time_ms,
        'wall_time_ms': (end - start) * 1000.0,
    }


def run_bench(cv_dir: str, jd_file: str, out_csv: str, out_plots_dir: str, algorithms: List[str]=None) -> None:
    if algorithms is None:
        algorithms = ['kmp', 'rk', 'brute']
    
    # Ensure output directories exist
    os.makedirs(out_plots_dir, exist_ok=True)
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)

    # Load patterns from job description file
    with open(jd_file, 'r', encoding='utf-8', errors='ignore') as f:
        patterns = [line.strip() for line in f.readlines() if line.strip()]

    if not patterns:
        print('No patterns found in job description file:', jd_file)
        return

    rows = []
    cv_files = []
    
    # Find CV files
    for fn in os.listdir(cv_dir):
        path = os.path.join(cv_dir, fn)
        if os.path.isfile(path) and fn.lower().split('.')[-1] in ('txt', 'pdf', 'docx'):
            cv_files.append(path)

    if not cv_files:
        print('No CV files found in:', cv_dir)
        return

    print(f'Running benchmark on {len(cv_files)} CVs with {len(patterns)} patterns...')

    # Run experiments
    for cv in cv_files:
        print(f'Processing {os.path.basename(cv)}...')
        for alg in algorithms:
            # Single pattern test (first keyword)
            r = run_single_cv(cv, [patterns[0]], algorithm=alg)
            r['experiment'] = 'single'
            r['pattern'] = patterns[0]
            rows.append(r)
            
            # Multi-pattern test (all keywords)
            r = run_single_cv(cv, patterns, algorithm=alg)
            r['experiment'] = 'multi'
            r['pattern'] = 'all'
            rows.append(r)

    # Write CSV
    keys = ['cv', 'algorithm', 'experiment', 'pattern', 'num_patterns', 'matched_count', 'total_comparisons', 'total_time_ms', 'wall_time_ms']
    with open(out_csv, 'w', newline='', encoding='utf-8') as csvf:
        writer = csv.DictWriter(csvf, fieldnames=keys)
        writer.writeheader()
        for row in rows:
            out = {k: row.get(k, '') for k in keys}
            writer.writerow(out)

    df = pd.DataFrame(rows)
    # Aggregate by algorithm for multi experiment
    multi_df = df[df['experiment'] == 'multi']
    if not multi_df.empty:
        agg = multi_df.groupby('algorithm').agg({'total_time_ms': 'mean', 'total_comparisons': 'mean', 'matched_count': 'mean'}).reset_index()
        # Time bar
        plt.figure(figsize=(8, 5))
        plt.bar(agg['algorithm'], agg['total_time_ms'], color=['#4e79a7', '#f28e2b', '#e15759'])
        plt.ylabel('Average total_time_ms')
        plt.title('Average time by algorithm (multi-pattern)')
        plt.savefig(os.path.join(out_plots_dir, 'time_by_algorithm_multi.png'), bbox_inches='tight')
        plt.close()

        # Comparisons bar
        plt.figure(figsize=(8, 5))
        plt.bar(agg['algorithm'], agg['total_comparisons'], color=['#76b7b2', '#59a14f', '#edc949'])
        plt.ylabel('Average comparisons')
        plt.title('Average comparisons by algorithm (multi-pattern)')
        plt.savefig(os.path.join(out_plots_dir, 'comparisons_by_algorithm_multi.png'), bbox_inches='tight')
        plt.close()

    print('Benchmark complete. CSV:', out_csv)
    print('Plots saved in:', out_plots_dir)


if __name__ == '__main__':
    # Use absolute paths relative to this script
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    cv_dir = os.path.join(base_dir, 'dataset', 'cvs')
    jd_file = os.path.join(base_dir, 'dataset', 'job_descriptions', 'data_scientist.txt')
    out_csv = os.path.join(base_dir, 'results', 'benchmark_results.csv')
    out_plots = os.path.join(base_dir, 'results', 'plots')

    run_bench(cv_dir, jd_file, out_csv, out_plots)
