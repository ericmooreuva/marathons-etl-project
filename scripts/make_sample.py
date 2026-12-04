"""Build the fixed sample data/marathon_results.csv from the full Zenodo file (run once)."""
import sys
import pandas as pd

raw, out = sys.argv[1], sys.argv[2]
d = pd.read_csv(f"{raw}/all_marathons_final.csv", low_memory=False)

# 8 random results for each marathon in 2001, 2010, and 2019 (fixed seed)
parts = []
for year in [2001, 2010, 2019]:
    for marathon in sorted(d['Marathon'].unique()):
        g = d[(d['Year'] == year) & (d['Marathon'] == marathon)]
        parts.append(g.sample(n=min(8, len(g)), random_state=2029))

# 3 real misaligned rows: text such as '(M38)' in Place
place_number = pd.to_numeric(d['Place'], errors='coerce')
parts.append(d[place_number.isna() & d['Place'].notna()].head(3))
s = pd.concat(parts, ignore_index=True)

# Inject known problems so every rule is exercised
s.loc[1, 'Age'] = 0                         # invalid age: kept, blank age group
s.loc[2, 'Time'] = 95.5                     # faster than the world record: rejected
s = pd.concat([s, s.iloc[[0]]], ignore_index=True)   # exact duplicate: rejected
s.to_csv(f"{out}/marathon_results.csv", index=False)
print(len(s), "result rows")
print(s.groupby(['Year', 'Marathon']).size().unstack(fill_value=0))
