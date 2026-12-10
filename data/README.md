# Reading the data

[repositories.csv](repositories.csv) lists the 2,272 repositories the model classified as microservice systems. Each row represents one repository. Rows are sorted by creation year and then by numeric ID.

| Field | Meaning |
| --- | --- |
| `repository_id` | GitHub’s numeric repository ID. Use it to identify the same repository across datasets, even if its name changes. |
| `full_name` | The `owner/repository` name GitHub recorded when we collected it. |
| `created_year` | The year GitHub recorded the repository’s creation, in UTC. |
| `primary_language` | GitHub’s primary language at collection time. An empty field means GitHub recorded no language. |

To list the 120 TypeScript repositories created in 2025, run this Python example from the project root.

```python
import csv

with open("data/repositories.csv", encoding="utf-8", newline="") as records:
    for row in csv.DictReader(records):
        if row["created_year"] == "2025" and row["primary_language"] == "TypeScript":
            print(row["full_name"])
```

## Reading the yearly counts

[cohorts.csv](cohorts.csv) groups repositories by the year GitHub recorded their creation. It contains one row per year. The first eleven rows cover full calendar years. The last covers January 1 through September 25, 2026, in UTC.

| Field | Meaning |
| --- | --- |
| `year` | Repository creation year in UTC. |
| `collected` | Distinct repositories collected from the GitHub search after resolving duplicate identities. |
| `classified` | Collected repositories included in the model run. |
| `microservices` | Repositories that the model classified as microservice systems. |
| `Java`, `TypeScript`, `Python`, `JavaScript`, `Go`, `C#` | Microservice repositories with that saved GitHub primary language. |
| `Other` | All remaining microservice repositories, including those with no saved language. |

The search yielded 33,418 distinct collected repositories. Seven lacked the evidence needed for classification and one was excluded separately. That left 33,410 eligible repositories, of which 2,272 received the microservice label. We count a repository once, even when it contains multiple services.

The six named languages account for 2,015 repositories. The other 257 include 42 Rust, 24 HTML, 24 Jupyter Notebook and 23 Kotlin repositories, 131 with other recorded labels and 13 with no saved primary language. The repository list keeps each original label. The charts and yearly table group these 257 under `Other`.

## Two percentages you can calculate

The 2025 row illustrates why the denominator matters.

- **How common were microservices in the 2025 search results we classified?** Divide 460 by 3,370 to get **13.65%**.
- **How common was TypeScript among those 460 microservice repositories?** Divide 120 by 460 to get **26.09%**.

These proportions describe the repositories in this collection. A language label summarizes a whole repository, even if different services use different languages. For example, a repository created in 2019 appears in the 2019 row with the primary language we recorded at collection time.

## Reproducing the figures

Run `python scripts/figures.py` from the project root. The script counts the repository rows and checks all 84 year-by-language counts against the yearly table before it writes the three SVG files in [figures](../figures/). It also checks for duplicate IDs and verifies the totals for Rust, HTML, Jupyter Notebook, Kotlin and missing languages.

## How the search windows worked

Each annual search used this template. `START` and `END` stand for inclusive UTC dates in `YYYY-MM-DD` form.

```text
(microservice OR microservices OR micro-service OR micro-services) in:readme forks:>1 stars:>1 is:public created:START..END
```

We started each year with windows of up to 90 days and split a window into shorter ranges when it reached 1,000 results or GitHub returned incomplete or inconsistent results. Together the final windows cover every day from January 1, 2015 through September 25, 2026.

For repositories created on July 4, 2025, GitHub counted 14 results but returned 13 distinct repository IDs. We tried sorting by stars, forks and update time in both directions. We also repeated that day’s query with `size:0..9838` and `size:>9838` to check both size ranges. Only 13 IDs could be recovered. The collected count includes those 13.

## Source

The cohort counts come from the final study report, *Microservice repositories and language trends, 2015–2026 YTD*, prepared November 21, 2026. The annual counts on page 1 and the seven language groups on page 3 agree with the overall totals on page 2 and the annual rankings on page 4. The September cutoff is the last creation date covered by the study.
