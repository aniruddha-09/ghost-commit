# Ghost Commit

A Python script that copies my accepted LeetCode solutions into this repository, sorted by difficulty.

## What it does

1. Asks the LeetCode GraphQL API for my 20 most recent accepted submissions.
2. Skips the ones already listed in `synced_problems.json`.
3. Saves each new solution in `Easy/`, `Medium/` or `Hard/`, with the right file extension for its language.
4. Adds a row to the table at the end of this page and makes one commit per solution.

## Run it

You need Python 3 and a LeetCode account.

```bash
pip install -r requirements.txt
python scraper.py
git push
```

The script asks for your LeetCode username and two cookies from a signed-in browser: `LEETCODE_SESSION` and `csrftoken`. You can also set them as the environment variables `LEETCODE_USERNAME`, `LEETCODE_SESSION` and `CSRF_TOKEN`. Treat both cookies like passwords and never commit them.

## Run it every night

The GitHub Actions job in `.github/workflows/sync.yml` runs the script at about 11:59 PM IST and pushes anything new. To set it up:

1. In **Settings > Secrets and variables > Actions**, add `LEETCODE_USERNAME`, `LEETCODE_SESSION` and `CSRF_TOKEN`.
2. In the **Actions** tab, open **Sync Leetcode to GitHub** and enable it if it is switched off.
3. Choose **Run workflow** to test it.

LeetCode cookies expire. When that happens the run fails and says so, and you need to save fresh ones. GitHub also switches off scheduled jobs in public repositories after 60 days without activity.

## Solved problems

| Problem | Difficulty | Solution |
|---|---|---|
| Triangle | Medium | [Triangle](Medium/Triangle.cpp) |
| Valid Triangle Number | Medium | [Valid Triangle Number](Medium/Valid_Triangle_Number.cpp) |
| Largest Triangle Area | Easy | [Largest Triangle Area](Easy/Largest_Triangle_Area.py) |
| Largest Perimeter Triangle | Easy | [Largest Perimeter Triangle](Easy/Largest_Perimeter_Triangle.cpp) |
| Minimum Score Triangulation of Polygon | Medium | [Minimum Score Triangulation of Polygon](Medium/Minimum_Score_Triangulation_of_Polygon.cpp) |
| Find Triangular Sum of an Array | Medium | [Find Triangular Sum of an Array](Medium/Find_Triangular_Sum_of_an_Array.cpp) |
| Water Bottles II | Medium | [Water Bottles II](Medium/Water_Bottles_II.cpp) |
| Trapping Rain Water II | Hard | [Trapping Rain Water II](Hard/Trapping_Rain_Water_II.cpp) |
| Container With Most Water | Medium | [Container With Most Water](Medium/Container_With_Most_Water.cpp) |
| Pacific Atlantic Water Flow | Medium | [Pacific Atlantic Water Flow](Medium/Pacific_Atlantic_Water_Flow.cpp) |
| Swim in Rising Water | Hard | [Swim in Rising Water](Hard/Swim_in_Rising_Water.cpp) |
| Avoid Flood in The City | Medium | [Avoid Flood in The City](Medium/Avoid_Flood_in_The_City.cpp) |
| Successful Pairs of Spells and Potions | Medium | [Successful Pairs of Spells and Potions](Medium/Successful_Pairs_of_Spells_and_Potions.cpp) |
| Count Days Spent Together | Easy | [Count Days Spent Together](Easy/Count_Days_Spent_Together.java) |
| Number of Closed Islands | Medium | [Number of Closed Islands](Medium/Number_of_Closed_Islands.java) |
| Valid Anagram | Easy | [Valid Anagram](Easy/Valid_Anagram.java) |
| Valid Palindrome | Easy | [Valid Palindrome](Easy/Valid_Palindrome.java) |
| Count Islands With Total Value Divisible by K | Medium | [Count Islands With Total Value Divisible by K](Medium/Count_Islands_With_Total_Value_Divisible_by_K.java) |
| Create Grid With Exactly One Path | Easy | [Create Grid With Exactly One Path](Easy/Create_Grid_With_Exactly_One_Path.java) |
| Minimum XOR Path in a Grid | Medium | [Minimum XOR Path in a Grid](Medium/Minimum_XOR_Path_in_a_Grid.java) |
| Palindromic Path Queries in a Tree | Hard | [Palindromic Path Queries in a Tree](Hard/Palindromic_Path_Queries_in_a_Tree.java) |
| Shortest Path With At Most K Consecutive Identical Characters | Medium | [Shortest Path With At Most K Consecutive Identical Characters](Medium/Shortest_Path_With_At_Most_K_Consecutive_Identical_Characters.java) |
| Valid Parentheses | Easy | [Valid Parentheses](Easy/Valid_Parentheses.java) |
| Remove All Adjacent Duplicates In String | Easy | [Remove All Adjacent Duplicates In String](Easy/Remove_All_Adjacent_Duplicates_In_String.java) |
| Twisted Mirror Path Count | Medium | [Twisted Mirror Path Count](Medium/Twisted_Mirror_Path_Count.java) |
| Minimum Moves to Equal Array Elements | Medium | [Minimum Moves to Equal Array Elements](Medium/Minimum_Moves_to_Equal_Array_Elements.java) |
| Minimum Moves to Equal Array Elements II | Medium | [Minimum Moves to Equal Array Elements II](Medium/Minimum_Moves_to_Equal_Array_Elements_II.java) |
| Minimum Moves to Equal Array Elements III | Easy | [Minimum Moves to Equal Array Elements III](Easy/Minimum_Moves_to_Equal_Array_Elements_III.py) |
| Minimum Operations to Make Elements Within K Subarrays Equal | Hard | [Minimum Operations to Make Elements Within K Subarrays Equal](Hard/Minimum_Operations_to_Make_Elements_Within_K_Subarrays_Equal.java) |
| Find the Distance Value Between Two Arrays | Easy | [Find the Distance Value Between Two Arrays](Easy/Find_the_Distance_Value_Between_Two_Arrays.java) |
| Median of Two Sorted Arrays | Hard | [Median of Two Sorted Arrays](Hard/Median_of_Two_Sorted_Arrays.java) |
| Count Zero Request Servers | Medium | [Count Zero Request Servers](Medium/Count_Zero_Request_Servers.java) |
| Count Servers that Communicate | Medium | [Count Servers that Communicate](Medium/Count_Servers_that_Communicate.java) |
