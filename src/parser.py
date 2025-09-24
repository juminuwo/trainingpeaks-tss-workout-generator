import csv
import os
from typing import List, Dict

def parse_workouts(file_path: str) -> List[Dict[str, str]]:
    """
    Parses a TrainingPeaks workout CSV file with improved error handling.

    Args:
        file_path: The absolute path to the workout CSV file.

    Returns:
        A list of dictionaries, where each dictionary represents a workout.

    Raises:
        FileNotFoundError: If the CSV file doesn't exist
        ValueError: If the CSV file is empty or malformed
        PermissionError: If unable to read the file due to permissions
    """
    # Validate file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Workout CSV file not found: {file_path}")

    # Validate file is readable
    if not os.access(file_path, os.R_OK):
        raise PermissionError(f"Cannot read workout CSV file: {file_path}")

    # Check if file is empty
    if os.path.getsize(file_path) == 0:
        raise ValueError(f"Workout CSV file is empty: {file_path}")

    workouts = []
    try:
        with open(file_path, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)

            # Validate that we have expected headers
            if not reader.fieldnames:
                raise ValueError("CSV file has no headers")

            # Check for critical columns
            required_columns = ['Title', 'WorkoutDay']
            missing_columns = [col for col in required_columns if col not in reader.fieldnames]
            if missing_columns:
                print(f"Warning: Missing columns in CSV: {missing_columns}")

            row_count = 0
            for row in reader:
                # Skip completely empty rows
                if all(value.strip() == '' for value in row.values()):
                    continue
                workouts.append(row)
                row_count += 1

            if row_count == 0:
                raise ValueError("No valid workout data found in CSV file")

    except csv.Error as e:
        raise ValueError(f"Error parsing CSV file: {e}")
    except UnicodeDecodeError as e:
        raise ValueError(f"Error reading CSV file (encoding issue): {e}")

    return workouts
