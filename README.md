<img src="static/logo.svg" width="56" alt="">

# CareerQuest

A small job board that tells job seekers how well each job fits them, and why. Built with Flask and SQLite in April 2025, made safer and tested in December 2026.

![A job with its score of 70% and the five parts of the score](docs/recommendations.webp)

It runs on your own computer. There is no public copy.

## How to use it

- **Job seekers** fill in a profile (place, hours, work mode, skills, what they need at work) and get the open jobs in order of fit.
- **Companies** add, change and delete their own jobs.
- **Administrators** see all data under `/admin`.

## Run it

You need Python 3.11 or newer.

```sh
git clone https://github.com/Sushan-Adhikari/JobRecommendation
cd JobRecommendation
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python reset_db.py --demo     # new database with made-up jobs, prints the passwords
python app.py                 # http://127.0.0.1:5001
```

`reset_db.py` deletes all data. Leave out `--demo` to start with only the administrator. Set `SECRET_KEY` if you want to stay logged in when the server restarts.

## How the score works

```mermaid
flowchart LR
  p[Profile] --> f
  j[Job] --> f["Five numbers<br>from 0 to 1"]
  f --> s["Weighted sum"] --> l["Jobs in order"]
```

| Part | Weight | Rule |
|---|---:|---|
| Place | 30% | how many of city, state and country are the same |
| Skills | 30% | TF-IDF similarity of your text and the qualifications |
| Work mode | 20% | 100% if you accept it, otherwise 20% |
| Hours | 10% | falls to 0 at ten hours of difference |
| Needs at work | 10% | how many of your needs the job lists |

The weights are fixed numbers in the code, not learned from data, and this repository has no test with real job seekers. So the score is a way to sort jobs and not a chance of getting one. TF-IDF compares words, so “ML” and “machine learning” do not match.

## What changed in 2026

- Anybody could register as an administrator by changing the form. This is no longer possible.
- The API showed names, email addresses and needs at work of every user without a login. Now you only get your own.
- The fixed administrator password and secret key are gone, and links to apply must be web addresses.
- The score was written three times, now once. Packages with known vulnerabilities were updated.

## Test it

```sh
pip install -r requirements-dev.txt
python -m pytest
```

The tests cover signing up, the order of the jobs, the five rules, and who may see or change what.

## Limits

This is a learning project. Before real use it would need email checks, a limit on login attempts, tokens in the forms and a proper web server.

[MIT](LICENSE)
