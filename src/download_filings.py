try: 
    import requests
    import pandas as pd
    from dotenv import load_dotenv
    import os
except ImportError:
    print("Please install necessary packages")

## Config
load_dotenv()

N_YEARS = 3
USER_AGENT = os.getenv( "USER_AGENT")
WORKING_FOLDER = "/filings"

headers = {"User-Agent": USER_AGENT}

## Food and Beverages Companies

tickers = ["ADM", # Archer-Daniels-Midland Company,
"BG", # Bunge Global SA,
"CAG", # Conagra Brands Inc.,
"CMG", # Chipotle Mexican Grill Inc.,
"CPB", # Campbell Soup Co.,
"DRI", # Darden Restaurants Inc.,
"DPZ", # Dominos Pizza Inc.,
"GIS", # General Mills Inc.,
"HRL", # Hormel Foods Corp.,
"HSY", # The Hershey Co.,
"KHC", # The Kraft Heinz Co.,
"KO", # The Coca-Cola Co.,
"KDP", # Keurig Dr Pepper Inc.,
"MKC", # McCormick & Co. Inc.,
"MCD", # McDonalds Corp.,
"MDLZ", # Mondelez International Inc.,
"MNST", # Monster Beverage Corp.,
"PEP", # PepsiCo Inc.,
"SJM", # The J.M. Smucker Co.,
"SBUX", # Starbucks Corp.,
"SYY", # Sysco Corp.,
"TSN", # Tyson Foods Inc.,
"YUM", # Yum! Brands Inc.
]

 
# Get CIK from ticker

def get_cik(ticker):
    url = 'https://www.sec.gov/files/company_tickers.json'
    resp = requests.get(url,headers=headers).json()
    df = pd.DataFrame(resp).T
    df.columns = ["cik","ticker","title"]
    cik = df[df["ticker"] == ticker.upper()]["cik"].values[0]
    print(f"Got ticker for {ticker}")
    return str(cik).zfill(10)


# Get company facts

def get_company_facts(cik):
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
    print(f"Getting facts for {cik}")
    return requests.get(url, headers=headers).json()

## Extracting statements

def extract_statements(facts,metrics,nyears):

    data = {}

    for metric in metrics:
        if metric in facts:
            entries = facts[metric]["units"]["USD"]
            for e in entries:
                if "fy" in e and e.get("form") == "10-K":
                    year = e["fy"]
                    val = e["val"]

                    if year not in data:
                        data[year] = {}
                    data[year][metric] = val
    
    df = pd.DataFrame.from_dict(data, orient="index").sort_index(ascending=False)
    return df.head(nyears)


cik = {}
facts = {}
income_df = {}
balance_df = {}
cashflow_df = {}

income_statement_tags = ["Revenues", "CostOfRevenue", "GrossProfit",
                         "OperatingIncomeLoss", "NetIncomeLoss"]

balance_sheet_tags = ["Assets", "Liabilities", "StockholdersEquity",
                      "CashAndCashEquivalentsAtCarryingValue"]

cashflow_tags = ["NetCashProvidedByUsedInOperatingActivities",
                 "NetCashProvidedByUsedInInvestingActivities",
                 "NetCashProvidedByUsedInFinancingActivities",
                 "CashAndCashEquivalentsPeriodIncreaseDecrease"]


for ticker in tickers:

    cik[ticker] = get_cik(ticker)
    facts[ticker] = get_company_facts(cik[ticker])["facts"]["us-gaap"]

    income_df[ticker] = extract_statements(facts[ticker], income_statement_tags, N_YEARS)
    balance_df[ticker] = extract_statements(facts[ticker], balance_sheet_tags, N_YEARS)
    cashflow_df[ticker] = extract_statements(facts[ticker], cashflow_tags, N_YEARS)

