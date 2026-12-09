<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/meridian/hero-light.svg" />
  <img src="assets/meridian/hero-dark.svg" width="100%" alt="Omar Rezk: Data Analyst and BI Developer. I turn raw operational data into models, dashboards and decision tools people can trust." />
</picture>

<p align="center">
  <a href="https://omarrez2.github.io/meridian-intelligence/"><strong>Meridian (live)</strong></a> ·
  <a href="https://omarrez2.github.io/"><strong>Portfolio</strong></a> ·
  <a href="https://www.linkedin.com/in/omar-rezk-70868b211/">LinkedIn</a> ·
  <a href="https://www.kaggle.com/omarrezk">Kaggle</a> ·
  <a href="https://omarrez2.github.io/documents/Omar-Mahmoud-Sophy-Rezk-CV.pdf">CV</a> ·
  <a href="mailto:orezk337@gmail.com">Email</a>
</p>

I'm a **Data Analyst and BI Developer in Cairo**. I take messy operational data (sales, finance, operations, marketing), model it in **SQL Server** and **Power BI**, and check every figure against its source. Then I present the result in a way a decision-maker can act on. Lately I have been building analytics *products*: interactive tools that explain their own assumptions.

- **Now:** Marketing Data Analyst at Al Farouk Educational Services, and Data Analysis Instructor at eYouth.
- **Graduation project:** led the six-person DEPI team behind Wide World Importers | Supply Chain Analytics.
- **Learning next:** dbt, a cloud warehouse, and orchestration, to grow from analyst toward analytics engineering.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/meridian/divider-light.svg" />
  <img src="assets/meridian/divider-dark.svg" width="100%" alt="" />
</picture>

## Flagship: Wide World Importers | Supply Chain Analytics

**DEPI Graduation Project · Team Lead**

I led the six-person team, built a Python cleaning workflow for the source CSVs, and integrated the team's SQL Server warehouse with the Power BI report. The warehouse follows a **Medallion Architecture** (Bronze → Silver → Gold). We validated **71 DAX measures across three filter contexts** in the eight-page report.

**What we found.** The warehouse picked **96.13%** of ordered units, yet **360,276 units** went unpicked. Ranking the gaps by units gives the warehouse a different priority list from ranking them by order value.

[Project repository](https://github.com/OmarRez2/wide-world-importers-supply-chain-analytics) · [Portfolio case study](https://omarrez2.github.io/projects/meridian-supply-chain-intelligence) · [Meridian live demo](https://omarrez2.github.io/meridian-intelligence/)

### Meridian: the interactive web demo

<a href="https://omarrez2.github.io/meridian-intelligence/">
<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/meridian/meridian-light.svg" />
  <img src="assets/meridian/meridian-dark.svg" width="100%" alt="Meridian, WWI Supply Chain Intelligence: a bilingual analytics experience with an Analytics Lab and a Decision Simulator, built on 41 months of reconciled records." />
</picture>
</a>

**From report to web.** I built Meridian to let visitors explore 41 months of the same sample data in a browser. The site checks its totals against the team's SQL benchmarks and lets visitors compare trends and test decisions:

- **Analytics Lab.** Every statement is labelled *finding*, *calculation*, *hypothesis* or *recommendation*, and recomputed from the data at render time.
- **Decision Simulator.** Price, volume, supplier-shock and stock-cover scenarios. Each one shows a profit bridge whose steps add up exactly, a break-even point, sensitivity, and an A/B comparison. Results are presented as scenario arithmetic, not forecasts.
- **Built for real use.** English and Arabic (RTL), light and dark themes, keyboard support, zero axe-core violations, 81 automated data tests, and performance budgets.

[Live site](https://omarrez2.github.io/meridian-intelligence/) · [Decision Simulator](https://omarrez2.github.io/meridian-intelligence/#/simulator) · [Presentation Mode](https://omarrez2.github.io/meridian-intelligence/#/present) · [Source](https://github.com/OmarRez2/meridian-intelligence)<br />
<sub>TypeScript · Three.js/GLSL · D3 · Python · SQL Server · Power BI · GitHub Actions</sub>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/meridian/pipeline-light.svg" />
  <img src="assets/meridian/pipeline-dark.svg" width="100%" alt="How I work: sources, clean and stage, model, validate, decide. Every number traceable from source to decision." />
</picture>

## BI case studies

<table>
<tr>
<td width="50%" valign="top">
<a href="https://omarrez2.github.io/projects/uber-trips-analytics/"><picture><source media="(prefers-color-scheme: light)" srcset="assets/meridian/case-uber-light.svg" /><img src="assets/meridian/case-uber-dark.svg" width="100%" alt="Uber Trips Analytics: 103,728 trip records across five Power BI pages." /></picture></a>
<b>Uber Trips Analytics</b>: demand, booking value, vehicle and location patterns, with a reusable SQL Server model.<br />
<a href="https://omarrez2.github.io/projects/uber-trips-analytics/">Case study</a> · <a href="https://github.com/OmarRez2/Uber">Code</a>
</td>
<td width="50%" valign="top">
<a href="https://omarrez2.github.io/projects/finsight-finance-analysis/"><picture><source media="(prefers-color-scheme: light)" srcset="assets/meridian/case-finsight-light.svg" /><img src="assets/meridian/case-finsight-dark.svg" width="100%" alt="FinSight: a three-page Power BI report and an audited Python notebook." /></picture></a>
<b>FinSight</b>: transactions, customer segments and payment status. The Python notebook audits the data and documents how its figures differ from the report's.<br />
<a href="https://omarrez2.github.io/projects/finsight-finance-analysis/">Case study</a> · <a href="https://github.com/OmarRez2/Power-BI-Finance-Analysis">Code</a>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="https://omarrez2.github.io/projects/sales-intelligence-hub/"><picture><source media="(prefers-color-scheme: light)" srcset="assets/meridian/case-sales-light.svg" /><img src="assets/meridian/case-sales-dark.svg" width="100%" alt="Sales Intelligence Hub: a four-page executive Power BI experience." /></picture></a>
<b>Sales Intelligence Hub</b>: sales, profitability, customers and regions, built with Python, SQL, Excel and Power BI.<br />
<a href="https://omarrez2.github.io/projects/sales-intelligence-hub/">Case study</a> · <a href="https://github.com/OmarRez2/Sales-Intelligence-Hub">Code</a>
</td>
<td width="50%" valign="top">
<a href="https://omarrez2.github.io/projects/bank-loan-analysis/"><picture><source media="(prefers-color-scheme: light)" srcset="assets/meridian/case-bank-loan-light.svg" /><img src="assets/meridian/case-bank-loan-dark.svg" width="100%" alt="Bank Loan Portfolio: 38,576 loan records across three Power BI pages." /></picture></a>
<b>Bank Loan Portfolio</b>: applications, funding, repayments and loan quality, backed by T-SQL KPI and period-comparison queries.<br />
<a href="https://omarrez2.github.io/projects/bank-loan-analysis/">Case study</a> · <a href="https://github.com/OmarRez2/Bank-Loan">Code</a>
</td>
</tr>
</table>

Also: **[Pizza Sales Performance](https://omarrez2.github.io/projects/pizza-sales-performance/)** covers 48,620 transaction lines in Power BI and SQL ([code](https://github.com/OmarRez2/Pizza-Sales-Project)). Dashboard figures describe each project's dataset, not claimed business impact.

## Skills, with the evidence

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/meridian/skills-light.svg" />
  <img src="assets/meridian/skills-dark.svg" width="100%" alt="Skills with evidence. Strong: Power BI, DAX and Power Query; SQL Server and T-SQL; Excel. Proficient: Python and pandas; data modelling and quality. Working: TypeScript web data apps; testing and delivery. Learning next: dbt, cloud warehouse, orchestration." />
</picture>

<details>
<summary><b>Text version</b></summary>

| Skill | Level | Where it shows |
|---|---|---|
| Power BI · DAX · Power Query | Strong | Five BI case studies (PBIX and PBIP); 13-table semantic model in the team project |
| SQL Server · T-SQL | Strong | KPI and analysis queries in five projects; data models; source reconciliation |
| Excel | Strong | Cleaning, validation and reporting workbooks in three projects |
| Python · pandas | Proficient | Analysis notebooks; audited cleaning pipeline; dataset build script |
| Data modelling & quality | Proficient | Star schemas; benchmark reconciliation; validation rules |
| TypeScript · web data apps | Working | Meridian and portfolio site, built with AI pair-programming |
| Testing & delivery | Working | Data tests, Playwright, axe-core and GitHub Actions in Meridian |
| dbt · cloud warehouse · orchestration | Learning next | Not yet demonstrated |

</details>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/meridian/activity-light.svg" />
  <img src="assets/meridian/activity-dark.svg" width="100%" alt="Contribution skyline: public contributions per week over the last 12 months (snapshot)." />
</picture>

## Experience

**Marketing Data Analyst · [Al Farouk Educational Services](https://www.linkedin.com/company/al-faroukedu/)** · September 2026–present
Analyse course-launch campaigns, track CTR and related KPIs, prepare marketing data, and use statistical analysis to give the marketing team recommendations.

**Data Analysis Instructor · eYouth** · April 2026–present
Teach data cleaning, exploratory analysis, SQL, Power BI, KPI reporting and dashboard development.

<details>
<summary><b>Earlier experience and education</b></summary>

- **Programming Instructor · Almentor** · October 2023–August 2025: Python, data science and AI fundamentals through the DECI Initiative.
- **AI Model Trainer · Alignerr and Outlier** · 2023–2026: evaluating accuracy, reasoning and instruction following; structured quality feedback.
- **B.Sc. in Computers and Artificial Intelligence** · Benha University.
- **DEPI Graduation Project:** Professional Data Analyst track, as team lead. [Certificates](https://omarrez2.github.io/certificates/)

</details>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/meridian/footer-light.svg" />
  <img src="assets/meridian/footer-dark.svg" width="100%" alt="Good questions deserve clear answers. Open to Data Analyst and BI Developer conversations." />
</picture>

<sub>Profile art is generated by <code>scripts/generate-meridian-profile.mjs</code>: self-contained SVGs with dark and light variants, whose motion stops under reduced-motion settings.</sub>
