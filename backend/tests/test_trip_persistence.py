import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

os.environ.setdefault("AMAP_API_KEY", "test-amap-key")
os.environ["DEBUG"] = "false"

temp_dir = Path(tempfile.gettempdir()) / "helloagents_trip_planner_tests"
temp_dir.mkdir(parents=True, exist_ok=True)
db_path = temp_dir / "trip_plans_test.db"
os.environ["TRIP_PLAN_DB_PATH"] = str(db_path)

from app.api.main import app
from app.models.schemas import TripPlan
from app.services.trip_plan_store import get_trip_plan_store


class FakeAgentSubgroup:
    def list_tools(self):
        return []


class FakeAgent:
    attraction_agent = FakeAgentSubgroup()
    weather_agent = FakeAgentSubgroup()
    hotel_agent = FakeAgentSubgroup()

    def plan_trip(self, request):
        return TripPlan(
            city=request.city,
            start_date=request.start_date,
            end_date=request.end_date,
            overall_suggestions="Generated test itinerary",
            days=[
                {
                    "date": request.start_date,
                    "day_index": 0,
                    "description": "Day one",
                    "transportation": request.transportation,
                    "accommodation": request.accommodation,
                    "attractions": [
                        {
                            "name": "Test Attraction",
                            "address": "Test Address",
                            "location": {"longitude": 116.397128, "latitude": 39.916527},
                            "visit_duration": 120,
                            "description": "Attraction description",
                            "ticket_price": 50,
                        }
                    ],
                    "meals": [
                        {
                            "type": "lunch",
                            "name": "Test Lunch",
                            "description": "Meal description",
                        }
                    ],
                }
            ],
            weather_info=[
                {
                    "date": request.start_date,
                    "day_weather": "Sunny",
                    "night_weather": "Cloudy",
                    "day_temp": 28,
                    "night_temp": 20,
                    "wind_direction": "East",
                    "wind_power": "3",
                }
            ],
            budget={
                "total_attractions": 50,
                "total_hotels": 200,
                "total_meals": 80,
                "total_transportation": 40,
                "total": 370,
            },
        )


class TripPersistenceTests(unittest.TestCase):
    def setUp(self):
        if db_path.exists():
            db_path.unlink()
        get_trip_plan_store().initialize()
        self.client = TestClient(app)
        self.device_headers = {"X-Device-Id": "device-a"}
        self.other_headers = {"X-Device-Id": "device-b"}

    @patch("app.api.routes.trip.get_trip_planner_agent", return_value=FakeAgent())
    def test_trip_plan_crud_flow(self, _mock_agent):
        create_response = self.client.post(
            "/api/trip/plan",
            headers=self.device_headers,
            json={
                "city": "Shanghai",
                "start_date": "2026-04-10",
                "end_date": "2026-04-12",
                "travel_days": 3,
                "transportation": "Public Transit",
                "accommodation": "Budget Hotel",
                "preferences": ["Food"],
                "free_text_input": "",
            },
        )
        self.assertEqual(create_response.status_code, 200)
        created = create_response.json()
        self.assertTrue(created["plan_id"])
        self.assertEqual(created["data"]["city"], "Shanghai")

        plan_id = created["plan_id"]

        list_response = self.client.get("/api/trip/plans", headers=self.device_headers)
        self.assertEqual(list_response.status_code, 200)
        plans = list_response.json()["data"]
        self.assertEqual(len(plans), 1)
        self.assertEqual(plans[0]["plan_id"], plan_id)

        detail_response = self.client.get(f"/api/trip/plans/{plan_id}", headers=self.device_headers)
        self.assertEqual(detail_response.status_code, 200)
        self.assertEqual(detail_response.json()["data"]["overall_suggestions"], "Generated test itinerary")

        updated_payload = detail_response.json()["data"]
        updated_payload["overall_suggestions"] = "Updated itinerary"
        update_response = self.client.put(
            f"/api/trip/plans/{plan_id}",
            headers=self.device_headers,
            json=updated_payload,
        )
        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(update_response.json()["data"]["overall_suggestions"], "Updated itinerary")

        other_device_response = self.client.get(f"/api/trip/plans/{plan_id}", headers=self.other_headers)
        self.assertEqual(other_device_response.status_code, 404)

        delete_response = self.client.delete(f"/api/trip/plans/{plan_id}", headers=self.device_headers)
        self.assertEqual(delete_response.status_code, 200)

        missing_response = self.client.get(f"/api/trip/plans/{plan_id}", headers=self.device_headers)
        self.assertEqual(missing_response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
