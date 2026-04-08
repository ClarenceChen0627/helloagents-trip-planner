"""Trip planning routes."""

import asyncio

from fastapi import APIRouter, Header, HTTPException

from ...agents.trip_planner_agent import get_trip_planner_agent
from ...models.schemas import (
    BasicResponse,
    TripPlan,
    TripPlanListResponse,
    TripPlanResponse,
    TripRequest,
)
from ...services.trip_plan_store import get_trip_plan_store

router = APIRouter(prefix="/trip", tags=["trip"])


def require_device_id(x_device_id: str | None = Header(default=None)) -> str:
    if not x_device_id or not x_device_id.strip():
        raise HTTPException(status_code=400, detail="Missing X-Device-Id header")
    return x_device_id.strip()


@router.post(
    "/plan",
    response_model=TripPlanResponse,
    summary="Generate and persist a trip plan",
)
async def plan_trip(request: TripRequest, x_device_id: str | None = Header(default=None, alias="X-Device-Id")):
    try:
        device_id = require_device_id(x_device_id)
        agent = get_trip_planner_agent()
        trip_plan = await asyncio.to_thread(agent.plan_trip, request)
        record = get_trip_plan_store().create_plan(device_id, trip_plan)

        return TripPlanResponse(
            success=True,
            message="Trip plan generated successfully",
            plan_id=record["plan_id"],
            created_at=record["created_at"],
            updated_at=record["updated_at"],
            data=record["data"],
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate trip plan: {exc}",
        ) from exc


@router.get(
    "/plans",
    response_model=TripPlanListResponse,
    summary="List persisted trip plans for the current device",
)
async def list_trip_plans(x_device_id: str | None = Header(default=None, alias="X-Device-Id")):
    device_id = require_device_id(x_device_id)
    plans = get_trip_plan_store().list_plans(device_id)
    return TripPlanListResponse(
        success=True,
        message="Trip plans fetched successfully",
        data=plans,
    )


@router.get(
    "/plans/{plan_id}",
    response_model=TripPlanResponse,
    summary="Get a persisted trip plan",
)
async def get_trip_plan(plan_id: str, x_device_id: str | None = Header(default=None, alias="X-Device-Id")):
    device_id = require_device_id(x_device_id)
    record = get_trip_plan_store().get_plan(device_id, plan_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Trip plan not found")

    return TripPlanResponse(
        success=True,
        message="Trip plan fetched successfully",
        plan_id=record["plan_id"],
        created_at=record["created_at"],
        updated_at=record["updated_at"],
        data=record["data"],
    )


@router.put(
    "/plans/{plan_id}",
    response_model=TripPlanResponse,
    summary="Overwrite a persisted trip plan",
)
async def update_trip_plan(
    plan_id: str,
    plan: TripPlan,
    x_device_id: str | None = Header(default=None, alias="X-Device-Id"),
):
    device_id = require_device_id(x_device_id)
    record = get_trip_plan_store().update_plan(device_id, plan_id, plan)
    if record is None:
        raise HTTPException(status_code=404, detail="Trip plan not found")

    return TripPlanResponse(
        success=True,
        message="Trip plan updated successfully",
        plan_id=record["plan_id"],
        created_at=record["created_at"],
        updated_at=record["updated_at"],
        data=record["data"],
    )


@router.delete(
    "/plans/{plan_id}",
    response_model=BasicResponse,
    summary="Delete a persisted trip plan",
)
async def delete_trip_plan(plan_id: str, x_device_id: str | None = Header(default=None, alias="X-Device-Id")):
    device_id = require_device_id(x_device_id)
    deleted = get_trip_plan_store().delete_plan(device_id, plan_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Trip plan not found")

    return BasicResponse(success=True, message="Trip plan deleted successfully")


@router.get(
    "/health",
    summary="Check the trip planner service",
)
async def health_check():
    try:
        agent = get_trip_planner_agent()
        return {
            "status": "healthy",
            "service": "trip-planner",
            "agents": {
                "attraction_agent": len(agent.attraction_agent.list_tools()),
                "weather_agent": len(agent.weather_agent.list_tools()),
                "hotel_agent": len(agent.hotel_agent.list_tools()),
            },
            "total_tools": (
                len(agent.attraction_agent.list_tools())
                + len(agent.weather_agent.list_tools())
                + len(agent.hotel_agent.list_tools())
            ),
        }
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Service unavailable: {exc}") from exc
