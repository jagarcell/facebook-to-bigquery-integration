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
BIGQUERY_TABLES = {
    'ad_accounts': {
        'fields': {
            'id':{'name': 'id', 'type': 'STRING', 'description': 'The ID number of your ad account, which groups your advertising activity. Your ad account includes your campaigns, ads and billing.'},
            'name': {'name': 'name', 'type': 'STRING', 'description': 'The name of your ad account, which groups your advertising activity. Your ad account includes your campaigns, ads and billing.'},
            'account_status': {'name': 'account_status', 'type': 'STRING', 'description': 'The status of the ad account'},
            'currency': {'name': 'currency', 'type': 'STRING', 'description': 'Currency that is used by your ad account.'},
            'timezone_id': {'name': 'timezone_id', 'type': 'STRING'},
        }
    },
    'ad_campaigns': {
        'fields': {
            'id': {'name': 'id', 'type': 'STRING', 'description': 'The ID of the campaign'},
            'name': {'name': 'name', 'type': 'STRING', 'description': "Campaign`s name"},
            'status': {'name': 'status', 'type': 'STRING', 'description': 'If this status is PAUSED, all its active ad sets and ads will be paused and have an effective status CAMPAIGN_PAUSED. The field returns the same value as \'configured_status\', and is the suggested one to use.'},
            'lifetime_budget': {'name': 'lifetime_budget', 'type': 'FLOAT64', 'description': 'The lifetime budget of the campaign'},
            'daily_budget': {'name': 'daily_budget', 'type': 'FLOAT64', 'description': 'The daily budget of the campaign'},
            'start_time': {'name': 'start_time', 'type': 'DATETIME', 'description': 'The time the campaign started'},
            'stop_time': {'name': 'stop_time', 'type': 'DATETIME', 'description': 'The time the campaign stopped'},
            'account_id': {'name': 'account_id', 'type': 'STRING', 'description': 'ID of the ad account that owns this campaign'},
        }
    },
    'ad_campaign_adsets': {
        'fields': {
            'id': {'name': 'id', 'type': 'STRING', 'description': 'The ID of the ad set'},
            'name': {'name': 'name', 'type': 'STRING', 'description': 'The name of the ad set'},
            'status': {'name': 'status', 'type': 'STRING', 'description': 'enum {ACTIVE, PAUSED, DELETED, ARCHIVED}. The status set at the ad set level. It can be different from the effective status due to its parent campaign. The field returns the same value as configured_status, and is the suggested one to use.'},
            'campaign_id': {'name': 'campaign_id', 'type': 'STRING', 'description': 'The ID of the campaign that contains this ad set'},
            'optimization_goal': {'name': 'optimization_goal', 'type': 'STRING', 'description': 'The optimization goal this ad set is using.\
                NONE:\
                APP_INSTALLS:\
                AD_RECALL_LIFT:\
                CLICKS:\
                ENGAGED_USERS:\
                EVENT_RESPONSES:\
                IMPRESSIONS:\
                LEAD_GENERATION:\
                QUALITY_LEAD:\
                LINK_CLICKS:\
                OFFSITE_CONVERSIONS:\
                PAGE_LIKES:\
                POST_ENGAGEMENT:\
                QUALITY_CALL:\
                REACH:\
                LANDING_PAGE_VIEWS:\
                VISIT_INSTAGRAM_PROFILE:\
                VALUE:\
                THRUPLAY:\
                DERIVED_EVENTS:\
                APP_INSTALLS_AND_OFFSITE_CONVERSIONS:\
                CONVERSATIONS:\
                More info at: https://developers.facebook.com/docs/marketing-api/reference/ad-campaign'
            },
            'daily_budget': {'name': 'daily_budget', 'type': 'FLOAT64', 'description': 'The daily budget of the ad set'},
        }
    },
    'ad_campaign_ads': {
        'fields': {
            'id': {'name': 'id', 'type': 'STRING', 'description': 'The ID of the ad'},
            'name': {'name': 'name', 'type': 'STRING', 'description': 'Name of the ad.'},
            'adset_id': {'name': 'adset_id', 'type': 'STRING', 'description': 'The ID of the ad set that contains this ad'},
            'status': {'name': 'status', 'type': 'STRING', 'description': 'enum {ACTIVE, PAUSED, DELETED, ARCHIVED}. The configured status of the ad. The field returns the same value as configured_status. Use this field, instead of configured_status.'},
        }
    },
    'ad_metrics': {
        'fields': {
            'impressions': {'name': 'impressions', 'type': 'INTEGER', 'description': 'The number of times your ads were on screen.'},
            'clicks': {'name': 'clicks', 'type': 'INTEGER', 'description': 'The number of clicks on your ads.'},
            'spend': {'name': 'spend', 'type': 'FLOAT64', 'description': 'The estimated total amount of money you`ve spent on your campaign, ad set or ad during its schedule. This metric is estimated.'},
            'date_start': {'name': 'date_start', 'type': 'DATE', 'description': 'The start date of the reporting period.'},
            'date_stop': {'name': 'date_stop', 'type': 'DATE', 'description': 'The end date of the reporting period.'},
            'ad_id': {'name': 'ad_id', 'type': 'STRING', 'description': 'The ID of the ad.'},
        },
        'additional_fields': {
            'results': {'name': 'results', 'type': 'JSON'}
        }
    },
    'ad_metric_results': {
        'fields': {
            'indicator': {'name': 'indicator', 'type': 'STRING'},
            'value': {'name': 'value', 'type': 'FLOAT64'},
            'ad_id': {'name': 'ad_id', 'type': 'STRING', 'description': 'The unique ID of the ad you\'re viewing in reporting.'},
            'date_start': {'name': 'date_start', 'type': 'DATE', 'description': 'The start date of the reporting period.'},
            'date_stop': {'name': 'date_stop', 'type': 'DATE', 'description': 'The end date of the reporting period.'},
        }
    }
}
