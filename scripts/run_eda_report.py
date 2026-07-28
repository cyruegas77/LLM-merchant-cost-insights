from pathlib import Path

from merchant_cost_insights.eda.data_digest import profile_elo_folder

def main():
    """
    Starting with samples to get a quick understanding of data
    Sample sizes: historical transactions: 200000, 
    new merchant transactions: 200000,
    merchants: None,
    train: None,
    Once it works, then change to None for full load.
    """
    project_root = Path(__file__).resolve().parents[1]

    data_dir = project_root / 'data' / 'raw'
    report_dir = project_root / 'reports' / 'eda'

    nrows = {
        'historical_transactions': None,
        'new_merchant_transactions': None,
        'merchants': None,
        'train': None,
    }

    outputs = profile_elo_folder(
        data_dir = data_dir,
        report_dir = report_dir,
        nrows = nrows,
    )

    print('EDA reports created successfully.')
    print('\nFile overview:')
    print(outputs['overview'])

if __name__ == '__main__':
    main()