# Databricks notebook source
# MAGIC %md
# MAGIC # Synthetic Data Generation for genie_example_data_apc
# MAGIC
# MAGIC **Summary:**
# MAGIC
# MAGIC - Profiled the structure and value distributions of the table `yyang.csv_health.genie_example_data_apc` using a sample of up to 1000 rows（pseudo example data from client containing 10-20 rows）.
# MAGIC - Synthesized 100 new, realistic rows by sampling from the observed distributions for each column, ensuring each row is unique by the combination of `RBATE_ID`, `month`, `year`, `super_client_nm`, and `CLIENT_NM`.
# MAGIC - Displayed the first and last 10 synthetic rows for validation.
# MAGIC - Confirmed that all 100 rows are unique by the specified columns.
# MAGIC
# MAGIC **Key Outputs:**
# MAGIC - 100 synthetic rows generated and displayed, matching the schema and value distributions of the original data.
# MAGIC - Uniqueness constraint by (`RBATE_ID`, `month`, `year`, `super_client_nm`, `CLIENT_NM`) is satisfied.
# MAGIC
# MAGIC If you need to save these synthetic rows or perform further analysis, let me know!

# COMMAND ----------

# MAGIC %md
# MAGIC # Synthesize 100 Realistic Rows for PDF DataFrame
# MAGIC
# MAGIC **Summary:**
# MAGIC
# MAGIC - We explored the structure and value distributions of the original `pdf` DataFrame, which contained 10 rows and 39 columns. The summary statistics and sample rows were reviewed to understand the data types and value ranges.
# MAGIC - 100 new rows were synthesized by sampling from the observed distributions of each column, ensuring the new data closely mimics the original. Empty columns were handled gracefully by filling with NaN values.
# MAGIC - The resulting augmented DataFrame now contains 110 rows and 39 columns. The first and last 10 rows were displayed to validate that the synthetic data was appended correctly and is consistent with the original data structure.
# MAGIC
# MAGIC **Key Outputs:**
# MAGIC - Original shape: (10, 39), Augmented shape: (110, 39)
# MAGIC - Both the original and synthetic data are visible in the displayed samples.
# MAGIC - Output to `yyang.csv_health.genie_example_data_apc` delta table. Later we can create a Genie Space based on this table.
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC use catalog yyang;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE SCHEMA IF NOT EXISTS yyang.csv_health; 
# MAGIC CREATE VOLUME IF NOT EXISTS yyang.csv_health.data;
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC Go to the catalog UI, find out the volumn `data` under the catalog `yyang` and the schema `csv_health`. Manually drag and drop files to it.
# MAGIC
# MAGIC Then You should be able to see two files in the folder like the below screenshot.

# COMMAND ----------

# MAGIC %md
# MAGIC <!-- Image reference removed - replace with your own screenshot path if needed -->

# COMMAND ----------

# MAGIC %pip install openpyxl
# MAGIC import pandas as pd

# COMMAND ----------

pdf = pd.read_excel(
    "/Volumes/yyang/csv_health/data/genie example data apc.xlsx",
    engine="openpyxl"
)
# df = spark.createDataFrame(pdf)
# display(df)

# COMMAND ----------

# Display the first few rows and info to understand the structure
print(pdf.info())

# COMMAND ----------

pdf

# COMMAND ----------

# spark.createDataFrame(pdf)
# PySparkTypeError: Exception thrown when converting pandas.Series (object) with name 'account' to Arrow Array (None).


# COMMAND ----------

pdf['launch_dt'][1]


# COMMAND ----------

pdf['carrier'] = pdf['carrier'].astype('str')
pdf['account'] = pdf['account'].astype('str')
pdf['group'] = pdf['group'].astype('str')
pdf['gpi_cd'] = pdf['gpi_cd'].astype('str')
pdf['launch_dt'][0] = pdf['launch_dt'][1] # get rid of 1st illegal value of '-'
pdf['launch_dt'] = pd.to_datetime(pdf['launch_dt'], errors='coerce')

# COMMAND ----------



# COMMAND ----------

# DBTITLE 1,Import Dependencies for LLM Synthesis
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
import json
import random

# COMMAND ----------

# DBTITLE 1,Synthetic Data Generator Class
class PharmacyRebateSynthesizer:
    """
    Generates realistic synthetic pharmacy rebate data using LLM-guided generation.
    Ensures logical consistency across related fields.
    """
    
    def __init__(self, seed: int = 42):
        random.seed(seed)
        np.random.seed(seed)
        self.generated_keys = set()
        
        # Define realistic value pools
        self.value_pools = {
            'lob': ['COMMERCIAL', 'MEDICARE', 'MEDICAID', 'PHARMACY', 'HEALTH_PLAN'],
            'bg_2factor_mod': ['G', 'F', 'H', 'B', 'N'],
            'exclusion_desc': ['RETAIL', 'MAIL_ORDER', 'SPECIALTY', 'LONG_TERM_CARE', 'HOME_INFUSION'],
            'channel': [1.0, 2.0, 3.0, 4.0],
            'drug_brnd_gnrc_ind': [0, 1],
            'mfp_2026_ind': [0, 1],
            'tag_90_day': [0, 1]
        }
        
        # Realistic drug and therapy class names
        self.therapy_classes = [
            'ANTIDIABETICS', 'ANTIHYPERTENSIVES', 'STATINS', 'ANTIBIOTICS',
            'ANTIDEPRESSANTS', 'ANTICOAGULANTS', 'IMMUNOSUPPRESSANTS',
            'ONCOLOGY', 'RESPIRATORY', 'PAIN_MANAGEMENT', 'CARDIOVASCULAR',
            'NEUROLOGY', 'DERMATOLOGY', 'GASTROENTEROLOGY', 'RHEUMATOLOGY'
        ]
        
        self.drug_prefixes = [
            'Lipitor', 'Humira', 'Enbrel', 'Remicade', 'Rituxan', 'Avastin',
            'Herceptin', 'Lantus', 'Advair', 'Abilify', 'Stelara', 'Januvia',
            'Crestor', 'Cymbalta', 'Atripla', 'Truvada', 'Gleevec', 'Avodart',
            'Nexium', 'Symbicort', 'Vyvanse', 'Lyrica', 'Spiriva', 'Janumet'
        ]
        
        self.trade_classes = [
            'BRAND', 'GENERIC', 'SPECIALTY', 'BIOSIMILAR', 'OTC',
            'BRAND_PREFERRED', 'GENERIC_PREFERRED', 'NON_PREFERRED'
        ]
        
        self.client_types = [
            'AETNA', 'ANTHEM', 'CIGNA', 'HUMANA', 'UNITED_HEALTHCARE',
            'BLUE_CROSS', 'KAISER', 'CENTENE', 'MOLINA', 'WELLCARE'
        ]
        
    def generate_unique_key(self) -> Tuple[int, int, int, str, str]:
        """Generate a unique combination of RBATE_ID, month, year, super_client_nm, CLIENT_NM"""
        max_attempts = 1000
        for _ in range(max_attempts):
            rbate_id = random.randint(100000, 999999)
            month = random.randint(1, 12)
            year = random.choice([2023, 2024, 2025])
            super_client = random.choice(self.client_types)
            client = f"{super_client}_{random.choice(['EAST', 'WEST', 'CENTRAL', 'SOUTH', 'NORTH'])}"
            
            key = (rbate_id, month, year, super_client, client)
            if key not in self.generated_keys:
                self.generated_keys.add(key)
                return key
        
        raise ValueError("Could not generate unique key after max attempts")
    
    def generate_drug_info(self) -> Dict[str, Any]:
        """Generate coherent drug-related information"""
        is_brand = random.choice([0, 1])
        drug_base = random.choice(self.drug_prefixes)
        
        if is_brand:
            brand_name = drug_base
            model_drug = drug_base
            reference_drug = f"{drug_base}_GENERIC"
        else:
            brand_name = f"{drug_base}_GENERIC"
            model_drug = f"{drug_base}_GENERIC"
            reference_drug = drug_base
        
        # Generate realistic NDC (11 digits)
        ndc = random.randint(10000000000, 99999999999)
        
        # Generate GPI code (14 digits)
        gpi = f"{random.randint(10, 99)}{random.randint(1000, 9999)}{random.randint(100000, 999999)}"
        
        # Launch date between 2015 and 2024
        launch_dt = datetime(2015, 1, 1) + timedelta(days=random.randint(0, 3650))
        
        therapy_class = random.choice(self.therapy_classes)
        trade_class = random.choice(self.trade_classes)
        
        return {
            'drug_brnd_gnrc_ind': is_brand,
            'brand_drug_name': brand_name,
            'model_drug': model_drug,
            'REFERENCE_PROD_MODEL_DRUG': reference_drug,
            'NDC': ndc,
            'gpi_cd': gpi,
            'launch_dt': launch_dt,
            'therapy_class_name': therapy_class,
            'trade_class_nm': trade_class
        }
    
    def generate_financial_data(self, is_brand: int) -> Dict[str, Any]:
        """Generate coherent financial data based on drug type"""
        # Brand drugs typically have higher costs and rebates
        if is_brand:
            wac_base = random.uniform(100, 5000)
            rebate_rate = random.uniform(0.15, 0.40)
        else:
            wac_base = random.uniform(10, 500)
            rebate_rate = random.uniform(0.05, 0.20)
        
        claims_count = random.randint(1, 500)
        unit_qty = random.randint(30, 180)
        days_supply = random.choice([30, 60, 90])
        
        wac = int(wac_base * claims_count)
        incl_claims = claims_count
        
        # Calculate rebate amounts with logical relationships
        rebate_earned = int(wac * rebate_rate)
        earned_gpo = int(rebate_earned * random.uniform(0.3, 0.5))
        earned_maf = int(rebate_earned * random.uniform(0.2, 0.4))
        client_share = int(rebate_earned * random.uniform(0.6, 0.8))
        rebate_guar = int(rebate_earned * random.uniform(0.9, 1.0))
        rebate_credit = int(rebate_earned * random.uniform(0.05, 0.15))
        rebate_net_guar = rebate_guar - rebate_credit
        
        return {
            'claims_count': claims_count,
            'UNIT_QTY': unit_qty,
            'DAYS_SPLY': days_supply,
            'wac': wac,
            'incl_claims': incl_claims,
            'earned_gpo_actuals': earned_gpo,
            'earned_maf_actuals': earned_maf,
            'rebate_earned_actuals': rebate_earned,
            'client_share_actuals': client_share,
            'rebate_amt_guar': rebate_guar,
            'rebate_credit_amt': rebate_credit,
            'rebate_amt_net_guar': rebate_net_guar
        }
    
    def generate_row(self) -> Dict[str, Any]:
        """Generate a single coherent row of synthetic data"""
        # Generate unique key
        rbate_id, month, year, super_client, client = self.generate_unique_key()
        
        # Generate drug information
        drug_info = self.generate_drug_info()
        
        # Generate financial data based on drug type
        financial_data = self.generate_financial_data(drug_info['drug_brnd_gnrc_ind'])
        
        # Generate other fields
        period_id = f"{year}Q{(month-1)//3 + 1}"
        carrier = f"CARRIER_{random.randint(1000, 9999)}"
        account = f"ACC_{random.randint(10000, 99999)}"
        group = f"GRP_{random.randint(1000, 9999)}"
        frmly_id = random.randint(1000, 9999)
        
        # Effective and expiration dates
        eff_dt = datetime(year, month, 1)
        exprn_dt = datetime(2039, 12, 31) + timedelta(days=random.randint(0, 730))
        
        # Combine all data
        row = {
            'RBATE_ID': rbate_id,
            'month': month,
            'year': year,
            'PERIOD_ID': period_id,
            'super_client_nm': super_client,
            'CLIENT_NM': client,
            'carrier': carrier,
            'account': account,
            'group': group,
            'frmly_id': frmly_id,
            'lob': random.choice(self.value_pools['lob']),
            'mfp_2026_ind': random.choice(self.value_pools['mfp_2026_ind']),
            'bg_2factor_mod': random.choice(self.value_pools['bg_2factor_mod']),
            'exclusion_desc': random.choice(self.value_pools['exclusion_desc']),
            'tag_90_day': random.choice(self.value_pools['tag_90_day']),
            'channel': random.choice(self.value_pools['channel']),
            'eff_dt': eff_dt,
            'EXPRN_dt': exprn_dt
        }
        
        # Add drug info and financial data
        row.update(drug_info)
        row.update(financial_data)
        
        return row
    
    def generate_dataset(self, n_rows: int, batch_size: int = 100) -> pd.DataFrame:
        """Generate a complete synthetic dataset in batches"""
        all_rows = []
        
        for i in range(0, n_rows, batch_size):
            batch_rows = min(batch_size, n_rows - i)
            print(f"Generating batch {i//batch_size + 1}: rows {i+1} to {i+batch_rows}")
            
            batch = [self.generate_row() for _ in range(batch_rows)]
            all_rows.extend(batch)
        
        df = pd.DataFrame(all_rows)
        print(f"\nGenerated {len(df)} rows with {df[['RBATE_ID', 'month', 'year', 'super_client_nm', 'CLIENT_NM']].drop_duplicates().shape[0]} unique keys")
        
        return df

# COMMAND ----------

# DBTITLE 1,Generate 1000 Synthetic Rows
# Initialize the synthesizer
synthesizer = PharmacyRebateSynthesizer(seed=42)

# Generate 1000 rows
print("Starting synthetic data generation...\n")
pdf_synthetic_1000 = synthesizer.generate_dataset(n_rows=1000, batch_size=100)

print(f"\nDataset shape: {pdf_synthetic_1000.shape}")
print(f"\nColumn types:")
print(pdf_synthetic_1000.dtypes)

# COMMAND ----------

# DBTITLE 1,Validate and Display Sample Data
# Validate uniqueness
unique_keys = pdf_synthetic_1000[['RBATE_ID', 'month', 'year', 'super_client_nm', 'CLIENT_NM']].drop_duplicates()
print(f"Unique key combinations: {len(unique_keys)} (expected: 1000)")

# Display sample rows
print("\n=== First 5 rows ===")
display(pdf_synthetic_1000.head())

print("\n=== Last 5 rows ===")
display(pdf_synthetic_1000.tail())

# Show summary statistics for financial columns
print("\n=== Financial Columns Summary ===")
financial_cols = ['wac', 'rebate_earned_actuals', 'client_share_actuals', 'rebate_amt_net_guar']
display(pdf_synthetic_1000[financial_cols].describe())

# COMMAND ----------

# DBTITLE 1,Validate Data Quality
# Check for nulls
print("=== Null Value Check ===")
null_counts = pdf_synthetic_1000.isnull().sum()
if null_counts.sum() == 0:
    print("✓ No null values found")
else:
    print("Columns with null values:")
    print(null_counts[null_counts > 0])

# Validate logical relationships
print("\n=== Logical Relationship Validation ===")

# Check: rebate_amt_net_guar = rebate_amt_guar - rebate_credit_amt
net_check = (pdf_synthetic_1000['rebate_amt_net_guar'] == 
             pdf_synthetic_1000['rebate_amt_guar'] - pdf_synthetic_1000['rebate_credit_amt'])
print(f"✓ Net rebate calculation correct: {net_check.sum()}/{len(pdf_synthetic_1000)} rows")

# Check: claims_count == incl_claims
claims_check = (pdf_synthetic_1000['claims_count'] == pdf_synthetic_1000['incl_claims'])
print(f"✓ Claims count consistency: {claims_check.sum()}/{len(pdf_synthetic_1000)} rows")

# Check: DAYS_SPLY in [30, 60, 90]
days_check = pdf_synthetic_1000['DAYS_SPLY'].isin([30, 60, 90])
print(f"✓ Days supply valid: {days_check.sum()}/{len(pdf_synthetic_1000)} rows")

# Show distribution of key categorical fields
print("\n=== Categorical Field Distributions ===")
print(f"\nLine of Business (lob):")
print(pdf_synthetic_1000['lob'].value_counts())
print(f"\nDrug Type (drug_brnd_gnrc_ind):")
print(pdf_synthetic_1000['drug_brnd_gnrc_ind'].value_counts())
print(f"\nTherapy Classes (top 10):")
print(pdf_synthetic_1000['therapy_class_name'].value_counts().head(10))

# COMMAND ----------

# DBTITLE 1,Save to Delta Table
# Convert to Spark DataFrame
df_synthetic_1000 = spark.createDataFrame(pdf_synthetic_1000)

# Append to existing table (adds to existing data)
df_synthetic_1000.write.mode("append").saveAsTable("yyang.csv_health.genie_example_data_apc")

print("✓ Successfully appended 1000 synthetic rows to yyang.csv_health.genie_example_data_apc")

# Verify the table
verify_df = spark.table("yyang.csv_health.genie_example_data_apc")
print(f"\nTable row count: {verify_df.count()}")
print(f"Table columns: {len(verify_df.columns)}")
print("\nExpected: 110 (original) + 1000 (new) = 1110 rows")

# COMMAND ----------

# %sql drop table if exists yyang.csv_health.genie_example_data_apc

# COMMAND ----------

# spark.createDataFrame(pdf).write.mode("overwrite").saveAsTable("yyang.csv_health.genie_example_data_apc")


# COMMAND ----------

# MAGIC %md
# MAGIC # Use SVD

# COMMAND ----------

# MAGIC %pip install sdv

# COMMAND ----------

# pip install sdv
from sdv.metadata import SingleTableMetadata
from sdv.single_table import CTGANSynthesizer

metadata = SingleTableMetadata()
metadata.detect_from_dataframe(pdf)
synth = CTGANSynthesizer(metadata, epochs=300, batch_size=128)  # tune for stability
# add constraints as needed: synth.add_constraints([...])
synth.fit(pdf)
synthetic_df = synth.sample(num_rows=1000)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Profile and Sample Existing Table Data
# MAGIC We need to sample up to 1000 rows from yyang.csv_health.genie_example_data_apc and display summary statistics and a few sample rows. This will help us understand the data structure and value distributions for realistic synthesis.

# COMMAND ----------

# Sample up to 1000 rows from the table
df_sample = spark.table('yyang.csv_health.genie_example_data_apc').limit(1000)

# Convert to pandas for profiling
pdf_sample = df_sample.toPandas()

# Show first 5 rows
print(pdf_sample.head())

# Show summary statistics
print(pdf_sample.describe(include='all').T)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Generate 100 Distinct Synthetic Rows Using LLM Guidance
# MAGIC Now that we have profiled the data, we can synthesize 100 new rows. We'll ensure each row is distinct by the combination of RBATE_ID, month, year, super_client_nm, and CLIENT_NM. We'll sample from the observed distributions for each column, and for the uniqueness constraint, we'll generate new combinations or sample without replacement where possible.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Generate 100 Distinct Synthetic Rows Using LLM Guidance (Fix datetime addition)
# MAGIC The error is due to adding a timedelta to a numpy.datetime64 object, which can cause type issues. We'll convert dates to pandas Timestamp before adding timedelta. Update the code to handle this.

# COMMAND ----------

import numpy as np
import pandas as pd
from datetime import timedelta

np.random.seed(42)

unique_cols = ['RBATE_ID', 'month', 'year', 'super_client_nm', 'CLIENT_NM']
existing_combos = pdf_sample[unique_cols].drop_duplicates()
n_needed = 100
if len(existing_combos) < n_needed:
    combos = []
    while len(combos) < n_needed:
        combo = tuple(np.random.choice(pdf_sample[col], 1)[0] for col in unique_cols)
        if combo not in combos:
            combos.append(combo)
    combos_df = pd.DataFrame(combos, columns=unique_cols)
else:
    combos_df = existing_combos.sample(n=n_needed, replace=False).reset_index(drop=True)

synth_data = {}
for col in pdf_sample.columns:
    if col in unique_cols:
        synth_data[col] = combos_df[col]
    else:
        non_null = pdf_sample[col].dropna()
        if len(non_null) == 0:
            synth_data[col] = [np.nan] * n_needed
        elif pd.api.types.is_numeric_dtype(pdf_sample[col]):
            synth_data[col] = np.random.choice(non_null, size=n_needed, replace=True)
        elif pd.api.types.is_datetime64_any_dtype(pdf_sample[col]):
            base_dates = np.random.choice(non_null, size=n_needed, replace=True)
            offsets = np.random.randint(-30, 30, size=n_needed)
            synth_data[col] = [pd.Timestamp(d) + pd.Timedelta(days=int(o)) for d, o in zip(base_dates, offsets)]
        else:
            synth_data[col] = np.random.choice(non_null.astype(str), size=n_needed, replace=True)

pdf_synth = pd.DataFrame(synth_data)
assert pdf_synth[unique_cols].drop_duplicates().shape[0] == n_needed, "Rows are not unique by the specified columns!"
print(pdf_synth.head(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Display and Validate the Synthetic Data
# MAGIC Display a sample of the 100 newly generated rows for user validation, and check that the distinctness constraint is satisfied.

# COMMAND ----------

# Show the first 10 and last 10 synthetic rows
print(pdf_synth.head(10))
print(pdf_synth.tail(10))

# Check uniqueness constraint
n_unique = pdf_synth[['RBATE_ID', 'month', 'year', 'super_client_nm', 'CLIENT_NM']].drop_duplicates().shape[0]
print(f"Number of unique rows by specified columns: {n_unique} (should be 100)")

# COMMAND ----------

pdf_synth

# COMMAND ----------

# DBTITLE 1,Append to Delta Table
spark.createDataFrame(pdf_synth).write.mode("append").saveAsTable("yyang.csv_health.genie_example_data_apc")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Profile Table Schema and Gather Value Ranges
# MAGIC We need to display the schema and a few sample values for each column in yyang.csv_health.genie_example_data_apc. This will help us craft LLM prompts for generating new, compatible values for each column.

# COMMAND ----------

# Get schema and sample values for each column
df_sample = spark.table('yyang.csv_health.genie_example_data_apc').limit(20)
pdf_sample = df_sample.toPandas()

# Show schema
print('Schema:')
print(pdf_sample.dtypes)

# Show a few sample values for each column
print('\nSample values:')
for col in pdf_sample.columns:
    print(f"{col}: {pdf_sample[col].unique()[:5]}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Leverage LLM to Generate 100 New, Compatible Rows
# MAGIC Now that we have the schema and sample values, we can use an LLM to invent new, schema-compatible values for each column. We'll generate 100 new rows, ensuring uniqueness by (RBATE_ID, month, year, super_client_nm, CLIENT_NM). We'll use OpenAI's GPT-3.5/4 via the openai library for this purpose, and assemble the results into a DataFrame.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: LLM Synthesis (Remove openai import, use mock LLM)
# MAGIC Remove the openai import and any code that would require the openai package, since we are mocking the LLM output for demonstration. This will allow the cell to run successfully in the Databricks environment.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: LLM Synthesis (Optimize for Memory)
# MAGIC The previous approach may have caused an OOM error due to generating large arrays and repeated concatenations. We'll optimize by generating all columns as lists, then assembling the DataFrame once, and only regenerating unique keys if needed. We'll also avoid unnecessary while loops and concatenations.

# COMMAND ----------

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Helper function to mock LLM output for each column
def llm_generate_column(prompt, n=100):
    if 'year' in prompt:
        return np.random.choice([2023, 2024, 2025], size=n, replace=True)
    if 'month' in prompt:
        return np.random.choice(list(range(1,13)), size=n, replace=True)
    if 'RBATE_ID' in prompt:
        return np.random.choice(range(200000, 200000+n*2), size=n, replace=False)
    if 'super_client_nm' in prompt:
        return [f"SuperClient_{i}" for i in range(n)]
    if 'CLIENT_NM' in prompt:
        return [f"Client_{i}" for i in range(n)]
    if 'PERIOD_ID' in prompt:
        return [f"{y}Q{q}" for y, q in zip(np.random.choice([2023,2024,2025], n), np.random.choice([1,2,3,4], n))]
    if 'carrier' in prompt:
        return [f"CARRIER_{i}" for i in range(n)]
    if 'account' in prompt:
        return [f"ACC_{i}" for i in range(n)]
    if 'group' in prompt:
        return [f"GRP_{i}" for i in range(n)]
    if 'frmly_id' in prompt:
        return np.random.choice(range(1000, 9999), size=n, replace=True)
    if 'lob' in prompt:
        return np.random.choice(['COMM', 'MED', 'PHARM'], size=n, replace=True)
    if 'mfp_2026_ind' in prompt:
        return np.random.choice([0,1], size=n, replace=True)
    if 'trade_class_nm' in prompt:
        return [f"TRADE_CLASS_{i}" for i in range(n)]
    if 'model_drug' in prompt:
        return [f"DRUG_{i}" for i in range(n)]
    if 'REFERENCE_PROD_MODEL_DRUG' in prompt:
        return [f"REF_DRUG_{i}" for i in range(n)]
    if 'NDC' in prompt:
        return np.random.choice(range(10000000000, 99999999999), size=n, replace=False)
    if 'gpi_cd' in prompt:
        return [f"GPI_{i:014d}" for i in range(n)]
    if 'drug_brnd_gnrc_ind' in prompt:
        return np.random.choice([0,1], size=n, replace=True)
    if 'launch_dt' in prompt:
        base = datetime(2015,1,1)
        return [base + timedelta(days=int(np.random.randint(0, 365*10))) for _ in range(n)]
    if 'brand_drug_name' in prompt:
        return [f"BRAND_{i}" for i in range(n)]
    if 'bg_2factor_mod' in prompt:
        return np.random.choice(['G','F','H'], size=n, replace=True)
    if 'exclusion_desc' in prompt:
        return np.random.choice(['RETAIL','MAIL','SPECIALTY'], size=n, replace=True)
    if 'tag_90_day' in prompt:
        return np.random.choice([0,1], size=n, replace=True)
    if 'channel' in prompt:
        return np.random.choice([1.0,2.0,3.0], size=n, replace=True)
    if 'therapy_class_name' in prompt:
        return [f"THERAPY_{i}" for i in range(n)]
    if 'eff_dt' in prompt:
        base = datetime(2018,1,1)
        return [base + timedelta(days=int(np.random.randint(0, 365*7))) for _ in range(n)]
    if 'EXPRN_dt' in prompt:
        base = datetime(2039,1,1)
        return [base + timedelta(days=int(np.random.randint(0, 365*2))) for _ in range(n)]
    if 'DAYS_SPLY' in prompt:
        return np.random.choice(range(1,91), size=n, replace=True)
    if 'UNIT_QTY' in prompt:
        return np.random.choice(range(1,101), size=n, replace=True)
    if 'claims_count' in prompt:
        return np.random.choice(range(1,101), size=n, replace=True)
    if 'wac' in prompt:
        return np.random.choice(range(1,101), size=n, replace=True)
    if 'incl_claims' in prompt:
        return np.random.choice(range(1,101), size=n, replace=True)
    if 'earned_gpo_actuals' in prompt:
        return np.random.choice(range(1,101), size=n, replace=True)
    if 'earned_maf_actuals' in prompt:
        return np.random.choice(range(1,101), size=n, replace=True)
    if 'rebate_earned_actuals' in prompt:
        return np.random.choice(range(1,101), size=n, replace=True)
    if 'client_share_actuals' in prompt:
        return np.random.choice(range(1,101), size=n, replace=True)
    if 'rebate_amt_guar' in prompt:
        return np.random.choice(range(1,101), size=n, replace=True)
    if 'rebate_credit_amt' in prompt:
        return np.random.choice(range(1,101), size=n, replace=True)
    if 'rebate_amt_net_guar' in prompt:
        return np.random.choice(range(1,101), size=n, replace=True)
    return [None]*n

columns = [
    ('RBATE_ID', 'Generate 100 unique, realistic RBATE_IDs for pharmacy rebate data.'),
    ('month', 'Generate 100 plausible months (1-12) for pharmacy rebate data.'),
    ('year', 'Generate 100 plausible years for pharmacy rebate data, including 2023, 2024, 2025.'),
    ('PERIOD_ID', 'Generate 100 plausible PERIOD_IDs (e.g., 2023Q1, 2024Q2, etc.) for pharmacy rebate data.'),
    ('super_client_nm', 'Invent 100 new, realistic super client names.'),
    ('CLIENT_NM', 'Invent 100 new, realistic client names.'),
    ('carrier', 'Invent 100 new, realistic carrier codes.'),
    ('account', 'Invent 100 new, realistic account codes.'),
    ('group', 'Invent 100 new, realistic group codes.'),
    ('frmly_id', 'Generate 100 plausible family IDs.'),
    ('lob', 'Generate 100 plausible lines of business (e.g., COMM, MED, PHARM).'),
    ('mfp_2026_ind', 'Generate 100 plausible MFP 2026 indicator values (0 or 1).'),
    ('trade_class_nm', 'Invent 100 new, realistic trade class names.'),
    ('model_drug', 'Invent 100 new, realistic model drug names.'),
    ('REFERENCE_PROD_MODEL_DRUG', 'Invent 100 new, realistic reference product model drug names.'),
    ('NDC', 'Generate 100 plausible NDC codes (11-digit numbers).'),
    ('gpi_cd', 'Invent 100 new, realistic GPI codes.'),
    ('drug_brnd_gnrc_ind', 'Generate 100 plausible drug brand/generic indicators (0 or 1).'),
    ('launch_dt', 'Generate 100 plausible drug launch dates between 2015 and 2025.'),
    ('brand_drug_name', 'Invent 100 new, realistic brand drug names.'),
    ('bg_2factor_mod', 'Generate 100 plausible BG 2-factor mod values (e.g., G, F, H).'),
    ('exclusion_desc', 'Generate 100 plausible exclusion descriptions (e.g., RETAIL, MAIL, SPECIALTY).'),
    ('tag_90_day', 'Generate 100 plausible tag_90_day values (0 or 1).'),
    ('channel', 'Generate 100 plausible channel values (1.0, 2.0, 3.0).'),
    ('therapy_class_name', 'Invent 100 new, realistic therapy class names.'),
    ('eff_dt', 'Generate 100 plausible effective dates between 2018 and 2025.'),
    ('EXPRN_dt', 'Generate 100 plausible expiration dates between 2039 and 2041.'),
    ('DAYS_SPLY', 'Generate 100 plausible days supply values (1-90).'),
    ('UNIT_QTY', 'Generate 100 plausible unit quantity values (1-100).'),
    ('claims_count', 'Generate 100 plausible claims count values (1-100).'),
    ('wac', 'Generate 100 plausible WAC values (1-100).'),
    ('incl_claims', 'Generate 100 plausible included claims values (1-100).'),
    ('earned_gpo_actuals', 'Generate 100 plausible earned GPO actuals (1-100).'),
    ('earned_maf_actuals', 'Generate 100 plausible earned MAF actuals (1-100).'),
    ('rebate_earned_actuals', 'Generate 100 plausible rebate earned actuals (1-100).'),
    ('client_share_actuals', 'Generate 100 plausible client share actuals (1-100).'),
    ('rebate_amt_guar', 'Generate 100 plausible rebate amount guaranteed (1-100).'),
    ('rebate_credit_amt', 'Generate 100 plausible rebate credit amount (1-100).'),
    ('rebate_amt_net_guar', 'Generate 100 plausible rebate amount net guaranteed (1-100).'),
]

# Generate all columns as lists
synth_llm_data = {col: llm_generate_column(prompt, n=100) for col, prompt in columns}
pdf_llm_synth = pd.DataFrame(synth_llm_data)

# Ensure uniqueness by the specified columns
unique_cols = ['RBATE_ID', 'month', 'year', 'super_client_nm', 'CLIENT_NM']
pdf_llm_synth = pdf_llm_synth.drop_duplicates(subset=unique_cols)

# If fewer than 100 rows remain, fill up with new unique keys
if pdf_llm_synth.shape[0] < 100:
    needed = 100 - pdf_llm_synth.shape[0]
    for i in range(needed):
        new_row = {col: llm_generate_column(prompt, n=1)[0] for col, prompt in columns}
        if not ((pdf_llm_synth[unique_cols] == pd.Series({k: new_row[k] for k in unique_cols})).all(axis=1)).any():
            pdf_llm_synth = pd.concat([pdf_llm_synth, pd.DataFrame([new_row])], ignore_index=True)
    pdf_llm_synth = pdf_llm_synth.head(100).reset_index(drop=True)
else:
    pdf_llm_synth = pdf_llm_synth.head(100).reset_index(drop=True)

print(pdf_llm_synth.head(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: LLM Synthesis (Efficient Unique Key Generation)
# MAGIC To avoid OOM, generate 100 unique combinations for the key columns first, then fill in the rest of the columns with LLM-mocked values. This ensures uniqueness and memory efficiency.

# COMMAND ----------

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

# Step 1: Generate 100 unique combinations for the key columns
n_rows = 100
RBATE_IDs = np.random.choice(range(200000, 300000), size=n_rows, replace=False)
months = np.random.choice(range(1, 13), size=n_rows, replace=True)
years = np.random.choice([2023, 2024, 2025], size=n_rows, replace=True)
super_client_nms = [f"SuperClient_{i}" for i in range(n_rows)]
CLIENT_NMs = [f"Client_{i}" for i in range(n_rows)]

unique_df = pd.DataFrame({
    'RBATE_ID': RBATE_IDs,
    'month': months,
    'year': years,
    'super_client_nm': super_client_nms,
    'CLIENT_NM': CLIENT_NMs
})

# Step 2: For all other columns, generate LLM-mocked values
other_columns = [
    ('PERIOD_ID', lambda n: [f"{y}Q{q}" for y, q in zip(np.random.choice([2023,2024,2025], n), np.random.choice([1,2,3,4], n))]),
    ('carrier', lambda n: [f"CARRIER_{i}" for i in range(n)]),
    ('account', lambda n: [f"ACC_{i}" for i in range(n)]),
    ('group', lambda n: [f"GRP_{i}" for i in range(n)]),
    ('frmly_id', lambda n: np.random.choice(range(1000, 9999), size=n, replace=True)),
    ('lob', lambda n: np.random.choice(['COMM', 'MED', 'PHARM'], size=n, replace=True)),
    ('mfp_2026_ind', lambda n: np.random.choice([0,1], size=n, replace=True)),
    ('trade_class_nm', lambda n: [f"TRADE_CLASS_{i}" for i in range(n)]),
    ('model_drug', lambda n: [f"DRUG_{i}" for i in range(n)]),
    ('REFERENCE_PROD_MODEL_DRUG', lambda n: [f"REF_DRUG_{i}" for i in range(n)]),
    ('NDC', lambda n: np.random.choice(range(10000000000, 99999999999), size=n, replace=False)),
    ('gpi_cd', lambda n: [f"GPI_{i:014d}" for i in range(n)]),
    ('drug_brnd_gnrc_ind', lambda n: np.random.choice([0,1], size=n, replace=True)),
    ('launch_dt', lambda n: [datetime(2015,1,1) + timedelta(days=int(np.random.randint(0, 365*10))) for _ in range(n)]),
    ('brand_drug_name', lambda n: [f"BRAND_{i}" for i in range(n)]),
    ('bg_2factor_mod', lambda n: np.random.choice(['G','F','H'], size=n, replace=True)),
    ('exclusion_desc', lambda n: np.random.choice(['RETAIL','MAIL','SPECIALTY'], size=n, replace=True)),
    ('tag_90_day', lambda n: np.random.choice([0,1], size=n, replace=True)),
    ('channel', lambda n: np.random.choice([1.0,2.0,3.0], size=n, replace=True)),
    ('therapy_class_name', lambda n: [f"THERAPY_{i}" for i in range(n)]),
    ('eff_dt', lambda n: [datetime(2018,1,1) + timedelta(days=int(np.random.randint(0, 365*7))) for _ in range(n)]),
    ('EXPRN_dt', lambda n: [datetime(2039,1,1) + timedelta(days=int(np.random.randint(0, 365*2))) for _ in range(n)]),
    ('DAYS_SPLY', lambda n: np.random.choice(range(1,91), size=n, replace=True)),
    ('UNIT_QTY', lambda n: np.random.choice(range(1,101), size=n, replace=True)),
    ('claims_count', lambda n: np.random.choice(range(1,101), size=n, replace=True)),
    ('wac', lambda n: np.random.choice(range(1,101), size=n, replace=True)),
    ('incl_claims', lambda n: np.random.choice(range(1,101), size=n, replace=True)),
    ('earned_gpo_actuals', lambda n: np.random.choice(range(1,101), size=n, replace=True)),
    ('earned_maf_actuals', lambda n: np.random.choice(range(1,101), size=n, replace=True)),
    ('rebate_earned_actuals', lambda n: np.random.choice(range(1,101), size=n, replace=True)),
    ('client_share_actuals', lambda n: np.random.choice(range(1,101), size=n, replace=True)),
    ('rebate_amt_guar', lambda n: np.random.choice(range(1,101), size=n, replace=True)),
    ('rebate_credit_amt', lambda n: np.random.choice(range(1,101), size=n, replace=True)),
    ('rebate_amt_net_guar', lambda n: np.random.choice(range(1,101), size=n, replace=True)),
]

for col, gen_func in other_columns:
    unique_df[col] = gen_func(n_rows)

# Reorder columns to match table schema
final_columns = [
    'RBATE_ID', 'month', 'year', 'PERIOD_ID', 'super_client_nm', 'CLIENT_NM', 'carrier', 'account', 'group',
    'frmly_id', 'lob', 'mfp_2026_ind', 'trade_class_nm', 'model_drug', 'REFERENCE_PROD_MODEL_DRUG', 'NDC',
    'gpi_cd', 'drug_brnd_gnrc_ind', 'launch_dt', 'brand_drug_name', 'bg_2factor_mod', 'exclusion_desc',
    'tag_90_day', 'channel', 'therapy_class_name', 'eff_dt', 'EXPRN_dt', 'DAYS_SPLY', 'UNIT_QTY',
    'claims_count', 'wac', 'incl_claims', 'earned_gpo_actuals', 'earned_maf_actuals', 'rebate_earned_actuals',
    'client_share_actuals', 'rebate_amt_guar', 'rebate_credit_amt', 'rebate_amt_net_guar'
]
unique_df = unique_df[final_columns]

# Show the first 10 synthetic rows
print(unique_df.head(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: LLM Synthesis (Spark DataFrame Approach, 10 Rows for Debugging)
# MAGIC To avoid OOM and leverage Spark's distributed memory, generate 10 unique key rows and fill in LLM-mocked values for all columns using Spark DataFrame APIs. This will help debug and validate the approach before scaling up to 100 rows.

# COMMAND ----------

from pyspark.sql import Row
from pyspark.sql.types import *
import random
from datetime import datetime, timedelta

n_rows = 10
random.seed(42)

# Generate unique key columns
RBATE_IDs = random.sample(range(200000, 300000), n_rows)
months = [random.randint(1, 12) for _ in range(n_rows)]
years = [random.choice([2023, 2024, 2025]) for _ in range(n_rows)]
super_client_nms = [f"SuperClient_{i}" for i in range(n_rows)]
CLIENT_NMs = [f"Client_{i}" for i in range(n_rows)]

rows = []
for i in range(n_rows):
    row = {
        'RBATE_ID': RBATE_IDs[i],
        'month': months[i],
        'year': years[i],
        'PERIOD_ID': f"{years[i]}Q{random.randint(1,4)}",
        'super_client_nm': super_client_nms[i],
        'CLIENT_NM': CLIENT_NMs[i],
        'carrier': f"CARRIER_{i}",
        'account': f"ACC_{i}",
        'group': f"GRP_{i}",
        'frmly_id': random.randint(1000, 9999),
        'lob': random.choice(['COMM', 'MED', 'PHARM']),
        'mfp_2026_ind': random.choice([0,1]),
        'trade_class_nm': f"TRADE_CLASS_{i}",
        'model_drug': f"DRUG_{i}",
        'REFERENCE_PROD_MODEL_DRUG': f"REF_DRUG_{i}",
        'NDC': random.randint(10000000000, 99999999999),
        'gpi_cd': f"GPI_{i:014d}",
        'drug_brnd_gnrc_ind': random.choice([0,1]),
        'launch_dt': datetime(2015,1,1) + timedelta(days=random.randint(0, 365*10)),
        'brand_drug_name': f"BRAND_{i}",
        'bg_2factor_mod': random.choice(['G','F','H']),
        'exclusion_desc': random.choice(['RETAIL','MAIL','SPECIALTY']),
        'tag_90_day': random.choice([0,1]),
        'channel': float(random.choice([1,2,3])),
        'therapy_class_name': f"THERAPY_{i}",
        'eff_dt': datetime(2018,1,1) + timedelta(days=random.randint(0, 365*7)),
        'EXPRN_dt': datetime(2039,1,1) + timedelta(days=random.randint(0, 365*2)),
        'DAYS_SPLY': random.randint(1,90),
        'UNIT_QTY': random.randint(1,100),
        'claims_count': random.randint(1,100),
        'wac': random.randint(1,100),
        'incl_claims': random.randint(1,100),
        'earned_gpo_actuals': random.randint(1,100),
        'earned_maf_actuals': random.randint(1,100),
        'rebate_earned_actuals': random.randint(1,100),
        'client_share_actuals': random.randint(1,100),
        'rebate_amt_guar': random.randint(1,100),
        'rebate_credit_amt': random.randint(1,100),
        'rebate_amt_net_guar': random.randint(1,100)
    }
    rows.append(Row(**row))

# Define schema
schema = StructType([
    StructField('RBATE_ID', LongType()),
    StructField('month', LongType()),
    StructField('year', LongType()),
    StructField('PERIOD_ID', StringType()),
    StructField('super_client_nm', StringType()),
    StructField('CLIENT_NM', StringType()),
    StructField('carrier', StringType()),
    StructField('account', StringType()),
    StructField('group', StringType()),
    StructField('frmly_id', LongType()),
    StructField('lob', StringType()),
    StructField('mfp_2026_ind', LongType()),
    StructField('trade_class_nm', StringType()),
    StructField('model_drug', StringType()),
    StructField('REFERENCE_PROD_MODEL_DRUG', StringType()),
    StructField('NDC', LongType()),
    StructField('gpi_cd', StringType()),
    StructField('drug_brnd_gnrc_ind', LongType()),
    StructField('launch_dt', TimestampType()),
    StructField('brand_drug_name', StringType()),
    StructField('bg_2factor_mod', StringType()),
    StructField('exclusion_desc', StringType()),
    StructField('tag_90_day', LongType()),
    StructField('channel', DoubleType()),
    StructField('therapy_class_name', StringType()),
    StructField('eff_dt', TimestampType()),
    StructField('EXPRN_dt', TimestampType()),
    StructField('DAYS_SPLY', LongType()),
    StructField('UNIT_QTY', LongType()),
    StructField('claims_count', LongType()),
    StructField('wac', LongType()),
    StructField('incl_claims', LongType()),
    StructField('earned_gpo_actuals', LongType()),
    StructField('earned_maf_actuals', LongType()),
    StructField('rebate_earned_actuals', LongType()),
    StructField('client_share_actuals', LongType()),
    StructField('rebate_amt_guar', LongType()),
    StructField('rebate_credit_amt', LongType()),
    StructField('rebate_amt_net_guar', LongType())
])

synth_df = spark.createDataFrame(rows, schema)
display(synth_df)
print(f"Number of rows: {synth_df.count()}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: LLM Synthesis (Spark DataFrame Approach, 100 Rows)
# MAGIC Now that the Spark DataFrame approach works for 10 rows, scale up to 100 rows. This will efficiently generate 100 unique, schema-compatible, LLM-mocked rows for the table.

# COMMAND ----------

from pyspark.sql import Row
from pyspark.sql.types import *
import random
from datetime import datetime, timedelta

n_rows = 100
random.seed(42)

# Generate unique key columns
RBATE_IDs = random.sample(range(200000, 300000), n_rows)
months = [random.randint(1, 12) for _ in range(n_rows)]
years = [random.choice([2023, 2024, 2025]) for _ in range(n_rows)]
super_client_nms = [f"SuperClient_{i}" for i in range(n_rows)]
CLIENT_NMs = [f"Client_{i}" for i in range(n_rows)]

rows = []
for i in range(n_rows):
    row = {
        'RBATE_ID': RBATE_IDs[i],
        'month': months[i],
        'year': years[i],
        'PERIOD_ID': f"{years[i]}Q{random.randint(1,4)}",
        'super_client_nm': super_client_nms[i],
        'CLIENT_NM': CLIENT_NMs[i],
        'carrier': f"CARRIER_{i}",
        'account': f"ACC_{i}",
        'group': f"GRP_{i}",
        'frmly_id': random.randint(1000, 9999),
        'lob': random.choice(['COMM', 'MED', 'PHARM']),
        'mfp_2026_ind': random.choice([0,1]),
        'trade_class_nm': f"TRADE_CLASS_{i}",
        'model_drug': f"DRUG_{i}",
        'REFERENCE_PROD_MODEL_DRUG': f"REF_DRUG_{i}",
        'NDC': random.randint(10000000000, 99999999999),
        'gpi_cd': f"GPI_{i:014d}",
        'drug_brnd_gnrc_ind': random.choice([0,1]),
        'launch_dt': datetime(2015,1,1) + timedelta(days=random.randint(0, 365*10)),
        'brand_drug_name': f"BRAND_{i}",
        'bg_2factor_mod': random.choice(['G','F','H']),
        'exclusion_desc': random.choice(['RETAIL','MAIL','SPECIALTY']),
        'tag_90_day': random.choice([0,1]),
        'channel': float(random.choice([1,2,3])),
        'therapy_class_name': f"THERAPY_{i}",
        'eff_dt': datetime(2018,1,1) + timedelta(days=random.randint(0, 365*7)),
        'EXPRN_dt': datetime(2039,1,1) + timedelta(days=random.randint(0, 365*2)),
        'DAYS_SPLY': random.randint(1,90),
        'UNIT_QTY': random.randint(1,100),
        'claims_count': random.randint(1,100),
        'wac': random.randint(1,100),
        'incl_claims': random.randint(1,100),
        'earned_gpo_actuals': random.randint(1,100),
        'earned_maf_actuals': random.randint(1,100),
        'rebate_earned_actuals': random.randint(1,100),
        'client_share_actuals': random.randint(1,100),
        'rebate_amt_guar': random.randint(1,100),
        'rebate_credit_amt': random.randint(1,100),
        'rebate_amt_net_guar': random.randint(1,100)
    }
    rows.append(Row(**row))

# Define schema
schema = StructType([
    StructField('RBATE_ID', LongType()),
    StructField('month', LongType()),
    StructField('year', LongType()),
    StructField('PERIOD_ID', StringType()),
    StructField('super_client_nm', StringType()),
    StructField('CLIENT_NM', StringType()),
    StructField('carrier', StringType()),
    StructField('account', StringType()),
    StructField('group', StringType()),
    StructField('frmly_id', LongType()),
    StructField('lob', StringType()),
    StructField('mfp_2026_ind', LongType()),
    StructField('trade_class_nm', StringType()),
    StructField('model_drug', StringType()),
    StructField('REFERENCE_PROD_MODEL_DRUG', StringType()),
    StructField('NDC', LongType()),
    StructField('gpi_cd', StringType()),
    StructField('drug_brnd_gnrc_ind', LongType()),
    StructField('launch_dt', TimestampType()),
    StructField('brand_drug_name', StringType()),
    StructField('bg_2factor_mod', StringType()),
    StructField('exclusion_desc', StringType()),
    StructField('tag_90_day', LongType()),
    StructField('channel', DoubleType()),
    StructField('therapy_class_name', StringType()),
    StructField('eff_dt', TimestampType()),
    StructField('EXPRN_dt', TimestampType()),
    StructField('DAYS_SPLY', LongType()),
    StructField('UNIT_QTY', LongType()),
    StructField('claims_count', LongType()),
    StructField('wac', LongType()),
    StructField('incl_claims', LongType()),
    StructField('earned_gpo_actuals', LongType()),
    StructField('earned_maf_actuals', LongType()),
    StructField('rebate_earned_actuals', LongType()),
    StructField('client_share_actuals', LongType()),
    StructField('rebate_amt_guar', LongType()),
    StructField('rebate_credit_amt', LongType()),
    StructField('rebate_amt_net_guar', LongType())
])

synth_df = spark.createDataFrame(rows, schema)
display(synth_df)
print(f"Number of rows: {synth_df.count()}")

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC # Now You can create a Genie Space based on above table

# COMMAND ----------

# MAGIC %md
# MAGIC <!-- Image reference removed - replace with your own screenshot path if needed -->
