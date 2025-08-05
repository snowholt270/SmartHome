import pandas as pd
import requests

def fetch_data(url):
    """
    Fetch data from the given URL and return it as a pandas DataFrame.
    
    Args:
        url (str): The URL to fetch data from.
        
    Returns:
        pd.DataFrame: DataFrame containing the fetched data.
    """
    headers = {
        'REPLIERS-API-KEY': 'p92HcBI57jzmp40xEfRvGVL0MCqOUb',
        'Content-Type': 'application/json'
    }
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        return pd.DataFrame(data)
    else:
        raise Exception(f"Failed to fetch data: {response.status_code}")

def prepare_data(df):
    """
    Prepare the DataFrame by cleaning and transforming it.
    
    Args:
        df (pd.DataFrame): The DataFrame to prepare.
        
    Returns:
        pd.DataFrame: Cleaned and transformed DataFrame.
    """
    # Example transformation: drop rows with any NaN values
    df_cleaned = df.dropna()
    
    # Example transformation: reset index
    df_cleaned.reset_index(drop=True, inplace=True)
    
    return df_cleaned