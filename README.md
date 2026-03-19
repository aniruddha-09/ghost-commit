🚀 The Problem
During intense study periods (like Mumbai University exam seasons), maintaining a consistent GitHub contribution graph is difficult. While you may be solving 3-5 LeetCode problems a day in C++, your GitHub profile remains inactive.

💡 The Solution
A lightweight GitHub Action that runs a Python-based scraper every night. It checks your LeetCode profile for new "Accepted" submissions, fetches the code, and pushes it to your repository, categorized by difficulty.

🛠️ Key Features
Zero Manual Effort: Runs on a Cron Job (Schedule) via GitHub Actions at 11:59 PM IST daily.

Duplicate Prevention: Uses a local sync_log.json to ensure problems are only committed once.

Auto-Categorization: Automatically sorts solutions into /Easy, /Medium, and /Hard directories.

Clean Documentation: Auto-updates a "Progress Table" in the repository's main README.

C++ Optimized: Specifically handles .cpp file extensions and code formatting.

🏗️ Technical Architecture
Language: Python 3.x

Automation: GitHub Actions (YAML)

Data Retrieval: LeetCode GraphQL API / Web Scraping

State Management: JSON-based idempotency tracking
