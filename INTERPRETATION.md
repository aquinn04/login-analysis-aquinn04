# Findings and Interpretation

**Course/NetID:** 625, aquinn04

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

**Does the pattern make sense?** Yes, mostly. This is what a normal Monday–Friday workforce looks like. Each weekday has between 232,000 and 252,000 attempts, which works out to about 7,600–8,100 a day. Saturday drops to about 60,000 (around 2,000 a day) and Sunday to about 22,000 (around 700 a day). Weekend logins are about a quarter (Saturday) and a tenth (Sunday) of a weekday, which fits a few people catching up on work rather than anything unusual. Two things are worth noting:
- Monday's total is the lowest of the weekdays even though there are 31 Mondays in the period. This is because three holidays (Memorial Day, Labor Day, and the observed Juneteenth date) fall on Mondays. Two of them, Memorial Day and Labor Day, had almost no traffic, which pulls the Monday average down.
- Monday also has the highest failure rate, 22.2% against about 19.3% for every other day. This turns out to come from a single day. July 4 (a Monday) had 99.12% of its attempts fail. Leave it out, and Monday's failure rate is 19.28%, the same as every other day. So the day-of-week pattern itself is normal, and July 4 is an anomaly to look into later.

**Does the chart make anything easier to see?** Yes. The weekday-versus-weekend gap shows up at a glance in the chart, while in the table you have to compare six-digit numbers to notice it. The stacked failure segment also shows that failures make up a fairly steady share of every bar. What the chart does *not* make easy to see is the small Monday failure-rate difference (22% vs. 19%). That only stands out in the table's FailureRate column. So the chart is best for the overall shape, and the numbers are still needed for the details.

## Part 3 — The failure-rate list

[What did you notice at the very top of the username failure-rate ranking, and why is it suspicious?]
What is suspicious is that Adimin has a 100% failure rate when loging in and EJeanneau51 has a 82% more then a third higher then the rest. 

**Post-termination logins:** 5 employees continued to log in after there termination date and were sucessful in doing so. one of the emplyees was able to acess it 3,364 after there termination even though they were only employed 1 day 

**Inactive accounts (30+ days, not terminated):** One thing that stands out is the 82% on the unable to log in chart shows back up as an inactive acount and has not logged in for 44 days. However he hasnt logged in since 20 days prior to him even being hired at the company. 

**Non-employee logins:** The only thing that stands out with this is the admin log ins which are failures and they have ben going for the whole log in period. There also is 0 ipaddresses that are also used by any employes so we know that no employee is accessing this. 

## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning: DSketch54 (David Sketch) is the most likely to have deleted the records, because they are the only regular user with zero logins on all 13 days with deleted records, and the 439 missing records match their usual volume (about 34 a day) and the hours they normally log in (11 a.m. to midnight), so the deleted records were almost certainly their own.

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

[What did you expect, and what did the bot compute?]

The agent's take:
- Agent's answer: Yes, the company had far fewer logins than expected on all four closed holidays. The expectation was the average for the same weekday with the closed holidays left out: 8,095 attempts for the three Mondays and 8,004 for Thanksgiving (a Thursday). Actual attempts were 164 on Memorial Day, 169 on Labor Day and 180 on Thanksgiving, about 2% of a normal day and well below even an average Sunday (717). Independence Day shows 8,533 attempts, which looks normal, but 8,444 of them were a brute-force attack from North Korea on EJeanneau51 between 4:11 and 6:31 a.m., and none succeeded. Without the attack, only 89 attempts (1.10% of normal) were made that day, the quietest of the four holidays. Other things of note: about 100 users logged in on each holiday, three of them (ETupman99, PSpadazzi8 and BMacLleese55) on all four, and one of the deleted log records falls on Memorial Day.
- Do you agree? Yes, I agree because the agent completed the output tables (holiday_summary.csv and the chart in FACTS.md), and the numbers in them support its answer.

## Part 6 — Travel distance

Your threshold and what the bot flagged:

[What threshold or rule did you use, and how many pairs did it flag?]

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 7 — What we found on our own

[What did you look for? What (if anything) did you find? Do you think it's worth escalating? What's one additional check that would help you decide?]
