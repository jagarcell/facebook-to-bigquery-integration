###########################################################################################################################################################
# BigQuery table schemas                                                                                                                                  #
# These BigQuery tables must be created under the dataset created at https://console.cloud.google.com/bigquery?project=media-analytics-473214&authuser=1  #
# They must have a basic schema with the following fields:                                                                                                #  
#  - date (DATE)                                                                                                                                          #
#  - account_name (STRING)                                                                                                                                #
#  - account_id (STRING)                                                                                                                                  #
#  - campaign_group_name (STRING)                                                                                                                         #
#  - campaign_group_id (STRING)                                                                                                                           #
#  - campaign_name (STRING)                                                                                                                               #
#  - campaign_id (STRING)                                                                                                                                 #
#  - campaign_type (STRING)                                                                                                                               #
#  - campaign_status (STRING)                                                                                                                             #
###########################################################################################################################################################

# You will have to add the desired metric columns to the previous schema for each data table as per the metrics listed below

# Here are added the table names and the metrics to be pulled for each one, this metrics must match both LinkedIn API and the table schema created in BigQuery
BIGQUERY_TABLES = [
    {
        '<a_table_name>': {
            'fields': [
                {'name': 'id', 'type': '<STRING,BYTES,INTEGER,FLOAT,NUMERIC,BIGNUMERIC,BOOLEAN,TIMESTAMP,DATE,TIME,DATETIME,GEOGRAPHY,RECORD,RANGE,JSON>', 'description': '<Description to show in Looker Studio>'},
                { ... },
            ]
        }
    },
    {
        '<a_table_name>': {
            'fields': [
                {'name': 'id', 'type': '<STRING,BYTES,INTEGER,FLOAT,NUMERIC,BIGNUMERIC,BOOLEAN,TIMESTAMP,DATE,TIME,DATETIME,GEOGRAPHY,RECORD,RANGE,JSON>', 'description': '<Description to show in Looker Studio>'},
                { ... },
            ],
            # The additional fields will be pulled from the metrics but won't be ingested into BigQuery
            'additional_fields': [
                {'name': 'id', 'type': '<STRING,BYTES,INTEGER,FLOAT,NUMERIC,BIGNUMERIC,BOOLEAN,TIMESTAMP,DATE,TIME,DATETIME,GEOGRAPHY,RECORD,RANGE,JSON>', 'description': '<Description to show in Looker Studio>'},
                { ... },
            ]
        }
    },
    {
        ...
    }
]
