# Sprint project 01
> E-Commerce Data Pipeline

Hi! this is the first of several projects we're going to be working on during this course.
You will be expected to finish this project on your own, but you can use the available channels on Discord to ask questions and help others. 

Please go through this `README` file before starting. It will give you a better idea of what you need to accomplish.

## The Business problem

You are working for one of the largest e-commerce sites in Latam and they requested the Data Science team to analyze company data and make visualizations to better understand the company's performance on specific metrics during the years 2016-2018.

There are two main areas they want to explore: **Revenue** and **Delivery**.

Basically, they would like to understand how much revenue they got each year, which were the most and least popular product categories, and how much revenue they got in each state. On the other hand, it's important to know how effectively the company is delivering the sold products to their users. For example, by identifying the difference between the estimated delivery date and the real one, for each month and state.

## About the data

You will consume and use data from two sources.

The first one is a Brazilian e-commerce public dataset of orders made at the Olist Store, provided as CSVs files. This is real commercial data, that has been anonymized. The dataset has information on 100k orders from 2016 to 2018 made at multiple marketplaces in Brazil. Its features allow viewing orders from multiple dimensions: order status, delivery date, product information, customer information, geolocation, customer reviews, among others. You will find an image showing the database schema at `images/data_schema.png`. 

- To get the dataset, please download it from this [link](https://drive.google.com/file/d/1HIy4LNNQESuXUj-u_mNJTCGCRrCeSbo-/view?usp=share_link), extract the `dataset` folder from the `.zip` file, and place it into the root project folder. See `ASSIGNMENT.md`, section **Project Structure** to validate you've placed the dataset as it's needed.

The second source is a public API: https://date.nager.at. You will use it to retrieve information about Brazil's Public Holidays and correlate it with certain metrics about product delivery.

## Technical aspects

Because the team knows the data will come from different sources and formats, you will probably have to provide these kinds of reports on a monthly or annual basis. They decided to build a data pipeline (ELT) that they can execute from time to time to produce the results. You will have to go through the steps outlined in `ASSIGNMENT.md` to build this pipeline.

The technologies involved are:
- Python as the main programming language
- Pandas for consuming data from CSVs files
- Requests for querying the public holidays API
- SQLite as a database engine
- SQL as the main language for storing, manipulating, and retrieving data in our Data Warehouse
- Matplotlib and Seaborn for the visualizations
- Jupyter notebooks to make the report an interactive way

## Getting started

Follow these steps to set up the project locally, validate the pipeline, and review the results.

### Prerequisites

- **Python** 3.9, 3.10, 3.11, or 3.12 (see `ASSIGNMENT.md` for compatibility notes).
- **pip** and **Git**.
- **Internet access** — the extract step calls the public holidays API at https://date.nager.at.
- **OS**: Linux, macOS, or Windows.

For the optional Airflow task, use **Python 3.10 or 3.11** in a separate virtual environment (Airflow 2.9 does not support Python 3.12+).

### 1. Clone the repository

```console
$ git clone <your-repo-url> sprint-project-01
$ cd sprint-project-01
```

### 2. Create a virtual environment and install dependencies

We recommend Python 3.9 for the main pipeline. A `requirements.txt` file lists all runtime and test dependencies.

```console
$ python3 -m venv venv
$ source venv/bin/activate          # Linux / macOS
# .\venv\Scripts\activate           # Windows PowerShell

$ pip install --upgrade pip
$ pip install -r requirements.txt
```

### 3. Download and place the dataset

The CSV files are **not** included in this repository (they are large). Download the ZIP from the [Google Drive link](https://drive.google.com/file/d/1HIy4LNNQESuXUj-u_mNJTCGCRrCeSbo-/view?usp=share_link), extract it, and place the `dataset/` folder at the project root:

```text
sprint-project-01/
├── dataset/
│   ├── olist_customers_dataset.csv
│   ├── olist_geolocation_dataset.csv
│   ├── olist_order_items_dataset.csv
│   ├── olist_order_payments_dataset.csv
│   ├── olist_order_reviews_dataset.csv
│   ├── olist_orders_dataset.csv
│   ├── olist_products_dataset.csv
│   ├── olist_sellers_dataset.csv
│   └── product_category_name_translation.csv
├── src/
├── queries/
└── ...
```

If `dataset/` is missing or incomplete, `pytest` and the notebook will fail during extract.

### 4. Run the unit tests

From the project root (with the virtual environment activated):

```console
$ pytest tests/ -v
```

All **11 tests** should pass:

- `tests/test_extract.py` — public holidays API and CSV extract
- `tests/test_transform.py` — SQL queries and Pandas transforms (uses a fixture that runs the full extract/load pipeline)

To run a single module:

```console
$ pytest tests/test_extract.py -v
$ pytest tests/test_transform.py -v
```

> If you see `SystemExit: HTTPSConnectionPool ... date.nager.at`, the environment cannot reach the holidays API. Check your network or DNS; this is an environment issue, not a code defect.

### 5. Run the full pipeline in the notebook

```console
$ jupyter notebook "AnyoneAI - Sprint Project 01.ipynb"
```

In the notebook:

1. Use **Kernel → Restart & Run All**.
2. Confirm every cell runs without errors (Extract → Load → Transform → Visualize).
3. Review the charts and the written analyses in sections 4.1 and 4.2.

When the run finishes, `olist.db` is created at the project root. You can inspect it with any SQLite client (for example, DBeaver: **File → New Database Connection → SQLite** and select `olist.db`).

Generated artifacts (`olist.db`, `airflow/staging/`, `airflow/reports/`, virtual environments) are listed in `.gitignore` and should not be committed.

### 6. Review checklist

Use this list when validating a submission or your own work:

| Step | What to check |
| ---- | ------------- |
| Dataset | All nine CSV files are under `dataset/` |
| Tests | `pytest tests/ -v` — 11 passed |
| Notebook | Restart & Run All — no errors; plots render |
| Warehouse | `olist.db` exists and contains raw tables after load |
| Queries | Transform cells return expected metrics (revenue, delivery, categories) |
| Code style | Optional: `black --line-length=88 .` |

For implementation details and the project layout, see `ASSIGNMENT.md`.

### Optional: Apache Airflow

This repository includes an optional DAG under `airflow/` that orchestrates the same ELT steps using the modules in `src/`. Airflow is **not** in the main `requirements.txt`; install it in a dedicated environment (`venv-airflow/`).

Quick test (no scheduler or web UI):

```console
$ source venv-airflow/bin/activate
$ export AIRFLOW_HOME="$(pwd)/airflow_home"
$ export AIRFLOW__CORE__DAGS_FOLDER="$(pwd)/airflow/dags"
$ export AIRFLOW__CORE__LOAD_EXAMPLES=False
$ airflow dags test olist_elt_pipeline $(date +%Y-%m-%d)
```

After a successful run you will have `olist.db` (raw + `report_*` tables) and CSV exports under `airflow/reports/`.

Full setup (constraints file, metadata DB, scheduler, web UI) is documented in [`airflow/README.md`](airflow/README.md).

### Troubleshooting

| Symptom | Likely cause | Fix |
| ------- | ------------ | --- |
| `HTTPSConnectionPool ... date.nager.at` | No internet or blocked DNS | Use a network that can reach the API |
| `FileNotFoundError: dataset/...` | Missing or incomplete `dataset/` | Re-download the ZIP and extract to the project root |
| `ModuleNotFoundError: pandas` (etc.) | Virtual env not activated or deps not installed | `source venv/bin/activate && pip install -r requirements.txt` |
| `unable to open database file` | Write permissions on project root | Ensure the folder is writable for `olist.db` |
| `airflow: command not found` | Airflow venv not activated | `source venv-airflow/bin/activate` |
| DAG missing in Airflow UI | Wrong `DAGS_FOLDER` | Re-export `AIRFLOW__CORE__DAGS_FOLDER` before starting scheduler/webserver |

## Code Style

Following a style guide keeps the code's aesthetics clean and improves readability, making contributions and code reviews easier. Automated Python code formatters make sure your codebase stays in a consistent style without any manual work on your end. If adhering to a specific style of coding is important to you, employing an automated to do that job is the obvious thing to do. This avoids bike-shedding on nitpicks during code reviews, saving you an enormous amount of time overall.

We use [Black](https://black.readthedocs.io/) for automated code formatting in this project, you can run it with:

```console
$ black --line-length=88 .
```

Wanna read more about Python code style and good practices? Please see:
- [The Hitchhiker’s Guide to Python: Code Style](https://docs.python-guide.org/writing/style/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)

## Tests

We provide unit tests along with the project that you can run and check from your side the code meets the minimum requirements of correctness needed to approve. To run just execute:

```console
$ pytest tests/
```

If you want to learn more about testing Python code, please read:
- [Effective Python Testing With Pytest](https://realpython.com/pytest-python-testing/)
- [The Hitchhiker’s Guide to Python: Testing Your Code](https://docs.python-guide.org/writing/tests/)
