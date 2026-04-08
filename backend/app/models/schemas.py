"""Application schemas."""

from typing import List, Optional, Union

from pydantic import BaseModel, Field, field_validator


class TripRequest(BaseModel):
    """Trip planning request."""

    city: str = Field(..., description="Destination city", example="Beijing")
    start_date: str = Field(..., description="Start date in YYYY-MM-DD", example="2025-06-01")
    end_date: str = Field(..., description="End date in YYYY-MM-DD", example="2025-06-03")
    travel_days: int = Field(..., description="Travel days", ge=1, le=30, example=3)
    transportation: str = Field(..., description="Preferred transportation", example="Public Transit")
    accommodation: str = Field(..., description="Preferred accommodation", example="Budget Hotel")
    preferences: List[str] = Field(default_factory=list, description="Preference tags")
    free_text_input: Optional[str] = Field(default="", description="Extra request")

    class Config:
        json_schema_extra = {
            "example": {
                "city": "Beijing",
                "start_date": "2025-06-01",
                "end_date": "2025-06-03",
                "travel_days": 3,
                "transportation": "Public Transit",
                "accommodation": "Budget Hotel",
                "preferences": ["History", "Food"],
                "free_text_input": "Please include museums.",
            }
        }


class POISearchRequest(BaseModel):
    """POI search request."""

    keywords: str = Field(..., description="Search keywords", example="Forbidden City")
    city: str = Field(..., description="City", example="Beijing")
    citylimit: bool = Field(default=True, description="Whether to limit the search to the city")


class RouteRequest(BaseModel):
    """Route request."""

    origin_address: str = Field(..., description="Origin address")
    destination_address: str = Field(..., description="Destination address")
    origin_city: Optional[str] = Field(default=None, description="Origin city")
    destination_city: Optional[str] = Field(default=None, description="Destination city")
    route_type: str = Field(default="walking", description="Route type: walking/driving/transit")


class Location(BaseModel):
    """Geolocation."""

    longitude: float = Field(..., description="Longitude")
    latitude: float = Field(..., description="Latitude")


class Attraction(BaseModel):
    """Attraction."""

    name: str = Field(..., description="Attraction name")
    address: str = Field(..., description="Address")
    location: Location = Field(..., description="Coordinates")
    visit_duration: int = Field(..., description="Recommended visit duration in minutes")
    description: str = Field(..., description="Description")
    category: Optional[str] = Field(default="Attraction", description="Category")
    rating: Optional[float] = Field(default=None, description="Rating")
    photos: Optional[List[str]] = Field(default_factory=list, description="Photo URLs")
    poi_id: Optional[str] = Field(default="", description="POI ID")
    image_url: Optional[str] = Field(default=None, description="Image URL")
    ticket_price: int = Field(default=0, description="Ticket price")


class Meal(BaseModel):
    """Meal."""

    type: str = Field(..., description="Meal type: breakfast/lunch/dinner/snack")
    name: str = Field(..., description="Meal name")
    address: Optional[str] = Field(default=None, description="Address")
    location: Optional[Location] = Field(default=None, description="Coordinates")
    description: Optional[str] = Field(default=None, description="Description")
    estimated_cost: int = Field(default=0, description="Estimated cost")


class Hotel(BaseModel):
    """Hotel."""

    name: str = Field(..., description="Hotel name")
    address: str = Field(default="", description="Address")
    location: Optional[Location] = Field(default=None, description="Coordinates")
    price_range: str = Field(default="", description="Price range")
    rating: str = Field(default="", description="Rating")
    distance: str = Field(default="", description="Distance")
    type: str = Field(default="", description="Hotel type")
    estimated_cost: int = Field(default=0, description="Estimated cost")


class DayPlan(BaseModel):
    """Single day trip plan."""

    date: str = Field(..., description="Date in YYYY-MM-DD")
    day_index: int = Field(..., description="Zero-based day index")
    description: str = Field(..., description="Day description")
    transportation: str = Field(..., description="Transportation")
    accommodation: str = Field(..., description="Accommodation")
    hotel: Optional[Hotel] = Field(default=None, description="Recommended hotel")
    attractions: List[Attraction] = Field(default_factory=list, description="Attractions")
    meals: List[Meal] = Field(default_factory=list, description="Meals")


class WeatherInfo(BaseModel):
    """Weather information."""

    date: str = Field(..., description="Date in YYYY-MM-DD")
    day_weather: str = Field(default="", description="Day weather")
    night_weather: str = Field(default="", description="Night weather")
    day_temp: Union[int, str] = Field(default=0, description="Day temperature")
    night_temp: Union[int, str] = Field(default=0, description="Night temperature")
    wind_direction: str = Field(default="", description="Wind direction")
    wind_power: str = Field(default="", description="Wind power")

    @field_validator("day_temp", "night_temp", mode="before")
    @classmethod
    def parse_temperature(cls, value: Union[int, str]) -> int:
        if isinstance(value, str):
            value = value.replace("°C", "").replace("℃", "").replace("°", "").strip()
            try:
                return int(value)
            except ValueError:
                return 0
        return int(value)


class Budget(BaseModel):
    """Budget."""

    total_attractions: int = Field(default=0, description="Total attraction cost")
    total_hotels: int = Field(default=0, description="Total hotel cost")
    total_meals: int = Field(default=0, description="Total meal cost")
    total_transportation: int = Field(default=0, description="Total transportation cost")
    total: int = Field(default=0, description="Total cost")


class TripPlan(BaseModel):
    """Trip plan."""

    city: str = Field(..., description="Destination city")
    start_date: str = Field(..., description="Start date")
    end_date: str = Field(..., description="End date")
    days: List[DayPlan] = Field(..., description="Daily plans")
    weather_info: List[WeatherInfo] = Field(default_factory=list, description="Weather info")
    overall_suggestions: str = Field(..., description="Overall suggestions")
    budget: Optional[Budget] = Field(default=None, description="Budget")


class TripPlanSummary(BaseModel):
    """Trip plan list item."""

    plan_id: str = Field(..., description="Trip plan ID")
    city: str = Field(..., description="Destination city")
    start_date: str = Field(..., description="Start date")
    end_date: str = Field(..., description="End date")
    travel_days: int = Field(..., description="Travel days")
    overall_suggestions: str = Field(..., description="Overall suggestions")
    created_at: str = Field(..., description="Created at in ISO 8601")
    updated_at: str = Field(..., description="Updated at in ISO 8601")


class TripPlanResponse(BaseModel):
    """Trip plan detail response."""

    success: bool = Field(..., description="Whether the request succeeded")
    message: str = Field(default="", description="Message")
    plan_id: Optional[str] = Field(default=None, description="Trip plan ID")
    created_at: Optional[str] = Field(default=None, description="Created at in ISO 8601")
    updated_at: Optional[str] = Field(default=None, description="Updated at in ISO 8601")
    data: Optional[TripPlan] = Field(default=None, description="Trip plan")


class TripPlanListResponse(BaseModel):
    """Trip plan list response."""

    success: bool = Field(..., description="Whether the request succeeded")
    message: str = Field(default="", description="Message")
    data: List[TripPlanSummary] = Field(default_factory=list, description="Trip plan summaries")


class BasicResponse(BaseModel):
    """Simple operation response."""

    success: bool = Field(..., description="Whether the request succeeded")
    message: str = Field(default="", description="Message")


class POIInfo(BaseModel):
    """POI info."""

    id: str = Field(..., description="POI ID")
    name: str = Field(..., description="Name")
    type: str = Field(..., description="Type")
    address: str = Field(..., description="Address")
    location: Location = Field(..., description="Coordinates")
    tel: Optional[str] = Field(default=None, description="Telephone")


class POISearchResponse(BaseModel):
    """POI search response."""

    success: bool = Field(..., description="Whether the request succeeded")
    message: str = Field(default="", description="Message")
    data: List[POIInfo] = Field(default_factory=list, description="POI list")


class RouteInfo(BaseModel):
    """Route info."""

    distance: float = Field(..., description="Distance in meters")
    duration: int = Field(..., description="Duration in seconds")
    route_type: str = Field(..., description="Route type")
    description: str = Field(..., description="Route description")


class RouteResponse(BaseModel):
    """Route response."""

    success: bool = Field(..., description="Whether the request succeeded")
    message: str = Field(default="", description="Message")
    data: Optional[RouteInfo] = Field(default=None, description="Route info")


class WeatherResponse(BaseModel):
    """Weather response."""

    success: bool = Field(..., description="Whether the request succeeded")
    message: str = Field(default="", description="Message")
    data: List[WeatherInfo] = Field(default_factory=list, description="Weather info")


class ErrorResponse(BaseModel):
    """Error response."""

    success: bool = Field(default=False, description="Whether the request succeeded")
    message: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(default=None, description="Error code")
