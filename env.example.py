GCP_PROJECT_ID='<your-project-id>' # The Google Cloud Project ID
BIGQUERY_DATASET='<your-dataset-name>' # The Google Cloud BigQuery dataset name under the project

# ------------------------------
# CONFIG
# ------------------------------
SYSTEM_USER_TOKEN = "<your-system-user-access-token>" # This is ct=reated in Facebook Business Manager
BUSINESS_ID = "<your-business-id>" # The number from the ?business_id= URL
GRAPH_API_VERSION = "<your-graph-api-version>" # e.g., "v24.0"
BASE_URL = f"https://graph.facebook.com/{GRAPH_API_VERSION}" # Base URL for Facebook Graph API

# Email settings
EMAIL_USER = "<your-email>" # Email address used to send notifications
EMAIL_PASS = "<your-email-password>" # Password or app-specific password for the email
SMTP_SERVER = "smtp.gmail.com" # SMTP server address
SMTP_PORT = 587 # SMTP server port
EMAIL_RECIPIENT = "<recipient-email>" # Email address to receive notifications, usually an Admin within your organization
