import httpx


class NobitexClient:

    BASE_URL = "https://apiv2.nobitex.ir"

    def __init__(self, timeout: float = 10.0):
        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            timeout=timeout,
        )

    async def get_klines(
        self,
        symbol: str,
        resolution: str = "60",
        from_time: int = 0,
        to_time: int = 0,
    ) -> dict:

        if not symbol or not symbol.isalnum():
            raise ValueError("Invalid symbol")

        if resolution not in {"1", "5", "15", "30", "60", "240", "1D", "D"}:
            raise ValueError("Unsupported resolution")

        if from_time <= 0 or to_time <= from_time:
            raise ValueError("Invalid time range")

        try:
            response = await self.client.get(
                "/market/udf/history",
                params={
                    "symbol": symbol.upper(),
                    "resolution": resolution,
                    "from": from_time,
                    "to": to_time,
                },
            )

            response.raise_for_status()
            data = response.json()

        except httpx.TimeoutException as exc:
            raise RuntimeError("Nobitex request timed out") from exc

        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"Nobitex HTTP error: {exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:
            raise RuntimeError("Could not connect to Nobitex") from exc

        except ValueError as exc:
            raise RuntimeError("Invalid JSON response from Nobitex") from exc

        if not isinstance(data, dict) or data.get("s") != "ok":
            raise RuntimeError(f"Nobitex API error: {data}")

        return data

    async def close(self):
        await self.client.aclose()