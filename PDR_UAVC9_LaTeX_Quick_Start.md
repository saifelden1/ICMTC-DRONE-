# UAVC-9 PDR LaTeX Quick Start

## Files
- `PDR_UAVC9_Embedded_Hardware_Template.tex` — Main report template.

## 1) Install LaTeX
Choose one:
- **Windows (recommended):** MiKTeX (https://miktex.org)
- **Cross-platform:** TeX Live (https://www.tug.org/texlive/)

## 2) Compile PDF
From this workspace folder:

```powershell
pdflatex -interaction=nonstopmode PDR_UAVC9_Embedded_Hardware_Template.tex
pdflatex -interaction=nonstopmode PDR_UAVC9_Embedded_Hardware_Template.tex
```

Run twice so the table of contents and references are updated.

## 3) Fill placeholders
Search for:
- `[Fill:` for general placeholders
- `Mechanical/airframe design content placeholder` for non-embedded sections

## 4) Keep within competition limits
- Body: **max 15 pages**
- Schematics/tables support: **max 3 pages**

Tips:
- Move detailed tables/extra drawings to appendices.
- Keep each section concise and evidence-based.
- Explicitly state mission elements you are **not** including (e.g., airdrop).

## 5) Suggested workflow
1. Fill title page and team organization first.
2. Complete requirements and concept selection.
3. Add embedded-system architecture + data flow figure.
4. Fill budgets, safety matrix, and test plan.
5. Do a final page-count and trim before submission.
