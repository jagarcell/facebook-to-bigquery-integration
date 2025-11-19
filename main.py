import re
import sys
from flask import jsonify
import pandas as pd
import requests
import smtplib

from datetime import date, timedelta
from google.cloud import bigquery
import env
import metric_tables
import bigquery_view
from google.api_core.exceptions import NotFound
from email.mime.text import MIMEText

# ======================================================================
# Project config
# ======================================================================
PROJECT_ID = env.GCP_PROJECT_ID
DATASET_ID = env.BIGQUERY_DATASET
TABLE_IDS = metric_tables.BIGQUERY_TABLES
SYSTEM_USER_TOKEN = env.SYSTEM_USER_TOKEN
BUSINESS_ID = env.BUSINESS_ID
GRAPH_API_VERSION = env.GRAPH_API_VERSION
BASE_URL = env.BASE_URL

# ======================================================================
# Email settings
# ======================================================================
EMAIL_USER = env.EMAIL_USER
EMAIL_PASS = env.EMAIL_PASS
SMTP_SERVER = env.SMTP_SERVER
SMTP_PORT = env.SMTP_PORT
EMAIL_RECIPIENT = env.EMAIL_RECIPIENT

# ======================================================================
# Command line arguments handling
# ======================================================================
START_DATE = None
END_DATE = None

valid_table_names = []
# Get the table names from the keys in TABLE_IDS
for table_name in TABLE_IDS:
    valid_table_names.append(table_name)

# Validate date format from command line args if provided
date_validator = r'^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$'

# Find if --start-date is among the arguments and return its position
if '--start-date' in sys.argv:
    start_date_index = sys.argv.index('--start-date') + 1
    if start_date_index < len(sys.argv):
        START_DATE = sys.argv[start_date_index]
    else:
        print("Error: --start-date argument provided but no date found.")
        sys.exit(1)
    # Validate date format
    if (not re.match(date_validator, sys.argv[start_date_index])):
        print(f"Invalid --start-date format, must be YYYY-MM-DD")
        sys.exit(1)

# Find if --end-date is among the arguments and return its position    
if '--end-date' in sys.argv:
    end_date_index = sys.argv.index('--end-date') + 1
    if end_date_index < len(sys.argv):
        END_DATE = sys.argv[end_date_index]
    else:
        print("Error: --end-date argument provided but no date found.")
        sys.exit(1)
    # Validate date format
    if (not re.match(date_validator, sys.argv[end_date_index])):
        print(f"Invalid --end-date format, must be YYYY-MM-DD")
        sys.exit(1)

# Check if START_DATE is before END_DATE
if (START_DATE and END_DATE and START_DATE > END_DATE):
    print("Error: --start-date must be before or equal to --end-date")
    sys.exit(1)

# Check if --table is among the arguments
if '--table' in sys.argv:
    table_index = sys.argv.index('--table') + 1
    if table_index < len(sys.argv):
        table_name = sys.argv[table_index]
        # Get the valid table names from TABLE_IDS
        if table_name not in valid_table_names:
            print(f"Error: --table argument provided but table '{table_name}' is not valid.")
            print(f"Valid tables are: {', '.join(valid_table_names)}")
            sys.exit(1)
        # Filter TABLE_IDS to only include the specified table
        TABLE_IDS = [t for t in TABLE_IDS if list(t.keys())[0] == table_name]
    else:
        print("Error: --table argument provided but no table name found.")
        sys.exit(1)
    print(f"--table found, using table: {table_name}")


# ======================================================================
# Email helpers
# ======================================================================
def send_email(recipient, subject, body):
    msg = MIMEText(body)
    msg["From"] = EMAIL_USER
    msg["To"] = recipient
    msg["Subject"] = subject

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.sendmail(EMAIL_USER, recipient, msg.as_string())

# =========================================================================
# BigQuery Helpers
# ========================================================================
bq_client = bigquery.Client(project=PROJECT_ID)

# Function to strip timezone ID from date strings
def strip_tz_id_is_date(value):
    """Strip timezone ID from date strings if present."""
    pattern = r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{4}$'
    if isinstance(value, str) and re.match(pattern, value):
        return value[:19]  # Remove the last 5 characters (timezone part)
    return value

# Function to normalize date fields in a list of rows
def normalize_fields(rows):
    """Normalize date fields to UTC timezone."""
    for row in rows:
        keys_to_remove = []
        # Loop the row keys and values to remove timezone from date strings
        # And remove the fields that have a nested dictionary or list
        for key, value in row.items():
            if isinstance(value, (dict, list)):
                keys_to_remove.append(key)
            else:
                row[key] = strip_tz_id_is_date(value)

        for key in keys_to_remove:
            del row[key]
    return rows

# Create BigQuery dataset if it does not exist
def create_bq_dataset(dataset_id):
    """
    Creates a BigQuery dataset if it does not exist.
    Args:
        dataset_id (str): The ID of the dataset to create.
    Returns:
        bigquery.Dataset: The created BigQuery dataset object.
    """
    client = bigquery.Client(project=PROJECT_ID)
    dataset_ref = client.dataset(dataset_id)
    dataset = bigquery.Dataset(dataset_ref)
    try:
        dataset = client.create_dataset(dataset)
        print(f"✅ Dataset {dataset.project}.{dataset.dataset_id} created successfully.")
    except Exception as e:
        print(f"⚠️  Failed to create dataset: {e}")
        return None
    return dataset

# Create BigQuery table with given schema if it does not exist
def create_bq_table(table_id, schema_fields):
    """
    Creates a BigQuery table with a given schema.
    Args:
        table_id (str): The ID of the table to create.
        schema_fields (list): A list of dictionaries defining the schema fields.
    Returns:
        bigquery.Table: The created BigQuery table object.
    """
    # Initialize BigQuery client
    client = bigquery.Client(project=PROJECT_ID)

    # Define the fully-qualified table ID
    full_table_id = f"{PROJECT_ID}.{DATASET_ID}.{table_id}"

    # Convert schema dicts into BigQuery SchemaField objects
    schema = [
        bigquery.SchemaField(field_info["name"], field_info["type"], mode=field_info.get("mode", "NULLABLE"), description=field_info.get("description", ""))
        for field, field_info in schema_fields.items()
    ]

    # Create table object
    table = bigquery.Table(full_table_id, schema=schema)

    try:
        # Create the table
        table = client.create_table(table)
        print(f"✅ Table {table.project}.{table.dataset_id}.{table.table_id} created successfully.")
        return table
    except Exception as e:
        print(f"⚠️  Failed to create table: {e}")
        return None

# Create all BigQuery tables defined in TABLE_IDS using their schemas
def create_bq_tables():
    for TABLE_ID, table_config in TABLE_IDS.items():
        # print(f"Creating table {TABLE_ID}...")
        # print("Table config before removing JSON fields:", table_config)
        # fields_to_remove = []
        # for field, field_info in table_config['fields'].items():
        #     print("Field info:", field_info)
        #     if field_info['type'] == 'JSON':
        #         fields_to_remove.append(field)
        # print("Fields to remove (JSON type):", fields_to_remove)
        # for field in fields_to_remove:
        #     table_config['fields'].items().remove((field, table_config['fields'][field]))
        # print("Table config after removing JSON fields:", table_config)
        create_bq_table(TABLE_ID, table_config['fields'])

# Create BigQuery Views defined in bigquery_view.BIGQUERY_SQL_VIEWS
def create_bq_views():
    for view_sql_name, view_sql_query in bigquery_view.BIGQUERY_SQL_VIEWS.items():
        try:
            query_job = bq_client.query(view_sql_query)
            query_job.result()  # Wait for the job to complete
            print(f"✅ View '{view_sql_name}' executed successfully.")
        except Exception as e:
            print(f"⚠️  Failed to create or replace view: {e}")

# Insert rows into BigQuery table
def insert_rows_into_bq(rows, table_id):
    if not rows:
        print("No rows to insert.")
        return 0
    rows = normalize_fields(rows)
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{table_id}"
    job = bq_client.load_table_from_json(rows, table_ref)
    try:
        job.result()  # Wait for the job to complete
    except Exception as e:
        print("Load Job Failed")
        if job.errors:
            print("BigQuery insert errors:", job.errors)
            raise RuntimeError(f"BigQuery insert errors: {job.errors}")
        else:
            raise RuntimeError(f"BigQuery load job failed: {e}")
    print(f"Inserted {job.output_rows} rows into {table_ref}")
    return job.output_rows

# Delete records in date range
def delete_records_in_date_range(start_date, end_date, table_id):
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{table_id}"
    query = f"""
        DELETE FROM `{table_ref}`
        WHERE date_start = @start_date AND date_stop = @end_date
    """
    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("start_date", "DATE", start_date),
            bigquery.ScalarQueryParameter("end_date", "DATE", end_date),
        ]
    )
    query_job = bq_client.query(query, job_config=job_config)
    query_job.result()  # Wait for job to complete
    print(f"Deleted records from {start_date} to {end_date} in {table_ref}")
    return query_job.num_dml_affected_rows

# Insert row into BigQuery table if unique_key value does not already exist
def insert_in_bq_if_not_exists(row, table_id, unique_key):
    print("Rows to insert:", row)
    if not row:
        print("No row to insert.")
        return 0
    row = normalize_fields([row])[0]

    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{table_id}"
    table = bq_client.get_table(table_ref)

    query = f"SELECT {unique_key} FROM `{table_ref}`"
    query_job = bq_client.query(query)
    # check if the unique_key value already exists
    existing_ids = {str(row[unique_key]) for row in query_job.result()}
    if str(row[unique_key]) in existing_ids:
        # Row already exists
        print(f"Row with {unique_key}={row[unique_key]} already exists. Skipping insert.")
        return 0
    else:
        try:
            errors = bq_client.insert_rows_json(table, [row])
            if errors:
                raise RuntimeError(f"BigQuery insert errors: {errors}")
        except Exception as e:
            print("Insert Job Failed")
            raise RuntimeError(f"BigQuery insert errors: {e}")
        print(f"Inserted row with {unique_key}={row[unique_key]} into {table_ref}")
        return 1

# =========================================================================
# Metrics Fetching Helpers
# ========================================================================

# Fetch ad accounts owned by the Business
def get_ad_accounts_owned(token):
    """
    Fetch ad accounts from the Business object.
    account_type: "owned" or "client"
    """
    url = f"{BASE_URL}/{BUSINESS_ID}/owned_ad_accounts"

    all_accounts = []
    params = {"access_token": token, "limit": 100}
    
    while url:
        resp = requests.get(url, params=params)
        data = resp.json()
        print("Account:", data)
        
        if "error" in data:
            raise Exception(f"Graph API Error: {data['error']}")
        
        accounts = data.get("data", [])
        for acct in accounts:
            all_accounts.append({
                "id": acct.get("id"),
            })
        
        # Paging
        paging = data.get("paging", {})
        url = paging.get("next")

    print("\n=== Owned Ad Accounts ===")
    if not all_accounts:
        print("No ad accounts found.")
    for a in all_accounts:
        print(f"Account: {a}")
        # print(f"ID: {a['id']}, Name: {a['name']}, Status: {a['account_status']}")
    
    return all_accounts

# Fetch api fields for a given table from the table schema
def fetch_table_fields(token, endpoint_url, table_id):

    # Create a list of fields to be fetched based on the table schema
    fields = [field for field in TABLE_IDS[table_id]['fields']]
    # Join the fields with commas striping any extra spaces
    fields_to_fetch = ",".join(fields)

    params = {
        "access_token": token,
        "fields": fields_to_fetch
    }
    resp = requests.get(endpoint_url, params=params)
    data = resp.json()
    
    if "error" in data:
        raise Exception(f"Graph API Error: {data['error']}")
    return data

# Fetch api fields for a given table from the table schema within a date range
def fetch_table_fields_within_date_range(token, endpoint_url, table_id, since, until):
    fields = [field for field in TABLE_IDS[table_id]['fields']]
    fields_to_fetch = ",".join(fields)
    params = {
        "access_token": token,
        "fields": fields_to_fetch,
        "time_increment": 1
    }

    if since:
        params["time_range[since]"] = since
        if until:
            params["time_range[until]"] = until
        else:
            params["time_range[until]"] = since
    else:
        params["date_preset"] = "yesterday"

    resp = requests.get(endpoint_url, params=params)
    data = resp.json()
    
    if "error" in data:
        raise Exception(f"Graph API Error: {data['error']}")
    return data

# Fetch API additional fields for a given table from the table additional_fields schema
def fetch_table_additional_fields_within_date_range(token, endpoint_url, table_id, since, until):
    # Build the fields parameter string comma separated
    fields = [field for field in TABLE_IDS[table_id]['additional_fields']]
    fields_to_fetch = ",".join(fields)
    params = {
        "access_token": token,
        "fields": fields_to_fetch,
        "time_increment": 1
    }

    if since:
        params["time_range[since]"] = since
        if until:
            params["time_range[until]"] = until
        else:
            params["time_range[until]"] = since
    else:
        params["date_preset"] = "yesterday"

    resp = requests.get(endpoint_url, params=params)
    data = resp.json()
    
    if "error" in data:
        raise Exception(f"Graph API Error: {data['error']}")
    return data

# Fetch data from the API for a given asset and table schema
# (e.g., ad insights). This data fields are specified in the 'fields' section of the table schema
def get_api_data(token, asset_id, table_id, endpoint_suffix=""):
    """Fetch data from the API for a given asset and table schema."""
    url = f"{BASE_URL}/{asset_id}/{endpoint_suffix}"
    data = fetch_table_fields(token, url, table_id)
    return data

# Fetch data from the API for a given asset and table schema within a date range
# (e.g., ad insights). This data fields are specified in the 'fields' section of the table schema
def get_api_data_within_date_range(token, asset_id, table_id, endpoint_suffix="", since=None, until=None):
    """Fetch data from the API for a given asset and table schema within a date range."""
    url = f"{BASE_URL}/{asset_id}/{endpoint_suffix}"
    data = fetch_table_fields_within_date_range(token, url, table_id, since, until)
    return data

# Fetch additional data from the API for a given asset and table schema within a date range
# (e.g., ad insights). This data fields are specified in the 'additional_fields' section of the table schema
def get_api_additional_data_within_date_range(token, asset_id, table_id, endpoint_suffix="", since=None, until=None):
    """Fetch additional data from the API for a given asset and table schema within a date range."""
    url = f"{BASE_URL}/{asset_id}/{endpoint_suffix}"
    data = fetch_table_additional_fields_within_date_range(token, url, table_id, since, until)
    return data

# =========================================================================
# Facebook Graph API Helpers
# ========================================================================

# Get user name associated with the token
def get_user_name(token):
    """Fetch the name of the user associated with the token."""
    url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/me"
    params = {"access_token": token}
    resp = requests.get(url, params=params)
    data = resp.json()
    
    if "error" in data:
        raise Exception(f"Graph API Error: {data['error']}")
    
    return data

# Get basic info about a given node (user, ad account, etc.)
def get_node_info(token, node_id):
    """Fetch basic info about a given node (user, ad account, etc.)."""
    url = f"{BASE_URL}/{node_id}/?metadata=1&access_token={token}"
    resp = requests.get(url)
    data = resp.json()
    
    if "error" in data:
        raise Exception(f"Graph API Error: {data['error']}")
    
    return data

# Get the /me node info
def get_me(token):
    """Fetch the /me node info."""
    url = f"{BASE_URL}/me?access_token={token}&fields=id,name"
    resp = requests.get(url)
    data = resp.json()
    
    if "error" in data:
        raise Exception(f"Graph API Error: {data['error']}")
    
    return data

# Get delivery metrics for ad accounts at specified level (ad, adset, campaign)
def get_account_metrics_by_level(token, ad_account_id, since, until, level="ad"):
    """Fetch delivery metrics for ad accounts at specified level (ad, adset, campaign)."""
    url = f"{BASE_URL}/{ad_account_id}/insights"
    params = {
        "access_token": token,
        "fields": "campaign_id,campaign_name,adset_id,adset_name,ad_id,ad_name,impressions,clicks,spend,actions,results",
        "level": level,
        "time_range[since]": since,
        "time_range[until]": until
    }
    resp = requests.get(url, params=params)
    data = resp.json()
    
    if "error" in data:
        raise Exception(f"Graph API Error: {data['error']}")
    
    return data

# =========================================================================
# Cloud Function Entry point
# =========================================================================
def ph_facebook_to_bq(request):
    """HTTP Cloud Function to fetch Facebook Ad data and store in BigQuery."""
    try:
        global START_DATE, END_DATE
        if not request:
            print("Running as standalone script...")
            
            print("\nYou may enter the following arguments when executing this script:\n")
            print("  --start-date YYYY-MM-DD : The start date for data fetching (default: yesterday)\n")
            print("  --end-date YYYY-MM-DD   : The end date for data fetching (default: yesterday)\n")
            print("  --table TABLE_NAME      : The specific table to fetch data for (defaults to all tables)\n")

            # If no argument was specified prompt the user
            if len(sys.argv) == 1:
                print("No arguments specified, using default values.\n")
                print(f"Using START_DATE: {START_DATE}")
                print(f"Using END_DATE: {END_DATE}\n")
                print(f"Using all tables: {', '.join(valid_table_names)}\n")
                # Ask if exit or continue
                user_input = input("Press Enter to continue with these settings, or type 'exit' to quit: ")
                if user_input.lower() == 'exit':
                    sys.exit(0)

        # Owned ad accounts
        owned_accounts = get_ad_accounts_owned(SYSTEM_USER_TOKEN)
        create_bq_dataset(DATASET_ID)
        create_bq_tables()
        create_bq_views()

        if (not START_DATE) and (not END_DATE):
            # Make both START_DATE and END_DATE yesterday's date
            yesterday = (date.today() - timedelta(days=1)).strftime('%Y-%m-%d')
            START_DATE = yesterday
            END_DATE = yesterday

        accounts_processed = []
        ad_metric_rows = []
        ad_metric_results_rows = []

        for acct in owned_accounts:
            account_info = get_api_data(SYSTEM_USER_TOKEN, acct['id'], "ad_accounts")
            account_info['id'] = account_info.get('id').strip('act_')  # Remove 'act_' prefix if present
            insert_in_bq_if_not_exists(account_info, "ad_accounts", "id")
            accounts_processed.append(account_info['name'])
            account_campaigns = get_api_data(SYSTEM_USER_TOKEN, acct['id'], "ad_campaigns", "campaigns")
            for campaign in account_campaigns.get('data', []):
                insert_in_bq_if_not_exists(campaign, "ad_campaigns", "id")
                campaign_adsets = get_api_data(SYSTEM_USER_TOKEN, campaign['id'], "ad_campaign_adsets", "adsets")
                for adset in campaign_adsets.get('data', []):
                    insert_in_bq_if_not_exists(adset, "ad_campaign_adsets", "id")
                    adset_ads = get_api_data(SYSTEM_USER_TOKEN, adset['id'], "ad_campaign_ads", "ads")
                    for ad in adset_ads.get('data', []):
                        insert_in_bq_if_not_exists(ad, "ad_campaign_ads", "id")
                        ad_metrics = get_api_data_within_date_range(SYSTEM_USER_TOKEN, ad['id'], "ad_metrics", "insights", since=START_DATE, until=END_DATE)
                        for metric in ad_metrics.get('data', []):
                            ad_metric_rows.append(metric)
                            ad_additional_metrics = get_api_additional_data_within_date_range(SYSTEM_USER_TOKEN, ad['id'], "ad_metrics", "insights", since=START_DATE, until=END_DATE)
                            data = ad_additional_metrics.get('data', [])
                            for results in data:
                                results = results.get('results', [])
                                print(f"Inserting additional metric results: {results}")
                                for result in results:
                                    print(f"Result: {result}")
                                    indicator = result['indicator']
                                    for value in result['values']:
                                        print(f"Value: {value}")
                                        ad_metric_results_rows.append({
                                            "ad_id": ad['id'],
                                            "indicator": indicator,
                                            "value": value['value'],
                                            "date_start": metric['date_start'],
                                            "date_stop": metric['date_stop']
                                        })
            
        delete_records_in_date_range(START_DATE, END_DATE, "ad_metrics")
        delete_records_in_date_range(START_DATE, END_DATE, "ad_metric_results")
        metric_rows = insert_rows_into_bq(ad_metric_rows, "ad_metrics")
        metric_results_rows = insert_rows_into_bq(ad_metric_results_rows, "ad_metric_results")
        
        # Set a comma separated string to hold account names
        account_names = ", ".join(accounts_processed)
        send_email(
            EMAIL_RECIPIENT, 
            "Facebook Data Ingestion", 
            (
                f"Ingested metrics into BigQuery.\n"
                f"Dates processed: {START_DATE} to {END_DATE}\n"
                f"Metric Rows: {metric_rows}\n"
                f"Metric Results Rows: {metric_results_rows}\n"
                f"Account Names: {account_names}\n"
                f"Dataset: {DATASET_ID}\n"
            )
        )
        print("\nDone!")
        if request:
            return jsonify({"status": "success", "message": "Data fetched and stored in BigQuery successfully."})

    except Exception as e:
        # Set a comma separated string to hold account names
        account_names = ", ".join(accounts_processed)
        send_email(
            EMAIL_RECIPIENT, 
            "Facebook Data Ingestion Error", 
            (
                f"Error: {e}\n"
                f"Dates processed: {START_DATE} to {END_DATE}\n"
                f"Account Name: {account_names}\n"
                f"Dataset: {DATASET_ID}\n"
            )
        )
        print(f"Error: {e}")
        if request:
            return jsonify({"status": "error", "message": str(e)}), 500

# MAIN
# =========================================================================
# Run as standalone script
# =========================================================================
if __name__ == "__main__":
    ph_facebook_to_bq(None)
