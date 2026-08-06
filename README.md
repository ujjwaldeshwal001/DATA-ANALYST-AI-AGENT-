# 📊 Data Analyst Agent

A **Streamlit + Agno + DuckDB + OpenAI** app that lets you upload a CSV/Excel file and ask natural-language questions about your data. The agent writes and runs DuckDB SQL queries to answer you.

## 1. Requirements

- **Python 3.10 – 3.14** (tested on Python 3.14.4 on Windows 11)
- An **OpenAI API key**

## 2. Setup & Run (Windows)

Open **Command Prompt (cmd)** or **PowerShell** in the project folder, then run:

```bat
:: 1) Create a virtual environment
python -m venv venv

:: 2) Activate it (Windows - PowerShell)
venv\Scripts\Activate.ps1
::   (or in cmd: venv\Scripts\activate)

:: 3) Upgrade pip (optional but recommended)
python -m pip install --upgrade pip

:: 4) Install dependencies
pip install -r requirements.txt

:: 5) Run the app
streamlit run app.py
```

> Your terminal prompt should now show `(venv)`. When you're done, deactivate with `deactivate`.
>
> **Note:** The pinned versions in `requirements.txt` are selected to have prebuilt wheels for Python 3.14 on Windows. Older pins (e.g. pandas 2.2.3) have no `cp314` wheel and would try to compile from source (which fails without a C compiler).

### Verified installed versions

```
streamlit 1.61.1
pandas 2.3.3
duckdb 1.5.5
openai 2.53.0
agno 2.8.7
python-dotenv 1.2.2
```

## 3. Get an OpenAI API key

1. Go to <https://platform.openai.com/api-keys> and log in.
2. Click **Create new secret key**, give it a name, and copy it (it starts with `sk-...`).
3. Add a **small credit balance** to your OpenAI account (the app costs ~cents per query).
4. Put the key in one of two places:
   - **In the app sidebar** (type it in the password box) — easiest, but only lasts for the session.
   - **In a `.env` file** — persistent. Copy `.env.example` to `.env` and paste your key:
     ```env
     OPENAI_API_KEY=sk-your-actual-key-here
     ```

## 4. What is `agno`?

**Agno** (formerly _Phidata_) is a lightweight Python framework for building **AI agents**. An agent is an LLM (e.g. GPT-4o) that has access to **tools** — functions it can call to read data, run SQL, execute code, browse, etc. Agno wires the model + tools together and lets the model decide when to call them.

Install it with:

```bash
pip install agno
```

Two key tools used here:

- **`DuckDbTools`** (`from agno.tools.duckdb import DuckDbTools`)
  - Lets the agent run **SQL queries** against a DuckDB database.
  - We load the uploaded file into an in-memory DuckDB table named `uploaded_data`, then the agent queries it like a real database. Great for `SELECT`, `GROUP BY`, `AVG`, `JOIN`, etc.

- **`PandasTools`** (`from agno.tools.pandas import PandasTools`)
  - Lets the agent run **Python/Pandas code** for data manipulation — filtering, cleaning, transforming, pivoting, merging — anything SQL is awkward for.

## 5. Sample data & example queries

Upload **`sample_data.csv`** (10 rows of fake orders), then try:

1. "What is the total sales amount by region?"
2. "Which product had the highest total revenue?"
3. "Show me the monthly sales trend for 2024."
4. "What is the average unit price for electronics products?"
5. "How many orders were placed in the North region?"

## 6. Project files

| File               | Purpose                       |
| ------------------ | ----------------------------- |
| `app.py`           | The Streamlit app (main code) |
| `requirements.txt` | Pinned package versions       |
| `sample_data.csv`  | Sample CSV with 10 rows       |
| `.env.example`     | Template for your API key     |
