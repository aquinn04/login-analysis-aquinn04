# Findings and Interpretation

**Course/NetID:** 625, aquinn04

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

**Does the pattern make sense?** Yes, mostly. This is what a normal Monday–Friday workforce looks like. Each weekday has between 232,000 and 252,000 attempts, which works out to about 7,600–8,100 a day. Saturday drops to about 60,000 (around 2,000 a day) and Sunday to about 22,000 (around 700 a day). Weekend logins are about a quarter (Saturday) and a tenth (Sunday) of a weekday, which fits a few people catching up on work rather than anything unusual. Two things are worth noting:
- Monday's total is the lowest of the weekdays even though there are 31 Mondays in the period. This is because three holidays (Memorial Day, Labor Day, and the observed Juneteenth date) fall on Mondays. Two of them, Memorial Day and Labor Day, had almost no traffic, which pulls the Monday average down.
- Monday also has the highest failure rate, 22.2% against about 19.3% for every other day. This turns out to come from a single day. July 4 (a Monday) had 99.12% of its attempts fail. Leave it out, and Monday's failure rate is 19.28%, the same as every other day. So the day-of-week pattern itself is normal, and July 4 is an anomaly to look into later.

**Does the chart make anything easier to see?** Yes. The weekday-versus-weekend gap shows up at a glance in the chart, while in the table you have to compare six-digit numbers to notice it. The stacked failure segment also shows that failures make up a fairly steady share of every bar. What the chart does *not* make easy to see is the small Monday failure-rate difference (22% vs. 19%). That only stands out in the table's FailureRate column. So the chart is best for the overall shape, and the numbers are still needed for the details.

## Part 3 — The failure-rate list

What is suspicious is that Adimin has a 100% failure rate when loging in and EJeanneau51 has a 82% more then a third higher then the rest. 

**Post-termination logins:** 5 employees continued to log in after there termination date and were sucessful in doing so. one of the emplyees was able to acess it 3,364 after there termination even though they were only employed 1 day 

**Inactive accounts (30+ days, not terminated):** One thing that stands out is the 82% on the unable to log in chart shows back up as an inactive acount and has not logged in for 44 days. However he hasnt logged in since 20 days prior to him even being hired at the company. 

**Non-employee logins:** The only thing that stands out with this is the admin log ins which are failures and they have ben going for the whole log in period. There also is 0 ipaddresses that are also used by any employes so we know that no employee is accessing this. 

## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning: DSketch54 (David Sketch) is the most likely to have deleted the records, because they are the only regular user with zero logins on all 13 days with deleted records, and the 439 missing records match their usual volume (about 34 a day) and the hours they normally log in (11 a.m. to midnight), so the deleted records were almost certainly their own.

The agent's take:
- Agent's answer: DSketch54 (David Sketch, a current employee hired in 2017) is the most likely to have deleted the missing records, and the deleted records appear to be their own logins. There are 439 missing LogEntry numbers spread over 418 small gaps on 13 days, in two windows: May 28 to June 7 and August 2 to 9. DSketch54 normally logs in on about 61% of days but has zero attempts on any of those 13 days, and they are the only regular user missing from all of them. Their usual volume, 34.53 attempts per active day, matches the 33.77 missing records per gap day. Every missing record falls between 11 a.m. and midnight, which are DSketch54's normal working hours, and the hourly pattern of the missing records matches their own almost exactly (correlation 0.979). The gaps are one to three records long rather than one large block, which suggests the records were picked out and removed on purpose, not lost in an outage. The data cannot prove who actually ran the deletions, though, because someone else with database access could have removed DSketch54's records. I would check the database's own audit trail of deletions, whether DSketch54 has administrator rights over the log, and what DSketch54 was doing in other systems on those 13 days.
- Do you agree? Yes, I agree, because several separate pieces of evidence all point to the same person: DSketch54 is the only regular user missing from every gap day, and the number of missing records and the hours they fall in match DSketch54's normal pattern.

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

I expected far fewer logins than normal because the company is closed on these four days. My baseline was the average number of attempts on the same weekday with the closed holidays left out: 8,095 for a Monday (Memorial Day, Independence Day, Labor Day) and 8,004 for a Thursday (Thanksgiving). I also used the average Sunday (717) as a normal closed day. The bot found 164 attempts on Memorial Day, 8,533 on Independence Day, 169 on Labor Day and 180 on Thanksgiving. Three of the four were about 2% of a normal day, as expected, but Independence Day was 105% of a normal Monday.

The agent's take:
- Agent's answer: Independence Day (Monday, July 4) does not match the expectation. It had 8,533 login attempts, more than an average Monday (8,095), even though the company was closed, while the other three holidays had only 164–180 (about 2% of normal). The summary also showed that 99.12% of that day's attempts failed (only 75 succeeded), which pointed to something other than staff working. To find out why, I asked for a breakdown by user, by country and by hour. It showed that 8,444 of the attempts (98.96%) came from North Korea, all against one account, EJeanneau51, between 4:11 and 6:31 a.m. (2,940 in the 4 a.m. hour and 3,601 in the 5 a.m. hour), from 144 different IP addresses. None of them succeeded. EJeanneau51's only successful login that day was at 8:24 a.m., from Illinois on one of their usual company IP addresses, so it was the real employee and not the attacker. With the attack removed, only 89 attempts were made that day (1.10% of normal), which fits the company being closed. This looks like a brute-force password attack timed for a holiday morning, when no one would be watching. I would investigate whether the security system alerted anyone or locked the account during the attack, why 8,444 failed attempts from one country were not blocked, whether EJeanneau51's password was reset afterward, and whether the attack is connected to EJeanneau51 going inactive after October 17.
- Do you agree? Yes, I agree because the agent completed the output tables (holiday_summary.csv, the breakdowns by user, country and hour, and the chart in FACTS.md), and the numbers in them support its answer.

## Part 6 — Travel distance

Your threshold and what the bot flagged:

I used only U.S. logins and measured the straight-line (haversine) distance between each username's consecutive logins, plus the time between them. My expectation is that a person's next login should be somewhere they could have driven to in that time. A pair is flagged when the two logins are at least 100 miles apart and the trip would have needed an average speed above 65 mph, which is faster than nonstop highway driving, so the move could only have been made by plane. I ignored moves under 100 miles because the locations are approximate. The bot flagged 46 pairs, and 0 of them were on the same day.

The agent's take:
- Agent's answer: No, travel between logins is not always reasonable. Out of 1,281,988 pairs of consecutive U.S. logins, 952 were 100+ miles apart, and 46 of those could not have been driven in the time available, so they are flagged. All 46 belong to one user, MPiddlesden66 (Marney Piddlesden, a current employee). They switch back and forth between Illinois and California, about 1,780 miles, overnight: a late login in one state (as late as 11:46 p.m.) followed by a login around 7:50 a.m. the next day in the other. The fastest pair needed 219.5 mph, covering 1,782 miles in 8.1 hours. None of the flagged pairs are on the same day; in fact, no user ever changes location within a single day. None of them are physically impossible either: with 3 hours of airport time plus a 500 mph flight, the trip takes about 6.6 hours, so each pair on its own could be a red-eye flight. What is not reasonable is the pattern. It would mean flying cross-country overnight 46 times in seven months, sometimes on back-to-back nights, and still logging in the next morning. A more likely explanation is that two people in two states are sharing one account, or that MPiddlesden66's password is being used by someone else. The threshold holds up: at 55 mph only one more user is flagged (DGrose49, a 492-mile overnight drive), at 100 mph it drops to 31 pairs, and at 500 mph (faster than a plane) nothing is flagged, but MPiddlesden66 is the only consistent outlier. I would investigate whether MPiddlesden66 really travels for work, whether the Illinois and California logins come from different devices, and whether anyone else knows the password.
- Do you agree? Yes, I agree because of the way the agent explored the data, testing distances, times and speeds before choosing a threshold, and how it organized the fastest pairings. Sorting them from fastest to slowest showed right away that every flagged pair belongs to MPiddlesden66 and follows the same Illinois-to-California overnight pattern.

## Part 7 — What we found on our own

[What did you look for? What (if anything) did you find? Do you think it's worth escalating? What's one additional check that would help you decide?]
