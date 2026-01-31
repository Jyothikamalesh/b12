import json
import hashlib
import hmac
import os
import urllib.request
import urllib.error
from datetime import datetime

def submit_application():
    # 1. Gather Data
    # We use environment variables for the run ID to construct the dynamic link
    server_url = os.environ.get('GITHUB_SERVER_URL', 'https://github.com')
    repo = os.environ.get('GITHUB_REPOSITORY', 'Jyothikamalesh/b12')
    run_id = os.environ.get('GITHUB_RUN_ID', '0')
    
    action_run_link = f"{server_url}/{repo}/actions/runs/{run_id}"
    
    # 2. Construct Payload
    # Keys must be sorted alphabetically, no extra whitespace
    payload = {
        "action_run_link": action_run_link,
        "email": "jyothikamaleshs@gmail.com",
        "name": "Jyothikamalesh",
        "repository_link": f"{server_url}/{repo}",
        "resume_link": f"https://github.com/{repo}/raw/main/Jyothikamalesh_Fullstack_B12.pdf",
        "timestamp": datetime.utcnow().isoformat(timespec='milliseconds') + 'Z'
    }

    # 3. Canonicalize JSON
    # separators=(',', ':') removes whitespace to ensure compact format
    # sort_keys=True ensures alphabetical order
    json_payload = json.dumps(payload, separators=(',', ':'), sort_keys=True)
    print(f"Payload to sign: {json_payload}")

    # 4. Generate Signature (HMAC-SHA256)
    secret = b"hello-there-from-b12"
    signature = hmac.new(
        secret, 
        json_payload.encode('utf-8'), 
        hashlib.sha256
    ).hexdigest()

    # 5. Send Request
    url = "https://b12.io/apply/submission"
    headers = {
        "Content-Type": "application/json",
        "X-Signature-256": f"sha256={signature}"
    }
    
    req = urllib.request.Request(
        url, 
        data=json_payload.encode('utf-8'), 
        headers=headers, 
        method="POST"
    )

    try:
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                response_body = response.read().decode('utf-8')
                print("\nSUCCESS! Here is your response:")
                print(response_body)
                
                # Parse and print the receipt specifically for easy copying
                resp_json = json.loads(response_body)
                if 'receipt' in resp_json:
                    print(f"\nRECEIPT CODE: {resp_json['receipt']}")
            else:
                print(f"Failed with status: {response.status}")
                print(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code}")
        print(e.read().decode('utf-8'))
        exit(1)
    except Exception as e:
        print(f"Error: {e}")
        exit(1)

if __name__ == "__main__":
    submit_application()
