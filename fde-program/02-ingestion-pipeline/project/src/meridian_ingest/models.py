"""The data contract. A record that does not fit these shapes does not get into the platform."""
from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, model_validator

from .normalise import CATEGORY, parse_date, parse_paise, parse_status

LegacyDate = Annotated[datetime, BeforeValidator(parse_date)]
Paise = Annotated[int, BeforeValidator(parse_paise)]
Status = Annotated[str, BeforeValidator(parse_status)]
Flag = Annotated[bool, BeforeValidator(lambda v: str(v).strip().upper() == "Y")]


class Record(BaseModel):
    # Legacy column names come in as aliases, so ORD_NO never leaks past this file.
    model_config = ConfigDict(populate_by_name=True, str_strip_whitespace=True, extra="ignore")
    row_ver: int = Field(alias="ROW_VER")


class Customer(Record):
    customer_id: int = Field(alias="CUST_ID", gt=0)
    city: str = Field(alias="CITY", min_length=1)
    pin_area: str = Field(alias="PIN_AREA")
    email_masked: str | None = Field(alias="EMAIL_MASKED", default=None)
    is_active: Flag = Field(alias="STAT_FLG")


class Product(Record):
    sku: str = Field(alias="PROD_CD", min_length=1)
    name: str = Field(alias="PROD_DESC", min_length=1)
    category: Annotated[str, BeforeValidator(lambda v: CATEGORY.get(str(v).strip(), "Other"))] = Field(alias="CAT_CD")
    unit_price_paise: Paise = Field(alias="UNIT_PRC", gt=0)
    is_active: Flag = Field(alias="ACTV_FLG")


class Stock(Record):
    warehouse: str = Field(alias="WH_CD")
    sku: str = Field(alias="PROD_CD")
    on_hand: int = Field(alias="QTY_ON_HAND", ge=0)
    reserved: int = Field(alias="QTY_RSVD", ge=0)

    @model_validator(mode="after")
    def reserved_fits(self):
        if self.reserved > self.on_hand:
            raise ValueError(f"reserved {self.reserved} is more than on hand {self.on_hand}")
        return self


class OrderLine(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")
    line_no: int = Field(alias="LINE_NO")
    sku: str = Field(alias="PROD_CD")
    quantity: int = Field(alias="QTY", gt=0)
    unit_price_paise: Paise = Field(alias="UNIT_PRC", gt=0)
    discount_pct: int = Field(alias="DISC_PCT", ge=0, le=100)

    @property
    def total_paise(self) -> int:
        return round(self.unit_price_paise * self.quantity * (100 - self.discount_pct) / 100)


class Order(Record):
    order_id: int = Field(alias="ORD_NO", gt=0)
    customer_id: int = Field(alias="CUST_ID")
    ordered_at: LegacyDate = Field(alias="ORD_DT")
    status: Status = Field(alias="ORD_STAT")
    payment_method: Annotated[Literal["upi", "card", "cod", "netbanking"],
                              BeforeValidator(lambda v: str(v).strip().lower())] = Field(alias="PAY_MODE")
    total_paise: Paise = Field(alias="TOT_AMT", ge=0)
    warehouse: str = Field(alias="WH_CD")
    updated_at: LegacyDate = Field(alias="LST_UPD_DT")
    lines: list[OrderLine] = Field(min_length=1)

    @model_validator(mode="after")
    def header_matches_lines(self):
        expected = sum(line.total_paise for line in self.lines)
        if abs(expected - self.total_paise) > 1:  # one paisa of rounding is fine
            raise ValueError(f"header total {self.total_paise} does not match lines {expected}")
        return self
