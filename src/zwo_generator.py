"""
ZWO file generator for workout suggestions.
Creates Zwift-compatible workout files that can be imported to TrainingPeaks and other platforms.
"""

import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime
from typing import Dict, List
from fit_generator import WorkoutStep, get_workout_steps_for_fit


def create_zwo_workout_file(workout: Dict, output_filename: str = None) -> str:
    """
    Create a ZWO workout file from a workout suggestion.

    Args:
        workout: Workout dictionary from suggest_workout()
        output_filename: Optional filename for the output file

    Returns:
        Path to the created ZWO file
    """
    if output_filename is None:
        # Try to get the actual template name, fallback to workout name
        from enhanced_workout_generator import get_workout_template_info
        try:
            template_info = get_workout_template_info(workout)
            template_name = template_info.get('template_name', workout['name'])
        except:
            template_name = workout['name']

        # Generate filename based on template name and date
        safe_name = template_name.replace(' ', '_').replace('/', '_')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_filename = f"{safe_name}_{timestamp}.zwo"

    # Get workout steps and determine sport type
    activity_type = workout['activity_type'].lower()
    workout_steps = get_workout_steps_for_fit(workout)

    if activity_type == 'cycling':
        sport_type = "bike"
    elif activity_type == 'running':
        sport_type = "run"
    elif activity_type == 'swimming':
        sport_type = "bike"  # Zwift doesn't have native swimming, use bike
    else:
        sport_type = "bike"

    # Create XML structure
    root = ET.Element("workout_file")

    # Add metadata
    author = ET.SubElement(root, "author")
    author.text = "TrainingPeaks Auto Generator"

    name = ET.SubElement(root, "name")
    # Use the template name for consistency with filename
    try:
        from enhanced_workout_generator import get_workout_template_info
        template_info = get_workout_template_info(workout)
        name.text = template_info.get('template_name', workout['name'])
    except:
        name.text = workout['name']

    description = ET.SubElement(root, "description")
    context = workout['training_context']
    description.text = (f"{workout['description']} "
                       f"Generated based on recent 14-day TSS: {context['recent_14d_tss']:.1f}, "
                       f"Training phase: {context['training_phase'].title()}.")

    sport_type_elem = ET.SubElement(root, "sportType")
    sport_type_elem.text = sport_type

    # Add tags
    tags = ET.SubElement(root, "tags")
    tag_intensity = ET.SubElement(tags, "tag")
    tag_intensity.set("name", workout['intensity'].replace(' ', '_').lower())

    tag_phase = ET.SubElement(tags, "tag")
    tag_phase.set("name", context['training_phase'])

    # Add workout elements
    workout_elem = ET.SubElement(root, "workout")

    # Convert workout steps to ZWO format
    convert_steps_to_zwo(workout_steps, workout_elem, sport_type)

    # Format and save XML
    rough_string = ET.tostring(root, encoding='unicode')
    reparsed = minidom.parseString(rough_string)
    pretty_xml = reparsed.toprettyxml(indent="  ")

    # Remove empty lines and fix formatting
    lines = [line for line in pretty_xml.split('\n') if line.strip()]
    formatted_xml = '\n'.join(lines[1:])  # Skip XML declaration

    with open(output_filename, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write(formatted_xml)

    return output_filename


def convert_steps_to_zwo(workout_steps: List[WorkoutStep], workout_elem: ET.Element, sport_type: str):
    """
    Convert workout steps to ZWO XML elements.

    Args:
        workout_steps: List of WorkoutStep objects
        workout_elem: XML workout element to append to
        sport_type: "bike" or "run"
    """
    current_time = 0

    for i, step in enumerate(workout_steps):
        duration = step.duration_seconds

        # Determine ZWO element type based on step characteristics
        if step.intensity == 'warmup':
            elem = create_warmup_element(step, sport_type)
        elif step.intensity == 'cooldown':
            elem = create_cooldown_element(step, sport_type)
        elif is_interval_pattern(workout_steps, i):
            # Check if this is part of an interval pattern (work + recovery)
            elem = create_intervals_element(workout_steps, i, sport_type)
            if elem is not None:
                workout_elem.append(elem)
                # Skip the recovery steps that were included in the interval
                continue
        else:
            elem = create_steadystate_element(step, sport_type)

        if elem is not None:
            # Add text events for guidance
            add_text_events(elem, step, current_time, sport_type)
            workout_elem.append(elem)

        current_time += duration


def is_interval_pattern(workout_steps: List[WorkoutStep], index: int) -> bool:
    """
    Check if the current step is the start of an interval pattern (work + recovery).
    """
    if index >= len(workout_steps) - 1:
        return False

    current = workout_steps[index]
    next_step = workout_steps[index + 1]

    # Look for work/recovery pattern
    return (current.intensity == 'active' and
            next_step.intensity == 'recovery' and
            'interval' in current.name.lower())


def create_intervals_element(workout_steps: List[WorkoutStep], start_index: int, sport_type: str) -> ET.Element:
    """
    Create an IntervalsT element from work/recovery pattern.
    """
    work_step = workout_steps[start_index]

    # Find how many intervals in this set
    repeat_count = 0
    work_duration = work_step.duration_seconds
    recovery_duration = 0

    # Count consecutive work/recovery pairs
    for i in range(start_index, len(workout_steps) - 1, 2):
        if (i + 1 < len(workout_steps) and
            workout_steps[i].intensity == 'active' and
            workout_steps[i + 1].intensity == 'recovery' and
            'interval' in workout_steps[i].name.lower()):
            repeat_count += 1
            if recovery_duration == 0:  # Get recovery duration from first pair
                recovery_duration = workout_steps[i + 1].duration_seconds
        else:
            break

    if repeat_count == 0:
        return None

    elem = ET.Element("IntervalsT")
    elem.set("Repeat", str(repeat_count))
    elem.set("OnDuration", str(work_duration))
    elem.set("OffDuration", str(recovery_duration))

    # Set power/pace targets
    if sport_type == "bike":
        # Convert power percentages to decimals
        on_power = work_step.target_low / 100.0 if work_step.target_low else 0.9
        off_power = 0.5  # Default recovery power
        elem.set("OnPower", f"{on_power:.2f}")
        elem.set("OffPower", f"{off_power:.2f}")
    elif sport_type == "run":
        # For running, use pace percentages
        on_power = 1.0  # 100% of threshold pace for intervals
        off_power = 0.6  # 60% for recovery
        elem.set("OnPower", f"{on_power:.2f}")
        elem.set("OffPower", f"{off_power:.2f}")

    return elem


def create_warmup_element(step: WorkoutStep, sport_type: str) -> ET.Element:
    """Create a Warmup element."""
    elem = ET.Element("Warmup")
    elem.set("Duration", str(step.duration_seconds))

    if sport_type == "bike":
        power_low = (step.target_low / 100.0) if step.target_low else 0.3
        power_high = (step.target_high / 100.0) if step.target_high else 0.7
        elem.set("PowerLow", f"{power_low:.2f}")
        elem.set("PowerHigh", f"{power_high:.2f}")
    elif sport_type == "run":
        # For running warmup, use moderate pace
        elem.set("pace", "0.7")

    return elem


def create_cooldown_element(step: WorkoutStep, sport_type: str) -> ET.Element:
    """Create a Cooldown element."""
    elem = ET.Element("Cooldown")
    elem.set("Duration", str(step.duration_seconds))

    if sport_type == "bike":
        power_high = (step.target_high / 100.0) if step.target_high else 0.5
        power_low = (step.target_low / 100.0) if step.target_low else 0.3
        elem.set("PowerLow", f"{power_low:.2f}")
        elem.set("PowerHigh", f"{power_high:.2f}")
    elif sport_type == "run":
        # For running cooldown, use easy pace
        elem.set("pace", "0.6")

    return elem


def create_steadystate_element(step: WorkoutStep, sport_type: str) -> ET.Element:
    """Create a SteadyState element."""
    elem = ET.Element("SteadyState")
    elem.set("Duration", str(step.duration_seconds))

    if sport_type == "bike":
        # Use average of target range
        if step.target_low and step.target_high:
            power = ((step.target_low + step.target_high) / 2) / 100.0
        else:
            power = 0.75  # Default moderate power
        elem.set("Power", f"{power:.2f}")
    elif sport_type == "run":
        # For running, use pace based on intensity
        if step.intensity == 'recovery':
            pace = 0.6
        elif step.intensity == 'active':
            pace = 0.85
        else:
            pace = 0.75
        elem.set("pace", f"{pace:.2f}")

    return elem


def add_text_events(elem: ET.Element, step: WorkoutStep, start_time: int, sport_type: str):
    """Add text event guidance to workout elements."""

    # Add opening message
    text_event = ET.SubElement(elem, "textevent")
    text_event.set("timeoffset", "10")

    if step.intensity == 'warmup':
        text_event.set("message", f"Starting {step.name.lower()} - gradually build intensity")
    elif step.intensity == 'cooldown':
        text_event.set("message", f"Starting {step.name.lower()} - gradually reduce intensity")
    elif step.intensity == 'active':
        if step.target_low and step.target_high:
            if sport_type == "bike":
                target_msg = f"Target: {step.target_low:.0f}-{step.target_high:.0f}% power"
            else:
                target_msg = f"Target: Strong effort"
        else:
            target_msg = "Maintain steady effort"
        text_event.set("message", f"{step.name} - {target_msg}")
    elif step.intensity == 'recovery':
        text_event.set("message", f"{step.name} - keep it easy")
    else:
        text_event.set("message", f"{step.name}")

    # Add mid-interval guidance for longer segments
    if step.duration_seconds > 300:  # 5+ minutes
        mid_event = ET.SubElement(elem, "textevent")
        mid_offset = step.duration_seconds // 2
        mid_event.set("timeoffset", str(mid_offset))

        if step.intensity == 'active':
            mid_event.set("message", "Halfway through - maintain focus")
        elif step.intensity == 'warmup':
            mid_event.set("message", "Continue building intensity gradually")
        elif step.intensity == 'cooldown':
            mid_event.set("message", "Continue cooling down")

    # Add final guidance
    if step.duration_seconds > 120:  # 2+ minutes
        final_event = ET.SubElement(elem, "textevent")
        final_offset = max(30, step.duration_seconds - 30)
        final_event.set("timeoffset", str(final_offset))

        if step.intensity == 'active':
            final_event.set("message", "Final push - maintain power!")
        elif step.intensity == 'warmup':
            final_event.set("message", "Almost ready for main workout")
        elif step.intensity == 'cooldown':
            final_event.set("message", "Great workout! Almost done")


def get_zwo_preview(workout: Dict) -> str:
    """
    Generate a preview of what the ZWO file will contain.

    Args:
        workout: Workout dictionary from suggest_workout()

    Returns:
        Formatted string preview of the ZWO structure
    """
    activity_type = workout['activity_type'].lower()
    if activity_type == 'cycling':
        workout_steps = get_workout_steps_for_fit(workout)
        sport_type = "bike"
    elif activity_type == 'running':
        workout_steps = get_workout_steps_for_fit(workout)
        sport_type = "run"
    else:
        workout_steps = get_workout_steps_for_fit(workout)
        sport_type = "bike"

    preview_lines = []
    # Use the template name for consistency
    try:
        from enhanced_workout_generator import get_workout_template_info
        template_info = get_workout_template_info(workout)
        display_name = template_info.get('template_name', workout['name'])
    except:
        display_name = workout['name']

    preview_lines.append(f"ZWO Preview - {display_name}")
    preview_lines.append(f"Sport: {sport_type}")
    preview_lines.append(f"Total Duration: {sum(s.duration_seconds for s in workout_steps) // 60} minutes")
    preview_lines.append("")

    current_time = 0
    i = 0
    while i < len(workout_steps):
        step = workout_steps[i]
        duration_min = step.duration_seconds // 60

        if step.intensity == 'warmup':
            preview_lines.append(f"  Warmup: {duration_min}min")
        elif step.intensity == 'cooldown':
            preview_lines.append(f"  Cooldown: {duration_min}min")
        elif is_interval_pattern(workout_steps, i):
            # Count intervals
            repeat_count = 0
            work_duration = step.duration_seconds
            recovery_duration = 0

            for j in range(i, len(workout_steps) - 1, 2):
                if (j + 1 < len(workout_steps) and
                    workout_steps[j].intensity == 'active' and
                    workout_steps[j + 1].intensity == 'recovery' and
                    'interval' in workout_steps[j].name.lower()):
                    repeat_count += 1
                    if recovery_duration == 0:
                        recovery_duration = workout_steps[j + 1].duration_seconds
                else:
                    break

            work_min = work_duration // 60
            recovery_min = recovery_duration // 60
            preview_lines.append(f"  Intervals: {repeat_count} x {work_min}min work / {recovery_min}min recovery")

            # Skip the processed intervals
            i += repeat_count * 2 - 1
        else:
            preview_lines.append(f"  {step.name}: {duration_min}min")

        current_time += step.duration_seconds
        i += 1

    return "\n".join(preview_lines)