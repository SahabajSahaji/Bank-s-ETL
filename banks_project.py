# Code for ETL operations on Country-GDP data

# Importing the required libraries

from bs4 import BeautifulSoup
import requests
import pandas as pd
import numpy as np
import sqlite3
from datetime import datetime 

def log_progress(message):
    ''' This function logs the mentioned message of a given stage of the
    code execution to a log file. Function returns nothing'''
    timestamp_format = '%Y-%h-%d-%H:%M:%S' # Year-Monthname-Day-Hour-Minute-Second 
    now = datetime.now() # get current timestamp 
    timestamp = now.strftime(timestamp_format) 
    with open("./code_log.txt","a") as f: 
        f.write(timestamp + ' : ' + message + '\n') 



def extract(url, table_attribs):
    ''' This function aims to extract the required
    information from the website and save it to a data frame. The
    function returns the data frame for further processing. '''

    page=requests.get(url).text
    data=BeautifulSoup(page,'html.parser')
    df=pd.DataFrame(columns=table_attribs)
    table=data.find('table',class_='wikitable')
    rows=table.find_all('tr')
    for row in rows:
        col =row.find_all('td')
        if len(col)!=0:
            data_dict={"Name":col[1].text.strip(),
                       "MC_USD_Billion": col[2].text.strip()}
            df1=pd.DataFrame(data_dict,index=[0])
            df=pd.concat([df,df1],ignore_index=True)

    return df

def transform(df, csv_path):

    exchange_rate = pd.read_csv(csv_path)

    gbp_rate = float(
        exchange_rate.loc[
            exchange_rate['Currency'] == 'GBP',
            'Rate'
        ].values[0]
    )

    df['MC_GBP_Billion'] = [
        np.round(float(x) * gbp_rate, 2)
        for x in df['MC_USD_Billion']
    ]

    eur_rate = float(
        exchange_rate.loc[
            exchange_rate['Currency'] == 'EUR',
            'Rate'
        ].values[0]
    )

    df['MC_EUR_Billion'] = [
        np.round(float(x) * eur_rate, 2)
        for x in df['MC_USD_Billion']
    ]

    inr_rate = float(
        exchange_rate.loc[
            exchange_rate['Currency'] == 'INR',
            'Rate'
        ].values[0]
    )

    df['MC_INR_Billion'] = [
        np.round(float(x) * inr_rate, 2)
        for x in df['MC_USD_Billion']
    ]

    return df


def load_to_csv(df, output_path):
    ''' This function saves the final data frame as a CSV file in
	the provided path. Function returns nothing.'''

    df.to_csv(output_path)

def load_to_db(df, sql_connection, table_name):
    ''' This function saves the final data frame to a database
	table with the provided name. Function returns nothing.'''
    df.to_sql(table_name,sql_connection,if_exists='replace',index=False)

def run_query(query_statement, sql_connection):
    ''' This function runs the query on the database table and
    prints the output on the terminal. Function returns nothing. '''

    print(query_statement)
    query_output=pd.read_sql(query_statement,sql_connection)
    print(query_output)

''' Here, you define the required entities and call the relevant
functions in the correct order to complete the project. Note that this
portion is not inside any function.'''

url="https://web.archive.org/web/20230908091635 /https://en.wikipedia.org/wiki/List_of_largest_banks"
table_attribs=['Name','MC_USD_Billion']
table_name='Largest_Banks'
db_name='Banks.db'
output_path="./Largest_banks_data.csv"

log_progress("Preliminaries complete.Initiating ETL process")
df=extract(url,table_attribs)
print(df)
log_progress("Data extraction complete. Initiating Transformation process")
df=transform(df,"exchange_rate.csv")
print(df)
log_progress("Data transformation complete. Initiating Loading process")
load_to_csv(df,output_path)
log_progress("Data saved to CSV file")

log_progress("SQL Connection initiated")
sql_connection=sqlite3.connect(db_name)
load_to_db(df,sql_connection,table_name)
log_progress("Data loaded to Database as a table,Executing queries")
query_statement=f"SELECT AVG(MC_GBP_Billion) FROM {table_name}"
run_query(query_statement,sql_connection)
log_progress("Process Complete")
log_progress("Server Connection closed")
