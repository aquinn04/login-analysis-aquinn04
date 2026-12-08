# FACTS — computed by bot.py

_Generated 2026-12-08 by `python3 bot.py`. Do not hand-edit; re-run the bot._

Config: INACTIVE_DAYS=30, TRAVEL_MIN_MILES=100, TRAVEL_DRIVE_MPH=65, TRAVEL_FLIGHT_MPH=500, TRAVEL_FLIGHT_OVERHEAD_H=3, holidays=4

Rule: NULL is not zero. Where a join or lookup leaves a field with no value, it stays NULL and is excluded from that calculation — it is never treated as 0.

## Part 1 — Data overview

- **Total login attempts in the data set:** 1,292,180
- **Successful:** 1,035,745 (80.15%)
- **Failed:** 256,435
- **Percentage of all logins that failed:** 19.85%
- **Average login attempts per employee per active day:** 19.68 (1,290,903 employee attempts over 65,604 employee-days with at least one attempt; non-employee usernames such as `Admin` excluded)
- **Date range:** 2022-05-01 to 2022-11-30 (214 distinct days)
- **Distinct usernames in log:** 472
- **Distinct IP addresses:** 838
- **Countries:** 44

- **Employees on file:** 1,474
- **Currently employed (StartDate present, EndDate blank):** 466
- **Terminated (EndDate present):** 1,005
- **Unknown status (no StartDate and no EndDate — not counted as employed):** 3 (NNemrow20, ALewis1, DLunt07)
- **Employees with EndDate before StartDate:** 4 (CMiquelet93, RFibbings28, BNatalie80, EGlossop59)

### Attempts by country


| Country             |   Attempts |   Successes |
|:--------------------|-----------:|------------:|
| United States       |    1282459 |     1035745 |
| North Korea         |       8444 |           0 |
| China               |        220 |           0 |
| Canada              |        168 |           0 |
| Germany             |        159 |           0 |
| United Kingdom      |         96 |           0 |
| Taiwan              |         63 |           0 |
| Australia           |         56 |           0 |
| Hong Kong S.A.R.    |         55 |           0 |
| South Korea         |         51 |           0 |
| Netherlands         |         42 |           0 |
| Italy               |         40 |           0 |
| India               |         39 |           0 |
| Japan               |         32 |           0 |
| Belgium             |         31 |           0 |
| Colombia            |         21 |           0 |
| Switzerland         |         20 |           0 |
| Israel              |         18 |           0 |
| Mexico              |         17 |           0 |
| Spain               |         16 |           0 |
| Turkey              |         13 |           0 |
| Thailand            |         13 |           0 |
| Sweden              |         10 |           0 |
| New Zealand         |          9 |           0 |
| France              |          9 |           0 |
| Austria             |          8 |           0 |
| Russia              |          6 |           0 |
| Finland             |          6 |           0 |
| Trinidad and Tobago |          5 |           0 |
| Norway              |          5 |           0 |
| Malaysia            |          5 |           0 |
| Kenya               |          5 |           0 |
| Greece              |          5 |           0 |
| Brazil              |          5 |           0 |
| Bahamas             |          4 |           0 |
| Czechia             |          4 |           0 |
| Guatemala           |          4 |           0 |
| Uruguay             |          4 |           0 |
| Costa Rica          |          4 |           0 |
| Ireland             |          4 |           0 |
| Chile               |          2 |           0 |
| Denmark             |          1 |           0 |
| Philippines         |          1 |           0 |
| Vietnam             |          1 |           0 |


## Part 2 — Logins by day of week


| DayOfWeek   |   Attempts |   Successes |   Failures |   FailureRate |   DaysInPeriod |   AvgAttemptsPerDay |
|:------------|-----------:|------------:|-----------:|--------------:|---------------:|--------------------:|
| Monday      |     235521 |      183300 |      52221 |        0.2217 |             31 |              7597.5 |
| Tuesday     |     252117 |      203708 |      48409 |        0.192  |             31 |              8132.8 |
| Wednesday   |     249695 |      201196 |      48499 |        0.1942 |             31 |              8054.7 |
| Thursday    |     232287 |      187297 |      44990 |        0.1937 |             30 |              7742.9 |
| Friday      |     240374 |      193903 |      46471 |        0.1933 |             30 |              8012.5 |
| Saturday    |      59952 |       48427 |      11525 |        0.1922 |             30 |              1998.4 |
| Sunday      |      22234 |       17914 |       4320 |        0.1943 |             31 |               717.2 |

![Login attempts by day of week](output/logins_by_day_of_week.png)

## Part 3 — Failure rates and access exceptions


### Employee logins (employee_data.csv joined to login_log)

- **employee_logins.csv row count:** 1,474
- **Employees with at least one login attempt:** 471
- **Employees with no login attempts in the log (0 successful, 0 failed):** 1,003
- **Check: total attempts in file vs. employee attempts in log:** 1,290,903 vs. 1,290,903

| UserName       | EmployeeName       |   SuccessfulLogins |   FailedLogins |
|:---------------|:-------------------|-------------------:|---------------:|
| CGonnin6       | Cullie Gonnin      |              10491 |           1074 |
| NLax62         | Nadeen Lax         |               9301 |            985 |
| GWhitelock12   | Gil Whitelock      |               8996 |           2402 |
| SBenito53      | Son Benito         |               8481 |           2235 |
| GEmons23       | Garrek Emons       |               8469 |           3173 |
| BFateley41     | Baxie Fateley      |               8291 |            529 |
| BMacLleese55   | Babbette MacLleese |               8159 |           2716 |
| GWenban49      | Georgetta Wenban   |               7829 |           1351 |
| IAbberley18    | Ilyssa Abberley    |               7796 |           1163 |
| MPhillpot35    | Meagan Phillpot    |               7528 |            781 |
| CGeri66        | Charmian Geri      |               7420 |           1568 |
| SCraigmyle23   | Shelley Craigmyle  |               6853 |           1972 |
| JBachman67     | Jaymee Bachman     |               6745 |            495 |
| AWaszkiewicz14 | Amata Waszkiewicz  |               6412 |           1292 |
| AFysh87        | Anneliese Fysh     |               6165 |            559 |

Full list: `employee_logins.csv`

### Username failure-rate ranking — top 15 (every username in the log)

Failure rate = failed attempts ÷ total attempts, for each username that appears at least once in the log, whether or not it matches an employee. Sorted highest first.
- **Usernames ranked:** 472
- **Of which not in employee_data.csv:** 1
- **Overall failure rate:** 19.85%
- **Median username failure rate:** 18.69%

|   Rank | UserName      |   TotalAttempts |   FailedAttempts | FailureRate   | IsEmployee   |
|-------:|:--------------|----------------:|-----------------:|:--------------|:-------------|
|      1 | Admin         |            1277 |             1277 | 100.00%       | False        |
|      2 | EJeanneau51   |           10526 |             8630 | 81.99%        | True         |
|      3 | ABragger43    |            2504 |             1429 | 57.07%        | True         |
|      4 | LEvennett22   |            1473 |              786 | 53.36%        | True         |
|      5 | MVedeniktov67 |            2569 |             1218 | 47.41%        | True         |
|      6 | GDunstone64   |            2580 |             1215 | 47.09%        | True         |
|      7 | MCowdray63    |            1239 |              570 | 46.00%        | True         |
|      8 | EMaclaine19   |            2235 |             1008 | 45.10%        | True         |
|      9 | SSpeariett40  |            1320 |              580 | 43.94%        | True         |
|     10 | EDoveston85   |            4220 |             1748 | 41.42%        | True         |
|     11 | JGuerra86     |            2266 |              928 | 40.95%        | True         |
|     12 | WDeller12     |            1643 |              654 | 39.81%        | True         |
|     13 | ZGirodias96   |            2090 |              816 | 39.04%        | True         |
|     14 | LMaylor89     |            1356 |              510 | 37.61%        | True         |
|     15 | MForrestor62  |            1161 |              427 | 36.78%        | True         |

Full list: `output/failure_rate_by_user.csv`

![Top 15 usernames by failure rate — outliers highlighted](output/failure_rate_top15.png)

- **Outlier rule (highlighted in chart):** failure rate above Q3 + 3×IQR of all 472 usernames = 80.54%
- **Usernames above the outlier line:** Admin (100.00%, not an employee), EJeanneau51 (81.99%)

### Post-termination logins

A post-termination login is any attempt dated **after** the employee's EndDate (the termination day itself is not counted). Employees with a blank EndDate are never included — NULL is not a termination date.
- **Terminated employees with post-termination attempts:** 5
- **...of whom logged in successfully:** 5
- **Total post-termination attempts:** 4,595
- **...successful:** 3,413
- **...failed:** 1,182
- **Attempts on the termination day itself (not counted above):** 88

| UserName      | EmployeeName       | StartDate   | EndDate    |   DaysEmployed | FirstLoginAfter   | LastLoginAfter   |   DaysAccessContinued |   ActiveDaysAfter |   SuccessfulLogins |   FailedLogins |   TotalAttempts |
|:--------------|:-------------------|:------------|:-----------|---------------:|:------------------|:-----------------|----------------------:|------------------:|-------------------:|---------------:|----------------:|
| KMathwen54    | Kameko Mathwen     | 2013-09-13  | 2013-09-14 |              1 | 2022-05-02        | 2022-11-30       |                  3364 |               137 |               2289 |            966 |            3255 |
| DOlech99      | Dennie Olech       | 2018-12-11  | 2022-09-28 |           1387 | 2022-09-29        | 2022-11-30       |                    63 |                40 |                409 |             31 |             440 |
| BAldington1   | Bancroft Aldington | 2012-07-10  | 2022-10-04 |           3738 | 2022-10-05        | 2022-11-29       |                    56 |                37 |                379 |             79 |             458 |
| HMacMenamin51 | Hugues MacMenamin  | 2011-12-29  | 2022-11-18 |           3977 | 2022-11-21        | 2022-11-30       |                    12 |                 7 |                239 |             80 |             319 |
| RGiannoni72   | Richard Giannoni   | 2017-12-29  | 2022-11-22 |           1789 | 2022-11-23        | 2022-11-30       |                     8 |                 5 |                 97 |             26 |             123 |

Columns: *DaysEmployed* = EndDate − StartDate; *DaysAccessContinued* = last post-termination attempt − EndDate; *ActiveDaysAfter* = distinct dates with an attempt after termination. Saved as `output/post_termination_logins.csv`.

### Inactive accounts (30+ days without a successful login, not terminated)

An inactive account belongs to a current employee (StartDate present, EndDate blank) whose most recent **successful** login is 30 or more days before the last day of the log. Failed attempts do not count as activity. An employee with no successful login at all has a NULL last-login date — they are listed separately, not treated as 0 days.
- **Measured as of:** 2022-11-30 (last day of log)
- **Current employees checked:** 466
- **Inactive accounts (30+ days):** 2
- **Current employees with no successful login in the log period:** 0

| UserName    | EmployeeName   | StartDate   | LastSuccessfulLogin   |   DaysSinceLastSuccess | LastAttempt   |   AttemptsSinceLastSuccess |   FailedSinceLastSuccess |   TotalSuccessful |   TotalFailed |
|:------------|:---------------|:------------|:----------------------|-----------------------:|:--------------|---------------------------:|-------------------------:|------------------:|--------------:|
| AFilon70    | Audre Filon    | 2016-08-01  | 2022-08-16            |                    106 | 2022-08-16    |                          0 |                        0 |               674 |           343 |
| EJeanneau51 | Evyn Jeanneau  | 2010-11-01  | 2022-10-17            |                     44 | 2022-10-17    |                          0 |                        0 |              1896 |          8630 |

Columns: *DaysSinceLastSuccess* = as-of date − LastSuccessfulLogin; *AttemptsSinceLastSuccess* / *FailedSinceLastSuccess* = attempts dated after the last success. Saved as `output/inactive_accounts.csv` (never-logged-in list: `output/active_never_logged_in.csv`).

### Non-employee logins (username not in employee_data.csv)

A non-employee login is any attempt whose UserName has no match in employee_data.csv (the left join leaves its employee fields NULL). Matching is exact, as stored.
- **Distinct non-employee usernames:** 1
- **Attempts by non-employee usernames:** 1,277
- **...successful:** 0

| UserName   |   TotalAttempts |   SuccessfulLogins |   FailedLogins | FirstSeen   | LastSeen   |   ActiveDays |   AvgAttemptsPerActiveDay |   DistinctIPs |   SharedIPsWithEmployees |   Countries |   USAttempts | EarliestTime   | LatestTime   |
|:-----------|----------------:|-------------------:|---------------:|:------------|:-----------|-------------:|--------------------------:|--------------:|-------------------------:|------------:|-------------:|:---------------|:-------------|
| Admin      |            1277 |                  0 |           1277 | 2022-05-01  | 2022-11-30 |          191 |                      6.69 |           330 |                        0 |          42 |            0 | 05:51:07       | 23:39:57     |

Columns: *ActiveDays* = distinct dates with an attempt; *SharedIPsWithEmployees* = IP addresses this username used that any employee also used; *USAttempts* = attempts geolocated to the United States.

#### Non-employee attempts by country


| Country             |   Attempts |   DistinctIPs | ShareOfAttempts   |
|:--------------------|-----------:|--------------:|:------------------|
| China               |        220 |            59 | 17.23%            |
| Canada              |        168 |            43 | 13.16%            |
| Germany             |        159 |            39 | 12.45%            |
| United Kingdom      |         96 |            23 | 7.52%             |
| Taiwan              |         63 |            17 | 4.93%             |
| Australia           |         56 |            14 | 4.39%             |
| Hong Kong S.A.R.    |         55 |            13 | 4.31%             |
| South Korea         |         51 |            12 | 3.99%             |
| Netherlands         |         42 |            11 | 3.29%             |
| Italy               |         40 |            11 | 3.13%             |
| India               |         39 |            11 | 3.05%             |
| Japan               |         32 |             8 | 2.51%             |
| Belgium             |         31 |             7 | 2.43%             |
| Colombia            |         21 |             5 | 1.64%             |
| Switzerland         |         20 |             6 | 1.57%             |
| Israel              |         18 |             4 | 1.41%             |
| Mexico              |         17 |             4 | 1.33%             |
| Spain               |         16 |             6 | 1.25%             |
| Thailand            |         13 |             4 | 1.02%             |
| Turkey              |         13 |             3 | 1.02%             |
| Sweden              |         10 |             4 | 0.78%             |
| France              |          9 |             2 | 0.70%             |
| New Zealand         |          9 |             3 | 0.70%             |
| Austria             |          8 |             1 | 0.63%             |
| Finland             |          6 |             1 | 0.47%             |
| Russia              |          6 |             2 | 0.47%             |
| Brazil              |          5 |             1 | 0.39%             |
| Greece              |          5 |             1 | 0.39%             |
| Kenya               |          5 |             1 | 0.39%             |
| Malaysia            |          5 |             1 | 0.39%             |
| Norway              |          5 |             2 | 0.39%             |
| Trinidad and Tobago |          5 |             1 | 0.39%             |
| Bahamas             |          4 |             1 | 0.31%             |
| Costa Rica          |          4 |             1 | 0.31%             |
| Czechia             |          4 |             1 | 0.31%             |
| Guatemala           |          4 |             1 | 0.31%             |
| Ireland             |          4 |             1 | 0.31%             |
| Uruguay             |          4 |             1 | 0.31%             |
| Chile               |          2 |             1 | 0.16%             |
| Denmark             |          1 |             1 | 0.08%             |
| Philippines         |          1 |             1 | 0.08%             |
| Vietnam             |          1 |             1 | 0.08%             |

Saved as `output/non_employee_logins.csv` and `output/non_employee_logins_by_country.csv`.

### Logins before hire date

- **Attempts dated before the user's StartDate:** 0
- **Distinct users:** 0

## Part 4 — Deleted records (gaps in LogEntry)

- **LogEntry range:** 5,042,020 to 6,334,638
- **Rows expected if no gaps:** 1,292,619
- **Rows present:** 1,292,180
- **Duplicate LogEntry values:** 0
- **Out-of-order LogEntry values:** 0
- **Missing LogEntry numbers (total):** **439**
- **First / last missing number:** 5,212,408 / 5,654,980
Full list, sorted ascending: `missing_log_entries.csv` (one row per missing number, with the log rows immediately before and after it).
- **Number of separate gaps:** 418
- **Gap sizes (IDs missing : count of gaps):** 1: 399, 2: 17, 3: 2

### Gaps by date


| Date       |   Gaps |   IDsMissing | DayOfWeek   |
|:-----------|-------:|-------------:|:------------|
| 2022-05-28 |     34 |           36 | Saturday    |
| 2022-05-30 |      1 |            1 | Monday      |
| 2022-05-31 |     19 |           20 | Tuesday     |
| 2022-06-01 |     53 |           56 | Wednesday   |
| 2022-06-02 |     32 |           32 | Thursday    |
| 2022-06-07 |     31 |           32 | Tuesday     |
| 2022-08-02 |     24 |           24 | Tuesday     |
| 2022-08-03 |     42 |           44 | Wednesday   |
| 2022-08-04 |     58 |           63 | Thursday    |
| 2022-08-05 |     11 |           12 | Friday      |
| 2022-08-06 |     15 |           16 | Saturday    |
| 2022-08-08 |     56 |           58 | Monday      |
| 2022-08-09 |     42 |           45 | Tuesday     |

Every gap with surrounding rows: `output/logentry_gaps.csv`

- **Gap days:** 13
- **Users with at least one attempt on any gap day:** 471
- **Users with an attempt on every gap day:** 1 (ABovaird72)

| UserName   |   ActiveDaysTotal |   AvgAttemptsOtherActiveDays |   GapDaysPresent |   AttemptsOnGapDays |   AvgAttemptsPerGapDayPresent |   GapDayVsNormalRatio |
|:-----------|------------------:|-----------------------------:|-----------------:|--------------------:|------------------------------:|----------------------:|
| ABovaird72 |               143 |                        48.95 |               13 |                 741 |                            57 |                 1.165 |

Per-user activity on gap days vs. other days: `output/user_activity_on_gap_days.csv`

### Whose records are missing?

- **Users active in the log with zero attempts on every gap day:** DSketch54 (active on 60.7% of other days)
- **Missing records per gap day (average):** 33.77
- **Hours of day the missing records fall in:** 11:00–23:59

| UserName   |   AvgAttemptsPerActiveDay |   MissingPerGapDay | UsualHours   |   HourProfileCorrelationWithMissing |
|:-----------|--------------------------:|-------------------:|:-------------|------------------------------------:|
| DSketch54  |                     34.53 |              33.77 | 11:00–23:59  |                               0.979 |

*HourProfileCorrelationWithMissing* compares the share of the user's attempts in each hour of the day with the share of missing records in each hour (1.0 = identical shape).

## Part 5 — Closed-holiday logins

The company is closed on Memorial Day (5/30), Independence Day (7/4), Labor Day (9/5), Thanksgiving (11/24).
**Expectation:** far fewer logins than an ordinary day. **Baseline used:** the mean number of attempts on the same weekday across every other date in the log, with the closed holidays excluded (e.g. Memorial Day vs. the other Mondays). The average Sunday is shown as a closed-day reference. Foreign attempts are split out because no employee ever logged in successfully from outside the United States.

| Holiday          | Date       | DayOfWeek   |   ActualAttempts |   ActualSuccessful |   ActualFailed |   ForeignAttempts |   USAttempts |   UsersWithSuccessfulLogin |   MissingLogEntries |   BaselineAttempts |   BaselineSuccessful |   BaselineDaysAveraged |   PctOfBaseline |   USPctOfBaseline |   SundayReferenceAttempts |   DistinctUsernames |   DistinctIPs |   Countries | TopCountry    |   TopCountryAttempts | MostFailedUser   |   MostFailedUserFailures |   MostFailedUserShareOfFailures |   FailureRatePct | BusiestHour   |   BusiestHourAttempts | FirstAttempt   | LastAttempt   |
|:-----------------|:-----------|:------------|-----------------:|-------------------:|---------------:|------------------:|-------------:|---------------------------:|--------------------:|-------------------:|---------------------:|-----------------------:|----------------:|------------------:|--------------------------:|--------------------:|--------------:|------------:|:--------------|---------------------:|:-----------------|-------------------------:|--------------------------------:|-----------------:|:--------------|----------------------:|:---------------|:--------------|
| Memorial Day     | 2022-05-30 | Monday      |              164 |                134 |             30 |                 0 |          164 |                        102 |                   1 |            8094.82 |              6534    |                     28 |            2.03 |              2.03 |                    717.23 |                 114 |            54 |           1 | United States |                  164 | AFullicks10      |                        2 |                            6.67 |            18.29 | 11:00         |                    21 | 06:27:23       | 23:47:47      |
| Independence Day | 2022-07-04 | Monday      |             8533 |                 75 |           8458 |              8444 |           89 |                         64 |                   0 |            8094.82 |              6534    |                     28 |          105.41 |              1.1  |                    717.23 |                  73 |           144 |           2 | North Korea   |                 8444 | EJeanneau51      |                     8444 |                           99.83 |            99.12 | 05:00         |                  3601 | 04:11:00       | 23:32:07      |
| Labor Day        | 2022-09-05 | Monday      |              169 |                139 |             30 |                 0 |          169 |                        108 |                   0 |            8094.82 |              6534    |                     28 |            2.09 |              2.09 |                    717.23 |                 119 |            54 |           1 | United States |                  169 | MDreng5          |                        2 |                            6.67 |            17.75 | 13:00         |                    21 | 05:53:07       | 23:57:25      |
| Thanksgiving     | 2022-11-24 | Thursday    |              180 |                139 |             41 |                 0 |          180 |                        104 |                   0 |            8003.69 |              6453.72 |                     29 |            2.25 |              2.25 |                    717.23 |                 124 |            60 |           1 | United States |                  180 | SBenito53        |                        3 |                            7.32 |            22.78 | 12:00         |                    22 | 06:55:07       | 23:00:37      |

![Closed-holiday logins vs. same-weekday baseline](output/holiday_logins_vs_baseline.png)

- **Total attempts on the four closed holidays:** 9,046
- **Total expected (sum of baselines):** 32,288.15
- **Total attempts excluding foreign traffic:** 602
- **Holidays below 5% of baseline (US traffic only):** Memorial Day, Independence Day, Labor Day, Thanksgiving
- **Independence Day foreign traffic:** 8,444 attempts (98.96% of the day), 0 successful, from North Korea, 04:11:00–06:31:43, targeting EJeanneau51 (8,444 attempts)
- **Distinct users with a successful login on a closed holiday:** 267
- **Users who logged in on all four closed holidays:** ETupman99, PSpadazzi8, BMacLleese55

| UserName       |   HolidaySuccessfulLogins |   ClosedHolidaysLoggedIn |
|:---------------|--------------------------:|-------------------------:|
| SBenito53      |                         7 |                        2 |
| SCraigmyle23   |                         7 |                        3 |
| ATippett11     |                         6 |                        3 |
| CGonnin6       |                         6 |                        3 |
| ETupman99      |                         6 |                        4 |
| GWhitelock12   |                         6 |                        3 |
| JMace47        |                         5 |                        1 |
| LFitzsimmons94 |                         5 |                        3 |
| MPhillpot35    |                         5 |                        3 |
| PSpadazzi8     |                         5 |                        4 |
| VSoanes14      |                         5 |                        3 |
| AFysh87        |                         4 |                        2 |
| AHodcroft46    |                         4 |                        2 |
| BBlint37       |                         4 |                        3 |
| BMacLleese55   |                         4 |                        4 |


### Breakdown: who, where from, and when

Added because the summary alone shows Independence Day does not match the expectation but not why. These break each closed holiday down by user, by country and by hour.

| Holiday          |   DistinctUsernames |   DistinctIPs |   Countries | TopCountry    |   TopCountryAttempts | MostFailedUser   |   MostFailedUserFailures |   MostFailedUserShareOfFailures |   FailureRatePct | BusiestHour   |   BusiestHourAttempts | FirstAttempt   | LastAttempt   |
|:-----------------|--------------------:|--------------:|------------:|:--------------|---------------------:|:-----------------|-------------------------:|--------------------------------:|-----------------:|:--------------|----------------------:|:---------------|:--------------|
| Memorial Day     |                 114 |            54 |           1 | United States |                  164 | AFullicks10      |                        2 |                            6.67 |            18.29 | 11:00         |                    21 | 06:27:23       | 23:47:47      |
| Independence Day |                  73 |           144 |           2 | North Korea   |                 8444 | EJeanneau51      |                     8444 |                           99.83 |            99.12 | 05:00         |                  3601 | 04:11:00       | 23:32:07      |
| Labor Day        |                 119 |            54 |           1 | United States |                  169 | MDreng5          |                        2 |                            6.67 |            17.75 | 13:00         |                    21 | 05:53:07       | 23:57:25      |
| Thanksgiving     |                 124 |            60 |           1 | United States |                  180 | SBenito53        |                        3 |                            7.32 |            22.78 | 12:00         |                    22 | 06:55:07       | 23:00:37      |


#### Attempts by country on each closed holiday


| Country       |   Memorial Day |   Independence Day |   Labor Day |   Thanksgiving |
|:--------------|---------------:|-------------------:|------------:|---------------:|
| North Korea   |              0 |               8444 |           0 |              0 |
| United States |            164 |                 89 |         169 |            180 |


#### Top 5 usernames by attempts on each closed holiday


| Holiday          | UserName      |   Attempts |   Successful |   Failed |
|:-----------------|:--------------|-----------:|-------------:|---------:|
| Memorial Day     | JMace47       |          6 |            5 |        1 |
| Memorial Day     | AFullicks10   |          4 |            2 |        2 |
| Memorial Day     | JBachman67    |          4 |            4 |        0 |
| Memorial Day     | RLonie25      |          4 |            3 |        1 |
| Memorial Day     | SBenito53     |          4 |            3 |        1 |
| Independence Day | EJeanneau51   |       8445 |            1 |     8444 |
| Independence Day | CBeames92     |          3 |            2 |        1 |
| Independence Day | NLax62        |          3 |            2 |        1 |
| Independence Day | ABruckmann49  |          2 |            1 |        1 |
| Independence Day | AEnbury35     |          2 |            2 |        0 |
| Labor Day        | SBenito53     |          5 |            4 |        1 |
| Labor Day        | DVitet93      |          4 |            2 |        2 |
| Labor Day        | BGheeorghie50 |          3 |            3 |        0 |
| Labor Day        | CGonnin6      |          3 |            3 |        0 |
| Labor Day        | GEmons23      |          3 |            2 |        1 |
| Thanksgiving     | CBelvin7      |          5 |            3 |        2 |
| Thanksgiving     | EDoveston85   |          5 |            3 |        2 |
| Thanksgiving     | GWhitelock12  |          5 |            4 |        1 |
| Thanksgiving     | AAkett29      |          3 |            1 |        2 |
| Thanksgiving     | AHodcroft46   |          3 |            3 |        0 |


#### Attempts by hour of day on each closed holiday


|   Hour |   Memorial Day |   Independence Day |   Labor Day |   Thanksgiving |
|-------:|---------------:|-------------------:|------------:|---------------:|
|      4 |              0 |               2940 |           0 |              0 |
|      5 |              0 |               3601 |           1 |              0 |
|      6 |              3 |               1906 |           8 |              2 |
|      7 |              3 |                  1 |           7 |              5 |
|      8 |              5 |                  5 |          15 |             17 |
|      9 |             15 |                  5 |          16 |             14 |
|     10 |             19 |                 15 |          11 |             17 |
|     11 |             21 |                 12 |          15 |             20 |
|     12 |             15 |                  7 |          18 |             22 |
|     13 |             19 |                  8 |          21 |             18 |
|     14 |             16 |                  7 |          11 |             15 |
|     15 |             10 |                  9 |          14 |             15 |
|     16 |              6 |                  5 |           9 |             13 |
|     17 |              5 |                  2 |           7 |              5 |
|     18 |              6 |                  2 |           2 |              4 |
|     19 |              7 |                  5 |           4 |              5 |
|     20 |              6 |                  2 |           4 |              3 |
|     21 |              4 |                  0 |           1 |              4 |
|     22 |              1 |                  0 |           2 |              0 |
|     23 |              3 |                  1 |           3 |              1 |

Breakdowns saved as `output/holiday_breakdown_by_user.csv`, `output/holiday_breakdown_by_country.csv` and `output/holiday_breakdown_by_hour.csv`.

Saved as `holiday_summary.csv` (with the baseline used) and `output/holiday_logins_by_user.csv`.

## Part 6 — Travel distance between consecutive U.S. logins

**Data:** every pair of consecutive U.S. login attempts (successful or failed) by the same username, sorted by date and time. **Distance:** haversine great-circle distance between the two latitude/longitude points, in miles.
**Expectation:** a person's next login should be somewhere they could reasonably have *driven* to in the time since their last one. **Flag rule:** the two logins are at least 100 miles apart **and** the elapsed time is shorter than driving the distance at a sustained 65 mph with no stops (implied speed > 65 mph). Such a move could only have been made by flying. Moves under 100 miles are ignored because the coordinates are approximate IP locations. Each flag also records whether even a flight (3 h of airport time + 500 mph) could have made it.
- **Consecutive U.S. login pairs evaluated:** 1,281,988
- **Pairs where the location changed:** 41,153
- **Location changes within the same day:** 0
- **Pairs 100+ miles apart:** 952
- **Pairs flagged:** **46**
- **Flagged pairs on the same day:** **0**
- **Flagged pairs impossible even by air:** 0
- **Distinct usernames flagged:** 1

### Flagged usernames


| UserName      |   FlaggedPairs | Route                 |   MedianMiles |   MinElapsedHours |   MaxImpliedMPH | FirstFlag   | LastFlag   |
|:--------------|---------------:|:----------------------|--------------:|------------------:|----------------:|:------------|:-----------|
| MPiddlesden66 |             46 | California ↔ Illinois |        1782.4 |              8.12 |           219.5 | 2022-05-03  | 2022-11-24 |


### The 10 fastest flagged pairs


| UserName      | PrevDate   | PrevTime   | PrevState   | Date       | Time     | State      |   DistanceMiles |   ElapsedHours |   ImpliedMPH |   DriveHoursNeeded |   FlightHoursNeeded | SameDay   |
|:--------------|:-----------|:-----------|:------------|:-----------|:---------|:-----------|----------------:|---------------:|-------------:|-------------------:|--------------------:|:----------|
| MPiddlesden66 | 2022-06-16 | 23:46:07   | Illinois    | 2022-06-17 | 07:53:28 | California |          1782.4 |           8.12 |        219.5 |              27.42 |                6.56 | False     |
| MPiddlesden66 | 2022-06-13 | 23:10:54   | California  | 2022-06-14 | 07:49:18 | Illinois   |          1766.3 |           8.64 |        204.4 |              27.17 |                6.53 | False     |
| MPiddlesden66 | 2022-08-03 | 22:50:47   | California  | 2022-08-04 | 08:05:35 | Illinois   |          1765.1 |           9.25 |        190.8 |              27.16 |                6.53 | False     |
| MPiddlesden66 | 2022-11-16 | 22:32:23   | California  | 2022-11-17 | 07:55:40 | Illinois   |          1788.4 |           9.39 |        190.5 |              27.51 |                6.58 | False     |
| MPiddlesden66 | 2022-09-06 | 22:21:11   | California  | 2022-09-07 | 07:51:38 | Illinois   |          1782.4 |           9.51 |        187.4 |              27.42 |                6.56 | False     |
| MPiddlesden66 | 2022-11-01 | 21:46:06   | California  | 2022-11-02 | 07:54:56 | Illinois   |          1765.1 |          10.15 |        173.9 |              27.16 |                6.53 | False     |
| MPiddlesden66 | 2022-10-04 | 21:36:28   | California  | 2022-10-05 | 07:49:49 | Illinois   |          1761.9 |          10.22 |        172.4 |              27.11 |                6.52 | False     |
| MPiddlesden66 | 2022-11-15 | 21:37:44   | Illinois    | 2022-11-16 | 07:59:25 | California |          1782.4 |          10.36 |        172   |              27.42 |                6.56 | False     |
| MPiddlesden66 | 2022-09-20 | 21:18:02   | Illinois    | 2022-09-21 | 07:53:04 | California |          1782.4 |          10.58 |        168.5 |              27.42 |                6.56 | False     |
| MPiddlesden66 | 2022-11-14 | 20:59:35   | California  | 2022-11-15 | 07:54:35 | Illinois   |          1782.4 |          10.92 |        163.2 |              27.42 |                6.56 | False     |

![Distance vs. time between consecutive U.S. logins](output/distance_vs_time.png)


### How the count depends on the speed threshold


| Implied speed above   |   Pairs flagged |   Usernames |   Same day |
|:----------------------|----------------:|------------:|-----------:|
| 45 mph                |             102 |           8 |          0 |
| 55 mph                |              49 |           2 |          0 |
| 60 mph                |              47 |           2 |          0 |
| 65 mph                |              46 |           1 |          0 |
| 75 mph                |              44 |           1 |          0 |
| 100 mph               |              31 |           1 |          0 |
| 200 mph               |               2 |           1 |          0 |
| 500 mph               |               0 |           0 |          0 |

Saved as `distance_flags.csv` (one row per flagged pair: the user, both logins' LogEntry, date, time, success, IP, state and coordinates, plus distance, elapsed hours, implied speed, hours needed to drive or fly, same-day flag and reason).

## Part 7 — Our own checks


### 7a. Logins from places where the company has no employees

The employee file has no locations, so a place counts as having employees if at least one employee username logged in **successfully** from it.
- **Countries in the log:** 44
- **Countries with no employees:** 43 — 9,721 attempts, 0 successful
- **U.S. states in the log:** 20
- **U.S. states with no employees:** 0
- **U.S. 'State' values that are not a state or D.C.:** Denver
- **Usernames behind the no-employee-country attempts:** EJeanneau51 (8,444), Admin (1,277)

| Country          |   Attempts |   Successful |   Usernames |   EmployeesWithSuccessfulLogin |   IPAddresses | FirstSeen   | LastSeen   | TargetedUsernames   |   Failed |
|:-----------------|-----------:|-------------:|------------:|-------------------------------:|--------------:|:------------|:-----------|:--------------------|---------:|
| North Korea      |       8444 |            0 |           1 |                              0 |           100 | 2022-07-04  | 2022-07-04 | EJeanneau51         |     8444 |
| China            |        220 |            0 |           1 |                              0 |            59 | 2022-05-01  | 2022-11-30 | Admin               |      220 |
| Canada           |        168 |            0 |           1 |                              0 |            43 | 2022-05-02  | 2022-11-30 | Admin               |      168 |
| Germany          |        159 |            0 |           1 |                              0 |            39 | 2022-05-02  | 2022-11-30 | Admin               |      159 |
| United Kingdom   |         96 |            0 |           1 |                              0 |            23 | 2022-05-02  | 2022-11-27 | Admin               |       96 |
| Taiwan           |         63 |            0 |           1 |                              0 |            17 | 2022-05-02  | 2022-11-28 | Admin               |       63 |
| Australia        |         56 |            0 |           1 |                              0 |            14 | 2022-05-11  | 2022-11-28 | Admin               |       56 |
| Hong Kong S.A.R. |         55 |            0 |           1 |                              0 |            13 | 2022-05-03  | 2022-11-29 | Admin               |       55 |
| South Korea      |         51 |            0 |           1 |                              0 |            12 | 2022-05-03  | 2022-11-29 | Admin               |       51 |
| Netherlands      |         42 |            0 |           1 |                              0 |            11 | 2022-05-02  | 2022-11-30 | Admin               |       42 |
| Italy            |         40 |            0 |           1 |                              0 |            11 | 2022-05-04  | 2022-11-30 | Admin               |       40 |
| India            |         39 |            0 |           1 |                              0 |            11 | 2022-05-03  | 2022-11-30 | Admin               |       39 |
| Japan            |         32 |            0 |           1 |                              0 |             8 | 2022-05-02  | 2022-11-30 | Admin               |       32 |
| Belgium          |         31 |            0 |           1 |                              0 |             7 | 2022-05-19  | 2022-11-23 | Admin               |       31 |
| Colombia         |         21 |            0 |           1 |                              0 |             5 | 2022-05-03  | 2022-11-30 | Admin               |       21 |

Top 15 shown. All countries: `output/part7_locations_by_country.csv`; U.S. states: `output/part7_locations_by_us_state.csv`.

### 7b. Impossible travel — any country

Consecutive attempts by the same username, in any country, at least 100 miles apart with less time between them than a flight would take (3 h of airport time + 500 mph). Unlike Part 6, foreign attempts are included and the test is *impossible even by air*.
- **Pairs flagged:** 1,076
- **...on the same day:** 1,030
- **...between two different countries:** 1,032
- **Median minutes between the two attempts:** 59.7
- **Median distance:** 5,228 miles

| UserName    |   Pairs |   SameDay |   MedianMinutes |   MaxMiles |   SuccessfulAfterJump |
|:------------|--------:|----------:|----------------:|-----------:|----------------------:|
| Admin       |    1075 |      1029 |            59.5 |    11926.7 |                     0 |
| EJeanneau51 |       1 |         1 |           113   |     6559.7 |                     1 |

Users with only a few flagged pairs:

| UserName    | PrevDate   | PrevTime   | PrevCountry   | PrevState   | PrevLoginSuccess   | Date       | Time     | Country       | State    | LoginSuccess   |   DistanceMiles |   ElapsedMinutes |   FlightMinutesNeeded |
|:------------|:-----------|:-----------|:--------------|:------------|:-------------------|:-----------|:---------|:--------------|:---------|:---------------|----------------:|-----------------:|----------------------:|
| EJeanneau51 | 2022-07-04 | 06:31:43   | North Korea   | Pyongyang   | Failure            | 2022-07-04 | 08:24:40 | United States | Illinois | Success        |          6559.7 |              113 |                 967.2 |

Full list: `output/part7_impossible_travel.csv`

### 7c. One IP used by many usernames / one username from many IPs

- **IP addresses in the log:** 838
- **IPs used by exactly one username:** 526
- **IPs used by 100+ usernames:** 17 — all in Illinois, failure rates 18.50–19.45% (overall 19.85%)
- **IPs with a 100% failure rate:** 430 (countries: Australia, Austria, Bahamas, Belgium, Brazil, Canada…)
- **U.S. IPs with a 100% failure rate:** 0
- **IPs that appear in more than one country:** 0

| Usernames per IP   |   IPs |   Attempts |   Successful |   FailureRatePct |
|:-------------------|------:|-----------:|-------------:|-----------------:|
| 1                  |   526 |      24538 |        12031 |            50.97 |
| 2                  |    90 |      30456 |        23969 |            21.3  |
| 3–5                |    61 |      32105 |        25464 |            20.69 |
| 6–10               |    84 |     110065 |        86213 |            21.67 |
| 11–50              |    43 |     171263 |       139271 |            18.68 |
| 51–100             |    17 |     199729 |       162739 |            18.52 |
| 100+               |    17 |     724024 |       586058 |            19.06 |


- **Median IP addresses per username:** 17
- **Most IPs used by any ordinary username:** 17
- **Usernames with more than twice the median (34+ IPs):** 2

| UserName    | IsEmployee   |   IPAddresses |   ForeignIPs |   Countries |   Attempts |   Successful |   FailureRatePct |
|:------------|:-------------|--------------:|-------------:|------------:|-----------:|-------------:|-----------------:|
| Admin       | False        |           330 |          330 |          42 |       1277 |            0 |           100    |
| EJeanneau51 | True         |           117 |          100 |           2 |      10526 |         1896 |            81.99 |

Full lists: `output/part7_usernames_per_ip.csv`, `output/part7_ips_per_username.csv`

### Context: attempts by hour of day


|   Hour |   Attempts |   Successes |   FailureRate |
|-------:|-----------:|------------:|--------------:|
|      4 |       2940 |           0 |        1      |
|      5 |       8952 |        4533 |        0.4936 |
|      6 |      20291 |       15092 |        0.2562 |
|      7 |      36821 |       29493 |        0.199  |
|      8 |      81873 |       65547 |        0.1994 |
|      9 |     133146 |      107306 |        0.1941 |
|     10 |     142254 |      113957 |        0.1989 |
|     11 |     138513 |      111299 |        0.1965 |
|     12 |     135018 |      108592 |        0.1957 |
|     13 |     123052 |       99187 |        0.1939 |
|     14 |     113405 |       91148 |        0.1963 |
|     15 |      94800 |       76576 |        0.1922 |
|     16 |      73685 |       59728 |        0.1894 |
|     17 |      56685 |       46131 |        0.1862 |
|     18 |      43054 |       35086 |        0.1851 |
|     19 |      31464 |       25744 |        0.1818 |
|     20 |      22597 |       18555 |        0.1789 |
|     21 |      14894 |       12281 |        0.1754 |
|     22 |      11030 |        9140 |        0.1714 |
|     23 |       7706 |        6350 |        0.176  |

