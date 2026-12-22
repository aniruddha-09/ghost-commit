import os
import json
import requests
import time
import subprocess
import sys
import getpass

# GitHub Actions has no keyboard, so never wait for typing there.
INTERACTIVE = sys.stdin.isatty() and not os.environ.get('CI')

def finish(message, failed=False):
    """Print a message and stop. A failure makes the GitHub Actions run fail too."""
    print(message)
    if INTERACTIVE:
        input("\nPress Enter to exit...")
    sys.exit(1 if failed else 0)

# Config

LEETCODE_SESSION = os.environ.get('LEETCODE_SESSION', '').strip()
CSRF_TOKEN = os.environ.get('CSRF_TOKEN', '').strip()
USERNAME = os.environ.get('LEETCODE_USERNAME', '').strip()
SYNC_FILE = 'synced_problems.json'
README_FILE = 'README.md'

if INTERACTIVE:
    if not LEETCODE_SESSION:
        LEETCODE_SESSION = getpass.getpass("Enter your LEETCODE_SESSION cookie (typing will be hidden): ")
    if not CSRF_TOKEN:
        CSRF_TOKEN = getpass.getpass("Enter your CSRF_TOKEN cookie (typing will be hidden): ")
    if not USERNAME:
        USERNAME = input("Enter your LeetCode Username: ")

missing = [name for name, value in [
    ('LEETCODE_SESSION', LEETCODE_SESSION),
    ('CSRF_TOKEN', CSRF_TOKEN),
    ('LEETCODE_USERNAME', USERNAME),
] if not value]
if missing:
    finish(f"Error: missing {', '.join(missing)}. On GitHub, add them under "
           "Settings > Secrets and variables > Actions.", failed=True)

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

def ask_leetcode(payload):
    """Send one GraphQL request. Returns its data, or stops if LeetCode cannot be reached."""
    try:
        response = requests.post(API_URL, json=payload, headers=headers, cookies=cookies, timeout=30)
    except requests.exceptions.RequestException as error:
        finish(f"Error: could not reach LeetCode ({type(error).__name__}).", failed=True)
    if response.status_code != 200:
        finish(f"Error: LeetCode refused the request (HTTP {response.status_code}). "
               "The cookies may have expired, or LeetCode may be blocking this machine.", failed=True)
    try:
        return response.json().get('data') or {}
    except ValueError:
        finish("Error: LeetCode sent a reply that was not JSON.", failed=True)

def get_recent_submissions(username):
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
    variables = {"username": username, "limit": 20}
    payload = {"query": query, "variables": variables}
    
    submissions = ask_leetcode(payload).get('recentAcSubmissionList')
    if submissions is None:
        finish("Error: LeetCode returned no submission list. Check LEETCODE_USERNAME.", failed=True)
    return submissions

def get_own_submissions():
    """The signed-in list. It still works when the public recent list is empty or hidden."""
    try:
        response = requests.get("https://leetcode.com/api/submissions/?offset=0&limit=20",
                                headers=headers, cookies=cookies, timeout=30)
        entries = response.json().get('submissions_dump') or []
    except (requests.exceptions.RequestException, ValueError) as error:
        print(f"Could not read the signed-in submission list ({type(error).__name__}).")
        return []
    print(f"The signed-in list has {len(entries)} submission(s).")
    # Newest first, so keep only the latest accepted answer to each problem.
    accepted = {}
    for entry in entries:
        if entry.get('status_display') == 'Accepted':
            accepted.setdefault(entry['title_slug'], {
                'id': str(entry['id']),
                'title': entry['title'],
                'titleSlug': entry['title_slug'],
                'timestamp': str(entry['timestamp']),
            })
    return list(accepted.values())

def look_harder():
    """The public list was empty, so check the sign-in and try the other ways to get it."""
    status = ask_leetcode({"query": "query { userStatus { isSignedIn username } }"}).get('userStatus') or {}
    if not status.get('isSignedIn'):
        finish("Error: LeetCode did not accept the sign-in. "
               "Copy fresh LEETCODE_SESSION and CSRF_TOKEN cookies.", failed=True)
    # Do not print the names: the logs of a public repository are public.
    name = status.get('username') or ''
    if name.lower() != USERNAME.lower():
        finish("Error: LEETCODE_USERNAME is not the account the cookies belong to. Use the name from "
               "your profile link, leetcode.com/u/NAME, not your email or display name.", failed=True)
    submissions = (get_recent_submissions(name) if name != USERNAME else []) or get_own_submissions()
    if submissions:
        return submissions
    query = "query solved($username: String!) { matchedUser(username: $username) { submitStatsGlobal { acSubmissionNum { difficulty count } } } }"
    user = ask_leetcode({"query": query, "variables": {"username": name}}).get('matchedUser')
    if not user:
        finish("Error: the sign-in works, but LeetCode shows no public profile for this account.", failed=True)
    counts = (user.get('submitStatsGlobal') or {}).get('acSubmissionNum') or []
    solved = next((c['count'] for c in counts if c['difficulty'] == 'All'), 'an unknown number of')
    finish("Error: the sign-in and username are correct, but there are no recent accepted submissions. "
           f"This account has {solved} solved problem(s) in total.", failed=True)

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
    
    return ask_leetcode(payload).get('submissionDetails')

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
            
    # Standardize path separator to forward slash for GitHub markdown
    md_file_path = file_path.replace("\\", "/")
    row = f"| {problem_title} | {difficulty} | [{problem_title}]({md_file_path}) |\n"
    with open(README_FILE, 'r', encoding='utf-8') as f:
        if row in f.read():
            return  # solved again, so it is already in the table
    with open(README_FILE, 'a', encoding='utf-8') as f:
        f.write(row)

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
    submissions = get_recent_submissions(USERNAME) or look_harder()

    synced_problems = load_synced_problems()
    synced_ids = set(str(p['id']) for p in synced_problems)
    
    # Filter only problems we haven't synced yet
    unsynced = [sub for sub in submissions if str(sub['id']) not in synced_ids]
    
    if not unsynced:
        finish("No new problems to sync today.")
        
    print(f"--> Found {len(unsynced)} new problem(s) to sync. (LeetCode returns up to your 20 most recent submissions)")
    
    synced_count = 0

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
        
        synced_count += 1
        print(f"  -> Saved and committed '{title}' to {file_path}")

    if synced_count == 0:
        finish("Error: LeetCode would not show the code for any new submission. "
               "LEETCODE_SESSION has probably expired, so copy a fresh one.", failed=True)

    finish(f"\nSync complete: {synced_count} of {len(unsynced)} new problem(s) committed, ready to push.")

if __name__ == "__main__":
    main()
