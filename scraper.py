import os
import json
import requests
import time
import subprocess

# Config
import getpass

LEETCODE_SESSION = os.environ.get('LEETCODE_SESSION')
CSRF_TOKEN = os.environ.get('CSRF_TOKEN')
USERNAME = os.environ.get('LEETCODE_USERNAME')
SYNC_FILE = 'synced_problems.json'
README_FILE = 'README.md'

if not LEETCODE_SESSION:
    LEETCODE_SESSION = getpass.getpass("Enter your LEETCODE_SESSION cookie (typing will be hidden): ")
if not CSRF_TOKEN:
    CSRF_TOKEN = getpass.getpass("Enter your CSRF_TOKEN cookie (typing will be hidden): ")
if not USERNAME:
    USERNAME = input("Enter your LeetCode Username: ")

if not all([LEETCODE_SESSION, CSRF_TOKEN, USERNAME]):
    print("Error: LEETCODE_SESSION, CSRF_TOKEN, or LEETCODE_USERNAME missing.")
    input("Press Enter to exit...")
    exit(1)

API_URL = "https://leetcode.com/graphql"

cookies = {
    'LEETCODE_SESSION': LEETCODE_SESSION,
    'csrftoken': CSRF_TOKEN
}

headers = {
    'Content-Type': 'application/json',
    'x-csrftoken': CSRF_TOKEN,
    'Referer': 'https://leetcode.com/',
    'User-Agent': 'Mozilla/5.0'
}

def get_recent_submissions():
    query = """
    query recentAcSubmissions($username: String!, $limit: Int!) {
      recentAcSubmissionList(username: $username, limit: $limit) {
        id
        title
        titleSlug
        timestamp
      }
    }
    """
    variables = {"username": USERNAME, "limit": 20}
    payload = {"query": query, "variables": variables}
    
    response = requests.post(API_URL, json=payload, headers=headers, cookies=cookies)
    if response.status_code == 200:
        return response.json().get('data', {}).get('recentAcSubmissionList', [])
    else:
        print(f"Failed to fetch recent submissions: {response.text}")
        return []

def get_submission_details(submission_id):
    query = """
    query submissionDetails($submissionId: Int!) {
      submissionDetails(submissionId: $submissionId) {
        code
        lang {
          name
        }
        question {
          title
          titleSlug
          difficulty
        }
      }
    }
    """
    variables = {"submissionId": int(submission_id)}
    payload = {"query": query, "variables": variables}
    
    response = requests.post(API_URL, json=payload, headers=headers, cookies=cookies)
    if response.status_code == 200:
        return response.json().get('data', {}).get('submissionDetails')
    else:
        print(f"Failed to fetch submission details for ID {submission_id}: {response.text}")
        return None

def load_synced_problems():
    if os.path.exists(SYNC_FILE):
        with open(SYNC_FILE, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

def save_synced_problems(synced_list):
    with open(SYNC_FILE, 'w', encoding='utf-8') as f:
        json.dump(synced_list, f, indent=4)

def update_readme(problem_title, difficulty, file_path):
    if not os.path.exists(README_FILE):
        with open(README_FILE, 'w', encoding='utf-8') as f:
            f.write("# Ghost-Commits: DSA Portfolio\n\nAutomated DSA Portfolio Synchronizer fetching submissions from LeetCode.\n\n## Solved Problems\n| Problem | Difficulty | Solution |\n|---|---|---|\n")
            
    with open(README_FILE, 'a', encoding='utf-8') as f:
        # Standardize path separator to forward slash for GitHub markdown
        md_file_path = file_path.replace("\\", "/")
        f.write(f"| {problem_title} | {difficulty} | [{problem_title}]({md_file_path}) |\n")

def get_extension(lang_name):
    ext_map = {
        'cpp': '.cpp',
        'python3': '.py',
        'python': '.py',
        'java': '.java',
        'javascript': '.js',
        'c': '.c',
        'csharp': '.cs',
        'ruby': '.rb',
        'swift': '.swift',
        'go': '.go',
        'scala': '.scala',
        'kotlin': '.kt',
        'rust': '.rs',
        'php': '.php',
        'typescript': '.ts',
        'mysql': '.sql',
        'mssql': '.sql',
        'oraclesql': '.sql',
    }
    return ext_map.get(lang_name, '.txt')

def commit_changes(title, file_path):
    subprocess.run(["git", "add", file_path], check=False)
    subprocess.run(["git", "add", README_FILE], check=False)
    subprocess.run(["git", "add", SYNC_FILE], check=False)
    
    commit_msg = f"Sync: Solved {title} on LeetCode"
    subprocess.run(["git", "commit", "-m", commit_msg], check=False)

def main():
    print(f"Fetching recent submissions for {USERNAME}...")
    submissions = get_recent_submissions()
    if not submissions:
        print("No recent submissions found or API error.")
        return

    synced_problems = load_synced_problems()
    synced_ids = set(str(p['id']) for p in synced_problems)
    
    # Filter only problems we haven't synced yet
    unsynced = [sub for sub in submissions if str(sub['id']) not in synced_ids]
    
    if not unsynced:
        print("No new problems to sync today.")
        input("\nPress Enter to exit...")
        return
        
    print(f"--> Found {len(unsynced)} new problem(s) to sync. (LeetCode returns up to your 20 most recent submissions)")
    
    new_syncs = False

    # Process oldest first to maintain chronological order in commits
    for i, sub in enumerate(reversed(unsynced), 1):
        sub_id = str(sub['id'])
            
        print(f"[{i}/{len(unsynced)}] Processing: {sub['title']} (ID: {sub_id})")
        time.sleep(2) # Respect rate limits
        
        details = get_submission_details(sub_id)
        if not details or not details.get('question'):
            print(f"Could not get details for {sub_id}")
            continue
            
        code = details['code']
        lang = details['lang']['name']
        question = details['question']
        title = question['title']
        difficulty = question['difficulty']
        
        # Directory structure by difficulty
        diff_dir = difficulty
        if not os.path.exists(diff_dir):
            os.makedirs(diff_dir)
            
        ext = get_extension(lang)
        safe_title = "".join(c for c in title if c.isalnum() or c in " -_").strip().replace(' ', '_')
        file_name = f"{safe_title}{ext}"
        file_path = os.path.join(diff_dir, file_name)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(code)
            
        update_readme(title, difficulty, file_path)
        
        synced_problems.append({
            'id': sub_id,
            'title': title,
            'difficulty': difficulty,
            'lang': lang,
            'timestamp': sub['timestamp']
        })
        save_synced_problems(synced_problems)
        
        commit_changes(title, file_path)
        
        new_syncs = True
        print(f"  -> Saved and committed '{title}' to {file_path}")

    if new_syncs:
        print("\nSync complete. New problems committed. Will be pushed by Action.")
        
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
