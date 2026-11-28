"""Strict input contracts and conservative provider-neutral metadata."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Source = Literal["polyhaven", "sketchfab"]
Kind = Literal["texture", "model", "hdri"]
Term = Annotated[str, Field(min_length=1, max_length=100)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class AssetRef(Strict):
    source: Source
    asset_id: str = Field(min_length=1, max_length=100, pattern=r"^[a-zA-Z0-9_-]+$")


class Filters(Strict):
    asset_type: Kind | None = None
    categories: list[Term] = Field(default_factory=list, max_length=8)
    tags: list[Term] = Field(default_factory=list, max_length=8)
    min_resolution: int | None = Field(default=None, ge=1, le=65536)
    license: str | None = Field(default=None, max_length=80)
    downloadable: bool | None = None
    formats: list[Term] = Field(default_factory=list, max_length=8)
    max_polygons: int | None = Field(default=None, ge=0, le=1000000000)
    rigged: bool | None = None
    animated: bool | None = None
    attributes: dict[Term, Term] = Field(default_factory=dict, max_length=8)
    include_unknown: bool = False


class Search(Strict):
    query: str = Field(min_length=1, max_length=300)
    sources: list[Source] = Field(
        default_factory=lambda: ["polyhaven", "sketchfab"], min_length=1, max_length=2
    )
    filters: Filters = Field(default_factory=Filters)
    page: int = Field(default=1, ge=1, le=20)
    page_size: int = Field(default=10, ge=1, le=20)
    preview_count: int = Field(default=3, ge=0, le=3)


class Preview(AssetRef):
    count: int = Field(default=3, ge=1, le=3)


class Compare(Strict):
    assets: list[AssetRef] = Field(min_length=1, max_length=10)
    query: str = Field(default="", max_length=300)
    filters: Filters = Field(default_factory=Filters)
    preview_count: int = Field(default=3, ge=0, le=3)


class Asset(BaseModel):
    source: Source
    asset_id: str
    name: str | None = None
    description: str | None = None
    asset_type: Kind | None = None
    author: list[str] | None = None
    license: str | None = None
    license_url: str | None = None
    asset_url: str | None = None
    preview_urls: list[str] | None = None
    available_formats: list[Term] | None = None
    texture_resolution: list[int] | None = None
    texture_maps: list[str] | None = None
    polygon_count: int | None = None
    dimensions: dict | None = None
    rigged: bool | None = None
    animated: bool | None = None
    downloadable: bool | None = None
    categories: list[Term] | None = None
    tags: list[Term] | None = None
    attributes: dict | None = None
    verified_metadata: dict[str, str] = Field(default_factory=dict)
    unknown_fields: list[str] = Field(default_factory=list)

    def finish(self, evidence: str):
        excluded = {"verified_metadata", "unknown_fields"}
        self.unknown_fields = [k for k, v in self.model_dump().items() if v is None]
        for k, v in self.model_dump().items():
            if v is not None and k not in excluded:
                self.verified_metadata.setdefault(k, evidence)
        return self
