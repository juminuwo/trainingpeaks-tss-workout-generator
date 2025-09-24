import unittest
from datetime import datetime, timedelta
from src.workout_generator import (
    clean_workouts,
    calculate_total_tss,
    suggest_workout,
    ActivityType,
    WORKOUT_TEMPLATES
)


class TestWorkoutGenerator(unittest.TestCase):

    def setUp(self):
        """Set up test fixtures."""
        self.sample_raw_workouts = [
            {
                'Title': 'Test Workout 1',
                'TSS': '45.5',
                'WorkoutDay': '2025-09-20',
                'PlannedDuration': '1.0',
                'WorkoutType': 'Bike'
            },
            {
                'Title': 'Test Workout 2',
                'TSS': '38.2',
                'WorkoutDay': '2025-09-21',
                'PlannedDuration': '0.75',
                'WorkoutType': 'Run'
            },
            {
                'Title': 'Test Workout 3',
                'TSS': '',  # Empty TSS
                'WorkoutDay': '2025-09-22',
                'PlannedDuration': '0.5',
                'WorkoutType': 'Bike'
            }
        ]

    def test_clean_workouts_basic(self):
        """Test basic workout data cleaning."""
        cleaned = clean_workouts(self.sample_raw_workouts)

        self.assertEqual(len(cleaned), 3)

        # Check first workout
        self.assertEqual(cleaned[0]['Title'], 'Test Workout 1')
        self.assertEqual(cleaned[0]['TSS'], 45.5)  # Should be float
        self.assertIsInstance(cleaned[0]['WorkoutDay'], datetime)

        # Check empty TSS handling
        self.assertIsNone(cleaned[2]['TSS'])

    def test_clean_workouts_date_parsing(self):
        """Test date parsing in workout cleaning."""
        cleaned = clean_workouts(self.sample_raw_workouts)

        workout_date = cleaned[0]['WorkoutDay']
        self.assertEqual(workout_date.year, 2025)
        self.assertEqual(workout_date.month, 9)
        self.assertEqual(workout_date.day, 20)

    def test_clean_workouts_numeric_conversion(self):
        """Test numeric field conversion."""
        test_workout = [{
            'TSS': '123.45',
            'IntegerField': '42',
            'InvalidFloat': '12.abc',  # Contains decimal but invalid
            'NonNumeric': 'not_a_number',  # No decimal, should remain string
            'EmptyField': '',
            'WorkoutDay': '2025-09-20'
        }]

        cleaned = clean_workouts(test_workout)

        self.assertEqual(cleaned[0]['TSS'], 123.45)
        self.assertEqual(cleaned[0]['IntegerField'], 42)
        self.assertEqual(cleaned[0]['InvalidFloat'], 0.0)  # Should default to 0.0
        self.assertEqual(cleaned[0]['NonNumeric'], 'not_a_number')  # Should remain string
        self.assertIsNone(cleaned[0]['EmptyField'])

    def test_calculate_total_tss_empty_workouts(self):
        """Test TSS calculation with empty workout list."""
        tss = calculate_total_tss([])
        self.assertEqual(tss, 0.0)

    def test_calculate_total_tss_basic(self):
        """Test basic TSS calculation."""
        # Create workouts with recent dates
        recent_date = datetime.now() - timedelta(days=5)
        workouts = [
            {'TSS': 45.5, 'WorkoutDay': recent_date},
            {'TSS': 38.2, 'WorkoutDay': recent_date - timedelta(days=2)},
            {'TSS': None, 'WorkoutDay': recent_date - timedelta(days=1)},  # Should be ignored
        ]

        tss = calculate_total_tss(workouts)
        self.assertAlmostEqual(tss, 83.7, places=1)

    def test_calculate_total_tss_old_workouts(self):
        """Test TSS calculation excludes old workouts."""
        old_date = datetime.now() - timedelta(days=20)  # Outside 14-day window
        recent_date = datetime.now() - timedelta(days=5)

        workouts = [
            {'TSS': 45.5, 'WorkoutDay': recent_date},
            {'TSS': 100.0, 'WorkoutDay': old_date},  # Should be excluded
        ]

        tss = calculate_total_tss(workouts, days=14)
        self.assertEqual(tss, 45.5)

    def test_calculate_total_tss_custom_days(self):
        """Test TSS calculation with custom day range."""
        base_date = datetime.now()
        workouts = [
            {'TSS': 45.5, 'WorkoutDay': base_date - timedelta(days=3)},
            {'TSS': 38.2, 'WorkoutDay': base_date - timedelta(days=8)},  # Should be excluded for 7-day window
        ]

        # 7-day window should only include first workout
        tss_7day = calculate_total_tss(workouts, days=7)
        self.assertEqual(tss_7day, 45.5)

        # 14-day window should include both
        tss_14day = calculate_total_tss(workouts, days=14)
        self.assertAlmostEqual(tss_14day, 83.7, places=1)

    def test_suggest_workout_basic(self):
        """Test basic workout suggestion."""
        suggestion = suggest_workout(
            recent_tss=150,  # Low load
            available_minutes=60,
            activity_type="cycling"
        )

        self.assertIn('name', suggestion)
        self.assertIn('duration_minutes', suggestion)
        self.assertIn('target_tss', suggestion)
        self.assertIn('activity_type', suggestion)
        self.assertEqual(suggestion['activity_type'], 'cycling')
        self.assertEqual(suggestion['duration_minutes'], 60)

    def test_suggest_workout_recovery_needed(self):
        """Test workout suggestion when recovery is needed."""
        # High recent TSS should suggest recovery
        suggestion = suggest_workout(
            recent_tss=500,  # High load
            available_minutes=60,
            activity_type="cycling"
        )

        self.assertIn('Recovery', suggestion['name'])
        self.assertEqual(suggestion['intensity'], 'Very Easy')

    def test_suggest_workout_high_intensity_last(self):
        """Test workout suggestion after high intensity workout."""
        recent_workouts = [
            {'TSS': 95.0}  # High TSS workout
        ]

        suggestion = suggest_workout(
            recent_tss=200,
            available_minutes=60,
            activity_type="cycling",
            recent_workouts=recent_workouts
        )

        # Should suggest recovery due to recent high intensity
        self.assertIn('Recovery', suggestion['name'])

    def test_suggest_workout_different_activities(self):
        """Test workout suggestions for different activities."""
        base_params = {
            'recent_tss': 150,
            'available_minutes': 60
        }

        cycling_suggestion = suggest_workout(activity_type="cycling", **base_params)
        running_suggestion = suggest_workout(activity_type="running", **base_params)

        self.assertEqual(cycling_suggestion['activity_type'], 'cycling')
        self.assertEqual(running_suggestion['activity_type'], 'running')

        # Running suggestion should have adapted name
        if 'Ride' in cycling_suggestion['name']:
            self.assertIn('Run', running_suggestion['name'])

    def test_suggest_workout_time_constraints(self):
        """Test workout suggestions adapt to available time."""
        # Short time should suggest shorter workout
        short_suggestion = suggest_workout(
            recent_tss=150,
            available_minutes=30,
            activity_type="cycling"
        )

        # Long time should suggest longer workout
        long_suggestion = suggest_workout(
            recent_tss=150,
            available_minutes=150,
            activity_type="cycling"
        )

        self.assertLessEqual(short_suggestion['duration_minutes'], 45)
        self.assertGreaterEqual(long_suggestion['duration_minutes'], 120)

    def test_workout_templates_exist(self):
        """Test that all workout templates are properly defined."""
        expected_templates = ['recovery', 'endurance', 'tempo', 'intervals', 'strength']

        for template_name in expected_templates:
            self.assertIn(template_name, WORKOUT_TEMPLATES)
            template = WORKOUT_TEMPLATES[template_name]

            # Verify required fields
            self.assertIsInstance(template.name, str)
            self.assertIsInstance(template.activity_type, ActivityType)
            self.assertIsInstance(template.min_duration, int)
            self.assertIsInstance(template.max_duration, int)
            self.assertIsInstance(template.target_tss_per_hour, (int, float))
            self.assertIsInstance(template.intensity_description, str)
            self.assertIsInstance(template.description, str)

    def test_activity_type_enum(self):
        """Test ActivityType enum values."""
        self.assertEqual(ActivityType.CYCLING.value, "cycling")
        self.assertEqual(ActivityType.RUNNING.value, "running")
        self.assertEqual(ActivityType.SWIMMING.value, "swimming")


if __name__ == '__main__':
    unittest.main()