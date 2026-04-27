import csv
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

REQUIRED_FIELDS = ["date", "description", "amount"]


def validate_row(row: dict) -> tuple[bool, str]:
    """
    To Validate a single CSV row.
    """
    # Check required fields exist
    for field in REQUIRED_FIELDS:
        if field not in row or not row[field].strip():
            return False, f"Missing required field: {field}"

    # Validate date format
    try:
        datetime.strptime(row["date"].strip(), "%Y-%m-%d")
    except ValueError:
        return False, f"Invalid date format: {row['date']}. Expected YYYY-MM-DD"

    # Validate amount is in correct format
    try:
        # float(row["amount"].strip())
        normalize_amount(row["amount"])
    except ValueError:
        return False, f"Invalid amount: {row['amount']}. Must be a number"

    return True, ""


def count_total_rows(file_path: str) -> int:
    count = 0

    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        if reader.fieldnames is None:
            raise ValueError("CSV file has no headers")

        for _ in reader:
            count += 1

    return count


def process_csv_file(
    input_file_path: str,
    output_file_path: str,
    on_row_processed=None,
    batch_size: int = 10
) -> dict:
    """
    Process CSV file: validate rows and write to output file.

    Args:
        input_file_path: Path to input CSV
        output_file_path: Path to output CSV
        on_row_processed: Callback function(processed, valid, invalid) for progress
        batch_size: How often to call the callback

    Returns:
        dict with stats (total, valid, invalid)
    """
    valid_count = 0
    invalid_count = 0
    processed_count = 0

    try:
        with open(input_file_path, "r", encoding="utf-8") as infile, \
             open(output_file_path, "w", newline="", encoding="utf-8") as outfile:

            reader = csv.DictReader(infile)

            # Prepare output fieldnames: original + status
            if reader.fieldnames is None:
                raise ValueError("CSV file has no headers")

            output_fieldnames = list(reader.fieldnames) + ["status"]

            writer = csv.DictWriter(outfile, fieldnames=output_fieldnames)
            writer.writeheader()

            # Process each row
            for row in reader:
                is_valid, error_msg = validate_row(row)

                if is_valid:
                    row["status"] = "valid"
                    valid_count += 1
                else:
                    row["status"] = f"invalid: {error_msg}"
                    invalid_count += 1

                writer.writerow(row)
                processed_count += 1

                # Call progress callback every batch_size rows
                if processed_count % batch_size == 0:
                    if on_row_processed:
                        on_row_processed(processed_count, valid_count, invalid_count)

            # Final callback with complete counts
            if on_row_processed and processed_count % batch_size != 0:
                on_row_processed(processed_count, valid_count, invalid_count)

    except Exception as e:
        logger.error("Error processing CSV file %s: %s", input_file_path, str(e))
        raise

    return {
        "total": processed_count,
        "valid": valid_count,
        "invalid": invalid_count
    }

# to handel amount with diffrent format
def normalize_amount(value: str) -> float:
    cleaned = (
        value.replace("−", "-")
             .replace("–", "-")
             .replace("—", "-")
             .replace("₹", "")
             .replace(",", "")
             .replace("âˆ’", "-") 
             .strip()
    )
    return float(cleaned)