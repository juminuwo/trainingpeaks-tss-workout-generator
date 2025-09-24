"""
FIT file generator for workout suggestions.
Creates structured workout files compatible with Garmin and other training apps.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from fit_tool.fit_file_builder import FitFileBuilder
from fit_tool.profile.messages.workout_message import WorkoutMessage
from fit_tool.profile.messages.workout_step_message import WorkoutStepMessage
from fit_tool.profile.profile_type import Sport, WorkoutStepDuration, WorkoutStepTarget, Intensity


class WorkoutStep:
    """Represents a single step in a workout with duration and targets."""

    def __init__(self, name: str, duration_seconds: int, intensity: str = 'active',
                 target_type: str = 'heart_rate', target_low: float = None, target_high: float = None):
        self.name = name
        self.duration_seconds = duration_seconds
        self.intensity = intensity  # 'active', 'recovery', 'warmup', 'cooldown'
        self.target_type = target_type  # 'heart_rate', 'power', 'speed', 'cadence'
        self.target_low = target_low
        self.target_high = target_high


def get_workout_steps_for_fit(workout: Dict) -> List[WorkoutStep]:
    """Get workout steps compatible with FIT file generation."""
    try:
        from enhanced_workout_generator import create_enhanced_workout_steps
        enhanced_steps = create_enhanced_workout_steps(workout)
        return [step.to_workout_step() for step in enhanced_steps]
    except ImportError:
        # Fallback to original method
        return create_cycling_workout_steps(workout)


def create_cycling_workout_steps(workout: Dict) -> List[WorkoutStep]:
    """
    Create structured workout steps for cycling workouts.

    Args:
        workout: Workout dictionary from suggest_workout()

    Returns:
        List of WorkoutStep objects
    """
    duration_min = workout['duration_minutes']
    workout_name = workout['name'].lower()

    steps = []

    if 'recovery' in workout_name:
        # Simple recovery workout
        steps = [
            WorkoutStep("Warmup", 5 * 60, 'warmup', 'heart_rate', 50, 60),
            WorkoutStep("Recovery", (duration_min - 10) * 60, 'recovery', 'heart_rate', 55, 65),
            WorkoutStep("Cooldown", 5 * 60, 'cooldown', 'heart_rate', 50, 60)
        ]

    elif 'endurance' in workout_name or 'base' in workout_name:
        # Steady aerobic workout
        steps = [
            WorkoutStep("Warmup", 10 * 60, 'warmup', 'heart_rate', 60, 70),
            WorkoutStep("Steady Aerobic", (duration_min - 20) * 60, 'active', 'heart_rate', 70, 80),
            WorkoutStep("Cooldown", 10 * 60, 'cooldown', 'heart_rate', 60, 70)
        ]

    elif 'tempo' in workout_name or 'threshold' in workout_name:
        # Threshold intervals
        warmup_time = 10 * 60
        cooldown_time = 10 * 60
        work_time = duration_min - 20  # Remaining time for work intervals

        if work_time >= 30:
            # 3-4 x 8-12 min intervals with 3 min recovery
            interval_duration = min(12, max(8, work_time // 5)) * 60  # 8-12 min intervals
            recovery_duration = 3 * 60
            num_intervals = max(3, work_time // ((interval_duration // 60) + 3))

            steps.append(WorkoutStep("Warmup", warmup_time, 'warmup', 'power_3s', 55, 65))

            for i in range(num_intervals):
                steps.append(WorkoutStep(f"Threshold {i+1}", interval_duration, 'active', 'power_3s', 85, 95))
                if i < num_intervals - 1:  # No recovery after last interval
                    steps.append(WorkoutStep(f"Recovery {i+1}", recovery_duration, 'recovery', 'power_3s', 50, 60))

            steps.append(WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'power_3s', 55, 65))
        else:
            # Short tempo workout - continuous tempo
            steps = [
                WorkoutStep("Warmup", warmup_time, 'warmup', 'power_3s', 55, 65),
                WorkoutStep("Tempo", work_time * 60, 'active', 'power_3s', 80, 90),
                WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'power_3s', 55, 65)
            ]

    elif 'interval' in workout_name or 'vo2' in workout_name:
        # VO2 max intervals
        warmup_time = 15 * 60
        cooldown_time = 15 * 60
        work_time = duration_min - 30

        if work_time >= 25:
            # 5-6 x 3-4 min intervals with 3 min recovery
            interval_duration = min(4, max(3, work_time // 8)) * 60  # 3-4 min intervals
            recovery_duration = 3 * 60
            num_intervals = max(5, work_time // ((interval_duration // 60) + 3))

            steps.append(WorkoutStep("Warmup", warmup_time, 'warmup', 'power_3s', 55, 75))

            for i in range(num_intervals):
                steps.append(WorkoutStep(f"VO2max {i+1}", interval_duration, 'active', 'power_3s', 110, 120))
                if i < num_intervals - 1:
                    steps.append(WorkoutStep(f"Recovery {i+1}", recovery_duration, 'recovery', 'power_3s', 50, 65))

            steps.append(WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'power_3s', 55, 65))
        else:
            # Short high intensity
            steps = [
                WorkoutStep("Warmup", warmup_time, 'warmup', 'power_3s', 55, 75),
                WorkoutStep("High Intensity", work_time * 60, 'active', 'power_3s', 100, 115),
                WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'power_3s', 55, 65)
            ]

    elif 'strength' in workout_name:
        # Strength intervals - low cadence, high torque
        warmup_time = 15 * 60
        cooldown_time = 15 * 60
        work_time = duration_min - 30

        # 2 sets of 5 x 1 min strength intervals
        if work_time >= 20:
            steps.append(WorkoutStep("Warmup", warmup_time, 'warmup', 'power_3s', 60, 70))

            # Set 1
            for i in range(5):
                steps.append(WorkoutStep(f"Strength 1-{i+1}", 60, 'active', 'power_3s', 85, 100))
                steps.append(WorkoutStep(f"Recovery 1-{i+1}", 60, 'recovery', 'power_3s', 50, 60))

            # Rest between sets
            steps.append(WorkoutStep("Set Rest", 5 * 60, 'recovery', 'power_3s', 50, 60))

            # Set 2
            for i in range(5):
                steps.append(WorkoutStep(f"Strength 2-{i+1}", 60, 'active', 'power_3s', 85, 100))
                if i < 4:  # No recovery after last interval
                    steps.append(WorkoutStep(f"Recovery 2-{i+1}", 60, 'recovery', 'power_3s', 50, 60))

            steps.append(WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'power_3s', 60, 70))
        else:
            # Simple strength workout
            steps = [
                WorkoutStep("Warmup", warmup_time, 'warmup', 'power_3s', 60, 70),
                WorkoutStep("Strength", work_time * 60, 'active', 'power_3s', 85, 100),
                WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'power_3s', 60, 70)
            ]

    else:
        # Default workout structure
        steps = [
            WorkoutStep("Warmup", 10 * 60, 'warmup', 'heart_rate', 60, 70),
            WorkoutStep("Main Set", (duration_min - 20) * 60, 'active', 'heart_rate', 75, 85),
            WorkoutStep("Cooldown", 10 * 60, 'cooldown', 'heart_rate', 60, 70)
        ]

    return steps


def create_running_workout_steps(workout: Dict) -> List[WorkoutStep]:
    """
    Create structured workout steps for running workouts.

    Args:
        workout: Workout dictionary from suggest_workout()

    Returns:
        List of WorkoutStep objects
    """
    duration_min = workout['duration_minutes']
    workout_name = workout['name'].lower()

    steps = []

    if 'recovery' in workout_name:
        # Easy recovery run
        steps = [
            WorkoutStep("Easy Run", duration_min * 60, 'recovery', 'heart_rate', 60, 70)
        ]

    elif 'endurance' in workout_name or 'base' in workout_name:
        # Steady aerobic run
        steps = [
            WorkoutStep("Warmup", 10 * 60, 'warmup', 'heart_rate', 65, 75),
            WorkoutStep("Steady Run", (duration_min - 15) * 60, 'active', 'heart_rate', 75, 85),
            WorkoutStep("Cooldown", 5 * 60, 'cooldown', 'heart_rate', 65, 75)
        ]

    elif 'tempo' in workout_name or 'threshold' in workout_name:
        # Tempo run with threshold work
        warmup_time = 15 * 60
        cooldown_time = 10 * 60
        tempo_time = min(30, duration_min - 25) * 60  # 20-30 min tempo

        steps = [
            WorkoutStep("Warmup", warmup_time, 'warmup', 'speed', 2.5, 3.0),  # ~6:40-8:00/km pace
            WorkoutStep("Tempo", tempo_time, 'active', 'speed', 3.5, 4.0),     # ~4:10-4:46/km pace
            WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'speed', 2.5, 3.0)
        ]

    elif 'interval' in workout_name or 'vo2' in workout_name:
        # VO2 max intervals for running
        warmup_time = 15 * 60
        cooldown_time = 15 * 60
        work_time = duration_min - 30

        if work_time >= 20:
            # 5-6 x 3 min at 5K pace with 90 sec recovery
            interval_duration = 3 * 60
            recovery_duration = 90
            num_intervals = min(6, work_time // 5)

            steps.append(WorkoutStep("Warmup", warmup_time, 'warmup', 'speed', 2.8, 3.2))

            for i in range(num_intervals):
                steps.append(WorkoutStep(f"5K Pace {i+1}", interval_duration, 'active', 'speed', 4.0, 4.5))  # ~3:42-4:10/km
                if i < num_intervals - 1:
                    steps.append(WorkoutStep(f"Recovery {i+1}", recovery_duration, 'recovery', 'speed', 2.2, 2.8))

            steps.append(WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'speed', 2.5, 3.0))
        else:
            # Short tempo run
            steps = [
                WorkoutStep("Warmup", warmup_time, 'warmup', 'speed', 2.8, 3.2),
                WorkoutStep("Fast Run", work_time * 60, 'active', 'speed', 3.8, 4.2),
                WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'speed', 2.5, 3.0)
            ]

    elif 'strength' in workout_name:
        # Hill repeats or strength running
        warmup_time = 15 * 60
        cooldown_time = 15 * 60
        work_time = duration_min - 30

        if work_time >= 20:
            # 6-8 x 90 sec uphill efforts
            interval_duration = 90
            recovery_duration = 3 * 60  # Walk/jog down
            num_intervals = min(8, work_time // 4)

            steps.append(WorkoutStep("Warmup", warmup_time, 'warmup', 'speed', 2.5, 3.0))

            for i in range(num_intervals):
                steps.append(WorkoutStep(f"Hill {i+1}", interval_duration, 'active', 'speed', 3.8, 4.3))
                if i < num_intervals - 1:
                    steps.append(WorkoutStep(f"Recovery {i+1}", recovery_duration, 'recovery', 'speed', 2.0, 2.5))

            steps.append(WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'speed', 2.5, 3.0))
        else:
            # Simple strength run
            steps = [
                WorkoutStep("Warmup", warmup_time, 'warmup', 'speed', 2.5, 3.0),
                WorkoutStep("Strength Run", work_time * 60, 'active', 'speed', 3.5, 4.0),
                WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'speed', 2.5, 3.0)
            ]

    else:
        # Default running workout
        steps = [
            WorkoutStep("Warmup", 10 * 60, 'warmup', 'heart_rate', 65, 75),
            WorkoutStep("Main Run", (duration_min - 15) * 60, 'active', 'heart_rate', 75, 85),
            WorkoutStep("Cooldown", 5 * 60, 'cooldown', 'heart_rate', 65, 75)
        ]

    return steps


def create_swimming_workout_steps(workout: Dict) -> List[WorkoutStep]:
    """
    Create structured workout steps for swimming workouts.

    Args:
        workout: Workout dictionary from suggest_workout()

    Returns:
        List of WorkoutStep objects
    """
    duration_min = workout['duration_minutes']
    workout_name = workout['name'].lower()

    steps = []

    if 'recovery' in workout_name:
        # Easy recovery swim
        steps = [
            WorkoutStep("Easy Swim", duration_min * 60, 'recovery', 'heart_rate', 60, 70)
        ]

    elif 'endurance' in workout_name or 'base' in workout_name:
        # Steady aerobic swim
        steps = [
            WorkoutStep("Warmup", 10 * 60, 'warmup', 'heart_rate', 65, 75),
            WorkoutStep("Steady Swim", (duration_min - 15) * 60, 'active', 'heart_rate', 75, 85),
            WorkoutStep("Cooldown", 5 * 60, 'cooldown', 'heart_rate', 65, 75)
        ]

    elif 'tempo' in workout_name or 'threshold' in workout_name:
        # Threshold swimming intervals
        warmup_time = 10 * 60
        cooldown_time = 10 * 60
        work_time = duration_min - 20

        # 4-6 x 200m threshold with rest
        if work_time >= 20:
            interval_duration = 4 * 60  # ~4 min per 200m interval
            recovery_duration = 45
            num_intervals = min(6, work_time // 5)

            steps.append(WorkoutStep("Warmup", warmup_time, 'warmup', 'heart_rate', 65, 75))

            for i in range(num_intervals):
                steps.append(WorkoutStep(f"200m Threshold {i+1}", interval_duration, 'active', 'heart_rate', 85, 92))
                if i < num_intervals - 1:
                    steps.append(WorkoutStep(f"Rest {i+1}", recovery_duration, 'recovery', 'heart_rate', 60, 70))

            steps.append(WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'heart_rate', 65, 75))
        else:
            # Continuous threshold
            steps = [
                WorkoutStep("Warmup", warmup_time, 'warmup', 'heart_rate', 65, 75),
                WorkoutStep("Threshold", work_time * 60, 'active', 'heart_rate', 80, 88),
                WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'heart_rate', 65, 75)
            ]

    elif 'interval' in workout_name or 'vo2' in workout_name:
        # VO2 max intervals for swimming
        warmup_time = 15 * 60
        cooldown_time = 10 * 60
        work_time = duration_min - 25

        if work_time >= 20:
            # 8-10 x 100m at mile pace
            interval_duration = 90  # ~1.5 min per 100m
            recovery_duration = 20
            num_intervals = min(10, work_time // 2)

            steps.append(WorkoutStep("Warmup", warmup_time, 'warmup', 'heart_rate', 65, 75))

            for i in range(num_intervals):
                steps.append(WorkoutStep(f"100m Fast {i+1}", interval_duration, 'active', 'heart_rate', 90, 98))
                if i < num_intervals - 1:
                    steps.append(WorkoutStep(f"Rest {i+1}", recovery_duration, 'recovery', 'heart_rate', 60, 70))

            steps.append(WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'heart_rate', 65, 75))
        else:
            # Short high intensity
            steps = [
                WorkoutStep("Warmup", warmup_time, 'warmup', 'heart_rate', 65, 75),
                WorkoutStep("Fast Swim", work_time * 60, 'active', 'heart_rate', 88, 95),
                WorkoutStep("Cooldown", cooldown_time, 'cooldown', 'heart_rate', 65, 75)
            ]

    else:
        # Default swimming workout
        steps = [
            WorkoutStep("Warmup", 10 * 60, 'warmup', 'heart_rate', 65, 75),
            WorkoutStep("Main Set", (duration_min - 15) * 60, 'active', 'heart_rate', 75, 85),
            WorkoutStep("Cooldown", 5 * 60, 'cooldown', 'heart_rate', 65, 75)
        ]

    return steps


def map_intensity_to_fit(intensity: str) -> Intensity:
    """Map workout step intensity to FIT file intensity enum."""
    intensity_map = {
        'warmup': Intensity.WARMUP,
        'active': Intensity.ACTIVE,
        'recovery': Intensity.RECOVERY,
        'cooldown': Intensity.COOLDOWN
    }
    return intensity_map.get(intensity, Intensity.ACTIVE)


def map_target_type_to_fit(target_type: str) -> WorkoutStepTarget:
    """Map target type to FIT file target enum."""
    target_map = {
        'heart_rate': WorkoutStepTarget.HEART_RATE,
        'power': WorkoutStepTarget.POWER,
        'power_3s': WorkoutStepTarget.POWER_3S,
        'speed': WorkoutStepTarget.SPEED,
        'cadence': WorkoutStepTarget.CADENCE,
        'open': WorkoutStepTarget.OPEN
    }
    return target_map.get(target_type, WorkoutStepTarget.HEART_RATE)


def create_fit_workout_file(workout: Dict, output_filename: str = None) -> str:
    """
    Create a FIT workout file from a workout suggestion.

    Args:
        workout: Workout dictionary from suggest_workout()
        output_filename: Optional filename for the output file

    Returns:
        Path to the created FIT file
    """
    if output_filename is None:
        # Generate filename based on workout name and date
        safe_name = workout['name'].replace(' ', '_').replace('/', '_')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_filename = f"{safe_name}_{timestamp}.fit"

    # Determine sport type and get workout steps
    activity_type = workout['activity_type'].lower()
    if activity_type == 'cycling':
        sport = Sport.CYCLING
    elif activity_type == 'running':
        sport = Sport.RUNNING
    elif activity_type == 'swimming':
        sport = Sport.SWIMMING
    else:
        sport = Sport.GENERIC

    # Use enhanced workout steps
    workout_steps = get_workout_steps_for_fit(workout)

    # Create FIT file builder
    builder = FitFileBuilder(auto_define=True, min_string_size=50)

    # Create workout message
    workout_message = WorkoutMessage()
    workout_message.wkt_name = workout['name']  # Use correct field name
    workout_message.sport = sport
    workout_message.num_valid_steps = len(workout_steps)

    builder.add(workout_message)

    # Add workout steps
    for idx, step in enumerate(workout_steps):
        step_message = WorkoutStepMessage()
        step_message.message_index = idx
        step_message.wkt_step_name = step.name  # Use correct field name from examples
        step_message.intensity = map_intensity_to_fit(step.intensity)
        step_message.duration_type = WorkoutStepDuration.TIME
        step_message.duration_time = float(step.duration_seconds)  # Ensure it's float

        # Set target based on step target type
        target_type_fit = map_target_type_to_fit(step.target_type)
        step_message.target_type = target_type_fit

        if step.target_low is not None and step.target_high is not None:
            if step.target_type in ['power', 'power_3s']:
                # Power targets as percentages (0-100 scale in FIT files)
                step_message.custom_target_value_low = int(step.target_low)
                step_message.custom_target_value_high = int(step.target_high)
            elif step.target_type == 'speed':
                # Speed targets in m/s
                step_message.custom_target_speed_low = step.target_low
                step_message.custom_target_speed_high = step.target_high
            elif step.target_type == 'heart_rate':
                # Heart rate targets as percentages (0-100 scale)
                step_message.custom_target_value_low = int(step.target_low)
                step_message.custom_target_value_high = int(step.target_high)
            elif step.target_type == 'cadence':
                # Cadence targets in rpm
                step_message.custom_target_value_low = int(step.target_low)
                step_message.custom_target_value_high = int(step.target_high)
        else:
            # Set open target if no specific targets
            step_message.target_type = WorkoutStepTarget.OPEN

        builder.add(step_message)

    # Build and save the FIT file
    fit_file = builder.build()

    with open(output_filename, 'wb') as f:
        f.write(fit_file.to_bytes())

    return output_filename


def get_workout_summary(workout_steps: List[WorkoutStep]) -> str:
    """
    Generate a human-readable summary of workout steps.

    Args:
        workout_steps: List of WorkoutStep objects

    Returns:
        Formatted string summary of the workout
    """
    summary_lines = []
    total_time = 0

    for step in workout_steps:
        duration_min = step.duration_seconds // 60
        duration_sec = step.duration_seconds % 60
        total_time += step.duration_seconds

        time_str = f"{duration_min:02d}:{duration_sec:02d}"
        target_str = ""

        if step.target_low is not None and step.target_high is not None:
            if step.target_type in ['power', 'power_3s']:
                target_str = f"@ {step.target_low:.0f}-{step.target_high:.0f}%"
            elif step.target_type == 'speed':
                # Convert m/s to pace (min/km for display)
                pace_low = 1000 / (step.target_high * 60)  # slower pace from higher speed
                pace_high = 1000 / (step.target_low * 60)  # faster pace from lower speed
                target_str = f"@ {pace_low:.1f}-{pace_high:.1f} min/km"
            elif step.target_type == 'heart_rate':
                target_str = f"@ {step.target_low:.0f}-{step.target_high:.0f}% HR"
            elif step.target_type == 'cadence':
                target_str = f"@ {step.target_low:.0f}-{step.target_high:.0f} rpm"

        summary_lines.append(f"  {time_str} - {step.name} ({step.intensity}) {target_str}")

    total_min = total_time // 60
    summary_lines.insert(0, f"Total Duration: {total_min} minutes")
    summary_lines.insert(1, "")

    return "\n".join(summary_lines)