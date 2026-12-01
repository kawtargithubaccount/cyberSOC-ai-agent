
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import pandas as pd
import numpy as np

# =====================================
# CONFIGURATION
# =====================================

ZIP_PATH = Path("Data/Rows/MachineLearningCSV.zip")
OUTPUT_DIR = Path("Data/processed")
REPORT_DIR = OUTPUT_DIR / "reports"

CHUNK_SIZE = 100_000

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Reports
quality_reports = []
label_reports = []
constant_reports = []
duplicate_reports = []


# =====================================
# PROCESSING
# =====================================

with ZipFile(ZIP_PATH, "r") as archive:

    csv_files = [
        name for name in archive.namelist()
        if name.lower().endswith(".csv")
    ]

    print("Files found:", len(csv_files))

    for file_number, csv_name in enumerate(csv_files, 1):

        print(f"\n[{file_number}/{len(csv_files)}] Processing: {csv_name}")

        # Create output folder for this CSV
        file_stem = Path(csv_name).stem
        output_folder = OUTPUT_DIR / file_stem
        output_folder.mkdir(parents=True, exist_ok=True)

        # Remove old output parts to avoid mixing previous runs
        for old_part in output_folder.glob("part-*.parquet"):
            old_part.unlink()

        missing_counts = Counter()
        infinity_counts = Counter()
        label_counts = Counter()

        # Track constant columns using first value and variation
        first_values = {}
        changed_columns = set()

        # Track columns that may be identical
        candidate_duplicates = None

        total_rows = 0
        total_dropped_labels = 0
        part_number = 0
        columns = None

        with archive.open(csv_name) as file:

            reader = pd.read_csv(
                file,
                chunksize=CHUNK_SIZE,
                low_memory=False
            )

            for chunk in reader:

                chunk.columns = chunk.columns.str.strip()

                # Identify label column
                label_col = next(
                    (
                        col for col in chunk.columns
                        if col.lower() == "label"
                    ),
                    None
                )

                if label_col is None:
                    raise ValueError(
                        f"Label column missing in {csv_name}"
                    )

                if columns is None:
                    columns = chunk.columns.tolist()

                # Normalize labels
                labels = (
                    chunk[label_col]
                    .astype("string")
                    .str.strip()
                    .str.upper()
                )

                # Remove rows without labels
                valid_mask = labels.notna() & labels.ne("")
                total_dropped_labels += int((~valid_mask).sum())

                chunk = chunk.loc[valid_mask].copy()
                labels = labels.loc[valid_mask]

                # Create binary target
                #0 signifie trafic normal.
                #1 signifie trafic d'attaque.
                chunk["target"] = (
                    labels != "BENIGN"
                ).astype("int8")

                # Keep original Label column
                chunk[label_col] = labels

                label_counts.update(labels.value_counts().to_dict())

                # Identify numerical columns
                numeric_cols = chunk.select_dtypes(
                    include=np.number
                ).columns.tolist()

                # Count infinity values before replacing
                inf_mask = np.isinf(chunk[numeric_cols])

                for col in numeric_cols:
                    count = int(inf_mask[col].sum())
                    infinity_counts[col] += count

                # Replace infinity with NaN
                chunk[numeric_cols] = chunk[numeric_cols].replace(
                    [np.inf, -np.inf], np.nan
                )

                # Count missing values
                missing_counts.update(
                    chunk.isna().sum().to_dict()
                )

                # Identify constant columns
                for col in chunk.columns:
                    if col not in first_values:
                        first_values[col] = (
                            chunk[col].iloc[0]
                            if len(chunk) > 0 else None
                        )

                    if col not in changed_columns and len(chunk) > 0:
                        if not chunk[col].eq(
                            first_values[col]
                        ).fillna(
                            chunk[col].isna() &
                            pd.isna(first_values[col])
                        ).all():
                            changed_columns.add(col)

                # Identify identical feature columns
                feature_cols = [
                    col for col in chunk.columns
                    if col not in [label_col, "target"]
                ]

                if candidate_duplicates is None:
                    candidate_duplicates = [
                        (feature_cols[i], feature_cols[j])
                        for i in range(len(feature_cols))
                        for j in range(i + 1, len(feature_cols))
                    ]
                else:
                    candidate_duplicates = [
                        (a, b)
                        for a, b in candidate_duplicates
                        if chunk[a].equals(chunk[b])
                    ]

                # Save cleaned chunk as Parquet
                part_number += 1

                output_path = (
                    output_folder /
                    f"part-{part_number:05d}.parquet"
                )

                chunk.to_parquet(
                    output_path,
                    index=False,
                    engine="pyarrow"
                )

                total_rows += len(chunk)

                print(
                    f"  Saved part {part_number} "
                    f"({len(chunk):,} rows)"
                )

        # =====================================
        # REPORTS FOR THIS FILE
        # =====================================

        # Missing values
        for col, count in missing_counts.items():
            if count > 0:
                quality_reports.append({
                    "File": file_stem,
                    "Column": col,
                    "Missing_Count": count,
                    "Infinity_Count": infinity_counts[col]
                })

        # Infinity values
        for col, count in infinity_counts.items():
            if count > 0 and col not in missing_counts:
                quality_reports.append({
                    "File": file_stem,
                    "Column": col,
                    "Missing_Count": 0,
                    "Infinity_Count": count
                })

        # Constant columns
        for col, value in first_values.items():
            if col not in changed_columns:
                constant_reports.append({
                    "File": file_stem,
                    "Column": col,
                    "Value": str(value)
                })

        # Duplicate columns
        for col_a, col_b in candidate_duplicates or []:
            duplicate_reports.append({
                "File": file_stem,
                "Column_1": col_a,
                "Column_2": col_b
            })

        # Label distribution
        for label, count in label_counts.items():
            label_reports.append({
                "File": file_stem,
                "Label": label,
                "Count": count
            })

        print("Total rows saved:", f"{total_rows:,}")
        print("Dropped missing labels:", total_dropped_labels)


# =====================================
# SAVE REPORTS
# =====================================

pd.DataFrame(quality_reports).to_csv(
    REPORT_DIR / "data_quality.csv",
    index=False
)

pd.DataFrame(label_reports).to_csv(
    REPORT_DIR / "label_distribution.csv",
    index=False
)

pd.DataFrame(constant_reports).to_csv(
    REPORT_DIR / "constant_features.csv",
    index=False
)

pd.DataFrame(duplicate_reports).to_csv(
    REPORT_DIR / "duplicate_features.csv",
    index=False
)

print("\n=================================")
print("PREPROCESSING FINISHED")
print("=================================")
print("Processed files:", len(csv_files))
print("Output directory:", OUTPUT_DIR)
print("Reports directory:", REPORT_DIR)
