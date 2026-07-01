from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Literal

app = FastAPI(
    title="Room Management API",
    description="API quản lý phòng học và lịch đặt phòng",
    version="1.0"
)

rooms = [
    {
        "id": 1,
        "code": "R101",
        "name": "Room 101",
        "capacity": 30,
        "status": "AVAILABLE"
    },
    {
        "id": 2,
        "code": "R102",
        "name": "Room 102",
        "capacity": 20,
        "status": "AVAILABLE"
    },
    {
        "id": 3,
        "code": "R103",
        "name": "Room 103",
        "capacity": 40,
        "status": "MAINTENANCE"
    }
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

class Room(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)

    status: Literal[
        "AVAILABLE",
        "IN_USE",
        "MAINTENANCE"
    ]


class RoomBooking(BaseModel):
    room_id: int
    class_name: str = Field(..., min_length=1)
    student_count: int = Field(..., gt=0)
    date: str

    slot: Literal[
        "MORNING",
        "AFTERNOON",
        "EVENING"
    ]

@app.post("/rooms")
def create_room(room: Room):

    for item in rooms:
        if item["code"] == room.code:
            raise HTTPException(
                status_code=400,
                detail="Room code already exists"
            )

    new_id = max(room["id"] for room in rooms) + 1

    new_room = {
        "id": new_id,
        "code": room.code,
        "name": room.name,
        "capacity": room.capacity,
        "status": room.status
    }

    rooms.append(new_room)

    return {
        "message": "Room created successfully",
        "data": new_room
    }

@app.get("/rooms")
def get_rooms(
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    min_capacity: Optional[int] = None
):

    result = rooms

    if keyword:
        result = [
            room
            for room in result
            if keyword.lower() in room["code"].lower()
            or keyword.lower() in room["name"].lower()
        ]

    if status:
        result = [
            room
            for room in result
            if room["status"] == status
        ]

    if min_capacity is not None:
        result = [
            room
            for room in result
            if room["capacity"] >= min_capacity
        ]

    return result

@app.get("/rooms/{room_id}")
def get_room(room_id: int):

    for room in rooms:
        if room["id"] == room_id:
            return room

    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )

@app.put("/rooms/{room_id}")
def update_room(room_id: int, updated_room: Room):

    for room in rooms:
        if (
            room["code"] == updated_room.code
            and room["id"] != room_id
        ):
            raise HTTPException(
                status_code=400,
                detail="Room code already exists"
            )

    for index, room in enumerate(rooms):

        if room["id"] == room_id:

            rooms[index] = {
                "id": room_id,
                "code": updated_room.code,
                "name": updated_room.name,
                "capacity": updated_room.capacity,
                "status": updated_room.status
            }

            return {
                "message": "Room updated successfully",
                "data": rooms[index]
            }

    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )

@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):

    for index, room in enumerate(rooms):

        if room["id"] == room_id:

            deleted_room = rooms.pop(index)

            return {
                "message": "Room deleted successfully",
                "data": deleted_room
            }

    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )

@app.post("/room-bookings")
def create_booking(booking: RoomBooking):

    selected_room = None

    for room in rooms:
        if room["id"] == booking.room_id:
            selected_room = room
            break

    if selected_room is None:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    if selected_room["status"] != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="Room is not available"
        )

    if booking.student_count > selected_room["capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Room capacity exceeded"
        )

    for item in room_bookings:

        if (
            item["room_id"] == booking.room_id
            and item["date"] == booking.date
            and item["slot"] == booking.slot
        ):
            raise HTTPException(
                status_code=400,
                detail="Room already booked"
            )

    new_id = max(item["id"] for item in room_bookings) + 1

    new_booking = {
        "id": new_id,
        "room_id": booking.room_id,
        "class_name": booking.class_name,
        "student_count": booking.student_count,
        "date": booking.date,
        "slot": booking.slot
    }

    room_bookings.append(new_booking)

    return {
        "message": "Booking created successfully",
        "data": new_booking
    }

@app.get("/room-bookings")
def get_bookings():
    return room_bookings