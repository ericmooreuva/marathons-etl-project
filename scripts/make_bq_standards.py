"""Write data/bq_standards.csv: Boston qualifying standards by era, sex, and age group.

Source: Wikipedia, "Boston Marathon Qualifying Standards" (men's times).
Women's standard = men's + 30 minutes. Before fall 2011, times up to 59 s over the
standard were accepted (grace); from fall 2011 they were not.
"""
GROUPS = ['18-34', '35-39', '40-44', '45-49', '50-54', '55-59',
          '60-64', '65-69', '70-74', '75-79', '80+']
ERAS = {'1990-2002': ([190, 195, 200, 205, 210, 215, 220, 225, 230, 230, 230], 0.9833),
        '2003-2012': ([190, 195, 200, 210, 215, 225, 240, 255, 270, 285, 300], 0.9833),
        '2013-2019': ([185, 190, 195, 205, 210, 220, 235, 250, 265, 280, 295], 0)}

rows = ['bq_era,sex,age_group,standard_minutes,grace_minutes']
for era in ERAS:
    minutes, grace = ERAS[era]
    for sex, extra in [('M', 0), ('F', 30)]:
        for group, men in zip(GROUPS, minutes):
            rows.append(f"{era},{sex},{group},{men + extra},{grace}")
with open('data/bq_standards.csv', 'w') as f:
    f.write('\n'.join(rows) + '\n')
print(len(rows) - 1, 'standards written')
