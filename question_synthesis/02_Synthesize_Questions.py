# Databricks notebook source
# MAGIC %md
# MAGIC # Synthesize Questions from AI generated Table Metadata

# COMMAND ----------

# %pip install mlflow mlflow[databricks] databricks-agents
# dbutils.library.restartPython()

# COMMAND ----------

import os
import mlflow
from textwrap import dedent
from pyspark.sql import functions as F, Window

#: Databricks notebook widgets for parameterization
# catalog/schema/table refers to source table.

dbutils.widgets.removeAll()

dbutils.widgets.text("catalog_name", os.getenv("ETL_CATALOG_NAME", "yyang"))
dbutils.widgets.text("schema_name", os.getenv("ETL_SCHEMA_NAME", "csv_health"))
dbutils.widgets.text("table_name", os.getenv("ETL_AI_COMMENT_TABLE_NAME", "genie_example_data_apc_ai_comment"))

catalog_name = dbutils.widgets.get("catalog_name")
schema_name = dbutils.widgets.get("schema_name")
table_name = dbutils.widgets.get("table_name")

# Get optional parameters from environment variables
num_syn = int(os.getenv("ETL_NUM_SYNTHETIC_QUESTIONS", "200"))
chosen_endpoint = os.getenv("ETL_LLM_ENDPOINT", "databricks-llama-4-maverick")
seed_questions_path = os.getenv("ETL_SEED_QUESTIONS_PATH", "/Volumes/yyang/csv_health/data/Questions (Sheet1).csv")
questions_table_name = os.getenv("ETL_QUESTIONS_TABLE_NAME", "questions_table")

# Construct fully qualified table names
input_tbl = f"{catalog_name}.{schema_name}.{table_name}"
question_table = f"{catalog_name}.{schema_name}.{questions_table_name}"

# Retrieve detailed table description (includes columns, data types, comments, etc.)
df_description = spark.sql(
    f"DESCRIBE EXTENDED {input_tbl}"
)
# Display the metadata
display(df_description)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1 – Load & Display Column Metadata From All Three Tables
# MAGIC
# MAGIC In this step we:
# MAGIC 1. Read the metadata tables into Spark DataFrames.
# MAGIC 2. Drop the obsolete `comment` column.
# MAGIC 3. Union the three DataFrames together.
# MAGIC 4. Display the full result so that the LLM can later consume every row from all tables.
# MAGIC
# MAGIC Because each table only contains one row per column in the underlying datasets, the overall size is small, so scanning the full tables is safe even though we normally limit scans.

# COMMAND ----------

# Load DataFrame and drop obsolete column
df = spark.table(input_tbl).drop("comment")

# Add a source column for traceability
df = df.withColumn("source_table", F.lit(f"{table_name}"))

#: only do union if you have multiple tables to concat together
# Union all
# combined_df = frpm_df.unionByName(sat_df).unionByName(school_df)
combined_df = df

# Display full metadata
display(combined_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2 – Synthesize \# of BI Questions with an LLM
# MAGIC
# MAGIC We will now:
# MAGIC 1. Extract the column metadata we displayed in Step&nbsp;1 into a textual form suitable for prompting.
# MAGIC 2. Construct a prompt that:
# MAGIC    * Instructs the model to generate BI questions similar in style to the three examples given by the user.
# MAGIC    * Specifies that the `comment` column should be ignored and that extra weight should be placed on `updated_comment`.
# MAGIC    * Embeds the full column list including their `updated_comment` field.
# MAGIC 3. Invoke the Databricks model-serving endpoint via `mlflow.deployments` to obtain exactly # questions.
# MAGIC 4. Display the generated questions.

# COMMAND ----------

# DBTITLE 1,seed biz questions I/O
df_questions = spark.read.option("header", "false").csv(seed_questions_path)
display(df_questions)

# COMMAND ----------

# DBTITLE 1,reformatting
example_questions = "\n".join([f"{i+1}. {q}" for i, q in enumerate(df_questions.toPandas().squeeze().tolist())])

# COMMAND ----------

print(example_questions)

# COMMAND ----------

# DBTITLE 1,I/O into question_table
df_questions = df_questions.withColumnRenamed("_c0", "query") \
    .withColumn("id", F.row_number().over(Window.orderBy(F.monotonically_increasing_id()))) \
    .select("id", "query")
df_questions.display()
df_questions.write.mode("overwrite").saveAsTable(question_table)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Start to Synthesize

# COMMAND ----------

# DBTITLE 1,pipeline for synthesize using LLM
# Ensure combined_df exists
df_pd = combined_df.select("col_name", "data_type", "updated_comment", "source_table").toPandas()

# Build metadata block for prompt
def row_to_line(row):
    return f"{row['col_name']} ({row['data_type']}, source={row['source_table']}) - {row['updated_comment']}"

metadata_lines = "\n".join(df_pd.apply(row_to_line, axis=1).tolist())

system_prompt = dedent(f"""
You are an expert data analyst tasked with crafting business-intelligence (BI) questions that can be answered from the provided datasets.

Requirements:
* Use every column from the available columns info given below.
* Produce exactly {num_syn} DISTINCT questions similar in style and complexity to the sample questions given below.
* Vary the metrics (those columns look like measuring metrics, e.g., continuous variables), aggregation (highest, lowest, average, count, percentage, etc.), filtering dimensions (e.g., those columns in "string", i.e., categorical variables), and output formats (list values, top-N, aggregated value, etc.). Synthesize according to the tone of typical BI questions. 
* Allow multiple metrics/aggregations/dimensions/output formats asked in a single question.
* Allow multiple related or drill down sub-questions in a single question.
* Do NOT repeat the sample questions verbatim.
* Number the questions 1-{num_syn}.
* Do NOT generate any programming code.
* Return the final result in a json dictionary format. Only return the dictionary as your output. Dont omit anything like using "..." in the middle of your output. If you encounter context window token limit, use UPPERCASE FONT to print warning msg like "----------------CONTEXT WINDOW TOKEN LIMIT of {{model_context_window_token_limit}} EXCEEDED!----------------"
* Dedupe the dictionary. If not enough, keep synthesizing until you have {num_syn} unique entries in the json dictionary.

Available columns with updated descriptions:\n{metadata_lines}

Sample questions:\n{example_questions}

\n
Dedupe before you return the final result. If not meeting the required number after dedupe, keep synthesizing then dedupe again. Repeat this loop until you have {num_syn} unique entries in the json dictionary.
""")

print(system_prompt)

# Initialize deployments client
try:
    from mlflow import deployments as ml_deployments
except ImportError:
    import mlflow.deployments as ml_deployments

client = ml_deployments.get_deploy_client("databricks")

print(f"Using LLM endpoint: {chosen_endpoint}")

response = client.predict(
    endpoint=chosen_endpoint,
    inputs={"messages": [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Please generate the {num_syn} BI questions now."}
    ]}
)

try:
    questions_text = response["choices"][0]["message"]["content"].strip()
except Exception:
    questions_text = str(response)

print("\n---------------------------------------------------------------\n")
print("Generated Questions:\n")
print(questions_text)

# COMMAND ----------

# TODO: if generate more than 200, say I tried 500, output above will skip many questions, it tends to use '...' in the answer. We have to use a loop to concatenate, or we can write an agent calling the above function tool to generate the answer set X times and concatenate with dedupe.

# COMMAND ----------

# DBTITLE 1,dict to df
import json

questions_text = questions_text.replace("```json","").replace("```", "")

questions_dict = json.loads(questions_text)
questions_df = spark.createDataFrame([(k, v) for k, v in questions_dict.items()], ["number", "query"])
display(questions_df)

# COMMAND ----------

duplicate_queries = questions_df.groupBy("query").count().filter("count > 1")
display(duplicate_queries)

# COMMAND ----------

display(duplicate_queries.agg(F.sum("count").alias("total_count")))

# COMMAND ----------

# MAGIC %md
# MAGIC TODO:
# MAGIC 1. LLM can generate well but not audit, e.g., for uniqueness, cause it doesn't check back historical tokens and do comparison stuff
# MAGIC 2. We can create a post script to remove dups from the df and let the LLM regenerate more batches (say each time 20) until initial expected number reached (we dont have to define an Agent)
# MAGIC 3. We can also define an superviser Agent with dedupe tool and synthesis agent.

# COMMAND ----------

questions_df = questions_df.dropDuplicates(["query"])
assert questions_df.count() == questions_df.select("query").distinct().count(), "Duplicates found in 'query' column"
questions_df

# COMMAND ----------

questions_df.count()

# COMMAND ----------

# DBTITLE 1,if string output, formatting output to be a DataFrame
# from pyspark.sql import Row

# # Convert questions_text (numbered list) to list of questions
# questions = [q.strip().split('. ', 1)[1] if '. ' in q else q.strip() for q in questions_text.split('\n') if q.strip() and q[0].isdigit()]

# # Create Spark DataFrame
# questions_df = spark.createDataFrame([Row(query=q) for q in questions]) 

# COMMAND ----------

# %sql
# drop table if exists $catalog_name.$schema_name.aisynthesized_questions_table

# COMMAND ----------

questions_df.write.mode("append") \
            .option("delta.enableChangeDataFeed", "false") \
            .saveAsTable(f"{catalog_name}.{schema_name}.aisynthesized_questions_table") 

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3 - Update the existing delta table storing questions 
# MAGIC
# MAGIC The managed VS index will sync on this table

# COMMAND ----------

print(question_table)

# COMMAND ----------

# DBTITLE 1,UPSERT Merge Operation
from delta.tables import DeltaTable

target_table = question_table

# Get current max id from the target table
max_id = spark.table(target_table).agg(F.max("id")).collect()[0][0]
if max_id is None:
    max_id = 0

# Add incremented id to questions_df
questions_with_id = questions_df.withColumn("id", F.monotonically_increasing_id() + max_id + 1)

# Select only required columns for upsert
upsert_df = questions_with_id.select("id", "query")

# Upsert into Delta table
delta_table = DeltaTable.forName(spark, target_table)
delta_table.alias("target").merge(
    upsert_df.alias("source"),
    "target.query = source.query"
).whenNotMatchedInsert(
  values={"id": "source.id", "query": "source.query"}
).execute()

# whenMatchedUpdate is skipped for above DeltaTable operation

# COMMAND ----------

# DBTITLE 1,check if n liines updated
spark.table(target_table).count()

# COMMAND ----------

# MAGIC %md
# MAGIC ## (Optional) Step 4 - Sync the VS Index manually
# MAGIC
# MAGIC Depending on your setting of the VS Index update schedule, e.g., if 'Continous', you can skip below. But if you have "Triggered", please manually sync the VS index by running below cells.

# COMMAND ----------

# MAGIC %pip install databricks-vectorsearch
# MAGIC %restart_python

# COMMAND ----------

from databricks.vector_search.client import VectorSearchClient
vsc = VectorSearchClient()

# COMMAND ----------

table_name = target_table

vs_index_fullname = table_name.replace("questions_table", "questions_table_vs")

# COMMAND ----------

index = vsc.get_index(index_name=vs_index_fullname)

index.describe()

# COMMAND ----------

index.sync()
