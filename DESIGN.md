## Flow

```mermaid
flowchart TD
    A[CLI: main.py] -->|parse args: log_file, format, report-type, fields| B[Init GeoIpCountryLookup<br/>GeoLite2-Country.mmdb]
    B --> C[Init ApacheLogParser]
    C --> D{Read log file<br/>line by line}
    D --> E[ApacheLogParser.parse line]
    E -->|regex match fails| F[Skip / count as malformed]
    E -->|regex match ok| G[GeoIpCountryLookup.lookup ip → country]
    E --> H[parse_client_info user_agent → OS + Browser]
    G --> I[Build ParsedRecord<br/>country, operating_system, browser]
    H --> I
    I --> D
    D -->|EOF| J[ServerLogBreakdownReport<br/>records, fields, report_type]
    J --> K{report_type}
    K -->|top5| L[Top 5 per dimension + 'Other']
    K -->|full| M[Full breakdown per dimension]
    L --> N[render: percentages sorted desc]
    M --> N
    N --> O[write_report → outputs/apache_log_breakdown/report_*.txt]
    O --> P[Print output path]
```

## Our Goal
Build a module that reads an Apache web server log file and produces a statistical
report. The report should show what percentage of requests came from each of the
following dimensions: Country, OS, and Browser.
# Requirements
Requirements (by priority)
1. Working solution: Your code must run and produce output.
2. Design for extensibility: You will be asked to explain how you would add new
dimensions or other requirements.
3. Output format: Each metric reported separately,sorted by frequency
(descending), with two decimal places.

## Log Structure
Each line in an Apache log represents one HTTP request to a web server. Here is an
example line:
83.149.9.216 - - [17/May/2015:10:05:50 +0000] "GET /presentations/logstash-monitorama-2013/images/kibana-dashboard.png HTTP/1.1" 200 321631 "http://semicomplete.com/presentations/logstash-monitorama-2013/" "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_9_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/32.0.1700.77 Safari/537.36"


## Sample Output Format
Country:
United States 35.10%
United Kingdom 27.55%
Ukraine 20.33%
China 10.34%
Bolivia 4.38%
Other 2.30%

OS:
Windows 64.36%
Mac OS 22.15%
Linux 12.38%
Unknown 1.11%

Browser:
Chrome 35.45%
Safari 29.28%
Edge 23.17%
Unknown 12.10%

## Key Components
# Orchestrator
Gets the inputs of the user and based on his input and defaults orchestrating the flow, parse line - get the input and manage the counter per dimensions given if not given then default country,OS, Browser

#  Interface - LogParser
Should support parse line and get all necessary metadata for this task i.e. ip, OS, Browser (if we need more metadata we will add to the class the needed fields)
# Concrete implementation - ApacheLogParser
Knows to parse the Apache format

# Line Parsed data
country str
operating_system str # Windows/Mac OS/Linux, normalize the names I don't care about versions at this point Windows - windows are the same
browser str # Chrome/Safari/Edge .etc - same ormalize the names I don't care about versions at this point chrome-Chrome are the same

# Sub Component under apache log parser (unless should be general?) - User-Agent Parsing (User-Agent → OS + Browser) :
Find an appropriate library for your chosen language (e.g. ua-parser, browsercap, etc.) -> extract only needed data if possible and maybe need to normalization so it matches the output expectation

# In-Memory geolocation database
To lookup by ip the country it's based in.

# Storage
in memory save all the parsed lines based on the report need i.e. for now Country, OS, Browser

# ServerLogBreakDownReport
This component acess the data from the parsing and groups according to the requriments and outputs based on the report type strategy.
by default - `top5` -  get the top 5 values by category country/os/browser and group the rest as `Other` with their combined frequency by percentage, as shown in the Sample Output Format above.
`full` -  For the countries/OS/browsers - give full breakdown of every value and his frequency by percentage as mentiond in this documentation.

Reports types avaialble: `log_breakdown_report_top5` or `log_breakdown_report_full`.

## Architecture
# The App
Should be getting filename as a cli argument and format `apache` selected by default unless other format and should return the outputs as report file: under root 
 `outputs/apache_log_breakdown/` with the date of the generated output i.e. <report_name>_<strategy>_DD/MM/YYYY_HH:MM:SS:millis.txt with precision of 3 digits.

# Tech Stack
Python 3.14
UV

# Database for infering country location
GeoIP Database (IP → Country):
MaxMind GeoLite2 - free signup required: https://www.maxmind.com/en/geolite2/signup
Important: Use the downloadable database, NOT the web API (you will be rate-limited).

## Key Decisions
-  I want for a CLI app for simplicity, could be a web server that recives create report API calls and fetches relevant data and making report logic and send the report to the user back.
All infrastructure was done in memory but should be in db i.e. geolocations as db/third party api with persisting to db
- The report could be huge, I designed the parser to be able to take general data and see if fields match and just count the values based on the strategy.
- If other dimensions are asked we can add it by:
For the report service get set of fields in which you can extend whatever field you want to add based on the input and if it's exist, if not return error.
i.e. run the program `uv run main.py <log_file> [--format apache] [--report-type top5|full] [--fields country,os,browser]`
e.g. `uv run main.py data/apache_log.txt --format apache --report-type top5 --fields country,os,browser`
(`--format` defaults to `apache`, `--report-type` defaults to `top5`, `--fields` defaults to `country,os,browser`)
- I didn't add any tests from time prespective, but I would add tests for the report logic and output formats - to have sanity cases + edge cases base and that could be extended based on cases.