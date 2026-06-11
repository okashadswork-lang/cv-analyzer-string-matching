# (left unchanged) Example helper — preserved in place
import csv

def read_csv(path):
    with open(path, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        return list(reader)
