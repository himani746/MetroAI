from pydantic import BaseModel, ConfigDict


class AppSchema(BaseModel):
    """Base schema with shared config for all request/response models."""
    model_config = ConfigDict(
        from_attributes=True,       # Enables ORM model → schema conversion
        populate_by_name=True,
        str_strip_whitespace=True,
    )
