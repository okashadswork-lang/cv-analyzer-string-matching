import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'webapp'))

from algorithms import search_multiple
from utils import extract_text
import pandas as pd
from collections import defaultdict

def analyze_batch_cvs(cv_folder, job_desc_file, file_type='pdf', algorithm='kmp'):
    """
    Analyze a batch of CVs and rank them based on keyword matches
    
    Args:
        cv_folder (str): Path to folder containing CVs
        job_desc_file (str): Path to job description file
        file_type (str): Type of files to analyze ('pdf' or 'docx')
        algorithm (str): Algorithm to use ('kmp', 'rk', or 'brute')
    
    Returns:
        list: Sorted list of CV analysis results
    """
    # Read job description and extract keywords
    with open(job_desc_file, 'r', encoding='utf-8') as f:
        job_desc = f.read()
    
    # Extract keywords (assuming one per line)
    keywords = [k.strip() for k in job_desc.splitlines() if k.strip()]
    
    results = []
    
    # Process each CV in the folder
    for filename in os.listdir(cv_folder):
        if not filename.lower().endswith(f'.{file_type}'):
            continue
            
        cv_path = os.path.join(cv_folder, filename)
        try:
            # Extract text from CV
            cv_text = extract_text(cv_path)
            
            # Search for keywords
            search_results = search_multiple(cv_text, keywords, algorithm=algorithm)
            
            # Calculate match statistics
            matched = [k for k, r in search_results.items() if r['count'] > 0]
            missing = [k for k, r in search_results.items() if r['count'] == 0]
            score = (len(matched) / len(keywords)) * 100 if keywords else 0
            
            # Collect keyword frequency details
            keyword_freq = {k: r['count'] for k, r in search_results.items()}
            
            results.append({
                'filename': filename,
                'score': score,
                'matched_keywords': matched,
                'missing_keywords': missing,
                'keyword_frequencies': keyword_freq,
                'total_keywords_found': sum(v for v in keyword_freq.values())
            })
            
        except Exception as e:
            print(f"Error processing {filename}: {str(e)}")
    
    # Sort by score descending
    results.sort(key=lambda x: x['score'], reverse=True)
    return results

def generate_report(results, output_file):
    """Generate a detailed report of the analysis"""
    
    # Create a DataFrame for better formatting
    df = pd.DataFrame(results)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("CV Analysis Report\n")
        f.write("=================\n\n")
        
        # Overall statistics
        f.write("Summary Statistics:\n")
        f.write(f"Total CVs analyzed: {len(results)}\n")
        f.write(f"Average match score: {df['score'].mean():.2f}%\n")
        f.write(f"Highest match score: {df['score'].max():.2f}%\n")
        f.write(f"Lowest match score: {df['score'].min():.2f}%\n\n")
        
        # Detailed results for each CV
        f.write("Detailed Results (Ranked by Match Score):\n")
        f.write("----------------------------------------\n\n")
        
        for idx, result in enumerate(results, 1):
            f.write(f"{idx}. {result['filename']}\n")
            f.write(f"   Match Score: {result['score']:.2f}%\n")
            f.write(f"   Total Keywords Found: {result['total_keywords_found']}\n")
            f.write("   Matched Keywords:\n")
            for kw in result['matched_keywords']:
                freq = result['keyword_frequencies'][kw]
                f.write(f"     - {kw} (found {freq} times)\n")
            if result['missing_keywords']:
                f.write("   Missing Keywords:\n")
                for kw in result['missing_keywords']:
                    f.write(f"     - {kw}\n")
            f.write("\n")

def main():
    cv_folder = os.path.join(os.path.dirname(__file__), '..', 'dataset1', 'cvs')
    job_desc_file = os.path.join(os.path.dirname(__file__), '..', 'dataset1', 'job_description.txt')
    results_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
    
    # Ensure results directory exists
    os.makedirs(results_dir, exist_ok=True)
    
    # Check if job description exists
    if not os.path.exists(job_desc_file):
        print("Error: job_description.txt not found in dataset1 folder")
        return

    # Analyze both file types
    file_types = ['pdf', 'docx']
    all_results = {}

    for file_type in file_types:
        print(f"\nAnalyzing {file_type.upper()} files in {cv_folder}...")
        results = analyze_batch_cvs(cv_folder, job_desc_file, file_type=file_type)
        
        if results:
            all_results[file_type] = results
            
            # Generate individual report for this file type
            output_file = os.path.join(results_dir, f'batch_analysis_report_{file_type}.txt')
            generate_report(results, output_file)
            print(f"Report generated at: {output_file}")
            
            # Print top 3 matches for this file type
            print(f"\nTop 3 Matching {file_type.upper()} CVs:")
            for idx, result in enumerate(results[:3], 1):
                print(f"{idx}. {result['filename']} - {result['score']:.2f}% match")
        else:
            print(f"No {file_type.upper()} files found to analyze")

    if all_results:
        # Generate combined summary report
        summary_file = os.path.join(results_dir, 'batch_analysis_summary.txt')
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("CV Analysis Summary Report\n")
            f.write("=======================\n\n")
            
            # Overall best matches across all formats
            all_cvs = []
            for file_type, results in all_results.items():
                all_cvs.extend([(r['filename'], r['score'], file_type) for r in results])
            
            all_cvs.sort(key=lambda x: x[1], reverse=True)
            
            f.write("Top 5 Best Matches (All Formats):\n")
            f.write("--------------------------------\n")
            for idx, (filename, score, fmt) in enumerate(all_cvs[:5], 1):
                f.write(f"{idx}. {filename} ({fmt.upper()}) - {score:.2f}% match\n")
            
            # Statistics by file type
            for file_type, results in all_results.items():
                f.write(f"\n{file_type.upper()} Statistics:\n")
                f.write("-" * (len(file_type) + 12) + "\n")
                df = pd.DataFrame(results)
                f.write(f"Total CVs: {len(results)}\n")
                f.write(f"Average Score: {df['score'].mean():.2f}%\n")
                f.write(f"Highest Score: {df['score'].max():.2f}%\n")
                f.write(f"Lowest Score: {df['score'].min():.2f}%\n")

        print(f"\nSummary report generated at: {summary_file}")
        
        # Print overall top 3 matches to console
        print("\nOverall Top 3 Matches (All Formats):")
        for idx, (filename, score, fmt) in enumerate(all_cvs[:3], 1):
            print(f"{idx}. {filename} ({fmt.upper()}) - {score:.2f}% match")

if __name__ == '__main__':
    main()