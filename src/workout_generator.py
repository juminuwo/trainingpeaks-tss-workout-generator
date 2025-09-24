from datetime import datetime, timedelta
from typing import Optional, Dict, List
from dataclasses import dataclass
from enum import Enum

def clean_workouts(workouts: list[dict]) -> list[dict]:
    """
    Cleans and transforms the workout data.

    Args:
        workouts: A list of workout dictionaries.

    Returns:
        A list of cleaned workout dictionaries.
    """
    cleaned_workouts = []
    for workout in workouts:
        cleaned_workout = {}
        for key, value in workout.items():
            if "Date" in key or "Day" in key:
                try:
                    cleaned_workout[key] = datetime.strptime(value, "%Y-%m-%d")
                except (ValueError, TypeError):
                    cleaned_workout[key] = None
            elif isinstance(value, str) and value.isdigit():
                cleaned_workout[key] = int(value)
            elif isinstance(value, str) and '.' in value:
                try:
                    cleaned_workout[key] = float(value)
                except ValueError:
                    cleaned_workout[key] = 0.0
            elif value == '' or value is None:
                cleaned_workout[key] = None
            else:
                cleaned_workout[key] = value
        cleaned_workouts.append(cleaned_workout)
    return cleaned_workouts


def calculate_total_tss(workouts: list[dict], days: int = 14) -> float:
    """
    Calculates the total Training Stress Score (TSS) from workouts over the last N days.

    Args:
        workouts: List of cleaned workout dictionaries
        days: Number of days to look back (default 14)

    Returns:
        Total TSS from workouts in the specified timeframe
    """
    if not workouts:
        return 0.0

    cutoff_date = datetime.now() - timedelta(days=days)
    total_tss = 0.0

    for workout in workouts:
        workout_date = workout.get('WorkoutDay')
        tss = workout.get('TSS')

        # Skip if no date or TSS data
        if not workout_date or tss is None:
            continue

        # Skip if workout is older than cutoff
        if isinstance(workout_date, datetime) and workout_date < cutoff_date:
            continue

        # Add TSS if it's a valid number
        if isinstance(tss, (int, float)) and tss > 0:
            total_tss += tss

    return total_tss


class ActivityType(Enum):
    CYCLING = "cycling"
    RUNNING = "running"
    SWIMMING = "swimming"


@dataclass
class WorkoutTemplate:
    name: str
    activity_type: ActivityType
    min_duration: int  # in minutes
    max_duration: int  # in minutes
    target_tss_per_hour: float
    intensity_description: str
    description: str


# Workout templates for different training phases
WORKOUT_TEMPLATES = {
    "recovery": WorkoutTemplate(
        name="Recovery Ride/Run",
        activity_type=ActivityType.CYCLING,  # Will be adjusted based on user input
        min_duration=30,
        max_duration=90,
        target_tss_per_hour=20,
        intensity_description="Very Easy",
        description="Easy aerobic activity to promote recovery. Keep intensity low and focus on movement."
    ),
    "endurance": WorkoutTemplate(
        name="Endurance Base",
        activity_type=ActivityType.CYCLING,
        min_duration=60,
        max_duration=180,
        target_tss_per_hour=45,
        intensity_description="Moderate",
        description="Steady aerobic effort. Comfortable pace where you can maintain conversation."
    ),
    "tempo": WorkoutTemplate(
        name="Tempo Intervals",
        activity_type=ActivityType.CYCLING,
        min_duration=45,
        max_duration=120,
        target_tss_per_hour=75,
        intensity_description="Moderately Hard",
        description="Sustained efforts at threshold pace. Comfortably hard effort you could maintain for 1 hour."
    ),
    "intervals": WorkoutTemplate(
        name="VO2 Max Intervals",
        activity_type=ActivityType.CYCLING,
        min_duration=45,
        max_duration=90,
        target_tss_per_hour=90,
        intensity_description="Hard",
        description="High-intensity intervals at VO2 max. Short, hard efforts with recovery between."
    ),
    "strength": WorkoutTemplate(
        name="Strength Intervals",
        activity_type=ActivityType.CYCLING,
        min_duration=45,
        max_duration=75,
        target_tss_per_hour=60,
        intensity_description="Variable",
        description="Low-cadence, high-torque intervals to build strength. Focus on muscular force."
    )
}


def suggest_workout(
    recent_tss: float,
    available_minutes: int,
    activity_type: str = "cycling",
    recent_workouts: List[dict] = None
) -> Dict:
    """
    Suggests a workout based on recent training load and available time.

    Args:
        recent_tss: Total TSS from last 14 days
        available_minutes: Time available for workout
        activity_type: Preferred activity ("cycling", "running", etc.)
        recent_workouts: List of recent workouts to check for recovery needs

    Returns:
        Dictionary containing suggested workout details
    """
    # Determine training phase based on recent TSS
    # These thresholds are general guidelines and can be adjusted
    if recent_tss < 200:
        training_phase = "build"  # Low load, can handle more intensity
    elif recent_tss < 400:
        training_phase = "maintain"  # Moderate load, balanced approach
    else:
        training_phase = "recovery"  # High load, need recovery

    # Check if last workout was high intensity (basic fatigue check)
    needs_recovery = False
    if recent_workouts and len(recent_workouts) > 0:
        last_workout = recent_workouts[-1]
        last_tss = last_workout.get('TSS', 0) or 0
        if last_tss > 80:  # High TSS workout
            needs_recovery = True

    # Select workout type based on available time and training phase
    if needs_recovery or training_phase == "recovery":
        workout_key = "recovery"
    elif available_minutes < 60:
        # Short workouts are usually higher intensity or strength
        workout_key = "strength" if recent_tss < 300 else "recovery"
    elif available_minutes >= 120:
        # Longer workouts can be endurance or tempo
        workout_key = "endurance" if training_phase == "build" else "tempo"
    else:
        # Medium duration - intervals or tempo based on recent load
        workout_key = "intervals" if training_phase == "build" else "tempo"

    # Get base template and customize
    template = WORKOUT_TEMPLATES[workout_key]

    # Adjust duration to fit available time
    suggested_duration = min(max(available_minutes, template.min_duration), template.max_duration)
    if available_minutes < template.min_duration:
        suggested_duration = available_minutes

    # Calculate target TSS for this workout
    target_tss = (suggested_duration / 60) * template.target_tss_per_hour

    # Customize activity type
    activity_map = {
        "cycling": ActivityType.CYCLING,
        "running": ActivityType.RUNNING,
        "swimming": ActivityType.SWIMMING
    }
    selected_activity = activity_map.get(activity_type.lower(), ActivityType.CYCLING)

    # Adjust workout name for activity type
    workout_name = template.name
    if selected_activity == ActivityType.RUNNING:
        workout_name = workout_name.replace("Ride", "Run")
    elif selected_activity == ActivityType.SWIMMING:
        workout_name = workout_name.replace("Ride", "Swim").replace("Run", "Swim")

    return {
        "name": workout_name,
        "activity_type": selected_activity.value,
        "duration_minutes": suggested_duration,
        "target_tss": round(target_tss, 1),
        "intensity": template.intensity_description,
        "description": template.description,
        "training_context": {
            "recent_14d_tss": recent_tss,
            "training_phase": training_phase,
            "needs_recovery": needs_recovery
        }
    }
