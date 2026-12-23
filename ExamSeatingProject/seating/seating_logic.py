
def choose_seats(pending_student_ids, available_seats):
    """
    Assign unique available seats to unique pending students.

    Each seat must contain:
    seat_id, room_no, and seat_no.

    Duplicate student IDs and seat IDs are skipped.
    Students without an available seat remain unassigned.
    """
    allocations = []
    assigned_student_ids = set()
    assigned_seat_ids = set()

    # Keep only the first occurrence of each available seat.
    unique_seats = []
    seen_seat_ids = set()

    for seat in available_seats:
        seat_id = seat["seat_id"]

        if seat_id in seen_seat_ids:
            continue

        seen_seat_ids.add(seat_id)
        unique_seats.append(seat)

    seat_index = 0

    for student_id in pending_student_ids:
        if student_id in assigned_student_ids:
            continue

        # No more unique seats are available.
        if seat_index >= len(unique_seats):
            break

        seat = unique_seats[seat_index]
        seat_id = seat["seat_id"]
        seat_index += 1

        allocations.append({
            "student_id": student_id,
            "seat_id": seat_id,
            "room_no": seat["room_no"],
            "seat_no": seat["seat_no"],
        })

        assigned_student_ids.add(student_id)
        assigned_seat_ids.add(seat_id)

    return allocations
