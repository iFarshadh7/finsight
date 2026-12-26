from pydantic import BaseModel, ConfigDict, Field
from pydantic import model_validator

class Candle(BaseModel):
    model_config = ConfigDict(frozen=True)

    timestamp: int = Field(gt=0)
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)
    volume: float = Field(ge=0)
    
    @model_validator(mode="after")
    def validate_ohlc(self):
        if self.high < max(self.open, self.close, self.low):
            raise ValueError("High must be the highest price")

        if self.low > min(self.open, self.close, self.high):
            raise ValueError("Low must be the lowest price")

        return self
    

def parse_nobitex_candles(data: dict) -> list[Candle]:
    if data.get("s") != "ok":
        raise ValueError(f"Invalid Nobitex response: {data}")

    fields = ("t", "o", "h", "l", "c", "v")

    if any(field not in data for field in fields):
        raise ValueError("Missing candle fields")

    lengths = {len(data[field]) for field in fields}

    if len(lengths) != 1:
        raise ValueError("Inconsistent candle data lengths")

    candles = []

    for values in zip(
        data["t"], data["o"], data["h"],
        data["l"], data["c"], data["v"]
    ):
        timestamp, open_, high, low, close, volume = values

        candles.append(
            Candle(
                timestamp=timestamp,
                open=open_,
                high=high,
                low=low,
                close=close,
                volume=volume,
            )
        )

    return candles