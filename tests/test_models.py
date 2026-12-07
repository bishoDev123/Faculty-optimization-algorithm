"""Tests for the shared data models."""

import dataclasses

from core.models import (
    Assignment,
    Course,
    LectureSession,
    Lecturer,
    Problem,
    Room,
    StudentGroup,
    Timetable,
)
from tests.utility import sample_problem


def _models():
    return [
        Lecturer(id="L1", name="Dr. Smith"),
        StudentGroup(id="G1", name="CS-101", size=30),
        Room(id="R1", name="Hall A", capacity=40),
        Course(
            id="C1",
            name="Algorithms",
            lecturer_id="L1",
            group_id="G1",
            weekly_hours=4,
            duration=2,
        ),
        LectureSession(
            id="S1",
            course_id="C1",
            lecturer_id="L1",
            group_id="G1",
            duration=2,
        ),
        Assignment(session_id="S1", room_id="R1", day=0, start_slot=1),
    ]


def test_models_are_dataclasses_with_expected_fields():
    expected = {
        Lecturer: ["id", "name"],
        StudentGroup: ["id", "name", "size"],
        Room: ["id", "name", "capacity"],
        Course: [
            "id",
            "name",
            "lecturer_id",
            "group_id",
            "weekly_hours",
            "duration",
        ],
        LectureSession: [
            "id",
            "course_id",
            "lecturer_id",
            "group_id",
            "duration",
        ],
        Assignment: ["session_id", "room_id", "day", "start_slot"],
    }

    for model, field_names in expected.items():
        assert dataclasses.is_dataclass(model)
        assert [field.name for field in dataclasses.fields(model)] == field_names


def test_model_values_are_stored_correctly():
    lecturer, group, room, course, session, assignment = _models()

    assert lecturer.id == "L1"
    assert lecturer.name == "Dr. Smith"

    assert group.size == 30
    assert group.name == "CS-101"

    assert room.capacity == 40
    assert room.name == "Hall A"

    assert course.lecturer_id == "L1"
    assert course.group_id == "G1"
    assert course.weekly_hours == 4
    assert course.duration == 2

    assert session.course_id == "C1"
    assert session.lecturer_id == "L1"
    assert session.group_id == "G1"
    assert session.duration == 2

    assert assignment.session_id == "S1"
    assert assignment.room_id == "R1"
    assert assignment.day == 0
    assert assignment.start_slot == 1


def test_dataclasses_support_equality():
    assert Lecturer(id="L1", name="A") == Lecturer(id="L1", name="A")
    assert Lecturer(id="L1", name="A") != Lecturer(id="L1", name="B")

    assert Assignment(
        session_id="S1", room_id="R1", day=0, start_slot=0
    ) == Assignment(session_id="S1", room_id="R1", day=0, start_slot=0)


def test_timetable_holds_assignments():
    assignments = [
        Assignment(session_id="S1", room_id="R1", day=0, start_slot=0),
        Assignment(session_id="S2", room_id="R2", day=1, start_slot=2),
    ]
    timetable = Timetable(assignments=assignments)

    assert timetable.assignments is assignments
    assert len(timetable.assignments) == 2


def test_problem_holds_all_required_components(sample_problem):
    assert isinstance(sample_problem, Problem)
    assert len(sample_problem.lecturers) == 1
    assert len(sample_problem.groups) == 1
    assert len(sample_problem.rooms) == 1
    assert len(sample_problem.courses) == 1
    assert len(sample_problem.sessions) == 2
    assert sample_problem.days == ["Mon", "Tue", "Wed", "Thu", "Fri"]
    assert sample_problem.slots_per_day == 8


def test_problem_accepts_empty_collections():
    problem = Problem(
        lecturers=[],
        groups=[],
        rooms=[],
        courses=[],
        sessions=[],
        days=[],
        slots_per_day=0,
    )

    assert problem.lecturers == []
    assert problem.groups == []
    assert problem.rooms == []
    assert problem.courses == []
    assert problem.sessions == []
    assert problem.days == []
    assert problem.slots_per_day == 0


def test_models_are_mutable_dataclasses():
    room = Room(id="R1", name="Hall A", capacity=40)
    room.capacity = 50

    assert room.capacity == 50
