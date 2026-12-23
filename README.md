# Web Tours – QA Automation Project

## 1. Project Overview

This project focuses on testing **Web Tours**, a web-based flight reservation application.

The main objective is to design and execute manual and automated test scenarios, identify potential application defects, document the results, and integrate the automated test suite into a Jenkins CI pipeline.

The project is divided into two parts:

- **Part 1:** Test management using Jira and Xray.
- **Part 2:** Test automation using Python, Playwright, pytest, GitHub, and Jenkins.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Web Tours | Application under test |
| Python | Test automation programming language |
| Playwright | Browser automation |
| pytest | Test execution and organization |
| Chromium | Browser used for automated tests |
| Jira Cloud | Project and user story management |
| Xray | Test management and execution |
| Git / GitHub | Source code version control |
| Jenkins | Continuous integration and test execution |
| XML / CSV / Markdown | Test reports and documentation |

## 3. Application Installation and Configuration

### Prerequisites

- Java JDK 8
- Strawberry Perl 5.10.1.0
- Python 3
- Git
- Jenkins
- A Web Tours installation package

### Start Web Tours

The application is installed locally.

To start the server:

1. Open the Web Tours installation directory.
2. Navigate to `D:\Web Tours 1.0\WebTours`.
3. Execute `StartServer.bat`.
4. Open the application in your browser:

http://127.0.0.1:1080/WebTours/index.htm

The Web Tours server must be running before executing the automated tests.

## 4. Project Structure

```text
webtours-project/
│
├── tests/
│   ├── test_registration.py
│   ├── test_login.py
│   ├── test_search.py
│   ├── test_payment.py
│   └── test_itinerary.py
│
├── tools/
│   ├── build_docs.py
│   └── ...
│
├── docs/
│   ├── BUG_REPORT.md
│   ├── test_cases.csv
│   └── user_stories.csv
│
├── evidence/
│   └── screenshots of failed tests
│
├── cases.py
├── requirements.txt
├── pytest.ini
├── Jenkinsfile
├── run_all.ps1
├── README.md
└── .env.example
```

## 5. Test Strategy

The project contains 20 automated test scenarios distributed across five application modules.

Four testing categories are used:

- **FT – Functional Testing:** Verify that application features work correctly.
- **ET – Error Testing:** Verify application behavior when invalid information is provided.
- **BT – Boundary Testing:** Verify validation at boundary values.
- **PT – Permission Testing:** Verify access control and protection of restricted information.

### Application modules

| Module | Description |
|---|---|
| Registration | User account creation |
| Login | User authentication |
| Search | Flight search |
| Payment | Flight payment |
| Itinerary | Reservation and itinerary management |

Each module contains test scenarios selected according to the relevant testing categories.

## 6. Install Python Dependencies

Open a terminal in the project directory:

```cmd
cd C:\Users\ghass\Downloads\webtours-project
```

Install dependencies:

```cmd
python -m pip install -r requirements.txt
```

Install the Chromium browser:

```cmd
python -m playwright install chromium
```

The dependencies are defined in `requirements.txt`:

```text
playwright
pytest
requests
```

## 7. Execute Automated Tests

Make sure the Web Tours server is running.

Execute the complete test suite:

```cmd
python -m pytest
```

Generate a JUnit XML report:

```cmd
python -m pytest --junitxml=results.xml
```

Generate the project documentation and CSV reports:

```cmd
python tools\build_docs.py
```

Generated reports are available in the `docs/` directory.

Screenshots collected during failed test scenarios are stored in `evidence/`.

## 8. Jira and Xray Integration

Jira and Xray are used to organize and manage the test activities.

The project includes:

- 5 User Stories.
- 20 Xray test cases.
- A Test Plan: `WTQA-27`.
- A Test Execution: `WTQA-28`.

The automated test results are also imported into Xray to maintain traceability between requirements, test cases, and execution results.

### Configuration

Create a `.env` file based on `.env.example` and configure the required Jira and Xray API credentials.

**Important:** Never commit `.env` or publish API credentials to GitHub.

## 9. Jenkins CI Pipeline

Jenkins executes the automated test suite through the `Jenkinsfile`.

The pipeline contains four stages:

1. **Checkout:** Source code is available in the Jenkins workspace.
2. **Install:** Creates a Python virtual environment, installs dependencies, and installs Chromium.
3. **Check Web Tours:** Checks whether the local Web Tours application is accessible.
4. **Test:** Executes pytest and generates the JUnit XML report.

After execution, Jenkins publishes:

- JUnit test results.
- `results.xml`.
- Screenshots from the `evidence/` directory.

### Run the pipeline

Open the Jenkins job:

`WebTours-QA-Automation`

Click **Build Now** to execute the pipeline.

## 10. Test Execution Results

The latest verified Jenkins execution is Build #2, dated 23 December 2026.

| Result | Number |
|---|---:|
| Total tests | 20 |
| Passed | 11 |
| Failed | 9 |
| Skipped | 0 |

The failed tests reveal potential application defects, including:

- Unauthorized access to itinerary information.
- Password exposure through a URL.
- Insufficient payment input validation.
- Weak password validation.
- Invalid flight search parameters.
- Access to search functionality without authentication.

The failures are documented in `docs/BUG_REPORT.md`, with supporting screenshots in `evidence/`.

**Note:** The test results represent the behavior observed in the tested Web Tours configuration. The expected behavior and identified defects should be reviewed against the project requirements.

## 11. GitHub Repository

The project source code is maintained in GitHub:

https://github.com/Ghassenmarzougui/webtours-qa-automation

Git is used to track project changes, while Jenkins retrieves the repository to execute the automated tests.

## 12. Conclusion

This project demonstrates a complete QA workflow, combining test management, manual test design, automated browser testing, defect identification, reporting, version control, and continuous integration.

The integration of Jira, Xray, Playwright, pytest, GitHub, and Jenkins provides a structured approach to testing the Web Tours flight reservation application.
