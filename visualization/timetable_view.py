from core.models import Timetable, Problem
import pandas as pd


def timetable_to_dataframe(
    timetable: Timetable,
    problem: Problem
) -> pd.DataFrame:

    # Create lookup dictionaries
    sessions_by_id = {
        session.id: session
        for session in problem.sessions
    }

    courses_by_id = {
        course.id: course
        for course in problem.courses
    }

    lecturers_by_id = {
        lecturer.id: lecturer
        for lecturer in problem.lecturers
    }

    groups_by_id = {
        group.id: group
        for group in problem.groups
    }

    rooms_by_id = {
        room.id: room
        for room in problem.rooms
    }

    rows = []

    # Process each timetable assignment
    for assignment in timetable.assignments:

        session = sessions_by_id.get(
            assignment.session_id
        )

        # Find related entities
        course = (
            courses_by_id.get(session.course_id)
            if session else None
        )

        lecturer = (
            lecturers_by_id.get(session.lecturer_id)
            if session else None
        )

        group = (
            groups_by_id.get(session.group_id)
            if session else None
        )

        room = rooms_by_id.get(assignment.room_id)

        # Convert day index to day name
        if 0 <= assignment.day < len(problem.days):
            day = problem.days[assignment.day]
        else:
            day = f"Unknown Day ({assignment.day})"

        # Convert zero-based slots to readable slots
        start_slot = assignment.start_slot + 1

        duration = session.duration if session else 0

        end_slot = assignment.start_slot + duration

        # Build timetable row
        rows.append({
            "Day": day,
            "Start Slot": start_slot,
            "End Slot": end_slot,
            "Course": course.name if course else "Unknown",
            "Lecturer": lecturer.name if lecturer else "Unknown",
            "Student Group": group.name if group else "Unknown",
            "Room": room.name if room else "Unknown",
            "Session ID": assignment.session_id
        })

    # Create DataFrame
    columns = [
        "Day",
        "Start Slot",
        "End Slot",
        "Course",
        "Lecturer",
        "Student Group",
        "Room",
        "Session ID"
    ]

    dataframe = pd.DataFrame(rows, columns=columns)

    # Sort timetable by day and starting slot
    day_order = {
        day: index
        for index, day in enumerate(problem.days)
    }

    if not dataframe.empty:
        dataframe["_day_order"] = dataframe["Day"].map(day_order)
        dataframe = dataframe.sort_values(
            by=["_day_order", "Start Slot"]
        ).drop(columns=["_day_order"])

        dataframe = dataframe.reset_index(drop=True)

    return dataframe
