# ======================================================================
# deploy.py
# Script to deploy the Google Cloud Function using gcloud CLI
# For use, ensure Google Cloud SDK is installed and authenticated
# ======================================================================

import subprocess
import sys
import shutil

# ======================================================================
# Deploy Google Cloud Function
# ======================================================================
def deploy_application():
    
    # Try to locate gcloud automatically
    gcloud_path = shutil.which("gcloud")
    if not gcloud_path:
        print("Error: 'gcloud' command not found. Make sure Google Cloud SDK is installed and in your PATH.")
        sys.exit(1)

    # Construct the deploy command as a list
    command = [
        gcloud_path,
        "functions",
        "deploy",
        "ph_facebook_to_bq",
        "--runtime", "python311",
        "--trigger-http",
        "--timeout", "540s",
        "--allow-unauthenticated",
        "--region", "us-east1",
        "--entry-point", "ph_facebook_to_bq",
    ]

    print("Deploying Google Cloud Function...")
    try:
        # Run the command
        subprocess.run(command, check=True)
        print("Deployment completed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Deployment failed with exit code {e.returncode}")
        sys.exit(e.returncode)

if __name__ == "__main__":
    deploy_application()
