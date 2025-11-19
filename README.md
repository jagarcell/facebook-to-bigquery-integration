# Facebook-To-BigQuery-Integration
Pull metrics from Facebook and ingest them to BigQuery

You will need to install Python in your environment and make sure that is added to your PATH.

Install Google Cloud SDK in your local
# Run this commands in your local
gcloud auth login  (authenticate your local with Google Cloud)
gcloud config set project media-analytics-473214  (Select your project, can be other than this one)

This development is meant to be used with a project living here:
https://console.cloud.google.com/home/dashboard

The data ingested into BigQuery is meant to be used to create charts in Looker Studio.
https://lookerstudio.google.com

You can use main.py locally to pull metrics and ingest them into BigQuery.
To deploy the function to the cloud run deploy.py on your local within the App folder.

Facebook Marketing API documentation:
https://developers.facebook.com/docs/marketing-api

This integration works based on an App that must be created at:
https://developers.facebook.com/apps

Facebook Business account: (You may access this directly or through a Facebook account that was granted access)
https://business.facebook.com/

The SYSTEM_USER_TOKEN is created here https://business.facebook.com/ using a selected System User
For this to work you will need to assign as an asset the App to the System User
as well as any Facebook Ad Account.

BigQuery documentation:
https://docs.cloud.google.com/bigquery/docs

