# Microservices on GitHub

We built a dataset of **2,272 microservice repositories** by classifying **33,410 public GitHub repositories** created between January 1, 2015, and September 25, 2026.
Researchers and developers can filter the dataset by year or language and start studying the code without having to screen thousands of projects themselves.

**[Browse the 2,272 repositories](data/repositories.csv)** · [Explore the yearly counts](data/cohorts.csv) · [Read the data guide](data/README.md)

## How we built the collection

We searched public GitHub repositories with at least two stars and two forks. We looked for four spellings of “microservice” in the README. This was the first search window.

```text
(microservice OR microservices OR micro-service OR micro-services) in:readme forks:>1 stars:>1 is:public created:2015-01-01..2015-03-31
```

We varied the `created:START..END` dates to cover January 1, 2015 through September 25, 2026 UTC. We collected metadata for **33,418 distinct repositories** and used the available README files and directory trees to study how each project described and organized its services.

Two reviewers independently classified the same sample. A third reviewer resolved disagreements. We excluded projects whose main purpose was teaching. Platforms, frameworks, research prototypes and infrastructure systems qualified when they implemented a microservice architecture.

We used the reviewers’ decisions to refine our classification prompt, then ran it with **Gemini 3.5 Flash-Lite** on all 33,410 eligible repositories. The model classified **2,272 of them (6.8%)** as microservice systems.

## Which languages lead?

**Java accounts for about one in four repositories** in the collection. Its 579 repositories put it well ahead of TypeScript (389) and Python (325). The order changes when we group projects by the year they were created.

![Pie chart of the 2,272 repositories. Java accounts for 25.5%, TypeScript 17.1%, Python 14.3%, JavaScript 12.3%, Go 11.2%, C# 8.3% and Other 11.3%.](figures/languages.svg)

Each repository counts once, under the primary language GitHub recorded when we collected it. A project with Java services and a TypeScript interface still gets one label. **Other** includes Rust, HTML, Jupyter Notebook, Kotlin, all remaining languages and 13 repositories without a recorded language.

## What changed in 2025?

Java led every year from 2015 through 2024. The 2025 group had 16 more Java repositories than the 2024 group, yet **Java slipped from first to third**.

The total doubled from 230 to 460. Java went from 64 to 80, while TypeScript went from 46 to 120 and Python from 33 to 98. Together, TypeScript and Python account for **139 of the 230 additional repositories**.

![Stacked columns split each creation year by primary language. The count doubles from 230 in 2024 to 460 in 2025. The partial 2026 column contains 317 repositories.](figures/by-year.svg)

By September 25, 2026, just four repositories separated TypeScript and Python, **80 to 76**. Together they accounted for nearly half of the 317 repositories created since January 1.

<details>
<summary>Compare language shares across years</summary>

Java’s share fell from 27.8% in 2024 to 17.4% in 2025 as the total doubled. Giving every year the same height makes that shift easier to see.

![Every column sums to 100% of that year's microservice repositories. Java's share decreases from 27.8% in 2024 to 17.4% in 2025, while the combined TypeScript and Python share rises from 34.3% to 47.4%.](figures/shares-by-year.svg)

</details>

## Explore the data

The [yearly table](data/cohorts.csv) gives the exact counts behind the charts. To reproduce the figures, run the following command from the project root with Python 3.9 or later. It uses only the standard library.

```sh
python scripts/figures.py
```

The [data guide](data/README.md) explains the fields, how we count languages and how to compare years.
