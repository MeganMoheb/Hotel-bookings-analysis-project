# Hotel Bookings – Business Questions Project

This folder contains the cleaned, organized version of the team business-questions work for the `hotel_bookings.csv` dataset.

## Dataset
- `data/hotel_bookings.csv` (raw, 119,390 rows)
- `data/hotel_bookings_clean.csv` (cleaned, ~87,228 rows)

## Cleaning rules (applied consistently)
- Drop duplicate rows
- Fill missing: `children=0`, `country="Unknown"`, `agent=0`, `company=0`
- Cast: `children/agent/company` to int, `reservation_status_date` to datetime
- Remove invalid ADR: keep `0 <= adr < 1000`
- Remove zero-guest bookings: `adults + children + babies > 0`

## Structure
- `questions/` — one script per question (`q01_...py` to `q17_...py`) + shared `data_prep.py`
- `charts/` — generated chart images (`q01...q17`) plus the original notebook charts (`existing_*.png/svg`)
- `notebooks/project.ipynb` — original notebook (team's existing work; contains Q15-Q17 analysis + visuals)
- `_sources/` — original files as received (rar/zip extracts) for traceability
- `notebooks/` — original notebook

## Questions covered (current)

| # | Question | Script | Chart |
|---|---|---|---|
| Q1 | What is the cancellation rate by hotel type? | `questions/q01_cancellation_by_hotel.py` | `charts/q01_cancellation_by_hotel.png` |
| Q2 | How does lead time affect cancellation rate? | `questions/q02_lead_time_cancellation.py` | `charts/q02_lead_time_cancellation.png` |
| Q3 | What is the cancellation rate by deposit type? | `questions/q03_deposit_type_cancellation.py` | `charts/q03_deposit_type_cancellation.png` |
| Q4 | Which market segment and distribution channel have the highest cancellation rate? | `questions/q04_market_segment_channel_cancellation.py` | `charts/q04_market_segment_channel_cancellation.png` |
| Q5 | Are customers who canceled before more likely to cancel again? | `questions/q05_previous_cancellations.py` | `charts/q05_previous_cancellations.png` |
| Q6 | What is the ADR for each hotel and how does it change by month? | `questions/q06_adr_by_hotel_and_month.py` | `charts/q06_adr_by_hotel.png`, `charts/q06_adr_monthly_trend.png` |
| Q7 | How does total realized revenue change by month and by year? | `questions/q07_revenue_month_year.py` | `charts/q07_revenue_month_year.png` |
| Q8 | Which reserved room type has the highest ADR? | `questions/q08_adr_by_room_type.py` | `charts/q08_adr_by_room_type.png` |
| Q9 | How much revenue is lost because of cancellations? | `questions/q09_lost_revenue_cancellations.py` | `charts/q09_lost_revenue.png` |
| Q10 | Which market segment generates the highest revenue and which has the highest ADR? | `questions/q10_revenue_adr_by_market_segment.py` | `charts/q10_revenue_adr_by_market_segment.png` |
| Q11 | Which months are peak and low season for each hotel? | `questions/q11_seasonality.py` | `charts/q11_seasonality.png` |
| Q12 | What is the overall booking trend year over year? | `questions/q12_yearly_trend.py` | `charts/q12_yearly_trend.png` |
| Q13 | Which weeks and days of the month are busiest for arrivals? | `questions/q13_busiest_arrival_periods.py` | `charts/q13_busiest_arrival_periods.png` |
| Q14 | Which 10 countries book the most, and which of them bring the highest value? | `questions/q14_top_countries.py` | `charts/q14_top_countries.png` + `charts/q14_top_countries_map.png` |
| Q15 | What is the average length of stay per hotel and customer type? | `questions/q15_avg_length_of_stay.py` | `charts/q15_avg_length_of_stay.png` |
| Q16 | What is the share of family bookings, and which hotel attracts them more? | `questions/q16_family_share.py` | `charts/q16_family_share.png` |
| Q17 | Repeated vs new guests — cancellations and value. | `questions/q17_repeated_vs_new_guests.py` | `charts/q17_repeated_vs_new_guests.png` |
| Q18 | What % of bookings got a different room than reserved, and does it affect cancellation? | `questions/q18_room_change_vs_cancellation.py` | `charts/q18_room_change_vs_cancellation.png` |
| Q19 | How do special requests and booking changes relate to cancellation and ADR? | `questions/q19_special_requests_booking_changes.py` | `charts/q19_special_requests_booking_changes.png` |
| Q20 | Which agents/companies have the highest cancellation rates (min volume threshold)? | `questions/q20_agent_company_cancellation.py` | `charts/q20_agent_company_cancellation.png` |

> Q1-Q6 were extracted from `Hotel_Booking.rar` / `Hotel_Booking (2).rar` and normalized.
> Q7-Q14 were extracted from `Hotel_Questions_7_to_10.zip` and `11-14 (1).zip` and normalized.
> Q15-Q20 were extracted from `hotel_analysis.ipynb` (last 3 questions) and `notebooks/project.ipynb` (existing team work).

## How to run
From the project folder:

```bash
cd /home/shadowcipher/Downloads/bussiness/questions
python3 q01_cancellation_by_hotel.py   # or any qXX_*.py
```

Each script loads/cleans the raw CSV via `data_prep.py` and writes its chart(s) to `charts/`.

## Notes / duplicates handled
- `Hotel_Booking.rar` and `Hotel_Booking (2).rar` contained the same Q1-Q6 work (Q1-Q3 overlap; rar2 also included Q1). Kept as one normalized Q1-Q6 set.
- `Hotel_Questions_7_to_10.zip` and `11-14 (1).zip` used slightly different styles; both normalized to the same data prep and naming.
- Q15-Q20 were extracted from `hotel_analysis.ipynb` (last 3 questions) and `notebooks/project.ipynb` (existing team work).
- `question_1.py` in one archive was empty/corrupt in extraction; a valid Q1 version was recovered from the other archive.

## Part 2 – Cancellation Prediction with Machine Learning (KNIME)

**Goal:** predict whether a booking will be canceled (`is_canceled`: 1 = canceled, 0 = kept) and decide which model works better: a Decision Tree or a Random Forest.

![KNIME ML workflow](04_KNIME/Screenshots/ML_workflow.png)

### Workflow steps
1. **CSV Reader** loads the cleaned bookings table (86,622 rows).
2. **Column Filter** removes columns that leak the answer or add noise:
   - `reservation_status`, `reservation_status_date`, `estimated_revenue` (leakage)
   - `country`, `country_name`, `agent`, `company` (too many categories)
   - `booking_date`, `arrival_date`, `arrival_date_month` (raw or duplicate dates)
   - `adr_outlier`, `lead_time_outlier`, `nights_outlier` (helper flags)
3. **Number to String** converts `is_canceled` to a categorical target.
4. **Table Partitioner** splits the data 70% train (60,635 rows) / 30% test (25,987 rows), stratified on `is_canceled`, seed 42.
5. **Decision Tree Learner / Predictor** (Gini index, MDL pruning).
6. **Random Forest Learner / Predictor** (100 trees).
7. **Scorer** evaluates each model on the same test set.

### Results (class 1 = canceled)

| Metric | Decision Tree | Random Forest |
|---|---|---|
| Accuracy | 0.803 | **0.819** |
| Cohen's kappa | 0.469 | **0.517** |
| Precision | 0.688 | **0.719** |
| Recall | 0.527 | **0.568** |
| F1 score | 0.597 | **0.635** |

The Random Forest caught 301 more real cancellations and raised 121 fewer false alarms, so it is the recommended model. The Decision Tree is kept as a simpler baseline that is easier to explain.

### Files
- `04_KNIME/Hotel_ML.knwf` – the ML workflow (open in KNIME via *File → Import KNIME Workflow*)
- `04_KNIME/Hotel_Booking_Analysis.knwf` – the descriptive analysis / ETL workflow
- `05_Results/Hotel_ML_Results_Export.xlsx` – metrics, confusion matrices, and predictions
- `05_Results/Why Random Forest Is the Better Model – Hotel Cancellation Prediction.pdf` – full comparison

### Limitations
Both models still miss many cancellations (the Random Forest misses about 43%). The numbers come from a single train/test split and were not checked with cross-validation.
