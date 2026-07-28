from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

import pandas as pd
import numpy as np

ELO_FILES = {
    'historical_transactions': 'historical_transactions.csv',
    'new_merchant_transactions': 'new_merchant_transactions.csv',
    'merchants': 'merchants.csv',
    'train': 'train.csv',
}

DATE_COLUMNS = {
    'historical_transactions': ['purchase_date'],
    'new_merchant_transactions': ['purchase_date'],
    'merchants': [],
    'train': ['first_active_month'],
}

TRUE_ID_COLUMNS = {
    "card_id",
    "merchant_id",
    "merchant_group_id",
}

CATEGORY_CODE_COLUMNS = {
    "city_id",
    "state_id",
    "merchant_category_id",
    "subsector_id",
    "category_2",
    "feature_1",
    "feature_2",
    "feature_3",
    "installments",
}

PERIOD_COUNT_COLUMNS = {
    "month_lag",
    "active_months_lag3",
    "active_months_lag6",
    "active_months_lag12",
}

DATE_OR_TIMESTAMP_COLUMNS = {
    "purchase_date",
    "first_active_month",
}

@dataclass
class DataDigest:
    """

    Make it into one pandas datafram and returns a structured EDA output.
    The point is to decide what type of data, which columns are IDs, dates, categories or numeric.
    What columns have missing values and how to handle it?
    What should be the fact table and what should be the dimension tables?

    """

    name: str
    data: pd.DataFrame

    @classmethod
    def from_csv(
        cls,
        name: str,
        file_path: Path,
        parse_dates: Optional[list[str]] = None,
        nrows: Optional[int] = None,
    ) -> "DataDigest":
        """
        Create a DataDigest instance from a CSV file.

        Args:
            name (str): The name of the dataset.
            file_path (Path): The path to the CSV file.
        """
        if not file_path.exists():
            raise FileNotFoundError(f'Could not find file:{file_path}')
    
        df = pd.read_csv(
            file_path,
            parse_dates = parse_dates or [],
            nrows = nrows,
            low_memory = False,
        )

        return cls(name = name, data = df)
    
    def overview(self) -> pd.DataFrame:
        """
        One row summary of dataset
        """
        row_count = len(self.data)
        column_count = self.data.shape[1]

        duplicate_rows = int(self.data.duplicated().sum())

        total_cells = row_count * column_count
        missing_cells = int(self.data.isna().sum().sum())
        missing_rate = missing_cells / total_cells if total_cells > 0 else 0
        missing_pct = missing_rate * 100

        return pd.DataFrame(
            [
                {
                    "dataset": self.name,
                    "row_count": row_count,
                    "column_count": column_count,
                    "duplicate_rows": duplicate_rows,
                    "missing_cells": missing_cells,
                    "missing_pct": round(missing_pct, 4),
                    "memory_mb": round(
                        self.data.memory_usage(deep = True).sum() / 1_000_000,
                        2,
                    )
                }
            ]
        )
    
    def col_profile(self) -> pd.DataFrame:
        """ 
        Return one row per column with missingess, cardinality,
        role fuess, and Snowflake data type recommendation.
        """
        rows = []
        row_count = len(self.data)

        for col in self.data.columns:
            series = self.data[col]
            missing_count = int(series.isna().sum())
            unique_count = int(series.nunique(dropna = True))
            unique_pct = (unique_count / row_count) *100 if row_count > 0 else 0

            role_guess = self._guess_role(col, series, unique_count, unique_pct)
            snowflake_type = self._recommend_snowflake_type(role_guess, series)
            action = self._recommended_action(col, role_guess, missing_count, row_count)

            examples = (
                series.dropna().astype(str).drop_duplicates().head().tolist()
            )

            rows.append(
                {
                    'dataset': self.name,
                    'column_name': col,
                    'pandas_dtype': str(series.dtype),
                    'role_guess': role_guess,
                    'missing_count': missing_count,
                    'missing_pct': round((missing_count / row_count)*100 , 4) if row_count > 0 else 0,
                    'unique_count': unique_count,
                    'unique_pct': round(unique_pct, 4),
                    'example_values': examples,
                    'recommended_core_snowflake_type': snowflake_type,
                    'action_recommendation': action,
                }
            )
        return pd.DataFrame(rows)
    
    def duplicate_column_candidates(self, sample_rows: int = 25000) -> pd.DataFrame:
        """
        Find duplicate columns in dataset.
        Rows are sampled due to large transaction datasets. 
        It only reports possible duplicates and does not automatically drop them,
        """

        df = self.data.head(sample_rows)
        columns = list(df.columns)
        pairs = []

        for i, col_a in enumerate(columns):
            for col_b in columns[i + 1:]:
                exact_match = df[col_a].equals(df[col_b])

                string_match = (
                    df[col_a].astype(str).equals(df[col_b].astype(str))
                )

                if exact_match or string_match:
                    pairs.append(
                        {
                            'dataset': self.name,
                            'column_a': col_a,
                            'column_b': col_b,
                            'exact_match': exact_match,
                            'string_match': string_match,
                            'rows_checked': len(df),
                        }
                    )
        return pd.DataFrame(pairs)
            
    def _guess_role(
            self,
            col: str,
            series: pd.Series,
            unique_count: int,
            unique_pct: float,
    ) -> str:
        """
        Guess the role of a column in the data model
        """

        column = col.lower()

        if unique_count <= 1:
            return 'constant_or_single_value'
        
        if column in DATE_OR_TIMESTAMP_COLUMNS:
            return 'date_or_timestamp'

        if column in PERIOD_COUNT_COLUMNS:
            return "period_count_or_offset"

        if column in TRUE_ID_COLUMNS:
            return "id_or_join_key"

        if column in CATEGORY_CODE_COLUMNS:
            return 'categorical_code'

        if pd.api.types.is_numeric_dtype(series):
            if unique_count <= 20:
                return 'categorical_code'
            return 'continuous_numeric' 

        if unique_count <= 30:
            return 'categorical_text'

        if unique_pct > 80:
            return 'high_cardinality_text_or_key'
        
        return 'text_or_mixed'

    def _recommend_snowflake_type(
            self,
            role_guess: str,
            series: pd.Series
    ) -> str:
        """
        Recommend the target type for the column
        For context, in RAW all of the values are loaded as VARCHAR.
        This is to help make teh cleaned version with each column having
        their appropriate dtype in the DB.

        """

        if role_guess in {
            'id_or_join_key',
            'categorical_text',
            'high_cardinality_text_or_key',
            'text_or_mixed',
            'boolean_flag',

        }: 
            return 'VARCHAR'
        
        if role_guess == "date_or_timestamp":
            return 'TIMESTAMP_NTZ'
        
        if role_guess == "period_count_or_offset":
            return 'NUMBER'
        
        if role_guess == 'categorical_code':
            return 'VARCHAR'
        
        if role_guess == 'continuous_numeric':
            return 'FLOAT'
        
        if role_guess == "constant_or_single_value":
            return "VARCHAR"
        
        return 'VARCHAR'
    
    def _recommended_action(
            self,
            col: str,
            role_guess: str,
            missing_count: int,
            row_count: int,
    ) -> str:
        """
        Recommend how to treat a field during modeling
        """

        column = col.lower()
        missing_pct = (missing_count/row_count) if row_count > 0 else 0

        if column == 'purchase_amount':
            return(
                'Keep raw value. Elo purchase_amount is normalized and anonymized.'
                'use ABS or doc transformation for free logic'
            )
        
        if column == 'purchase_date':
            return 'Parse to TIMESTAMP_NTZ for dim_card.'
        
        if col == 'target':
            return 'Keep in raw; ignore for MC insights unless adding to a ML project'
        
        if col == 'first_active_month':
            return 'Parse to TIMESTAMP_NTZ for dim_card'
        
        if role_guess == 'id_or_join_key':
            return 'Use for joins or uniqueness checks only'
        
        if missing_pct >= 0.50:
            return 'High missingness; review it before using in KPI calc'
        
        if role_guess == 'categorical_code':
            return 'Treat as category/segment, not continous number'
        
        if role_guess == 'continuous_numeric':
            return 'Profile distribution and outlier before using in KPI logic'
        
        return 'Keep and review during core modeling'
    
def load_elo_digests(
        data_dir: Path,
        nrows: Optional[dict[str, int | None]] = None,
    ) -> Dict[str, DataDigest]:
        """
        Load the four project files into the DataDigest objects.
        """

        digests: Dict[str, DataDigest] = {}

        for dataset_name, file_name in ELO_FILES.items():
            file_path = data_dir / file_name
            parse_dates = DATE_COLUMNS.get(dataset_name,[])
            row_limit = None if nrows is None else nrows.get(dataset_name)

            digests[dataset_name] = DataDigest.from_csv(
                name=dataset_name,
                file_path=file_path,
                parse_dates=parse_dates,
                nrows=row_limit,
            )
        return digests
    
def profile_elo_folder(
        data_dir: Path,
        report_dir: Path,
        nrows: Optional[dict[str,int | None]] = None,
     ) -> dict[str,pd.DataFrame]:
        """

        Profiles all the ELO files and saves their reports
        """
        report_dir.mkdir(parents=True, exist_ok=True)

        digests = load_elo_digests(data_dir=data_dir, nrows=nrows)

        overview_frames = []
        profile_frames = []
        duplicate_frames = []

        for name, digest in digests.items():
            overview = digest.overview()
            profile = digest.col_profile()
            duplicates = digest.duplicate_column_candidates()

            overview.to_csv(report_dir / f'{name}_overview.csv', index = False)
            profile.to_csv(report_dir / f'{name}_column_profile.csv', index = False)

            if not duplicates.empty:
                duplicates.to_csv(
                    report_dir / f'{name}_duplicate_column_candidates.csv', index= False,
                )

            overview_frames.append(overview)
            profile_frames.append(profile)

            if not duplicates.empty:
                duplicate_frames.append(duplicates)

        all_overviews = pd.concat(overview_frames, ignore_index= True)
        all_profiles = pd.concat(profile_frames, ignore_index = True)

        all_overviews.to_csv(report_dir / 'all_file_overviews.csv', index = False)
        all_profiles.to_csv(report_dir / 'all_column_profiles.csv', index = False)

        outputs = {
            'overview': all_overviews,
            'profiles': all_profiles,
        }
        
        if duplicate_frames:
            all_duplicates = pd.concat(duplicate_frames, ignore_index = True)
            all_duplicates.to_csv(
                report_dir / 'all_duplicate_column_candidates.csv',
                index=False,
            )
        return outputs