"""
bot.py — automated login-control audit bot.

Reads data/login_log.csv.gz and data/employee_data.csv, runs rule-based tests,
and writes:
  FACTS.md     every computed fact (regenerated on every run; never hand-edit)
  output/*.csv supporting detail tables
  output/*.png charts

Thresholds for the judgment questions are set in the CONFIG block below so they
can be changed and defended without touching the test logic.

Run:  python3 bot.py
"""

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# --------------------------------------------------------------------------
# CONFIG — judgment thresholds (change these, then re-run)
# --------------------------------------------------------------------------
INACTIVE_DAYS = 30            # Part 3: no successful login for this many days
TOP_N = 15                    # rows shown in FACTS.md ranking tables

# Part 5: holidays the company is CLOSED (per the case). Expectation: far fewer logins
# than an ordinary day of the same weekday.
HOLIDAYS = {
    "2022-05-30": "Memorial Day",
    "2022-07-04": "Independence Day",
    "2022-09-05": "Labor Day",
    "2022-11-24": "Thanksgiving",
}

# Part 6: travel between each username's consecutive U.S. logins.
# Expectation: a move between two logins should be possible by car. A pair is flagged
# when the person would have had to cover the distance faster than sustained highway
# driving, i.e. they could only have done it by flying.
TRAVEL_MIN_MILES = 100        # smaller jumps are IP-geolocation noise (lat/long approximate)
TRAVEL_DRIVE_MPH = 65         # sustained highway speed, no stops: fastest realistic drive
TRAVEL_FLIGHT_MPH = 500       # commercial jet cruising speed
TRAVEL_FLIGHT_OVERHEAD_H = 3  # getting to/through/from airports

US_STATES = {
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut",
    "Delaware", "District of Columbia", "Florida", "Georgia", "Hawaii", "Idaho", "Illinois",
    "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland", "Massachusetts",
    "Michigan", "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada",
    "New Hampshire", "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota",
    "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island", "South Carolina",
    "South Dakota", "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
    "West Virginia", "Wisconsin", "Wyoming"}

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "output"
FACTS = ROOT / "FACTS.md"

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
class Facts:
    """Accumulates markdown for FACTS.md."""

    def __init__(self):
        self.lines = []

    def h(self, text, level=2):
        self.lines += ["", "#" * level + " " + text, ""]

    def p(self, text=""):
        self.lines.append(text)

    def kv(self, key, value):
        self.lines.append(f"- **{key}:** {value}")

    def table(self, df, index=False):
        self.lines += ["", df.to_markdown(index=index), ""]

    def write(self, path):
        path.write_text("\n".join(self.lines).lstrip() + "\n")


def fmt(n):
    return f"{n:,}" if isinstance(n, (int, np.integer)) else f"{n:,.2f}"


def pct(a, b):
    return f"{100 * a / b:.2f}%" if b else "n/a"


def haversine_miles(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 3958.8 * 2 * np.arcsin(np.sqrt(a))


# --------------------------------------------------------------------------
# Load
# --------------------------------------------------------------------------
def load():
    log = pd.read_csv(DATA / "login_log.csv.gz")
    log["Date"] = pd.to_datetime(log["Date"], format="%Y-%m-%d")
    log["Timestamp"] = pd.to_datetime(
        log["Date"].dt.strftime("%Y-%m-%d") + " " + log["LoginTime"], format="%Y-%m-%d %H:%M:%S")
    log["Success"] = log["LoginSuccess"].eq("Success")
    log["DayOfWeek"] = log["Date"].dt.day_name()

    emp = pd.read_csv(DATA / "employee_data.csv")
    emp["StartDate"] = pd.to_datetime(emp["StartDate"], format="%m/%d/%Y")
    emp["EndDate"] = pd.to_datetime(emp["EndDate"], format="%m/%d/%Y")
    # NULL is not a value: a blank EndDate means "still employed" only when the
    # record has a StartDate. A record with neither date has unknown status.
    emp["Status"] = np.select(
        [emp["EndDate"].notna(), emp["StartDate"].notna()],
        ["Terminated", "Active"], default="Unknown")
    return log, emp


# --------------------------------------------------------------------------
# Part 1 — Data overview & integrity
# --------------------------------------------------------------------------
def total_login_attempts(log):
    """Total number of login attempts (one row per attempt) in the data set."""
    return int(len(log))


def failed_login_percentage(log):
    """Percentage of all login attempts that failed, rounded to 2 decimal places."""
    return round(100 * (log["LoginSuccess"] == "Failure").sum() / len(log), 2)


def attempts_by_day_of_week(log):
    """Total login attempts for each day of the week, Monday through Sunday."""
    return log.groupby("DayOfWeek").size().reindex(DAY_ORDER).rename("Attempts")


def avg_attempts_per_employee_active_day(log, emp):
    """Average login attempts per employee per day they were actually active.

    An "active day" is a (UserName, Date) pair with at least one attempt. Only
    usernames on file in employee_data.csv count as employees. The average is
    total attempts on those days divided by the number of those days, rounded
    to 2 decimal places.
    """
    e = log[log["UserName"].isin(emp["UserName"])]
    per_day = e.groupby(["UserName", "Date"]).size()
    return round(per_day.sum() / len(per_day), 2), len(per_day), int(per_day.sum())


def part1_overview(log, emp, F):
    F.h("Part 1 — Data overview")
    n = total_login_attempts(log)
    succ = int(log["Success"].sum())
    F.kv("Total login attempts in the data set", fmt(n))
    F.kv("Successful", f"{fmt(succ)} ({pct(succ, n)})")
    F.kv("Failed", fmt(n - succ))
    F.kv("Percentage of all logins that failed", f"{failed_login_percentage(log):.2f}%")
    avg, days, att = avg_attempts_per_employee_active_day(log, emp)
    F.kv("Average login attempts per employee per active day",
         f"{avg:.2f} ({fmt(att)} employee attempts over {fmt(days)} employee-days with at least "
         f"one attempt; non-employee usernames such as `Admin` excluded)")
    F.kv("Date range", f"{log['Date'].min():%Y-%m-%d} to {log['Date'].max():%Y-%m-%d} "
                       f"({log['Date'].nunique()} distinct days)")
    F.kv("Distinct usernames in log", fmt(log["UserName"].nunique()))
    F.kv("Distinct IP addresses", fmt(log["IPAddress"].nunique()))
    F.kv("Countries", fmt(log["Country"].nunique()))

    F.p()
    F.kv("Employees on file", fmt(len(emp)))
    F.kv("Currently employed (StartDate present, EndDate blank)",
         fmt(int((emp["Status"] == "Active").sum())))
    F.kv("Terminated (EndDate present)", fmt(int((emp["Status"] == "Terminated").sum())))
    unk = emp[emp["Status"] == "Unknown"]
    F.kv("Unknown status (no StartDate and no EndDate — not counted as employed)",
         f"{len(unk)} ({', '.join(unk['UserName'])})")
    bad = emp[emp["EndDate"] < emp["StartDate"]]
    F.kv("Employees with EndDate before StartDate", f"{len(bad)} ({', '.join(bad['UserName'])})")

    F.h("Attempts by country", 3)
    c = log.groupby("Country").agg(Attempts=("LogEntry", "size"),
                                   Successes=("Success", "sum")).sort_values("Attempts", ascending=False)
    c["Successes"] = c["Successes"].astype(int)
    c.to_csv(OUT / "country_counts.csv")
    F.table(c, index=True)


# --------------------------------------------------------------------------
# Part 2 — Logins by day of week
# --------------------------------------------------------------------------
def part2_day_of_week(log, F):
    F.h("Part 2 — Logins by day of week")
    dow = attempts_by_day_of_week(log).to_frame()
    dow["Successes"] = log[log["Success"]].groupby("DayOfWeek").size().reindex(DAY_ORDER)
    dow["Successes"] = dow["Successes"].astype(int)
    dow["Failures"] = dow["Attempts"] - dow["Successes"]
    dow["FailureRate"] = (dow["Failures"] / dow["Attempts"]).round(4)
    days_per = log.drop_duplicates("Date").groupby("DayOfWeek").size().reindex(DAY_ORDER)
    dow["DaysInPeriod"] = days_per
    dow["AvgAttemptsPerDay"] = (dow["Attempts"] / dow["DaysInPeriod"]).round(1)
    dow.to_csv(OUT / "logins_by_day_of_week.csv")
    F.table(dow, index=True)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(dow.index, dow["Successes"], label="Success", color="#4C78A8")
    ax.bar(dow.index, dow["Failures"], bottom=dow["Successes"], label="Failure", color="#E45756")
    ax.set_title("Login attempts by day of week (May–Nov 2022)")
    ax.set_ylabel("Attempts")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "logins_by_day_of_week.png", dpi=150)
    plt.close(fig)
    F.p("![Login attempts by day of week](output/logins_by_day_of_week.png)")


# --------------------------------------------------------------------------
# Part 3 — Failure rates and access-control exceptions
# --------------------------------------------------------------------------
def employee_logins(log, emp):
    """Every employee with total successful and failed logins.

    Joins employee_data.csv to the log with the employee list on the left, so every
    employee appears exactly once. An employee with no attempts of a given kind made
    zero such attempts — that is a real count of 0, not a missing value.
    """
    counts = (log.groupby("UserName")["LoginSuccess"].value_counts()
                 .unstack(fill_value=0)
                 .reindex(columns=["Success", "Failure"], fill_value=0)
                 .rename(columns={"Success": "SuccessfulLogins", "Failure": "FailedLogins"}))
    out = emp[["UserName", "FirstName", "LastName"]].merge(
        counts, left_on="UserName", right_index=True, how="left")
    out[["SuccessfulLogins", "FailedLogins"]] = (
        out[["SuccessfulLogins", "FailedLogins"]].fillna(0).astype(int))
    out["EmployeeName"] = out["FirstName"] + " " + out["LastName"]
    out = out[["UserName", "EmployeeName", "SuccessfulLogins", "FailedLogins"]]
    return out.sort_values(["SuccessfulLogins", "UserName"],
                           ascending=[False, True]).reset_index(drop=True)


def failure_rate_by_username(log, emp):
    """Failure rate (failed ÷ total attempts) for every username in the log.

    Built from the log side, so usernames with no employee record (e.g. Admin) are
    included. Sorted by failure rate descending; ties broken by more attempts first,
    then username. FailureRate is a percentage rounded to 2 decimal places.
    """
    u = log.groupby("UserName").agg(TotalAttempts=("LogEntry", "size"),
                                    FailedAttempts=("LoginSuccess", lambda x: int((x == "Failure").sum())))
    u["FailureRate"] = (100 * u["FailedAttempts"] / u["TotalAttempts"]).round(2)
    u["IsEmployee"] = u.index.isin(emp["UserName"])
    u = u.reset_index()
    return u.sort_values(["FailureRate", "TotalAttempts", "UserName"],
                         ascending=[False, False, True]).reset_index(drop=True)


def failure_rate_chart(u, path, n=15):
    """Horizontal bar chart of the top-n usernames by failure rate.

    Bars beyond the extreme-outlier fence (Q3 + 3×IQR across ALL usernames) are
    drawn in an accent color; the rest are gray, so the unusual ones stand out.
    A non-employee username is called out in its label. Returns the fence value.
    """
    q1, q3 = u["FailureRate"].quantile([0.25, 0.75])
    fence = q3 + 3 * (q3 - q1)
    median = u["FailureRate"].median()
    top = u.head(n).iloc[::-1]            # reverse so rank 1 is drawn at the top
    is_out = top["FailureRate"] > fence

    ACCENT, MUTED, INK, INK2, GRID = "#f47230", "#c4c4c4", "#191919", "#666666", "#e6e6e6"
    fig, ax = plt.subplots(figsize=(9, 6.5))
    ax.barh(range(len(top)), top["FailureRate"], height=0.72,
            color=[ACCENT if o else MUTED for o in is_out], zorder=2)

    labels = [f"{r.UserName}  (not an employee)" if not r.IsEmployee else r.UserName
              for r in top.itertuples()]
    ax.set_yticks(range(len(top)), labels)
    for tick, o in zip(ax.get_yticklabels(), is_out):
        tick.set_color(INK if o else INK2)
        tick.set_fontweight("bold" if o else "normal")
    for i, r in enumerate(top.itertuples()):
        ax.text(r.FailureRate + 1, i, f"{r.FailureRate:.1f}%", va="center", fontsize=9,
                color=INK if is_out.iloc[i] else INK2,
                fontweight="bold" if is_out.iloc[i] else "normal")

    ax.set_ylim(-1.6, len(top) - 0.4)
    ax.axvline(median, color=INK2, lw=1, zorder=3)
    ax.text(median + 0.8, -1.1, f"median of all users: {median:.1f}%",
            fontsize=8, color=INK2, va="center")
    ax.axvline(fence, color=ACCENT, lw=1, zorder=3)
    ax.text(fence + 0.8, -1.1, f"outlier line: {fence:.1f}%",
            fontsize=8, color=INK2, va="center")
    ax.set_xlim(0, 110)
    ax.set_xticks(range(0, 101, 20), [f"{t}%" for t in range(0, 101, 20)])
    ax.xaxis.grid(True, color=GRID, lw=1, zorder=0)
    ax.tick_params(axis="both", length=0, labelsize=9, colors=INK2)
    ax.tick_params(axis="y", labelsize=10)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.set_xlabel("Failure rate (failed ÷ total attempts)", color=INK2, fontsize=9)
    fig.suptitle("Top 15 usernames by login failure rate", x=0.02, ha="left",
                 fontsize=13, fontweight="bold", color=INK)
    ax.set_title(f"Orange = extreme outlier (above {fence:.1f}%, i.e. Q3 + 3×IQR across all "
                 f"{len(u)} usernames). Gray = high but not extreme.",
                 loc="left", fontsize=9, color=INK2, pad=10)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)
    return fence


def post_termination_logins(merged):
    """One row per terminated employee with login attempts dated after their EndDate.

    `merged` is the log left-joined to employee_data. Rows with a NULL EndDate are
    excluded (not terminated / no record), never defaulted. Returns the table, sorted
    by SuccessfulLogins descending, and the count of attempts on the EndDate itself.
    """
    has_end = merged[merged["EndDate"].notna()]
    same_day = int((has_end["Date"] == has_end["EndDate"]).sum())
    post = has_end[has_end["Date"] > has_end["EndDate"]]
    if post.empty:
        return pd.DataFrame(), same_day
    t = (post.groupby(["UserName", "FirstName", "LastName", "StartDate", "EndDate"], dropna=False)
             .agg(FirstLoginAfter=("Date", "min"), LastLoginAfter=("Date", "max"),
                  ActiveDaysAfter=("Date", "nunique"),
                  SuccessfulLogins=("Success", "sum"), TotalAttempts=("LogEntry", "size"))
             .reset_index())
    t["SuccessfulLogins"] = t["SuccessfulLogins"].astype(int)
    t["FailedLogins"] = t["TotalAttempts"] - t["SuccessfulLogins"]
    t["EmployeeName"] = t["FirstName"] + " " + t["LastName"]
    t["DaysEmployed"] = (t["EndDate"] - t["StartDate"]).dt.days      # NULL if StartDate NULL
    t["DaysAccessContinued"] = (t["LastLoginAfter"] - t["EndDate"]).dt.days
    for c in ("StartDate", "EndDate", "FirstLoginAfter", "LastLoginAfter"):
        t[c] = t[c].dt.strftime("%Y-%m-%d")
    t = t[["UserName", "EmployeeName", "StartDate", "EndDate", "DaysEmployed",
           "FirstLoginAfter", "LastLoginAfter", "DaysAccessContinued", "ActiveDaysAfter",
           "SuccessfulLogins", "FailedLogins", "TotalAttempts"]]
    return t.sort_values(["SuccessfulLogins", "UserName"], ascending=[False, True]), same_day


def inactive_accounts(log, emp, days=INACTIVE_DAYS):
    """Current employees whose last successful login is `days`+ days before the log end.

    Current employee = Status "Active" (StartDate present, EndDate blank). An employee
    with no successful login has a NULL LastSuccessfulLogin; they are returned in a
    separate list rather than given a made-up day count.
    Returns (inactive_table, never_logged_in_table, as_of_date, n_current_employees).
    """
    as_of = log["Date"].max()
    active = emp[emp["Status"] == "Active"].copy()
    a = log[log["UserName"].isin(active["UserName"])]
    last_ok = a[a["Success"]].groupby("UserName")["Date"].max().rename("LastSuccessfulLogin")
    t = active.merge(last_ok, left_on="UserName", right_index=True, how="left")
    never = t[t["LastSuccessfulLogin"].isna()]
    t = t[t["LastSuccessfulLogin"].notna()].copy()
    t["DaysSinceLastSuccess"] = (as_of - t["LastSuccessfulLogin"]).dt.days
    t = t[t["DaysSinceLastSuccess"] >= days].copy()

    stats = a.groupby("UserName").agg(LastAttempt=("Date", "max"),
                                      TotalSuccessful=("Success", "sum"),
                                      TotalAttempts=("LogEntry", "size"))
    t = t.merge(stats, left_on="UserName", right_index=True, how="left")
    after = a.merge(t[["UserName", "LastSuccessfulLogin"]], on="UserName")
    after = after[after["Date"] > after["LastSuccessfulLogin"]]
    t["AttemptsSinceLastSuccess"] = t["UserName"].map(after.groupby("UserName").size()).fillna(0).astype(int)
    t["FailedSinceLastSuccess"] = t["UserName"].map(
        after[~after["Success"]].groupby("UserName").size()).fillna(0).astype(int)
    t["TotalSuccessful"] = t["TotalSuccessful"].astype(int)
    t["TotalFailed"] = t["TotalAttempts"] - t["TotalSuccessful"]
    t["EmployeeName"] = t["FirstName"] + " " + t["LastName"]
    for c in ("StartDate", "LastSuccessfulLogin", "LastAttempt"):
        t[c] = t[c].dt.strftime("%Y-%m-%d")
    t = t[["UserName", "EmployeeName", "StartDate", "LastSuccessfulLogin", "DaysSinceLastSuccess",
           "LastAttempt", "AttemptsSinceLastSuccess", "FailedSinceLastSuccess",
           "TotalSuccessful", "TotalFailed"]]
    never = never.assign(EmployeeName=never["FirstName"] + " " + never["LastName"],
                         StartDate=never["StartDate"].dt.strftime("%Y-%m-%d"))[
        ["UserName", "EmployeeName", "StartDate"]]
    return (t.sort_values(["DaysSinceLastSuccess", "UserName"], ascending=[False, True]),
            never, as_of, len(active))


def non_employee_logins(log, emp):
    """Usernames in the log with no record in employee_data.csv, and where they came from.

    Returns (one row per non-employee username, attempts by country for all of them).
    """
    is_emp = log["UserName"].isin(emp["UserName"])
    non = log[~is_emp]
    if non.empty:
        return pd.DataFrame(), pd.DataFrame()
    emp_ips = set(log.loc[is_emp, "IPAddress"])
    t = (non.groupby("UserName")
            .agg(TotalAttempts=("LogEntry", "size"), SuccessfulLogins=("Success", "sum"),
                 FirstSeen=("Date", "min"), LastSeen=("Date", "max"),
                 ActiveDays=("Date", "nunique"), AvgAttemptsPerActiveDay=("Date", "size"),
                 DistinctIPs=("IPAddress", "nunique"),
                 SharedIPsWithEmployees=("IPAddress", lambda x: len(set(x) & emp_ips)),
                 Countries=("Country", "nunique"),
                 USAttempts=("Country", lambda x: int((x == "United States").sum())),
                 EarliestTime=("LoginTime", "min"), LatestTime=("LoginTime", "max"))
            .reset_index())
    t["SuccessfulLogins"] = t["SuccessfulLogins"].astype(int)
    t["FailedLogins"] = t["TotalAttempts"] - t["SuccessfulLogins"]
    t["AvgAttemptsPerActiveDay"] = (t["TotalAttempts"] / t["ActiveDays"]).round(2)
    t["FirstSeen"] = t["FirstSeen"].dt.strftime("%Y-%m-%d")
    t["LastSeen"] = t["LastSeen"].dt.strftime("%Y-%m-%d")
    t = t[["UserName", "TotalAttempts", "SuccessfulLogins", "FailedLogins", "FirstSeen", "LastSeen",
           "ActiveDays", "AvgAttemptsPerActiveDay", "DistinctIPs", "SharedIPsWithEmployees",
           "Countries", "USAttempts", "EarliestTime", "LatestTime"]]
    c = (non.groupby("Country").agg(Attempts=("LogEntry", "size"), DistinctIPs=("IPAddress", "nunique"))
            .reset_index().sort_values(["Attempts", "Country"], ascending=[False, True]))
    c["ShareOfAttempts"] = (100 * c["Attempts"] / c["Attempts"].sum()).map(lambda v: f"{v:.2f}%")
    return t.sort_values("TotalAttempts", ascending=False), c


def part3_access(log, emp, F):
    F.h("Part 3 — Failure rates and access exceptions")

    el = employee_logins(log, emp)
    el.to_csv(ROOT / "employee_logins.csv", index=False)
    F.h("Employee logins (employee_data.csv joined to login_log)", 3)
    F.kv("employee_logins.csv row count", fmt(len(el)))
    F.kv("Employees with at least one login attempt",
         fmt(int(((el["SuccessfulLogins"] + el["FailedLogins"]) > 0).sum())))
    F.kv("Employees with no login attempts in the log (0 successful, 0 failed)",
         fmt(int(((el["SuccessfulLogins"] + el["FailedLogins"]) == 0).sum())))
    F.kv("Check: total attempts in file vs. employee attempts in log",
         f"{fmt(int(el['SuccessfulLogins'].sum() + el['FailedLogins'].sum()))} vs. "
         f"{fmt(int(log['UserName'].isin(emp['UserName']).sum()))}")
    F.table(el.head(TOP_N))
    F.p("Full list: `employee_logins.csv`")

    # Failure rate by username — every username in the log, employee or not
    u = failure_rate_by_username(log, emp)
    u.to_csv(OUT / "failure_rate_by_user.csv", index=False)
    F.h("Username failure-rate ranking — top 15 (every username in the log)", 3)
    F.p("Failure rate = failed attempts ÷ total attempts, for each username that appears at "
        "least once in the log, whether or not it matches an employee. Sorted highest first.")
    F.kv("Usernames ranked", fmt(len(u)))
    F.kv("Of which not in employee_data.csv", fmt(int((~u["IsEmployee"]).sum())))
    F.kv("Overall failure rate", pct(int(u["FailedAttempts"].sum()), int(u["TotalAttempts"].sum())))
    F.kv("Median username failure rate", f"{u['FailureRate'].median():.2f}%")
    top = u.head(15).copy()
    top.insert(0, "Rank", range(1, len(top) + 1))
    top["FailureRate"] = top["FailureRate"].map(lambda v: f"{v:.2f}%")
    F.table(top)
    F.p("Full list: `output/failure_rate_by_user.csv`")
    fence = failure_rate_chart(u, OUT / "failure_rate_top15.png")
    F.p()
    F.p(f"![Top 15 usernames by failure rate — outliers highlighted]"
        f"(output/failure_rate_top15.png)")
    F.p()
    F.kv("Outlier rule (highlighted in chart)",
         f"failure rate above Q3 + 3×IQR of all {len(u)} usernames = {fence:.2f}%")
    outl = u[u["FailureRate"] > fence]
    F.kv("Usernames above the outlier line",
         ", ".join(f"{r.UserName} ({r.FailureRate:.2f}%{'' if r.IsEmployee else ', not an employee'})"
                   for r in outl.itertuples()))

    # Left join: usernames with no employee record keep NULL StartDate/EndDate/Status.
    # NULL is not zero — those rows are never filled in, and every date test below
    # requires the date to be present (.notna()) rather than defaulting it.
    merged = log.merge(emp, on="UserName", how="left", indicator=True)

    # Post-termination logins
    F.h("Post-termination logins", 3)
    F.p("A post-termination login is any attempt dated **after** the employee's EndDate "
        "(the termination day itself is not counted). Employees with a blank EndDate are "
        "never included — NULL is not a termination date.")
    pt, same_day = post_termination_logins(merged)
    pt.to_csv(OUT / "post_termination_logins.csv", index=False)
    F.kv("Terminated employees with post-termination attempts", fmt(len(pt)))
    F.kv("...of whom logged in successfully", fmt(int((pt["SuccessfulLogins"] > 0).sum())))
    F.kv("Total post-termination attempts", fmt(int(pt["TotalAttempts"].sum())))
    F.kv("...successful", fmt(int(pt["SuccessfulLogins"].sum())))
    F.kv("...failed", fmt(int(pt["FailedLogins"].sum())))
    F.kv("Attempts on the termination day itself (not counted above)", fmt(same_day))
    if len(pt):
        F.table(pt)
    F.p("Columns: *DaysEmployed* = EndDate − StartDate; *DaysAccessContinued* = last "
        "post-termination attempt − EndDate; *ActiveDaysAfter* = distinct dates with an attempt "
        "after termination. Saved as `output/post_termination_logins.csv`.")

    # Inactive active-employee accounts
    F.h(f"Inactive accounts ({INACTIVE_DAYS}+ days without a successful login, not terminated)", 3)
    ia, never, as_of, n_active = inactive_accounts(log, emp)
    F.p(f"An inactive account belongs to a current employee (StartDate present, EndDate blank) "
        f"whose most recent **successful** login is {INACTIVE_DAYS} or more days before the last "
        f"day of the log. Failed attempts do not count as activity. An employee with no "
        f"successful login at all has a NULL last-login date — they are listed separately, "
        f"not treated as 0 days.")
    F.kv("Measured as of", f"{as_of:%Y-%m-%d} (last day of log)")
    F.kv("Current employees checked", fmt(n_active))
    F.kv(f"Inactive accounts ({INACTIVE_DAYS}+ days)", fmt(len(ia)))
    F.kv("Current employees with no successful login in the log period", fmt(len(never)))
    ia.to_csv(OUT / "inactive_accounts.csv", index=False)
    never.to_csv(OUT / "active_never_logged_in.csv", index=False)
    if len(ia):
        F.table(ia)
    F.p("Columns: *DaysSinceLastSuccess* = as-of date − LastSuccessfulLogin; "
        "*AttemptsSinceLastSuccess* / *FailedSinceLastSuccess* = attempts dated after the last "
        "success. Saved as `output/inactive_accounts.csv` "
        "(never-logged-in list: `output/active_never_logged_in.csv`).")

    # Non-employee logins
    F.h("Non-employee logins (username not in employee_data.csv)", 3)
    F.p("A non-employee login is any attempt whose UserName has no match in employee_data.csv "
        "(the left join leaves its employee fields NULL). Matching is exact, as stored.")
    ne, ne_country = non_employee_logins(log, emp)
    ne.to_csv(OUT / "non_employee_logins.csv", index=False)
    ne_country.to_csv(OUT / "non_employee_logins_by_country.csv", index=False)
    F.kv("Distinct non-employee usernames", fmt(len(ne)))
    F.kv("Attempts by non-employee usernames", fmt(int(ne["TotalAttempts"].sum()) if len(ne) else 0))
    F.kv("...successful", fmt(int(ne["SuccessfulLogins"].sum()) if len(ne) else 0))
    if len(ne):
        F.table(ne)
        F.p("Columns: *ActiveDays* = distinct dates with an attempt; *SharedIPsWithEmployees* = "
            "IP addresses this username used that any employee also used; *USAttempts* = attempts "
            "geolocated to the United States.")
        F.h("Non-employee attempts by country", 4)
        F.table(ne_country)
    F.p("Saved as `output/non_employee_logins.csv` and `output/non_employee_logins_by_country.csv`.")

    # Logins before hire date
    pre = merged[merged["StartDate"].notna() & (merged["Date"] < merged["StartDate"])]
    F.h("Logins before hire date", 3)
    F.kv("Attempts dated before the user's StartDate", fmt(len(pre)))
    F.kv("Distinct users", fmt(pre["UserName"].nunique()))


# --------------------------------------------------------------------------
# Part 4 — Deleted records (gaps in LogEntry)
# --------------------------------------------------------------------------
def missing_log_entries(log):
    """Every LogEntry number absent between the lowest and highest ID, sorted ascending.

    LogEntry should rise by exactly 1 per attempt, so every integer in [min, max] that is
    not present is a missing (deleted) record. Each row also shows the nearest surviving
    log rows before and after it, for context.
    """
    ids = log["LogEntry"].sort_values().to_numpy()
    full = np.arange(ids[0], ids[-1] + 1)
    miss = np.setdiff1d(full, ids)
    s = log.sort_values("LogEntry").reset_index(drop=True)
    pos = np.searchsorted(ids, miss)          # index of the next surviving row
    before, after = s.iloc[pos - 1].reset_index(drop=True), s.iloc[pos].reset_index(drop=True)
    return pd.DataFrame({
        "MissingLogEntry": miss,
        "PrevLogEntry": before["LogEntry"], "PrevDate": before["Date"].dt.strftime("%Y-%m-%d"),
        "PrevTime": before["LoginTime"], "PrevUserName": before["UserName"],
        "NextLogEntry": after["LogEntry"], "NextDate": after["Date"].dt.strftime("%Y-%m-%d"),
        "NextTime": after["LoginTime"], "NextUserName": after["UserName"],
    })


def part4_deleted(log, F):
    F.h("Part 4 — Deleted records (gaps in LogEntry)")
    ids = log["LogEntry"]
    lo, hi = int(ids.min()), int(ids.max())
    expected = hi - lo + 1
    missing = expected - ids.nunique()
    F.kv("LogEntry range", f"{fmt(lo)} to {fmt(hi)}")
    F.kv("Rows expected if no gaps", fmt(expected))
    F.kv("Rows present", fmt(len(log)))
    F.kv("Duplicate LogEntry values", fmt(int(ids.duplicated().sum())))
    F.kv("Out-of-order LogEntry values", fmt(int((ids.diff() < 0).sum())))
    ml = missing_log_entries(log)
    ml.to_csv(ROOT / "missing_log_entries.csv", index=False)
    assert len(ml) == missing, "missing-ID list disagrees with range arithmetic"
    F.kv("Missing LogEntry numbers (total)", f"**{fmt(len(ml))}**")
    F.kv("First / last missing number", f"{fmt(int(ml['MissingLogEntry'].min()))} / "
                                        f"{fmt(int(ml['MissingLogEntry'].max()))}" if len(ml) else "n/a")
    F.p("Full list, sorted ascending: `missing_log_entries.csv` (one row per missing number, with "
        "the log rows immediately before and after it).")

    s = log.sort_values("LogEntry").reset_index(drop=True)
    step = s["LogEntry"].diff()
    after_idx = s.index[step > 1]
    gaps = pd.DataFrame({
        "FirstMissingID": (s.loc[after_idx - 1, "LogEntry"].values + 1),
        "LastMissingID": (s.loc[after_idx, "LogEntry"].values - 1),
        "Date": s.loc[after_idx, "Date"].dt.strftime("%Y-%m-%d").values,
        "TimeBefore": s.loc[after_idx - 1, "LoginTime"].values,
        "TimeAfter": s.loc[after_idx, "LoginTime"].values,
        "UserBefore": s.loc[after_idx - 1, "UserName"].values,
        "UserAfter": s.loc[after_idx, "UserName"].values,
    })
    gaps["IDsMissing"] = gaps["LastMissingID"] - gaps["FirstMissingID"] + 1
    gaps.to_csv(OUT / "logentry_gaps.csv", index=False)
    F.kv("Number of separate gaps", fmt(len(gaps)))
    F.kv("Gap sizes (IDs missing : count of gaps)",
         ", ".join(f"{k}: {v}" for k, v in gaps["IDsMissing"].value_counts().sort_index().items()))

    F.h("Gaps by date", 3)
    by_day = gaps.groupby("Date").agg(Gaps=("IDsMissing", "size"), IDsMissing=("IDsMissing", "sum"))
    by_day["DayOfWeek"] = pd.to_datetime(by_day.index).day_name()
    F.table(by_day, index=True)
    F.p("Every gap with surrounding rows: `output/logentry_gaps.csv`")

    # Raw material for "who": on each gap day, how do users' visible logins compare to their norm?
    gap_days = pd.to_datetime(by_day.index)
    daily = log.groupby(["UserName", "Date"]).size().rename("n").reset_index()
    daily["GapDay"] = daily["Date"].isin(gap_days)
    norm = daily[~daily["GapDay"]].groupby("UserName")["n"].mean().rename("AvgAttemptsOtherActiveDays")
    on_gap = daily[daily["GapDay"]].groupby("UserName").agg(
        GapDaysPresent=("Date", "nunique"), AttemptsOnGapDays=("n", "sum"))
    w = log[log["Date"].isin(gap_days)]
    # Typical weekday activity for each user on the gap days' weekdays (presence rate)
    total_days = log.groupby("UserName")["Date"].nunique().rename("ActiveDaysTotal")
    who = pd.concat([total_days, norm, on_gap], axis=1)
    # A user absent on every gap day made 0 gap-day attempts (a real count), but a
    # user with no non-gap days has no "normal" average — leave that NULL, not 0.
    who[["GapDaysPresent", "AttemptsOnGapDays"]] = who[["GapDaysPresent", "AttemptsOnGapDays"]].fillna(0)
    who["GapDaysPresent"] = who["GapDaysPresent"].astype(int)
    who["AttemptsOnGapDays"] = who["AttemptsOnGapDays"].astype(int)
    who["AvgAttemptsPerGapDayPresent"] = (
        who["AttemptsOnGapDays"] / who["GapDaysPresent"].replace(0, np.nan)).round(2)
    who["GapDayVsNormalRatio"] = (
        who["AvgAttemptsPerGapDayPresent"] / who["AvgAttemptsOtherActiveDays"].replace(0, np.nan)).round(3)
    who["AvgAttemptsOtherActiveDays"] = who["AvgAttemptsOtherActiveDays"].round(2)
    who = who.sort_values(["GapDaysPresent", "AttemptsOnGapDays"], ascending=[True, True])
    who.to_csv(OUT / "user_activity_on_gap_days.csv")
    F.p()
    F.kv("Gap days", len(gap_days))
    F.kv("Users with at least one attempt on any gap day", fmt(int((who['GapDaysPresent'] > 0).sum())))
    all_days = who[who["GapDaysPresent"] == len(gap_days)]
    F.kv("Users with an attempt on every gap day",
         f"{len(all_days)} ({', '.join(all_days.index)})" if len(all_days) else "0")
    if len(all_days):
        F.table(all_days, index=True)
    F.p("Per-user activity on gap days vs. other days: `output/user_activity_on_gap_days.csv`")
    _ = w  # kept for clarity; gap-day subset of the log

    # Whose records are missing? A user who is normally active but has NO attempts on any
    # gap day, and whose usual volume and hours match the missing records, is the
    # strongest candidate.
    F.h("Whose records are missing?", 3)
    pres = daily.pivot_table(index="UserName", columns="Date", values="n", aggfunc="size").notna()
    is_gap = pres.columns.isin(gap_days)
    absent = pres[pres.loc[:, is_gap].sum(axis=1) == 0]
    rate_other = absent.loc[:, ~is_gap].mean(axis=1).sort_values(ascending=False)
    F.kv("Users active in the log with zero attempts on every gap day",
         ", ".join(f"{u} (active on {100 * r:.1f}% of other days)" for u, r in rate_other.items())
         or "none")
    mpd = round(int(gaps["IDsMissing"].sum()) / len(gap_days), 2)
    F.kv("Missing records per gap day (average)", mpd)
    miss_hours = pd.to_datetime(gaps["TimeBefore"], format="%H:%M:%S").dt.hour.repeat(gaps["IDsMissing"])
    F.kv("Hours of day the missing records fall in",
         f"{miss_hours.min():02d}:00–{miss_hours.max():02d}:59")
    rows = []
    for u in rate_other.index:
        lu = log[log["UserName"] == u]
        per_day = lu.groupby("Date").size()
        hrs = lu["Timestamp"].dt.hour
        prof_u = hrs.value_counts(normalize=True)
        prof_m = miss_hours.value_counts(normalize=True)
        idx = sorted(set(prof_u.index) | set(prof_m.index))
        corr = np.corrcoef(prof_u.reindex(idx, fill_value=0), prof_m.reindex(idx, fill_value=0))[0, 1]
        rows.append({"UserName": u,
                     "AvgAttemptsPerActiveDay": round(per_day.mean(), 2),
                     "MissingPerGapDay": mpd,
                     "UsualHours": f"{hrs.min():02d}:00–{hrs.max():02d}:59",
                     "HourProfileCorrelationWithMissing": round(corr, 3)})
    if rows:
        F.table(pd.DataFrame(rows))
        F.p("*HourProfileCorrelationWithMissing* compares the share of the user's attempts in each "
            "hour of the day with the share of missing records in each hour (1.0 = identical shape).")


# --------------------------------------------------------------------------
# Part 5 — Holidays
# --------------------------------------------------------------------------
def holiday_detail(log, d):
    """Per-holiday breakdown columns: who, where from, and when (added after review).

    These answer what the summary alone cannot: whether a holiday's traffic is staff
    working or something else (one targeted account, foreign sources, odd hours).
    """
    day = log[log["Date"] == d]
    if day.empty:
        return {}
    fails = day[~day["Success"]]
    top_fail_user = fails["UserName"].value_counts()
    countries = day["Country"].value_counts()
    hours = day["Timestamp"].dt.hour.value_counts()
    return {
        "DistinctUsernames": int(day["UserName"].nunique()),
        "DistinctIPs": int(day["IPAddress"].nunique()),
        "Countries": int(day["Country"].nunique()),
        "TopCountry": countries.index[0],
        "TopCountryAttempts": int(countries.iloc[0]),
        "MostFailedUser": top_fail_user.index[0] if len(top_fail_user) else None,
        "MostFailedUserFailures": int(top_fail_user.iloc[0]) if len(top_fail_user) else 0,
        "MostFailedUserShareOfFailures": (round(100 * top_fail_user.iloc[0] / len(fails), 2)
                                          if len(fails) else None),
        "FailureRatePct": round(100 * len(fails) / len(day), 2),
        "BusiestHour": f"{int(hours.index[0]):02d}:00",
        "BusiestHourAttempts": int(hours.iloc[0]),
        "FirstAttempt": day["LoginTime"].min(),
        "LastAttempt": day["LoginTime"].max(),
    }


def holiday_breakdowns(log):
    """Long-form breakdowns of every closed holiday by user, by country and by hour."""
    hol = log[log["Date"].isin(pd.to_datetime(list(HOLIDAYS)))].copy()
    hol["Holiday"] = hol["Date"].dt.strftime("%Y-%m-%d").map(HOLIDAYS)
    hol["Hour"] = hol["Timestamp"].dt.hour
    order = list(HOLIDAYS.values())

    def agg(keys):
        t = (hol.groupby(["Holiday"] + keys)
                .agg(Attempts=("LogEntry", "size"), Successful=("Success", "sum"))
                .reset_index())
        t["Successful"] = t["Successful"].astype(int)
        t["Failed"] = t["Attempts"] - t["Successful"]
        t["Holiday"] = pd.Categorical(t["Holiday"], order, ordered=True)
        return t

    by_user = agg(["UserName"]).sort_values(["Holiday", "Attempts", "UserName"],
                                            ascending=[True, False, True])
    by_country = agg(["Country"]).sort_values(["Holiday", "Attempts", "Country"],
                                              ascending=[True, False, True])
    by_hour = (hol.pivot_table(index="Hour", columns="Holiday", values="LogEntry",
                               aggfunc="size", observed=False)
                  .reindex(columns=order).reindex(range(24)).fillna(0).astype(int))
    return by_user, by_country, by_hour


def holiday_summary(log):
    """Logins on each closed holiday versus what an ordinary day would bring.

    Baseline (the expectation if it were a normal day) = mean attempts on the same
    weekday across every other date in the log, excluding all closed holidays.
    Closed-day reference = mean attempts on a Sunday (the office's normal closed day).
    Foreign attempts (outside the United States) are split out, because no employee
    ever logged in successfully from abroad, so that traffic is not staff activity.
    """
    hol = pd.to_datetime(list(HOLIDAYS))
    daily = log.groupby("Date").agg(Attempts=("LogEntry", "size"),
                                    Successful=("Success", "sum"),
                                    Foreign=("Country", lambda c: int((c != "United States").sum())),
                                    Users=("UserName", "nunique"))
    ok_users = log[log["Success"]].groupby("Date")["UserName"].nunique()
    daily["SuccessfulUsers"] = ok_users.reindex(daily.index).fillna(0).astype(int)
    daily["Successful"] = daily["Successful"].astype(int)
    daily["DayOfWeek"] = daily.index.day_name()
    ordinary = daily[~daily.index.isin(hol)]
    base = ordinary.groupby("DayOfWeek")["Attempts"].agg(["mean", "size"])
    base_ok = ordinary.groupby("DayOfWeek")["Successful"].mean()
    sunday = ordinary.loc[ordinary["DayOfWeek"] == "Sunday", "Attempts"].mean()

    ids = np.sort(log["LogEntry"].to_numpy())
    missing = np.setdiff1d(np.arange(ids[0], ids[-1] + 1), ids)
    s = log.sort_values("LogEntry")
    nxt = s.set_index("LogEntry")["Date"]
    miss_dates = nxt.reindex(ids[np.searchsorted(ids, missing)]).to_numpy()
    miss_by_day = pd.Series(1, index=pd.to_datetime(miss_dates)).groupby(level=0).sum()

    rows = []
    for d, name in HOLIDAYS.items():
        d = pd.Timestamp(d)
        if not (log["Date"].min() <= d <= log["Date"].max()):
            continue   # outside the log: no data, not "zero logins"
        r = daily.loc[d] if d in daily.index else None
        att = int(r["Attempts"]) if r is not None else 0
        wd = d.day_name()
        b = float(base.loc[wd, "mean"])
        foreign = int(r["Foreign"]) if r is not None else 0
        rows.append({
            "Holiday": name, "Date": f"{d:%Y-%m-%d}", "DayOfWeek": wd,
            "ActualAttempts": att,
            "ActualSuccessful": int(r["Successful"]) if r is not None else 0,
            "ActualFailed": att - (int(r["Successful"]) if r is not None else 0),
            "ForeignAttempts": foreign,
            "USAttempts": att - foreign,
            "UsersWithSuccessfulLogin": int(r["SuccessfulUsers"]) if r is not None else 0,
            "MissingLogEntries": int(miss_by_day.get(d, 0)),
            "BaselineAttempts": round(b, 2),
            "BaselineSuccessful": round(float(base_ok.loc[wd]), 2),
            "BaselineDaysAveraged": int(base.loc[wd, "size"]),
            "BaselineDescription": f"mean of {int(base.loc[wd, 'size'])} other {wd}s (closed holidays excluded)",
            "PctOfBaseline": round(100 * att / b, 2),
            "USPctOfBaseline": round(100 * (att - foreign) / b, 2),
            "SundayReferenceAttempts": round(float(sunday), 2),
            **holiday_detail(log, d),
        })
    return pd.DataFrame(rows)


def holiday_chart(h, path):
    """Grouped bars: each holiday's actual attempts beside its same-weekday baseline.

    The actual bar is split into US traffic and foreign traffic so an attack on the
    day does not look like staff working. The average Sunday is a thin reference line.
    """
    BASE, ACT, ATTACK, INK, INK2, GRID = "#c4c4c4", "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
    x = np.arange(len(h))
    w = 0.38
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.bar(x - w / 2 - 0.01, h["USAttempts"], w, color=ACT, label="Actual attempts (US)", zorder=2)
    ax.bar(x - w / 2 - 0.01, h["ForeignAttempts"], w, bottom=h["USAttempts"], color=ATTACK,
           label="Actual attempts (foreign — attack traffic)", zorder=2)
    ax.bar(x + w / 2 + 0.01, h["BaselineAttempts"], w, color=BASE,
           label="Expected: average of the same weekday", zorder=2)
    sun = h["SundayReferenceAttempts"].iloc[0]
    ax.axhline(sun, color=INK2, lw=1, zorder=3)
    ax.text(-0.55, sun + 120, f"average Sunday: {sun:,.0f}", ha="left", fontsize=8, color=INK2)
    for i, r in h.iterrows():
        lbl = (f"{r['ActualAttempts']:,}\n({r['USAttempts']:,} US)" if r["ForeignAttempts"]
               else f"{r['ActualAttempts']:,}")
        ax.text(i - w / 2 - 0.01, r["ActualAttempts"] + 120, lbl,
                ha="center", va="bottom", fontsize=9, color=INK, fontweight="bold")
        ax.text(i + w / 2 + 0.01, r["BaselineAttempts"] + 120, f"{r['BaselineAttempts']:,.0f}",
                ha="center", fontsize=9, color=INK2)
        if r["ForeignAttempts"] > 0.5 * r["ActualAttempts"]:
            ax.text(i - w / 2 - 0.01, r["ActualAttempts"] / 2, f"{r['ForeignAttempts']:,}\nforeign",
                    ha="center", va="center", fontsize=8, color="white", fontweight="bold")
    ax.set_xticks(x, [f"{r.Holiday}\n{pd.Timestamp(r.Date):%a %b %-d}" for r in h.itertuples()])
    ax.set_ylabel("Login attempts", color=INK2, fontsize=9)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.yaxis.grid(True, color=GRID, lw=1, zorder=0)
    ax.set_ylim(0, max(h["BaselineAttempts"].max(), h["ActualAttempts"].max()) * 1.15)
    ax.set_xlim(-0.6, len(h) - 0.4)
    ax.tick_params(length=0, labelsize=9, colors=INK2)
    ax.tick_params(axis="x", labelsize=10, colors=INK)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    fig.suptitle("Closed-holiday logins vs. an ordinary day", x=0.02, ha="left",
                 fontsize=13, fontweight="bold", color=INK)
    ax.set_title("Actual attempts on each closed holiday beside the average for the same weekday",
                 loc="left", fontsize=9, color=INK2, pad=34)
    ax.legend(frameon=False, fontsize=8, loc="lower left", bbox_to_anchor=(0, 1.015), ncol=3,
              handlelength=1.2, borderaxespad=0)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def part5_holidays(log, F):
    F.h("Part 5 — Closed-holiday logins")
    h = holiday_summary(log)
    h.to_csv(ROOT / "holiday_summary.csv", index=False)
    holiday_chart(h, OUT / "holiday_logins_vs_baseline.png")

    F.p("The company is closed on " + ", ".join(f"{n} ({pd.Timestamp(d):%-m/%-d})"
                                               for d, n in HOLIDAYS.items()) + ".")
    F.p("**Expectation:** far fewer logins than an ordinary day. **Baseline used:** the mean "
        "number of attempts on the same weekday across every other date in the log, with the "
        "closed holidays excluded (e.g. Memorial Day vs. the other Mondays). The average Sunday is "
        "shown as a closed-day reference. Foreign attempts are split out because no employee "
        "ever logged in successfully from outside the United States.")
    F.table(h.drop(columns=["BaselineDescription"]))
    F.p("![Closed-holiday logins vs. same-weekday baseline](output/holiday_logins_vs_baseline.png)")
    F.p()
    F.kv("Total attempts on the four closed holidays", fmt(int(h["ActualAttempts"].sum())))
    F.kv("Total expected (sum of baselines)", fmt(float(h["BaselineAttempts"].sum())))
    F.kv("Total attempts excluding foreign traffic", fmt(int(h["USAttempts"].sum())))
    F.kv("Holidays below 5% of baseline (US traffic only)",
         ", ".join(h.loc[h["USPctOfBaseline"] < 5, "Holiday"]))
    big = h[h["ForeignAttempts"] > 0.5 * h["ActualAttempts"]]
    for r in big.itertuples():
        f = log[(log["Date"] == pd.Timestamp(r.Date)) & (log["Country"] != "United States")]
        tgt = f["UserName"].value_counts()
        F.kv(f"{r.Holiday} foreign traffic",
             f"{fmt(r.ForeignAttempts)} attempts ({100 * r.ForeignAttempts / r.ActualAttempts:.2f}% of the day), "
             f"{int((f['LoginSuccess'] == 'Success').sum())} successful, from "
             f"{', '.join(f['Country'].unique())}, {f['LoginTime'].min()}–{f['LoginTime'].max()}, "
             f"targeting {tgt.index[0]} ({fmt(int(tgt.iloc[0]))} attempts)")
    hu = (log[log["Date"].isin(pd.to_datetime(list(HOLIDAYS))) & log["Success"]]
          .groupby("UserName").agg(HolidaySuccessfulLogins=("LogEntry", "size"),
                                   ClosedHolidaysLoggedIn=("Date", "nunique"))
          .sort_values(["HolidaySuccessfulLogins", "UserName"], ascending=[False, True]))
    hu.to_csv(OUT / "holiday_logins_by_user.csv")
    F.kv("Distinct users with a successful login on a closed holiday", fmt(len(hu)))
    F.kv("Users who logged in on all four closed holidays",
         ", ".join(hu.index[hu["ClosedHolidaysLoggedIn"] == len(h)]) or "none")
    F.table(hu.head(TOP_N), index=True)
    F.h("Breakdown: who, where from, and when", 3)
    F.p("Added because the summary alone shows Independence Day does not match the expectation "
        "but not why. These break each closed holiday down by user, by country and by hour.")
    by_user, by_country, by_hour = holiday_breakdowns(log)
    by_user.to_csv(OUT / "holiday_breakdown_by_user.csv", index=False)
    by_country.to_csv(OUT / "holiday_breakdown_by_country.csv", index=False)
    by_hour.to_csv(OUT / "holiday_breakdown_by_hour.csv")
    F.table(h[["Holiday", "DistinctUsernames", "DistinctIPs", "Countries", "TopCountry",
               "TopCountryAttempts", "MostFailedUser", "MostFailedUserFailures",
               "MostFailedUserShareOfFailures", "FailureRatePct", "BusiestHour",
               "BusiestHourAttempts", "FirstAttempt", "LastAttempt"]])
    F.h("Attempts by country on each closed holiday", 4)
    bc = (by_country.pivot_table(index="Country", columns="Holiday", values="Attempts",
                                 aggfunc="sum", observed=False)
                    .reindex(columns=list(HOLIDAYS.values())).fillna(0).astype(int))
    F.table(bc.loc[bc.sum(axis=1).sort_values(ascending=False).index], index=True)
    F.h("Top 5 usernames by attempts on each closed holiday", 4)
    F.table(by_user.groupby("Holiday", observed=True).head(5))
    F.h("Attempts by hour of day on each closed holiday", 4)
    F.table(by_hour[by_hour.sum(axis=1) > 0], index=True)
    F.p("Breakdowns saved as `output/holiday_breakdown_by_user.csv`, "
        "`output/holiday_breakdown_by_country.csv` and `output/holiday_breakdown_by_hour.csv`.")
    F.p()
    F.p("Saved as `holiday_summary.csv` (with the baseline used) and "
        "`output/holiday_logins_by_user.csv`.")


# --------------------------------------------------------------------------
# Part 6 — Travel distance (impossible travel)
# --------------------------------------------------------------------------
def consecutive_us_pairs(log):
    """Every pair of consecutive U.S. login attempts by the same username.

    U.S. attempts only (foreign traffic is attack traffic, handled elsewhere). All
    attempts count, successful or failed: a failed attempt still places someone at that
    location. Distance is the haversine great-circle distance between the two
    coordinates, in miles (Earth radius 3,958.8 mi).
    """
    us = log[log["Country"] == "United States"].sort_values(["UserName", "Timestamp", "LogEntry"])
    g = us.groupby("UserName")
    prev = {c: g[c].shift() for c in ("LogEntry", "Timestamp", "IPAddress", "State",
                                      "Latitude", "Longitude", "LoginSuccess")}
    p = pd.DataFrame({
        "UserName": us["UserName"],
        "PrevLogEntry": prev["LogEntry"], "PrevDate": prev["Timestamp"].dt.strftime("%Y-%m-%d"),
        "PrevTime": prev["Timestamp"].dt.strftime("%H:%M:%S"), "PrevLoginSuccess": prev["LoginSuccess"],
        "PrevIPAddress": prev["IPAddress"], "PrevState": prev["State"],
        "PrevLatitude": prev["Latitude"], "PrevLongitude": prev["Longitude"],
        "LogEntry": us["LogEntry"], "Date": us["Timestamp"].dt.strftime("%Y-%m-%d"),
        "Time": us["LoginTime"], "LoginSuccess": us["LoginSuccess"],
        "IPAddress": us["IPAddress"], "State": us["State"],
        "Latitude": us["Latitude"], "Longitude": us["Longitude"],
        "_t0": prev["Timestamp"], "_t1": us["Timestamp"],
    }).dropna(subset=["PrevLogEntry"])
    p["PrevLogEntry"] = p["PrevLogEntry"].astype(int)
    p["DistanceMiles"] = haversine_miles(p["PrevLatitude"], p["PrevLongitude"],
                                         p["Latitude"], p["Longitude"]).round(1)
    p["ElapsedHours"] = ((p["_t1"] - p["_t0"]).dt.total_seconds() / 3600).round(2)
    p["ImpliedMPH"] = (p["DistanceMiles"] / p["ElapsedHours"].replace(0, np.nan)).round(1)
    p["SameDay"] = p["PrevDate"] == p["Date"]
    p["DriveHoursNeeded"] = (p["DistanceMiles"] / TRAVEL_DRIVE_MPH).round(2)
    p["FlightHoursNeeded"] = (TRAVEL_FLIGHT_OVERHEAD_H + p["DistanceMiles"] / TRAVEL_FLIGHT_MPH).round(2)
    return p.drop(columns=["_t0", "_t1"]).reset_index(drop=True)


def distance_flags(pairs):
    """Pairs whose move could not have been driven in the time available.

    Flag when DistanceMiles >= TRAVEL_MIN_MILES and ElapsedHours < DriveHoursNeeded
    (i.e. ImpliedMPH > TRAVEL_DRIVE_MPH). Each flag also records whether even a flight
    (with airport overhead) would have been too slow.
    """
    f = pairs[(pairs["DistanceMiles"] >= TRAVEL_MIN_MILES)
              & (pairs["ElapsedHours"] < pairs["DriveHoursNeeded"])].copy()
    f["PossibleByFlight"] = f["ElapsedHours"] >= f["FlightHoursNeeded"]
    f["FlagReason"] = np.where(
        f["PossibleByFlight"],
        "Too far to drive in the time available; only possible by flying",
        "Too far even to fly in the time available (impossible travel)")
    return f.sort_values(["ImpliedMPH", "UserName"], ascending=[False, True]).reset_index(drop=True)


def distance_chart(pairs, flags, path):
    """Elapsed time (x, log scale) vs distance (y) for every U.S. pair that moved 100+ mi.

    Ordinary pairs are gray, flagged pairs orange. The 65-mph driving limit and the
    flight limit are drawn as lines, so a flagged pair visibly sits above the
    driving line (too far for the time) and the region above the flight line is
    physically impossible.
    """
    ACCENT, MUTED, INK, INK2, GRID = "#f47230", "#bdbdbd", "#191919", "#666666", "#e6e6e6"
    moved = pairs[pairs["DistanceMiles"] >= TRAVEL_MIN_MILES]
    ok = moved.merge(flags[["PrevLogEntry", "LogEntry"]], how="left", indicator=True)
    ok = ok[ok["_merge"] == "left_only"]
    fig, ax = plt.subplots(figsize=(9, 5.8))
    ax.scatter(ok["ElapsedHours"], ok["DistanceMiles"], s=14, color=MUTED, alpha=0.7,
               linewidths=0, label=f"Not flagged ({len(ok):,} pairs)", zorder=2)
    ax.scatter(flags["ElapsedHours"], flags["DistanceMiles"], s=34, color=ACCENT,
               edgecolors="white", linewidths=0.8,
               label=f"Flagged: too far to drive ({len(flags):,} pairs)", zorder=3)
    hrs = np.logspace(np.log10(0.5), np.log10(max(moved["ElapsedHours"].max(), 200)), 300)
    ax.plot(hrs, TRAVEL_DRIVE_MPH * hrs, color=INK2, lw=1, zorder=1)
    fl = TRAVEL_FLIGHT_MPH * np.clip(hrs - TRAVEL_FLIGHT_OVERHEAD_H, 0, None)
    ax.plot(hrs, fl, color=INK, lw=1, zorder=1)
    ax.fill_between(hrs, fl, 2100, color="#f6d5c4", alpha=0.35, zorder=0, lw=0)
    ax.text(26, 1250, f"driving limit\n({TRAVEL_DRIVE_MPH} mph, no stops)",
            fontsize=8, color=INK2, ha="left", va="center")
    ax.text(1.08, 1900, "impossible\neven by air", fontsize=8, color=INK2, va="top")
    ax.text(6.4, 1450, f"flight limit\n({TRAVEL_FLIGHT_OVERHEAD_H} h airport time\n+ {TRAVEL_FLIGHT_MPH} mph)",
            fontsize=8, color=INK, ha="left", va="center")
    ax.set_xscale("log")
    ticks = [1, 2, 4, 8, 12, 24, 48, 96, 168]
    ax.set_xticks(ticks, ["1 h", "2 h", "4 h", "8 h", "12 h", "1 day", "2 days", "4 days", "1 week"])
    ax.minorticks_off()
    ax.set_xlim(1, max(moved["ElapsedHours"].max() * 1.2, 200))
    ax.set_ylim(0, 2000)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f} mi"))
    ax.grid(True, color=GRID, lw=1, zorder=0)
    ax.tick_params(length=0, labelsize=9, colors=INK2)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.set_xlabel("Time since the user's previous login (log scale)", color=INK2, fontsize=9)
    ax.set_ylabel("Distance from the previous login", color=INK2, fontsize=9)
    fig.suptitle("Distance vs. time between consecutive U.S. logins", x=0.02, ha="left",
                 fontsize=13, fontweight="bold", color=INK)
    ax.set_title(f"Every pair that moved {TRAVEL_MIN_MILES}+ miles. Points above the driving line "
                 f"could only be done by plane.", loc="left", fontsize=9, color=INK2, pad=10)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def part6_travel(log, F):
    F.h("Part 6 — Travel distance between consecutive U.S. logins")
    pairs = consecutive_us_pairs(log)
    flags = distance_flags(pairs)
    flags.to_csv(ROOT / "distance_flags.csv", index=False)
    distance_chart(pairs, flags, OUT / "distance_vs_time.png")

    F.p(f"**Data:** every pair of consecutive U.S. login attempts (successful or failed) by the "
        f"same username, sorted by date and time. **Distance:** haversine great-circle distance "
        f"between the two latitude/longitude points, in miles.")
    F.p(f"**Expectation:** a person's next login should be somewhere they could reasonably have "
        f"*driven* to in the time since their last one. **Flag rule:** the two logins are at least "
        f"{TRAVEL_MIN_MILES} miles apart **and** the elapsed time is shorter than driving the "
        f"distance at a sustained {TRAVEL_DRIVE_MPH} mph with no stops (implied speed > "
        f"{TRAVEL_DRIVE_MPH} mph). Such a move could only have been made by flying. Moves under "
        f"{TRAVEL_MIN_MILES} miles are ignored because the coordinates are approximate IP "
        f"locations. Each flag also records whether even a flight ({TRAVEL_FLIGHT_OVERHEAD_H} h "
        f"of airport time + {TRAVEL_FLIGHT_MPH} mph) could have made it.")
    moved = pairs["DistanceMiles"] > 0
    F.kv("Consecutive U.S. login pairs evaluated", fmt(len(pairs)))
    F.kv("Pairs where the location changed", fmt(int(moved.sum())))
    F.kv("Location changes within the same day", fmt(int((moved & pairs["SameDay"]).sum())))
    F.kv(f"Pairs {TRAVEL_MIN_MILES}+ miles apart", fmt(int((pairs["DistanceMiles"] >= TRAVEL_MIN_MILES).sum())))
    F.kv("Pairs flagged", f"**{fmt(len(flags))}**")
    F.kv("Flagged pairs on the same day", f"**{fmt(int(flags['SameDay'].sum()))}**")
    F.kv("Flagged pairs impossible even by air", fmt(int((~flags["PossibleByFlight"]).sum())))
    F.kv("Distinct usernames flagged", fmt(flags["UserName"].nunique()))
    if len(flags):
        fu = (flags.groupby("UserName")
                   .agg(FlaggedPairs=("LogEntry", "size"),
                        Route=("State", lambda x: " ↔ ".join(sorted(set(x) | set(
                            flags.loc[x.index, "PrevState"]))) ),
                        MedianMiles=("DistanceMiles", "median"),
                        MinElapsedHours=("ElapsedHours", "min"),
                        MaxImpliedMPH=("ImpliedMPH", "max"),
                        FirstFlag=("Date", "min"), LastFlag=("Date", "max"))
                   .sort_values("FlaggedPairs", ascending=False))
        F.h("Flagged usernames", 3)
        F.table(fu, index=True)
        F.h("The 10 fastest flagged pairs", 3)
        F.table(flags.head(10)[["UserName", "PrevDate", "PrevTime", "PrevState", "Date", "Time",
                                "State", "DistanceMiles", "ElapsedHours", "ImpliedMPH",
                                "DriveHoursNeeded", "FlightHoursNeeded", "SameDay"]])
    F.p("![Distance vs. time between consecutive U.S. logins](output/distance_vs_time.png)")
    F.p()
    F.h("How the count depends on the speed threshold", 3)
    far = pairs[pairs["DistanceMiles"] >= TRAVEL_MIN_MILES]
    sens = pd.DataFrame(
        {"Implied speed above": f"{t} mph", "Pairs flagged": int((far["ImpliedMPH"] > t).sum()),
         "Usernames": int(far.loc[far["ImpliedMPH"] > t, "UserName"].nunique()),
         "Same day": int(far.loc[far["ImpliedMPH"] > t, "SameDay"].sum())}
        for t in (45, 55, 60, 65, 75, 100, 200, 500))
    F.table(sens)
    F.p("Saved as `distance_flags.csv` (one row per flagged pair: the user, both logins' LogEntry, "
        "date, time, success, IP, state and coordinates, plus distance, elapsed hours, implied "
        "speed, hours needed to drive or fly, same-day flag and reason).")


# --------------------------------------------------------------------------
# Part 7 — Extra raw material for independent exploration
# --------------------------------------------------------------------------
def locations_without_employees(log, emp):
    """Every country, and every U.S. state, with its login activity and employee presence.

    The employee file has no location, so "where the company has employees" is measured
    from the log: a location has employees if at least one employee username logged in
    SUCCESSFULLY from there. A location with none has no employee presence.
    """
    l = log.assign(IsEmployee=log["UserName"].isin(emp["UserName"]))
    l["EmpOK"] = l["IsEmployee"] & l["Success"]

    def summarise(df, key):
        t = df.groupby(key).agg(
            Attempts=("LogEntry", "size"), Successful=("Success", "sum"),
            Usernames=("UserName", "nunique"),
            EmployeesWithSuccessfulLogin=("UserName", lambda u: int(df.loc[u.index][df.loc[u.index, "EmpOK"]]["UserName"].nunique())),
            IPAddresses=("IPAddress", "nunique"),
            FirstSeen=("Date", "min"), LastSeen=("Date", "max"),
            TargetedUsernames=("UserName", lambda u: ", ".join(u.value_counts().index[:3])))
        t["Successful"] = t["Successful"].astype(int)
        t["Failed"] = t["Attempts"] - t["Successful"]
        t["HasEmployees"] = t["EmployeesWithSuccessfulLogin"] > 0
        t["FirstSeen"] = t["FirstSeen"].dt.strftime("%Y-%m-%d")
        t["LastSeen"] = t["LastSeen"].dt.strftime("%Y-%m-%d")
        return t.reset_index().sort_values(["HasEmployees", "Attempts", key], ascending=[True, False, True])

    countries = summarise(l, "Country")
    states = summarise(l[l["Country"] == "United States"], "State")
    return countries, states


def global_impossible_travel(log):
    """Consecutive attempts by the same username, any country, that no traveller could make.

    Flag when the two attempts are TRAVEL_MIN_MILES+ apart and the time between them is
    shorter than flying there: TRAVEL_FLIGHT_OVERHEAD_H hours + distance / TRAVEL_FLIGHT_MPH.
    """
    s = log.sort_values(["UserName", "Timestamp", "LogEntry"])
    g = s.groupby("UserName")
    p = pd.DataFrame({
        "UserName": s["UserName"],
        "PrevLogEntry": g["LogEntry"].shift(), "PrevTimestamp": g["Timestamp"].shift(),
        "PrevCountry": g["Country"].shift(), "PrevState": g["State"].shift(),
        "PrevIPAddress": g["IPAddress"].shift(), "PrevLoginSuccess": g["LoginSuccess"].shift(),
        "PrevLat": g["Latitude"].shift(), "PrevLon": g["Longitude"].shift(),
        "LogEntry": s["LogEntry"], "Timestamp": s["Timestamp"], "Country": s["Country"],
        "State": s["State"], "IPAddress": s["IPAddress"], "LoginSuccess": s["LoginSuccess"],
        "Lat": s["Latitude"], "Lon": s["Longitude"],
    }).dropna(subset=["PrevLogEntry"])
    p["DistanceMiles"] = haversine_miles(p["PrevLat"], p["PrevLon"], p["Lat"], p["Lon"]).round(1)
    p["ElapsedMinutes"] = ((p["Timestamp"] - p["PrevTimestamp"]).dt.total_seconds() / 60).round(1)
    p["FlightMinutesNeeded"] = (60 * (TRAVEL_FLIGHT_OVERHEAD_H + p["DistanceMiles"] / TRAVEL_FLIGHT_MPH)).round(1)
    p["ImpliedMPH"] = (p["DistanceMiles"] / (p["ElapsedMinutes"] / 60).replace(0, np.nan)).round(1)
    p["SameDay"] = p["PrevTimestamp"].dt.date == p["Timestamp"].dt.date
    f = p[(p["DistanceMiles"] >= TRAVEL_MIN_MILES) & (p["ElapsedMinutes"] < p["FlightMinutesNeeded"])].copy()
    f["PrevLogEntry"] = f["PrevLogEntry"].astype(int)
    f["PrevDate"] = f["PrevTimestamp"].dt.strftime("%Y-%m-%d")
    f["PrevTime"] = f["PrevTimestamp"].dt.strftime("%H:%M:%S")
    f["Date"] = f["Timestamp"].dt.strftime("%Y-%m-%d")
    f["Time"] = f["Timestamp"].dt.strftime("%H:%M:%S")
    cols = ["UserName", "PrevLogEntry", "PrevDate", "PrevTime", "PrevCountry", "PrevState",
            "PrevIPAddress", "PrevLoginSuccess", "LogEntry", "Date", "Time", "Country", "State",
            "IPAddress", "LoginSuccess", "DistanceMiles", "ElapsedMinutes", "FlightMinutesNeeded",
            "ImpliedMPH", "SameDay"]
    return f[cols].sort_values(["UserName", "PrevDate", "PrevTime"]).reset_index(drop=True)


def ip_sharing(log, emp):
    """Usernames per IP address, and IP addresses per username, with failure rates."""
    ip = (log.groupby("IPAddress")
             .agg(Usernames=("UserName", "nunique"), Attempts=("LogEntry", "size"),
                  Successful=("Success", "sum"), Country=("Country", "first"),
                  State=("State", "first"), Countries=("Country", "nunique"))
             .reset_index())
    ip["Successful"] = ip["Successful"].astype(int)
    ip["FailureRatePct"] = (100 * (1 - ip["Successful"] / ip["Attempts"])).round(2)
    ip = ip.sort_values(["Usernames", "Attempts", "IPAddress"], ascending=[False, False, True])
    us = (log.groupby("UserName")
             .agg(IPAddresses=("IPAddress", "nunique"), Attempts=("LogEntry", "size"),
                  Successful=("Success", "sum"), Countries=("Country", "nunique"),
                  ForeignIPs=("IPAddress", lambda x: int(log.loc[x.index][log.loc[x.index, "Country"] != "United States"]["IPAddress"].nunique())))
             .reset_index())
    us["Successful"] = us["Successful"].astype(int)
    us["FailureRatePct"] = (100 * (1 - us["Successful"] / us["Attempts"])).round(2)
    us["IsEmployee"] = us["UserName"].isin(emp["UserName"])
    us = us.sort_values(["IPAddresses", "UserName"], ascending=[False, True])
    return ip, us


def part7_own(log, emp, F):
    F.h("Part 7 — Our own checks")

    # 1. Locations with no employees ------------------------------------------------
    F.h("7a. Logins from places where the company has no employees", 3)
    F.p("The employee file has no locations, so a place counts as having employees if at "
        "least one employee username logged in **successfully** from it.")
    countries, states = locations_without_employees(log, emp)
    countries.to_csv(OUT / "part7_locations_by_country.csv", index=False)
    states.to_csv(OUT / "part7_locations_by_us_state.csv", index=False)
    none_c = countries[~countries["HasEmployees"]]
    F.kv("Countries in the log", fmt(len(countries)))
    F.kv("Countries with no employees", f"{fmt(len(none_c))} — {fmt(int(none_c['Attempts'].sum()))} "
         f"attempts, {fmt(int(none_c['Successful'].sum()))} successful")
    F.kv("U.S. states in the log", fmt(len(states)))
    F.kv("U.S. states with no employees", fmt(int((~states["HasEmployees"]).sum())))
    nonstd = sorted(set(states["State"]) - US_STATES)
    F.kv("U.S. 'State' values that are not a state or D.C.", ", ".join(nonstd) or "none")
    F.kv("Usernames behind the no-employee-country attempts",
         ", ".join(f"{u} ({fmt(n)})" for u, n in
                   log[log["Country"].isin(none_c["Country"])]["UserName"].value_counts().items()))
    F.table(none_c.drop(columns=["HasEmployees"]).head(TOP_N))
    F.p(f"Top {TOP_N} shown. All countries: `output/part7_locations_by_country.csv`; U.S. states: "
        "`output/part7_locations_by_us_state.csv`.")

    # 2. Impossible travel (any country) ---------------------------------------------
    F.h("7b. Impossible travel — any country", 3)
    F.p(f"Consecutive attempts by the same username, in any country, at least {TRAVEL_MIN_MILES} "
        f"miles apart with less time between them than a flight would take "
        f"({TRAVEL_FLIGHT_OVERHEAD_H} h of airport time + {TRAVEL_FLIGHT_MPH} mph). Unlike Part 6, "
        "foreign attempts are included and the test is *impossible even by air*.")
    it = global_impossible_travel(log)
    it.to_csv(OUT / "part7_impossible_travel.csv", index=False)
    F.kv("Pairs flagged", fmt(len(it)))
    F.kv("...on the same day", fmt(int(it["SameDay"].sum())))
    F.kv("...between two different countries", fmt(int((it["PrevCountry"] != it["Country"]).sum())))
    if len(it):
        F.kv("Median minutes between the two attempts", f"{it['ElapsedMinutes'].median():.1f}")
        F.kv("Median distance", f"{it['DistanceMiles'].median():,.0f} miles")
        by = (it.groupby("UserName")
                .agg(Pairs=("LogEntry", "size"), SameDay=("SameDay", "sum"),
                     MedianMinutes=("ElapsedMinutes", "median"), MaxMiles=("DistanceMiles", "max"),
                     SuccessfulAfterJump=("LoginSuccess", lambda x: int((x == "Success").sum())))
                .sort_values("Pairs", ascending=False))
        by["SameDay"] = by["SameDay"].astype(int)
        F.table(by, index=True)
        single = it[it["UserName"].map(it["UserName"].value_counts()) <= 3]
        if len(single):
            F.p("Users with only a few flagged pairs:")
            F.table(single[["UserName", "PrevDate", "PrevTime", "PrevCountry", "PrevState",
                            "PrevLoginSuccess", "Date", "Time", "Country", "State",
                            "LoginSuccess", "DistanceMiles", "ElapsedMinutes",
                            "FlightMinutesNeeded"]])
    F.p("Full list: `output/part7_impossible_travel.csv`")

    # 3. IP sharing -----------------------------------------------------------------
    F.h("7c. One IP used by many usernames / one username from many IPs", 3)
    ip, us = ip_sharing(log, emp)
    ip.to_csv(OUT / "part7_usernames_per_ip.csv", index=False)
    us.to_csv(OUT / "part7_ips_per_username.csv", index=False)
    med = float(us["IPAddresses"].median())
    typical_max = int(us.loc[us["IPAddresses"] <= 2 * med, "IPAddresses"].max())
    F.kv("IP addresses in the log", fmt(len(ip)))
    F.kv("IPs used by exactly one username", fmt(int((ip["Usernames"] == 1).sum())))
    big = ip[ip["Usernames"] >= 100]
    F.kv("IPs used by 100+ usernames",
         f"{len(big)} — all in {', '.join(big['State'].unique())}, failure rates "
         f"{big['FailureRatePct'].min():.2f}–{big['FailureRatePct'].max():.2f}% (overall "
         f"{failed_login_percentage(log):.2f}%)")
    F.kv("IPs with a 100% failure rate", f"{fmt(int((ip['FailureRatePct'] == 100).sum()))} "
         f"(countries: {', '.join(sorted(ip.loc[ip['FailureRatePct'] == 100, 'Country'].unique())[:6])}…)")
    F.kv("U.S. IPs with a 100% failure rate", fmt(int(((ip["FailureRatePct"] == 100) & (ip["Country"] == "United States")).sum())))
    F.kv("IPs that appear in more than one country", fmt(int((ip["Countries"] > 1).sum())))
    bins = pd.cut(ip["Usernames"], [0, 1, 2, 5, 10, 50, 100, 1000],
                  labels=["1", "2", "3–5", "6–10", "11–50", "51–100", "100+"])
    dist = (ip.groupby(bins, observed=False)
              .agg(IPs=("IPAddress", "size"), Attempts=("Attempts", "sum"),
                   Successful=("Successful", "sum")))
    dist["FailureRatePct"] = (100 * (1 - dist["Successful"] / dist["Attempts"])).round(2)
    dist.index.name = "Usernames per IP"
    F.table(dist, index=True)
    F.p()
    F.kv("Median IP addresses per username", f"{med:.0f}")
    F.kv("Most IPs used by any ordinary username", fmt(typical_max))
    outl = us[us["IPAddresses"] > 2 * med]
    F.kv(f"Usernames with more than twice the median ({2 * med:.0f}+ IPs)", fmt(len(outl)))
    F.table(outl[["UserName", "IsEmployee", "IPAddresses", "ForeignIPs", "Countries",
                  "Attempts", "Successful", "FailureRatePct"]])
    F.p("Full lists: `output/part7_usernames_per_ip.csv`, `output/part7_ips_per_username.csv`")

    # Context: hour of day
    hours = log["Timestamp"].dt.hour
    hr = log.groupby(hours).agg(Attempts=("LogEntry", "size"), Successes=("Success", "sum"))
    hr.index.name = "Hour"
    hr["Successes"] = hr["Successes"].astype(int)
    hr["FailureRate"] = (1 - hr["Successes"] / hr["Attempts"]).round(4)
    hr.to_csv(OUT / "logins_by_hour.csv")
    F.h("Context: attempts by hour of day", 3)
    F.table(hr, index=True)


# --------------------------------------------------------------------------
def main():
    OUT.mkdir(exist_ok=True)
    log, emp = load()
    F = Facts()
    F.p("# FACTS — computed by bot.py")
    F.p()
    F.p(f"_Generated {date.today():%Y-%m-%d} by `python3 bot.py`. Do not hand-edit; re-run the bot._")
    F.p()
    F.p(f"Config: INACTIVE_DAYS={INACTIVE_DAYS}, TRAVEL_MIN_MILES={TRAVEL_MIN_MILES}, "
        f"TRAVEL_DRIVE_MPH={TRAVEL_DRIVE_MPH}, TRAVEL_FLIGHT_MPH={TRAVEL_FLIGHT_MPH}, "
        f"TRAVEL_FLIGHT_OVERHEAD_H={TRAVEL_FLIGHT_OVERHEAD_H}, holidays={len(HOLIDAYS)}")
    F.p()
    F.p("Rule: NULL is not zero. Where a join or lookup leaves a field with no value, it stays "
        "NULL and is excluded from that calculation — it is never treated as 0.")

    part1_overview(log, emp, F)
    part2_day_of_week(log, F)
    part3_access(log, emp, F)
    part4_deleted(log, F)
    part5_holidays(log, F)
    part6_travel(log, F)
    part7_own(log, emp, F)

    F.write(FACTS)
    print(f"Wrote {FACTS.name} and {len(list(OUT.iterdir()))} files in {OUT.name}/")


if __name__ == "__main__":
    main()
