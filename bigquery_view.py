# Here you can add SQL views to transform the raw data tables into more usable formats for analysis
# Using CREATEOR REPLACE VIEW `project.dataset.view_name` AS SELECT ... will create the view in BigQuery
# And that view can be used in Looker Studio or other BI tools

import env
from metric_tables import BIGQUERY_TABLES

BIGQUERY_SQL_VIEWS = {
    'create view ad_performance_summary': 
    f"""
        CREATE OR REPLACE VIEW `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_performance_summary` AS
            SELECT 
                mr.date_start AS date,
                a.name AS account_name, 
                c.name AS campaign_name,
                c.lifetime_budget,
                c.stop_time AS campaign_stop_time,
                ca.name AS adset_name,
                ca.optimization_goal,
                mr.value AS goals,
                ad.name AS ad_name,
                m.clicks,
                m.impressions,
                m.spend
            FROM 
            `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_accounts` a
            JOIN
            `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_campaigns` c
            ON c.account_id = a.id
            JOIN
            `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_campaign_adsets` ca
            ON ca.campaign_id = c.id
            JOIN `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_campaign_ads` ad
            ON ad.adset_id = ca.id
            JOIN `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_metrics` m
            ON m.ad_id = ad.id
            JOIN `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_metric_results` mr
            ON mr.ad_id = m.ad_id AND mr.date_start = m.date_start AND mr.date_stop = m.date_stop
            WHERE 
            a.account_status = '1'
            AND c.status = 'ACTIVE'
            AND ca.status = 'ACTIVE'
            ORDER BY date;
    """,
    'set description for account_name':
    f"""
        ALTER VIEW `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_performance_summary`
        ALTER COLUMN `account_name` SET OPTIONS (description='{BIGQUERY_TABLES["ad_accounts"]["fields"]["name"]["description"]}');
    """,
    'set description for campaign_name':
    f"""
        ALTER VIEW `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_performance_summary`
        ALTER COLUMN `campaign_name` SET OPTIONS (description='{BIGQUERY_TABLES["ad_campaigns"]["fields"]["name"]["description"]}');
    """,
    'set description for lifetime_budget':
    f"""
        ALTER VIEW `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_performance_summary`
        ALTER COLUMN `lifetime_budget` SET OPTIONS (description='{BIGQUERY_TABLES["ad_campaigns"]["fields"]["lifetime_budget"]["description"]}');
    """,
    'set description for campaign_stop_time':
    f"""
        ALTER VIEW `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_performance_summary`
        ALTER COLUMN `campaign_stop_time` SET OPTIONS (description='{BIGQUERY_TABLES["ad_campaigns"]["fields"]["stop_time"]["description"]}');
    """,
    'set description for adset_name':
    f"""
        ALTER VIEW `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_performance_summary`
        ALTER COLUMN `adset_name` SET OPTIONS (description='{BIGQUERY_TABLES["ad_campaign_adsets"]["fields"]["name"]["description"]}');
    """,
    'set description for optimization_goal':
    f"""
        ALTER VIEW `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_performance_summary`
        ALTER COLUMN `optimization_goal` SET OPTIONS (description='{BIGQUERY_TABLES["ad_campaign_adsets"]["fields"]["optimization_goal"]["description"]}');
    """,
    'set description for ad_name':
    f"""
        ALTER VIEW `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_performance_summary`
        ALTER COLUMN `ad_name` SET OPTIONS (description='{BIGQUERY_TABLES["ad_campaign_ads"]["fields"]["name"]["description"]}');
    """,
    'set description for clicks':
    f"""
        ALTER VIEW `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_performance_summary`
        ALTER COLUMN `clicks` SET OPTIONS (description='{BIGQUERY_TABLES["ad_metrics"]["fields"]["clicks"]["description"]}');
    """,
    'set description for impressions':
    f"""
        ALTER VIEW `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_performance_summary`
        ALTER COLUMN `impressions` SET OPTIONS (description='{BIGQUERY_TABLES["ad_metrics"]["fields"]["impressions"]["description"]}');
    """,
    'set description for spend':
    f"""
        ALTER VIEW `{env.GCP_PROJECT_ID}.{env.BIGQUERY_DATASET}.ad_performance_summary`
        ALTER COLUMN `spend` SET OPTIONS (description='{BIGQUERY_TABLES["ad_metrics"]["fields"]["spend"]["description"]}');
    """,
}
