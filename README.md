# marathons-etl-project

An ETL pipeline in Docker that cleans US marathon results from 2000-2019, adds groups (pace and age), combines race details and the Boston qualifying standard for each marathon, highlights BQ standards, and saves the results in a csv file. Runs on a small ,fixed sample located in the data/ directory.

![Architecture](assets/architecture.png)

## Data Source

- "data/marathon_results.csv": 244 row sample of [Marathon Data 2000-2019](https://zenodo.org/records/6959864) (Albrecht, Ring-Jarvi & Hammerling, CC BY 4.0), by scripts/make_sample.py
- "data/marathons.csv": city, state, and month
- "data/bq_standards.csv": Boston qualifying standards from [Wikipedia](https://en.wikipedia.org/wiki/Boston_Marathon_Qualifying_Standards), by scripts/make_bq_standards.py

## Build, Run, Test
```bash
  docker build -t marathons-etl-project:1.0.0 .
  docker run --rm -v "$PWD/data":/app/data:ro -v "$PWD/output":/app/output marathons-etl-project:1.0.0
  docker run --rm --entrypoint python marathons-etl-project:1.0.0 tests/check_pipeline.py
``` 

Run without building, from repo:
```bash
docker run --rm -v "$PWD/output":/app/output ghcr.io/ericmooreuva/marathons-etl-project:1.0.0
```

With MySQL: copy ```.env.example``` to ```.env```, fill in your values, then

```bash
source .env
docker run --rm -e DBHOST -e DBUSER -e DBPASS -e DBNAME \
  -v "$PWD/data":/app/data:ro -v "$PWD/output":/app/output marathons-etl-project:1.0.0
```

The run also loads the cleaned finishers into the ```marathon_finishers``` table. Evidence: ```evidence/mysql-count.txt```.

The test prints "All checks passed" and exits with nonzero result if any test fails.

## Config
No config is needed for sample. Optional MySQL loads from env variables. copy .env.example to .env, then source .env

## Output
Results are in output/ on host and remain there after container exits. finishers.csv, race_summary.csv, pace_by_year_sex.csv, run_metrics.csv. An example of an expected result for sample data is in expected_output/.

## Extra Credit
- **GHCR image:** `ghcr.io/ericmooreuva/marathons-etl-project:1.0.0` with a no-build `docker run` command above. Evidence: `evidence/ghcr-image.txt`
- **Run metrics:** records read, rejected (by reason), written, and elapsed time are printed and saved to `output/run_metrics.csv`
- **Database load:** finishers loaded into MySQL with credentials from environment variables, see `.env.example`. Evidence: `evidence/mysql-count.txt`

## Credits

- Data: L. Albrecht, R. Ring-Jarvi, D. Hammerling, *Marathon Data 2000-2019*, Zenodo, doi:10.5281/zenodo.6959864, CC BY 4.0. BQ standards: Wikipedia.
- Code: Eric Moore, MIT License
