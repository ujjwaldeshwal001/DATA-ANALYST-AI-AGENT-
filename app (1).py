import tempfile
import csv
import os
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.duckdb import DuckDbTools
from agno.tools.pandas import PandasTools

# Load .env file if present (for OPENAI_API_KEY)
load_dotenv()


def preprocess_and_save(file):
    """Preprocess uploaded file and save to a temp CSV. Returns (temp_path, columns, df)."""
    try:
        # Case-insensitive extension check using the original filename
        file_name = file.name.lower()
        if file_name.endswith('.csv'):
            df = pd.read_csv(file, encoding='utf-8', na_values=['NA', 'N/A', 'missing'])
        elif file_name.endswith('.xlsx'):
            df = pd.read_excel(file, na_values=['NA', 'N/A', 'missing'])
        else:
            st.error("Unsupported file format. Please upload a CSV or Excel file.")
            return None, None, None

        # Basic sanity check
        if df.empty:
            st.error("The uploaded file is empty. Please upload a file with data.")
            return None, None, None

        # Normalize column names: strip whitespace, replace spaces with underscores
        df.columns = [str(c).strip().replace(" ", "_") for c in df.columns]

        # Convert date-like columns and coerce numeric object columns
        for col in df.columns:
            if 'date' in col.lower():
                df[col] = pd.to_datetime(df[col], errors='coerce')
            elif df[col].dtype == 'object':
                try:
                    df[col] = pd.to_numeric(df[col])
                except (ValueError, TypeError):
                    pass

        # Write to temp CSV with QUOTE_ALL so special characters are safe
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as temp_file:
            temp_path = temp_file.name
            df.to_csv(temp_path, index=False, quoting=csv.QUOTE_ALL)

        return temp_path, df.columns.tolist(), df
    except Exception as e:
        st.error(f"Error processing file: {e}")
        return None, None, None


# ------------- Page setup -------------
st.set_page_config(page_title="Data Analyst Agent", page_icon="📊", layout="wide")
st.title("📊 Data Analyst Agent")

# ------------- Sidebar: API key -------------
with st.sidebar:
    st.header("API Keys")

    # Prefer .env value, fall back to session state, then to manual input
    env_key = os.getenv("OPENAI_API_KEY", "").strip()
    session_key = st.session_state.get("openai_key", "")

    openai_key = st.text_input(
        "OpenAI API key:",
        type="password",
        value=session_key,
        placeholder="sk-..." if not env_key else "Loaded from .env",
    )

    if openai_key:
        st.session_state.openai_key = openai_key
        st.success("API key saved to session!")
    elif env_key:
        st.session_state.openai_key = env_key
        st.info("Using OPENAI_API_KEY from .env file.")
    else:
        st.warning("Please provide your OpenAI API key (or add it to .env).")

    st.markdown("---")
    st.markdown("**How to get a key:** [platform.openai.com/api-keys](https://platform.openai.com/api-keys)")

# ------------- Data upload -------------
uploaded_file = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"])

if st.button("Reset / Re-upload data"):
    for k in ("openai_key", "generated_code"):
        st.session_state.pop(k, None)
    st.rerun()

if uploaded_file is not None and "openai_key" in st.session_state:
    file_signature = f"{uploaded_file.name}-{uploaded_file.size}"
    if st.session_state.get("current_file") != file_signature:
        temp_path, columns, df = preprocess_and_save(uploaded_file)
        st.session_state.temp_path = temp_path
        st.session_state.columns = columns
        st.session_state.df = df
        st.session_state.current_file = file_signature
    else:
        temp_path = st.session_state.temp_path
        columns = st.session_state.columns
        df = st.session_state.df

    if temp_path and columns and df is not None:
        st.write("Uploaded Data:")
        st.dataframe(df)
        st.write("Uploaded columns:", columns)

# Load CSV into DuckDB (idempotent: drop & recreate)
        duckdb_tools = DuckDbTools()
        # Clean up any previously created table, then load the CSV
        try:
            duckdb_tools.run_query("DROP TABLE IF EXISTS uploaded_data")
        except Exception:
            pass
        duckdb_tools.load_local_csv_to_table(path=temp_path, table="uploaded_data")

        data_analyst_agent = Agent(
            model=OpenAIChat(id="gpt-4o", api_key=st.session_state.openai_key),
            tools=[duckdb_tools, PandasTools()],
            instructions=(
                "You are an expert data analyst. Data is stored in the DuckDB table "
                "'uploaded_data'. Use the DuckDB tools to run SQL queries against that "
                "table to answer the user's question. Always show the SQL you ran and "
                "the resulting numbers/table. Provide clear, concise answers. If a "
                "query fails, explain why and try a corrected approach."
            ),
            markdown=True,
        )

        if "generated_code" not in st.session_state:
            st.session_state.generated_code = None

        user_query = st.text_area("Ask a query about the data:")
        st.info("💡 Check your terminal for a clearer output of the agent's response")

        if st.button("Submit Query"):
            if user_query.strip() == "":
                st.warning("Please enter a query.")
            else:
                try:
                    with st.spinner('Processing your query...'):
                        response = data_analyst_agent.run(user_query)
                        if hasattr(response, 'content'):
                            response_content = response.content
                        elif hasattr(response, 'get_content_as_string'):
                            response_content = response.get_content_as_string()
                        else:
                            response_content = str(response)
                    st.markdown(response_content)
                except Exception as e:
                    st.error(f"Error generating response from the agent: {e}")
                    st.error("Please try rephrasing your query or check if the data format is correct.")
