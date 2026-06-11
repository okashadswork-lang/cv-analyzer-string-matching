import time
from typing import List, Tuple, Dict


def brute_force_search(text: str, pattern: str) -> Tuple[List[int], int]:
    """Brute force pattern search. Returns list of start indices and comparison count."""
    n = len(text)
    m = len(pattern)
    matches = []
    comparisons = 0
    if m == 0:
        return list(range(n + 1)), comparisons
    for i in range(n - m + 1):
        j = 0
        while j < m:
            comparisons += 1
            if text[i + j] != pattern[j]:
                break
            j += 1
        if j == m:
            matches.append(i)
    return matches, comparisons


def compute_lps(pattern: str) -> Tuple[List[int], int]:
    m = len(pattern)
    lps = [0] * m
    length = 0
    i = 1
    comparisons = 0
    while i < m:
        comparisons += 1
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1
    return lps, comparisons


def kmp_search(text: str, pattern: str) -> Tuple[List[int], int]:
    n = len(text)
    m = len(pattern)
    if m == 0:
        return list(range(n + 1)), 0
    lps, preprocess_comp = compute_lps(pattern)
    comparisons = preprocess_comp
    matches = []
    i = 0
    j = 0
    while i < n:
        comparisons += 1
        if text[i] == pattern[j]:
            i += 1
            j += 1
            if j == m:
                matches.append(i - j)
                j = lps[j - 1]
        else:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1
    return matches, comparisons


def rabin_karp_search(text: str, pattern: str, base: int = 256, mod: int = 101) -> Tuple[List[int], int]:
    n = len(text)
    m = len(pattern)
    matches = []
    comparisons = 0
    if m == 0:
        return list(range(n + 1)), comparisons
    if m > n:
        return matches, comparisons
    h = 1
    for i in range(m - 1):
        h = (h * base) % mod
    p_hash = 0
    t_hash = 0
    for i in range(m):
        p_hash = (base * p_hash + ord(pattern[i])) % mod
        t_hash = (base * t_hash + ord(text[i])) % mod
    for s in range(n - m + 1):
        # if hash equal then check
        comparisons += 1
        if p_hash == t_hash:
            match = True
            for i in range(m):
                comparisons += 1
                if text[s + i] != pattern[i]:
                    match = False
                    break
            if match:
                matches.append(s)
        if s < n - m:
            t_hash = (base * (t_hash - ord(text[s]) * h) + ord(text[s + m])) % mod
            if t_hash < 0:
                t_hash += mod
    return matches, comparisons


def search_multiple(text: str, patterns: List[str], algorithm: str = "kmp", case_sensitive: bool = False) -> Dict[str, Dict]:
    """Search a list of patterns in text using the specified algorithm.
    Returns dict mapping pattern -> {matches, comparisons, time}
    """
    if not case_sensitive:
        text_proc = text.lower()
        patterns_proc = [p.lower() for p in patterns]
    else:
        text_proc = text
        patterns_proc = patterns
    results = {}
    for pat_orig, pat in zip(patterns, patterns_proc):
        start = time.perf_counter()
        if algorithm == "brute":
            matches, comps = brute_force_search(text_proc, pat)
        elif algorithm == "rk":
            matches, comps = rabin_karp_search(text_proc, pat)
        else:
            matches, comps = kmp_search(text_proc, pat)
        end = time.perf_counter()
        results[pat_orig] = {
            "matches": matches,
            "count": len(matches),
            "comparisons": comps,
            "time_ms": (end - start) * 1000.0,
        }
    return results
