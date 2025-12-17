from dataclasses import dataclass, field
from typing import List, Optional, Sequence


@dataclass
class GeoRadius:
    lat: float
    lng: float
    radius_meters: int


@dataclass
class CampaignConfig:
    campaign_name: str
    geo_mode: str
    radius: Optional[GeoRadius] = None
    city_polygon: Optional[dict] = None
    keywords: Sequence[str] = field(default_factory=list)
    place_types: Optional[Sequence[str]] = None
    min_rating: Optional[float] = None
    min_reviews: Optional[int] = None
    exclude_keywords: Sequence[str] = field(default_factory=list)
    max_places_per_query: int = 60
    max_pages_per_site: int = 30
    crawl_depth: int = 2
    rate_limits_places_per_minute: int = 60
    rate_limits_site_requests_per_minute: int = 60
    dedupe_rules: Optional[dict] = None
    output_format: str = "csv"
    storage_backend: str = "sqlite"
    strict_robots: bool = True

    def validate(self) -> None:
        if self.geo_mode not in {"radius", "city_polygon"}:
            raise ValueError("geo_mode must be either 'radius' or 'city_polygon'")
        if self.geo_mode == "radius" and not self.radius:
            raise ValueError("radius configuration required when geo_mode is 'radius'")
        if self.geo_mode == "city_polygon" and not self.city_polygon:
            raise ValueError("city_polygon configuration required when geo_mode is 'city_polygon'")
        if self.output_format not in {"csv", "xlsx", "json"}:
            raise ValueError("output_format must be one of csv, xlsx, or json")


@dataclass
class RateLimitConfig:
    requests_per_minute: int
    burst: Optional[int] = None

    def __post_init__(self) -> None:
        if self.requests_per_minute <= 0:
            raise ValueError("requests_per_minute must be positive")
        if self.burst is not None and self.burst < self.requests_per_minute:
            raise ValueError("burst should be greater than or equal to requests_per_minute for simplicity")
