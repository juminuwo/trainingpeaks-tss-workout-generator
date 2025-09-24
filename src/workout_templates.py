"""
Comprehensive workout template library based on established training methodologies.
Contains structured workouts inspired by common training patterns from coaching literature.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
from enum import Enum


class WorkoutPhase(Enum):
    """Training phases for periodization."""
    BASE = "base"
    BUILD = "build"
    PEAK = "peak"
    RECOVERY = "recovery"


class IntensityZone(Enum):
    """Training intensity zones."""
    ACTIVE_RECOVERY = 1  # <55% FTP
    ENDURANCE = 2        # 55-75% FTP
    TEMPO = 3           # 76-90% FTP
    THRESHOLD = 4       # 91-105% FTP
    VO2MAX = 5          # 106-120% FTP
    ANAEROBIC = 6       # 121-150% FTP
    NEUROMUSCULAR = 7   # >150% FTP


@dataclass
class WorkoutSegment:
    """Represents a single segment within a workout."""
    name: str
    duration_seconds: int
    intensity_zone: IntensityZone
    power_low: float  # As percentage of FTP
    power_high: float  # As percentage of FTP
    description: str
    cadence_guidance: Optional[str] = None


@dataclass
class WorkoutTemplate:
    """Complete workout template with all segments."""
    name: str
    category: str
    phase: WorkoutPhase
    duration_range: Tuple[int, int]  # min and max duration in minutes
    target_tss_per_hour: float
    description: str
    segments: List[WorkoutSegment]
    tags: List[str]


# Base Building Workouts (Phase 1-2 equivalent)
BASE_WORKOUTS = [
    WorkoutTemplate(
        name="Endurance Foundation",
        category="endurance",
        phase=WorkoutPhase.BASE,
        duration_range=(60, 180),
        target_tss_per_hour=50,
        description="Steady aerobic base building at endurance pace. Foundation for all future training.",
        segments=[
            WorkoutSegment("Warmup", 10*60, IntensityZone.ENDURANCE, 50, 65, "Gradual warmup"),
            WorkoutSegment("Main Set", 0, IntensityZone.ENDURANCE, 65, 75, "Steady aerobic effort"),  # Duration calculated
            WorkoutSegment("Cooldown", 10*60, IntensityZone.ACTIVE_RECOVERY, 45, 60, "Easy spinning")
        ],
        tags=["aerobic", "base", "endurance"]
    ),

    WorkoutTemplate(
        name="Tempo Progression",
        category="tempo",
        phase=WorkoutPhase.BASE,
        duration_range=(60, 120),
        target_tss_per_hour=65,
        description="Progressive tempo intervals building aerobic power at upper Zone 2 / lower Zone 3.",
        segments=[
            WorkoutSegment("Warmup", 15*60, IntensityZone.ENDURANCE, 50, 70, "Progressive warmup"),
            WorkoutSegment("Tempo Block 1", 15*60, IntensityZone.TEMPO, 76, 85, "First tempo effort"),
            WorkoutSegment("Recovery", 5*60, IntensityZone.ENDURANCE, 60, 70, "Active recovery"),
            WorkoutSegment("Tempo Block 2", 15*60, IntensityZone.TEMPO, 78, 87, "Second tempo effort"),
            WorkoutSegment("Recovery", 5*60, IntensityZone.ENDURANCE, 60, 70, "Active recovery"),
            WorkoutSegment("Tempo Block 3", 10*60, IntensityZone.TEMPO, 80, 88, "Final tempo effort"),
            WorkoutSegment("Cooldown", 10*60, IntensityZone.ENDURANCE, 55, 65, "Easy cooldown")
        ],
        tags=["tempo", "threshold", "progression"]
    ),

    WorkoutTemplate(
        name="Recovery Spin",
        category="recovery",
        phase=WorkoutPhase.RECOVERY,
        duration_range=(30, 90),
        target_tss_per_hour=25,
        description="Easy recovery workout to promote blood flow and active recovery.",
        segments=[
            WorkoutSegment("Easy Spin", 0, IntensityZone.ACTIVE_RECOVERY, 45, 60, "Very easy effort throughout")
        ],
        tags=["recovery", "easy", "active_recovery"]
    )
]

# Build Phase Workouts (Phase 3-6 equivalent)
BUILD_WORKOUTS = [
    WorkoutTemplate(
        name="Sweet Spot Intervals",
        category="tempo",
        phase=WorkoutPhase.BUILD,
        duration_range=(60, 90),
        target_tss_per_hour=75,
        description="Sweet Spot training at 88-93% FTP. Maximum aerobic adaptation with manageable fatigue.",
        segments=[
            WorkoutSegment("Warmup", 15*60, IntensityZone.ENDURANCE, 50, 75, "Progressive warmup with openers"),
            WorkoutSegment("Sweet Spot 1", 12*60, IntensityZone.TEMPO, 88, 93, "First sweet spot interval"),
            WorkoutSegment("Recovery", 3*60, IntensityZone.ENDURANCE, 60, 70, "Easy spinning"),
            WorkoutSegment("Sweet Spot 2", 12*60, IntensityZone.TEMPO, 88, 93, "Second sweet spot interval"),
            WorkoutSegment("Recovery", 3*60, IntensityZone.ENDURANCE, 60, 70, "Easy spinning"),
            WorkoutSegment("Sweet Spot 3", 10*60, IntensityZone.TEMPO, 88, 93, "Final sweet spot interval"),
            WorkoutSegment("Cooldown", 15*60, IntensityZone.ENDURANCE, 55, 65, "Easy cooldown")
        ],
        tags=["sweet_spot", "tempo", "intervals"]
    ),

    WorkoutTemplate(
        name="Threshold Development",
        category="threshold",
        phase=WorkoutPhase.BUILD,
        duration_range=(60, 90),
        target_tss_per_hour=85,
        description="Lactate threshold intervals at FTP. Improve power at threshold.",
        segments=[
            WorkoutSegment("Warmup", 15*60, IntensityZone.ENDURANCE, 50, 75, "Build up to threshold"),
            WorkoutSegment("Threshold 1", 8*60, IntensityZone.THRESHOLD, 95, 100, "First threshold block"),
            WorkoutSegment("Recovery", 4*60, IntensityZone.ENDURANCE, 65, 75, "Active recovery"),
            WorkoutSegment("Threshold 2", 10*60, IntensityZone.THRESHOLD, 98, 103, "Extended threshold"),
            WorkoutSegment("Recovery", 3*60, IntensityZone.ENDURANCE, 65, 75, "Active recovery"),
            WorkoutSegment("Threshold 3", 8*60, IntensityZone.THRESHOLD, 95, 100, "Final threshold push"),
            WorkoutSegment("Cooldown", 12*60, IntensityZone.ENDURANCE, 55, 65, "Extended cooldown")
        ],
        tags=["threshold", "ftp", "lactate"]
    ),

    WorkoutTemplate(
        name="VO2 Max Development",
        category="vo2max",
        phase=WorkoutPhase.BUILD,
        duration_range=(60, 75),
        target_tss_per_hour=90,
        description="VO2 Max intervals at 110-118% FTP. Develop maximal oxygen uptake.",
        segments=[
            WorkoutSegment("Warmup", 15*60, IntensityZone.ENDURANCE, 50, 85, "Progressive warmup with openers"),
            WorkoutSegment("VO2 Max 1", 4*60, IntensityZone.VO2MAX, 112, 118, "First VO2 interval"),
            WorkoutSegment("Recovery", 4*60, IntensityZone.ENDURANCE, 55, 65, "Easy recovery"),
            WorkoutSegment("VO2 Max 2", 4*60, IntensityZone.VO2MAX, 112, 118, "Second VO2 interval"),
            WorkoutSegment("Recovery", 4*60, IntensityZone.ENDURANCE, 55, 65, "Easy recovery"),
            WorkoutSegment("VO2 Max 3", 4*60, IntensityZone.VO2MAX, 110, 116, "Third VO2 interval"),
            WorkoutSegment("Recovery", 4*60, IntensityZone.ENDURANCE, 55, 65, "Easy recovery"),
            WorkoutSegment("VO2 Max 4", 3*60, IntensityZone.VO2MAX, 110, 116, "Final VO2 interval"),
            WorkoutSegment("Cooldown", 15*60, IntensityZone.ENDURANCE, 55, 65, "Extended cooldown")
        ],
        tags=["vo2max", "intervals", "high_intensity"]
    ),

    WorkoutTemplate(
        name="Strength Endurance",
        category="strength",
        phase=WorkoutPhase.BUILD,
        duration_range=(60, 90),
        target_tss_per_hour=65,
        description="Low-cadence strength intervals. Build muscular endurance and force production.",
        segments=[
            WorkoutSegment("Warmup", 15*60, IntensityZone.ENDURANCE, 50, 70, "Normal cadence warmup"),
            WorkoutSegment("Strength 1", 8*60, IntensityZone.TEMPO, 85, 95, "Low cadence (60-70rpm)", "60-70 rpm"),
            WorkoutSegment("Recovery", 4*60, IntensityZone.ENDURANCE, 60, 70, "Easy spinning recovery"),
            WorkoutSegment("Strength 2", 8*60, IntensityZone.TEMPO, 85, 95, "Low cadence (60-70rpm)", "60-70 rpm"),
            WorkoutSegment("Recovery", 4*60, IntensityZone.ENDURANCE, 60, 70, "Easy spinning recovery"),
            WorkoutSegment("Strength 3", 6*60, IntensityZone.TEMPO, 85, 95, "Low cadence (60-70rpm)", "60-70 rpm"),
            WorkoutSegment("Cooldown", 15*60, IntensityZone.ENDURANCE, 55, 65, "Easy spinning cooldown")
        ],
        tags=["strength", "low_cadence", "force"]
    )
]

# Peak/Specialization Phase Workouts (Phase 7-8 equivalent)
PEAK_WORKOUTS = [
    WorkoutTemplate(
        name="Race Simulation",
        category="race_prep",
        phase=WorkoutPhase.PEAK,
        duration_range=(60, 120),
        target_tss_per_hour=85,
        description="Race-specific intervals with varied efforts to simulate competition demands.",
        segments=[
            WorkoutSegment("Warmup", 15*60, IntensityZone.ENDURANCE, 50, 85, "Progressive race warmup"),
            WorkoutSegment("Race Start", 3*60, IntensityZone.THRESHOLD, 95, 105, "Hard race start effort"),
            WorkoutSegment("Settle", 10*60, IntensityZone.TEMPO, 80, 88, "Settle into race pace"),
            WorkoutSegment("Attack 1", 2*60, IntensityZone.VO2MAX, 110, 120, "First attack simulation"),
            WorkoutSegment("Recovery", 5*60, IntensityZone.TEMPO, 75, 85, "Chase group effort"),
            WorkoutSegment("Attack 2", 90, IntensityZone.ANAEROBIC, 125, 140, "Second attack"),
            WorkoutSegment("Time Trial", 15*60, IntensityZone.THRESHOLD, 95, 102, "Sustained TT effort"),
            WorkoutSegment("Cooldown", 10*60, IntensityZone.ENDURANCE, 55, 65, "Race cooldown")
        ],
        tags=["race_simulation", "mixed", "specificity"]
    ),

    WorkoutTemplate(
        name="Anaerobic Power",
        category="anaerobic",
        phase=WorkoutPhase.PEAK,
        duration_range=(60, 75),
        target_tss_per_hour=85,
        description="Short, high-intensity intervals above FTP. Develop anaerobic power and capacity.",
        segments=[
            WorkoutSegment("Warmup", 20*60, IntensityZone.ENDURANCE, 50, 85, "Thorough warmup with openers"),
            WorkoutSegment("Anaerobic 1", 90, IntensityZone.ANAEROBIC, 125, 140, "First anaerobic effort"),
            WorkoutSegment("Recovery", 4*60, IntensityZone.ENDURANCE, 55, 65, "Full recovery"),
            WorkoutSegment("Anaerobic 2", 90, IntensityZone.ANAEROBIC, 130, 145, "Second effort"),
            WorkoutSegment("Recovery", 4*60, IntensityZone.ENDURANCE, 55, 65, "Full recovery"),
            WorkoutSegment("Anaerobic 3", 75, IntensityZone.ANAEROBIC, 125, 140, "Slightly shorter"),
            WorkoutSegment("Recovery", 4*60, IntensityZone.ENDURANCE, 55, 65, "Full recovery"),
            WorkoutSegment("Anaerobic 4", 75, IntensityZone.ANAEROBIC, 125, 140, "Final effort"),
            WorkoutSegment("Cooldown", 15*60, IntensityZone.ENDURANCE, 55, 65, "Long cooldown")
        ],
        tags=["anaerobic", "power", "short_intervals"]
    ),

    WorkoutTemplate(
        name="Neuromuscular Sprints",
        category="sprint",
        phase=WorkoutPhase.PEAK,
        duration_range=(45, 75),
        target_tss_per_hour=60,
        description="Very short, maximal sprints. Develop neuromuscular power and sprint technique.",
        segments=[
            WorkoutSegment("Warmup", 20*60, IntensityZone.ENDURANCE, 50, 80, "Long progressive warmup"),
            WorkoutSegment("Opener 1", 15, IntensityZone.VO2MAX, 110, 120, "First opener"),
            WorkoutSegment("Recovery", 5*60, IntensityZone.ENDURANCE, 55, 65, "Complete recovery"),
            WorkoutSegment("Sprint 1", 15, IntensityZone.NEUROMUSCULAR, 150, 200, "Maximal sprint"),
            WorkoutSegment("Recovery", 5*60, IntensityZone.ENDURANCE, 55, 65, "Full recovery"),
            WorkoutSegment("Sprint 2", 12, IntensityZone.NEUROMUSCULAR, 150, 200, "Second sprint"),
            WorkoutSegment("Recovery", 5*60, IntensityZone.ENDURANCE, 55, 65, "Full recovery"),
            WorkoutSegment("Sprint 3", 10, IntensityZone.NEUROMUSCULAR, 150, 200, "Final sprint"),
            WorkoutSegment("Cooldown", 15*60, IntensityZone.ENDURANCE, 55, 65, "Easy cooldown")
        ],
        tags=["sprints", "neuromuscular", "power", "technique"]
    )
]

# Recovery Phase Workouts (Phase 9 equivalent)
RECOVERY_WORKOUTS = [
    WorkoutTemplate(
        name="Active Recovery",
        category="recovery",
        phase=WorkoutPhase.RECOVERY,
        duration_range=(30, 60),
        target_tss_per_hour=30,
        description="Very easy active recovery to promote blood flow and facilitate recovery.",
        segments=[
            WorkoutSegment("Easy Ride", 0, IntensityZone.ACTIVE_RECOVERY, 45, 60, "Maintain easy, comfortable effort")
        ],
        tags=["recovery", "easy", "regeneration"]
    ),

    WorkoutTemplate(
        name="Technique Focus",
        category="skills",
        phase=WorkoutPhase.RECOVERY,
        duration_range=(45, 75),
        target_tss_per_hour=40,
        description="Easy-paced ride with focus on pedaling technique and bike handling skills.",
        segments=[
            WorkoutSegment("Easy Warmup", 10*60, IntensityZone.ACTIVE_RECOVERY, 45, 60, "Very easy start"),
            WorkoutSegment("Technique Block 1", 15*60, IntensityZone.ENDURANCE, 60, 70, "Focus on smooth pedaling"),
            WorkoutSegment("Easy Spin", 5*60, IntensityZone.ACTIVE_RECOVERY, 50, 60, "Very easy recovery"),
            WorkoutSegment("Technique Block 2", 10*60, IntensityZone.ENDURANCE, 65, 72, "Cadence variation drills"),
            WorkoutSegment("Easy Cooldown", 15*60, IntensityZone.ACTIVE_RECOVERY, 45, 60, "Relaxed finish")
        ],
        tags=["recovery", "technique", "skills", "drills"]
    )
]

# Combine all workouts
ALL_WORKOUT_TEMPLATES = {
    WorkoutPhase.BASE: BASE_WORKOUTS,
    WorkoutPhase.BUILD: BUILD_WORKOUTS,
    WorkoutPhase.PEAK: PEAK_WORKOUTS,
    WorkoutPhase.RECOVERY: RECOVERY_WORKOUTS
}

# Running-specific templates (adapted power zones to pace zones)
RUNNING_TEMPLATES = {
    "endurance": WorkoutTemplate(
        name="Base Building Run",
        category="endurance",
        phase=WorkoutPhase.BASE,
        duration_range=(45, 120),
        target_tss_per_hour=55,
        description="Aerobic base building run at comfortable, conversational pace.",
        segments=[
            WorkoutSegment("Warmup", 10*60, IntensityZone.ENDURANCE, 65, 75, "Easy warmup jog"),
            WorkoutSegment("Main Run", 0, IntensityZone.ENDURANCE, 70, 80, "Steady aerobic effort"),
            WorkoutSegment("Cooldown", 5*60, IntensityZone.ACTIVE_RECOVERY, 60, 70, "Easy cooldown")
        ],
        tags=["running", "aerobic", "base"]
    ),

    "tempo": WorkoutTemplate(
        name="Tempo Run",
        category="tempo",
        phase=WorkoutPhase.BUILD,
        duration_range=(45, 75),
        target_tss_per_hour=75,
        description="Comfortably hard tempo run at threshold pace.",
        segments=[
            WorkoutSegment("Warmup", 15*60, IntensityZone.ENDURANCE, 65, 75, "Progressive warmup"),
            WorkoutSegment("Tempo", 20*60, IntensityZone.THRESHOLD, 85, 92, "Threshold pace effort"),
            WorkoutSegment("Cooldown", 10*60, IntensityZone.ENDURANCE, 65, 75, "Easy cooldown")
        ],
        tags=["running", "tempo", "threshold"]
    ),

    "intervals": WorkoutTemplate(
        name="5K Pace Intervals",
        category="vo2max",
        phase=WorkoutPhase.BUILD,
        duration_range=(45, 60),
        target_tss_per_hour=85,
        description="5K race pace intervals to develop VO2 max.",
        segments=[
            WorkoutSegment("Warmup", 15*60, IntensityZone.ENDURANCE, 65, 80, "Progressive warmup with strides"),
            WorkoutSegment("5K Interval 1", 3*60, IntensityZone.VO2MAX, 95, 102, "5K race pace"),
            WorkoutSegment("Recovery", 2*60, IntensityZone.ENDURANCE, 65, 75, "Easy jog recovery"),
            WorkoutSegment("5K Interval 2", 3*60, IntensityZone.VO2MAX, 95, 102, "5K race pace"),
            WorkoutSegment("Recovery", 2*60, IntensityZone.ENDURANCE, 65, 75, "Easy jog recovery"),
            WorkoutSegment("5K Interval 3", 3*60, IntensityZone.VO2MAX, 95, 102, "5K race pace"),
            WorkoutSegment("Recovery", 2*60, IntensityZone.ENDURANCE, 65, 75, "Easy jog recovery"),
            WorkoutSegment("5K Interval 4", 2*60, IntensityZone.VO2MAX, 95, 102, "Shorter final interval"),
            WorkoutSegment("Cooldown", 10*60, IntensityZone.ENDURANCE, 65, 75, "Easy cooldown")
        ],
        tags=["running", "intervals", "5k_pace", "vo2max"]
    )
}


def get_workout_template(workout_type: str, phase: WorkoutPhase, duration_minutes: int, activity_type: str = "cycling") -> Optional[WorkoutTemplate]:
    """
    Get an appropriate workout template based on workout type, phase, duration, and activity.

    Args:
        workout_type: Type of workout (recovery, endurance, tempo, intervals, etc.)
        phase: Training phase
        duration_minutes: Available workout time
        activity_type: "cycling" or "running"

    Returns:
        Appropriate WorkoutTemplate or None if not found
    """
    if activity_type == "running":
        # Use running-specific templates
        if workout_type in ["recovery"]:
            template = RUNNING_TEMPLATES.get("endurance")  # Use easy endurance for recovery
            if template:
                # Modify for recovery
                template.segments = [WorkoutSegment("Easy Run", duration_minutes*60, IntensityZone.ACTIVE_RECOVERY, 60, 70, "Easy recovery pace")]
        elif workout_type in ["endurance", "base"]:
            template = RUNNING_TEMPLATES.get("endurance")
        elif workout_type in ["tempo", "threshold"]:
            template = RUNNING_TEMPLATES.get("tempo")
        elif workout_type in ["intervals", "vo2max"]:
            template = RUNNING_TEMPLATES.get("intervals")
        else:
            template = RUNNING_TEMPLATES.get("endurance")  # Default

        if template:
            return adapt_template_duration(template, duration_minutes)

    # Cycling templates
    templates = ALL_WORKOUT_TEMPLATES.get(phase, ALL_WORKOUT_TEMPLATES[WorkoutPhase.BUILD])

    # Find best match based on workout type and duration
    best_match = None
    for template in templates:
        # Check if workout type matches category
        if workout_type in template.category or any(tag in workout_type for tag in template.tags):
            # Check if duration fits
            if template.duration_range[0] <= duration_minutes <= template.duration_range[1]:
                best_match = template
                break

        # Fallback: if no exact match, find closest duration match in same phase
        if (not best_match and
            template.duration_range[0] <= duration_minutes * 1.2 and  # Allow 20% flexibility
            template.duration_range[1] >= duration_minutes * 0.8):
            best_match = template

    if best_match:
        return adapt_template_duration(best_match, duration_minutes)

    # Final fallback: use first template from the phase
    if templates:
        return adapt_template_duration(templates[0], duration_minutes)

    return None


def adapt_template_duration(template: WorkoutTemplate, target_duration: int) -> WorkoutTemplate:
    """
    Adapt a workout template to fit the target duration.

    Args:
        template: Original workout template
        target_duration: Target duration in minutes

    Returns:
        Modified template with adjusted durations
    """
    # Create a copy of the template
    adapted_segments = []
    total_fixed_time = 0
    main_segment_index = -1

    # First pass: identify fixed segments and main segment
    for i, segment in enumerate(template.segments):
        if segment.duration_seconds == 0:  # This is the main segment to be calculated
            main_segment_index = i
        else:
            total_fixed_time += segment.duration_seconds

    # Calculate remaining time for main segment
    target_seconds = target_duration * 60
    remaining_time = target_seconds - total_fixed_time

    # If we have a main segment, set its duration
    for i, segment in enumerate(template.segments):
        if i == main_segment_index and remaining_time > 0:
            adapted_segments.append(WorkoutSegment(
                segment.name,
                remaining_time,
                segment.intensity_zone,
                segment.power_low,
                segment.power_high,
                segment.description,
                segment.cadence_guidance
            ))
        else:
            adapted_segments.append(segment)

    # If no main segment exists, proportionally scale all segments
    if main_segment_index == -1:
        scale_factor = target_seconds / total_fixed_time
        adapted_segments = []
        for segment in template.segments:
            adapted_segments.append(WorkoutSegment(
                segment.name,
                int(segment.duration_seconds * scale_factor),
                segment.intensity_zone,
                segment.power_low,
                segment.power_high,
                segment.description,
                segment.cadence_guidance
            ))

    # Create new template with adapted segments
    return WorkoutTemplate(
        template.name,
        template.category,
        template.phase,
        (target_duration, target_duration),  # Fixed duration
        template.target_tss_per_hour,
        template.description,
        adapted_segments,
        template.tags
    )