"""
Enhanced workout generator using professional workout templates.
Replaces manual workout step generation with structured template system.
"""

from typing import Dict, List
from workout_templates import (
    WorkoutTemplate, WorkoutSegment, WorkoutPhase, IntensityZone,
    get_workout_template, ALL_WORKOUT_TEMPLATES
)
from fit_generator import WorkoutStep


class EnhancedWorkoutStep:
    """Enhanced workout step with additional metadata from templates."""

    def __init__(self, segment: WorkoutSegment):
        self.name = segment.name
        self.duration_seconds = segment.duration_seconds
        self.intensity = self._map_intensity_zone_to_string(segment.intensity_zone)
        self.target_type = 'power_3s'  # Default to power for cycling
        self.target_low = segment.power_low
        self.target_high = segment.power_high
        self.description = segment.description
        self.cadence_guidance = segment.cadence_guidance
        self.intensity_zone = segment.intensity_zone

    def _map_intensity_zone_to_string(self, zone: IntensityZone) -> str:
        """Map intensity zone to workout step intensity string."""
        mapping = {
            IntensityZone.ACTIVE_RECOVERY: 'recovery',
            IntensityZone.ENDURANCE: 'active',
            IntensityZone.TEMPO: 'active',
            IntensityZone.THRESHOLD: 'active',
            IntensityZone.VO2MAX: 'active',
            IntensityZone.ANAEROBIC: 'active',
            IntensityZone.NEUROMUSCULAR: 'active'
        }
        return mapping.get(zone, 'active')

    def to_workout_step(self) -> WorkoutStep:
        """Convert to standard WorkoutStep for compatibility."""
        return WorkoutStep(
            name=self.name,
            duration_seconds=self.duration_seconds,
            intensity=self.intensity,
            target_type=self.target_type,
            target_low=self.target_low,
            target_high=self.target_high
        )


def determine_training_phase(recent_tss: float, recent_workouts: List[Dict]) -> WorkoutPhase:
    """
    Determine current training phase based on recent training load and patterns.

    Args:
        recent_tss: Total TSS from last 14 days
        recent_workouts: List of recent workouts

    Returns:
        Appropriate WorkoutPhase
    """
    # Analyze recent training intensity and volume
    if recent_tss < 150:
        # Low training load - good for building
        return WorkoutPhase.BUILD
    elif recent_tss < 300:
        # Moderate load - continue building or maintain
        return WorkoutPhase.BUILD
    elif recent_tss < 450:
        # High load - might need to peak or maintain
        return WorkoutPhase.PEAK
    else:
        # Very high load - recovery needed
        return WorkoutPhase.RECOVERY


def map_workout_name_to_type(workout_name: str) -> str:
    """Map workout name to workout type for template selection."""
    name_lower = workout_name.lower()

    if 'recovery' in name_lower:
        return 'recovery'
    elif 'endurance' in name_lower or 'base' in name_lower:
        return 'endurance'
    elif 'tempo' in name_lower or 'threshold' in name_lower:
        return 'tempo'
    elif 'interval' in name_lower or 'vo2' in name_lower:
        return 'intervals'
    elif 'strength' in name_lower:
        return 'strength'
    elif 'sprint' in name_lower:
        return 'sprint'
    elif 'anaerobic' in name_lower:
        return 'anaerobic'
    else:
        return 'endurance'  # Default


def create_enhanced_workout_steps(workout: Dict) -> List[EnhancedWorkoutStep]:
    """
    Create enhanced workout steps using professional templates.

    Args:
        workout: Workout dictionary from suggest_workout()

    Returns:
        List of EnhancedWorkoutStep objects
    """
    # Determine training phase
    context = workout.get('training_context', {})
    recent_tss = context.get('recent_14d_tss', 200)
    training_phase_str = context.get('training_phase', 'build')

    # Map training phase string to enum
    phase_map = {
        'build': WorkoutPhase.BUILD,
        'maintain': WorkoutPhase.BUILD,  # Treat maintain as build
        'recovery': WorkoutPhase.RECOVERY,
        'base': WorkoutPhase.BASE,
        'peak': WorkoutPhase.PEAK
    }

    training_phase = phase_map.get(training_phase_str.lower(), WorkoutPhase.BUILD)

    # Override phase if recovery is needed
    if context.get('needs_recovery', False) or recent_tss > 450:
        training_phase = WorkoutPhase.RECOVERY

    # Override phase for specific alternative types to ensure proper template selection
    workout_type = workout.get('alternative_type')
    if workout_type == 'endurance':
        training_phase = WorkoutPhase.BASE  # Endurance templates are in BASE phase
    elif workout_type == 'recovery':
        training_phase = WorkoutPhase.RECOVERY

    # Get workout type and details
    workout_name = workout.get('name', '')
    # Check for alternative_type first (set by generate_alternative_suggestions)
    workout_type = workout.get('alternative_type')
    if not workout_type:
        workout_type = map_workout_name_to_type(workout_name)
    duration_minutes = workout.get('duration_minutes', 60)
    activity_type = workout.get('activity_type', 'cycling')

    # Get appropriate template
    template = get_workout_template(workout_type, training_phase, duration_minutes, activity_type)

    if not template:
        # Fallback to simple endurance template
        return create_fallback_workout_steps(workout)

    # Convert template segments to enhanced workout steps
    enhanced_steps = []
    for segment in template.segments:
        # Adapt power zones for running (convert to pace zones)
        if activity_type == 'running':
            segment = adapt_segment_for_running(segment)

        enhanced_step = EnhancedWorkoutStep(segment)

        # Set appropriate target type based on activity
        if activity_type == 'running':
            enhanced_step.target_type = 'speed'
            # Convert power percentages to speed ranges (rough approximation)
            enhanced_step.target_low = segment.power_low / 100 * 4.0  # ~4 m/s base pace
            enhanced_step.target_high = segment.power_high / 100 * 4.2
        elif activity_type == 'cycling':
            enhanced_step.target_type = 'power_3s'
            # Power percentages are already correct
        else:
            enhanced_step.target_type = 'heart_rate'
            # Use power percentages as HR percentages

        enhanced_steps.append(enhanced_step)

    return enhanced_steps


def adapt_segment_for_running(segment: WorkoutSegment) -> WorkoutSegment:
    """
    Adapt a cycling power-based segment for running pace zones.

    Args:
        segment: Original workout segment

    Returns:
        Adapted segment with running-appropriate zones
    """
    # Map power zones to running pace zones (approximate)
    # These are rough guidelines and should be customized per athlete
    zone_adaptations = {
        IntensityZone.ACTIVE_RECOVERY: (60, 70),   # Very easy pace
        IntensityZone.ENDURANCE: (70, 80),         # Conversational pace
        IntensityZone.TEMPO: (80, 88),             # Comfortably hard
        IntensityZone.THRESHOLD: (88, 95),         # Threshold pace
        IntensityZone.VO2MAX: (95, 105),           # 5K race pace
        IntensityZone.ANAEROBIC: (105, 115),       # 1500m pace
        IntensityZone.NEUROMUSCULAR: (115, 125)    # 800m pace
    }

    power_low, power_high = zone_adaptations.get(segment.intensity_zone, (75, 85))

    return WorkoutSegment(
        name=segment.name.replace("Power", "Pace"),
        duration_seconds=segment.duration_seconds,
        intensity_zone=segment.intensity_zone,
        power_low=power_low,
        power_high=power_high,
        description=segment.description.replace("power", "pace"),
        cadence_guidance=segment.cadence_guidance
    )


def create_fallback_workout_steps(workout: Dict) -> List[EnhancedWorkoutStep]:
    """
    Create basic workout steps as fallback when no template is found.

    Args:
        workout: Workout dictionary

    Returns:
        List of basic EnhancedWorkoutStep objects
    """
    duration_minutes = workout.get('duration_minutes', 60)
    workout_name = workout.get('name', 'Basic Workout')

    # Create simple 3-part workout
    warmup_duration = min(15, duration_minutes // 4) * 60
    cooldown_duration = min(10, duration_minutes // 6) * 60
    main_duration = (duration_minutes * 60) - warmup_duration - cooldown_duration

    segments = [
        WorkoutSegment("Warmup", warmup_duration, IntensityZone.ENDURANCE, 55, 70, "Easy warmup"),
        WorkoutSegment("Main Set", main_duration, IntensityZone.TEMPO, 75, 85, "Main workout effort"),
        WorkoutSegment("Cooldown", cooldown_duration, IntensityZone.ENDURANCE, 55, 65, "Easy cooldown")
    ]

    return [EnhancedWorkoutStep(segment) for segment in segments]


def get_enhanced_workout_summary(enhanced_steps: List[EnhancedWorkoutStep]) -> str:
    """
    Generate a detailed summary of enhanced workout steps.

    Args:
        enhanced_steps: List of EnhancedWorkoutStep objects

    Returns:
        Formatted string summary with enhanced details
    """
    summary_lines = []
    total_time = 0

    # Calculate total duration
    for step in enhanced_steps:
        total_time += step.duration_seconds

    total_min = total_time // 60
    summary_lines.append(f"Total Duration: {total_min} minutes")
    summary_lines.append("")

    # Add zone distribution
    zone_time = {}
    for step in enhanced_steps:
        zone = step.intensity_zone
        zone_time[zone] = zone_time.get(zone, 0) + step.duration_seconds

    summary_lines.append("Zone Distribution:")
    for zone, seconds in zone_time.items():
        minutes = seconds // 60
        percentage = (seconds / total_time) * 100
        summary_lines.append(f"  {zone.name}: {minutes}min ({percentage:.0f}%)")

    summary_lines.append("")

    # Add detailed step breakdown
    for step in enhanced_steps:
        duration_min = step.duration_seconds // 60
        duration_sec = step.duration_seconds % 60
        time_str = f"{duration_min:02d}:{duration_sec:02d}"

        target_str = ""
        if step.target_low and step.target_high:
            if step.target_type == 'power_3s':
                target_str = f"@ {step.target_low:.0f}-{step.target_high:.0f}% FTP"
            elif step.target_type == 'speed':
                # Convert m/s to pace (min/km for display)
                if step.target_high > 0:
                    pace_low = 1000 / (step.target_high * 60)
                    pace_high = 1000 / (step.target_low * 60) if step.target_low > 0 else pace_low + 1
                    target_str = f"@ {pace_low:.1f}-{pace_high:.1f} min/km"
            elif step.target_type == 'heart_rate':
                target_str = f"@ {step.target_low:.0f}-{step.target_high:.0f}% HR"

        cadence_str = f" [{step.cadence_guidance}]" if step.cadence_guidance else ""

        summary_lines.append(f"  {time_str} - {step.name} ({step.intensity_zone.name}) {target_str}{cadence_str}")
        if step.description and step.description != step.name:
            summary_lines.append(f"        → {step.description}")

    return "\n".join(summary_lines)


def generate_alternative_suggestions(
    recent_tss: float,
    available_minutes: int,
    activity_type: str,
    recent_workouts: List[Dict],
    exclude_categories: List[str] = None
) -> List[Dict]:
    """
    Generate alternative workout suggestions with different templates.

    Args:
        recent_tss: Total TSS from last 14 days
        available_minutes: Time available for workout
        activity_type: Preferred activity type
        recent_workouts: List of recent workouts
        exclude_categories: Categories to exclude from alternatives

    Returns:
        List of alternative workout suggestions
    """
    from workout_generator import suggest_workout

    exclude_categories = exclude_categories or []
    alternatives = []

    # Generate different workout types based on training phase and available time
    workout_types_to_try = []

    # Determine base training phase
    if recent_tss < 150:
        phase = "build"
        workout_types_to_try = ["intervals", "tempo", "endurance", "strength"]
    elif recent_tss < 300:
        phase = "build"
        workout_types_to_try = ["tempo", "intervals", "endurance", "recovery"]
    elif recent_tss < 450:
        phase = "peak"
        workout_types_to_try = ["intervals", "tempo", "anaerobic", "recovery"]
    else:
        phase = "recovery"
        workout_types_to_try = ["recovery", "endurance"]

    # Filter out excluded categories
    workout_types_to_try = [wt for wt in workout_types_to_try if wt not in exclude_categories]

    # Generate alternatives by modifying workout type
    for workout_type in workout_types_to_try[:3]:  # Limit to 3 alternatives
        try:
            # Create a modified suggestion
            alt_suggestion = suggest_workout(recent_tss, available_minutes, activity_type, recent_workouts)

            # Override the workout name to match the alternative type
            type_names = {
                "recovery": "Active Recovery",
                "endurance": "Endurance Base",
                "tempo": "Sweet Spot Training",
                "intervals": "VO2 Max Intervals",
                "strength": "Strength Intervals",
                "anaerobic": "Anaerobic Power",
                "threshold": "Threshold Development"
            }

            alt_suggestion['name'] = type_names.get(workout_type, f"{workout_type.title()} Workout")
            alt_suggestion['alternative_type'] = workout_type

            # Adjust description based on type
            descriptions = {
                "recovery": "Easy-paced active recovery to promote blood flow and facilitate recovery.",
                "endurance": "Steady aerobic effort to build endurance foundation and aerobic capacity.",
                "tempo": "Sweet spot training at 88-93% FTP for maximum aerobic adaptation.",
                "intervals": "High-intensity VO2 max intervals to improve maximal oxygen uptake.",
                "strength": "Low-cadence strength intervals to build muscular endurance and force.",
                "anaerobic": "Short, high-power intervals above FTP to develop anaerobic capacity.",
                "threshold": "Sustained efforts at lactate threshold to improve FTP."
            }

            alt_suggestion['description'] = descriptions.get(workout_type, alt_suggestion['description'])

            # Adjust target TSS based on type
            tss_multipliers = {
                "recovery": 0.4,
                "endurance": 0.7,
                "tempo": 0.9,
                "intervals": 1.1,
                "strength": 0.8,
                "anaerobic": 1.0,
                "threshold": 1.0
            }

            multiplier = tss_multipliers.get(workout_type, 1.0)
            alt_suggestion['target_tss'] = round(alt_suggestion['target_tss'] * multiplier, 1)

            alternatives.append(alt_suggestion)

        except Exception as e:
            # Skip this alternative if there's an error
            continue

    return alternatives


def get_workout_template_info(workout: Dict) -> Dict:
    """
    Get information about the selected workout template.

    Args:
        workout: Workout dictionary

    Returns:
        Dictionary with template information
    """
    context = workout.get('training_context', {})
    recent_tss = context.get('recent_14d_tss', 200)
    training_phase_str = context.get('training_phase', 'build')

    phase_map = {
        'build': WorkoutPhase.BUILD,
        'maintain': WorkoutPhase.BUILD,
        'recovery': WorkoutPhase.RECOVERY,
        'base': WorkoutPhase.BASE,
        'peak': WorkoutPhase.PEAK
    }

    training_phase = phase_map.get(training_phase_str.lower(), WorkoutPhase.BUILD)
    if context.get('needs_recovery', False) or recent_tss > 450:
        training_phase = WorkoutPhase.RECOVERY

    # Override phase for specific alternative types to ensure proper template selection
    workout_type_alt = workout.get('alternative_type')
    if workout_type_alt == 'endurance':
        training_phase = WorkoutPhase.BASE  # Endurance templates are in BASE phase
    elif workout_type_alt == 'recovery':
        training_phase = WorkoutPhase.RECOVERY

    workout_name = workout.get('name', '')
    # Check for alternative_type first (set by generate_alternative_suggestions)
    workout_type = workout.get('alternative_type')
    if not workout_type:
        workout_type = map_workout_name_to_type(workout_name)
    duration_minutes = workout.get('duration_minutes', 60)
    activity_type = workout.get('activity_type', 'cycling')

    template = get_workout_template(workout_type, training_phase, duration_minutes, activity_type)

    if template:
        return {
            'template_name': template.name,
            'category': template.category,
            'phase': training_phase.value,
            'target_tss_per_hour': template.target_tss_per_hour,
            'tags': template.tags,
            'description': template.description,
            'total_segments': len(template.segments)
        }
    else:
        return {
            'template_name': 'Fallback Template',
            'category': 'basic',
            'phase': training_phase.value,
            'target_tss_per_hour': 60,
            'tags': ['basic'],
            'description': 'Simple fallback workout structure',
            'total_segments': 3
        }