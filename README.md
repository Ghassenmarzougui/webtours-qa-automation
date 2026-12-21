# Web Tours test project

## Before the first run (only you can do these)
1. Create a free Jira Cloud site and add the Xray app (trial).
2. Copy `.env.example` to `.env`; add your Jira API token and Xray API key.

## Run everything (PowerShell)
    Set-ExecutionPolicy -Scope Process Bypass
    .\run_all.ps1 -Zip C:\path\to\WebTours.zip
Accept Windows install prompts and sign in to GitHub when the browser opens.
If the script reports missing Jira issue types, add them in the Xray project settings and run `python tools\push_to_jira.py`.

## Notes
- Expected results in `cases.py` are assumed requirements; check them with your teacher.
- Tests use the app's default server options (client-side validation is off).
