import requests
import json

# 🔧 Replace these values:
ACCESS_TOKEN = "EAAS2JZAQgS1IBPyEjwy0mLZC2ClYAtRAK1S3zgQ7u8gB9ZCuPRoJyFBoSrz1DaDP0eDL8Sqtmm3G4NqpEVMlbnyzbVFhJPnvdYTZAEYnoneGsaoph7LP755iG9OevxjBdvOXXloDRzrztlJeanFi9cVIbIZCdwQwhHgpRfueNfWkrSMLhukeMCulKDDfcCoy7mRdWBZCZAIGNDCtzRSZC785WXFpZCbqtJOseABPB"
BUSINESS_ID = "586711431509691"  # The number from the ?business_id= URL
GRAPH_API_VERSION = "v24.0"
BASE_URL = f"https://graph.facebook.com/{GRAPH_API_VERSION}"

def get_ad_accounts(business_id, access_token):
    """Fetch both owned and client ad accounts for a given Business Manager."""
    base_url = f"{BASE_URL}/{business_id}"

    endpoints = {
        "owned_ad_accounts": f"{base_url}/owned_ad_accounts",
        "client_ad_accounts": f"{base_url}/client_ad_accounts"
    }

    for name, url in endpoints.items():
        print(f"\n🔹 Checking {name}...")
        response = requests.get(url, params={"access_token": access_token})
        data = response.json()

        if "error" in data:
            print(f"❌ Error fetching {name}: {data['error']['message']}")
        elif "data" in data and data["data"]:
            print(f"✅ Found {len(data['data'])} accounts under {name}:")
            for account in data["data"]:
                acc_name = account.get("name", "Unnamed")
                acc_id = account.get("id")
                print(f"   - {acc_name} (ID: {acc_id})")
        else:
            print(f"⚠️ No accounts found for {name}.")

if __name__ == "__main__":
    print("🚀 Testing Facebook Marketing API connection...")
    get_ad_accounts(BUSINESS_ID, ACCESS_TOKEN)
