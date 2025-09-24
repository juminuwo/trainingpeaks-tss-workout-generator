import unittest
import tempfile
import os
from unittest.mock import patch
from src.parser import parse_workouts


class TestParser(unittest.TestCase):

    def setUp(self):
        """Set up test fixtures with sample CSV data."""
        self.sample_csv_content = """Title,WorkoutType,WorkoutDescription,PlannedDuration,TSS,WorkoutDay
Test Workout 1,Bike,Easy ride,1.0,45.5,2025-09-20
Test Workout 2,Run,Tempo run,0.75,38.2,2025-09-21
Test Workout 3,Bike,Recovery,0.5,15.0,2025-09-22"""

        self.empty_csv_content = """Title,WorkoutType,WorkoutDescription,PlannedDuration,TSS,WorkoutDay"""

        self.malformed_csv_content = """Title,WorkoutType
Test Workout 1,Bike,Extra field that breaks structure"""

    def create_temp_csv(self, content):
        """Create a temporary CSV file with given content."""
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        temp_file.write(content)
        temp_file.close()
        return temp_file.name

    def tearDown(self):
        """Clean up any temporary files."""
        # Clean up is handled by the test methods that create temp files
        pass

    def test_parse_workouts_success(self):
        """Test successful parsing of valid CSV file."""
        temp_file = self.create_temp_csv(self.sample_csv_content)
        try:
            workouts = parse_workouts(temp_file)

            self.assertEqual(len(workouts), 3)
            self.assertEqual(workouts[0]['Title'], 'Test Workout 1')
            self.assertEqual(workouts[0]['TSS'], '45.5')
            self.assertEqual(workouts[1]['WorkoutType'], 'Run')

        finally:
            os.unlink(temp_file)

    def test_parse_workouts_file_not_found(self):
        """Test handling of missing file."""
        with self.assertRaises(FileNotFoundError):
            parse_workouts('/nonexistent/path/file.csv')

    def test_parse_workouts_empty_file(self):
        """Test handling of empty file."""
        temp_file = tempfile.NamedTemporaryFile(suffix='.csv', delete=False)
        temp_file.close()  # Create empty file

        try:
            with self.assertRaises(ValueError) as context:
                parse_workouts(temp_file.name)
            self.assertIn("empty", str(context.exception))
        finally:
            os.unlink(temp_file.name)

    def test_parse_workouts_no_data_rows(self):
        """Test handling of CSV with headers but no data."""
        temp_file = self.create_temp_csv(self.empty_csv_content)
        try:
            with self.assertRaises(ValueError) as context:
                parse_workouts(temp_file)
            self.assertIn("No valid workout data found", str(context.exception))
        finally:
            os.unlink(temp_file)

    def test_parse_workouts_missing_required_columns(self):
        """Test warning for missing required columns."""
        csv_content = """Name,Type,TSS,Date
        Workout 1,Bike,45.5,2025-09-20"""

        temp_file = self.create_temp_csv(csv_content)
        try:
            with patch('builtins.print') as mock_print:
                workouts = parse_workouts(temp_file)
                mock_print.assert_called()
                # Check that warning was printed about missing columns
                warning_calls = [call for call in mock_print.call_args_list
                               if 'Warning: Missing columns' in str(call)]
                self.assertTrue(len(warning_calls) > 0)

        finally:
            os.unlink(temp_file)


if __name__ == '__main__':
    unittest.main()