"""
SolarMetrics — extract device metrics from history and processed data.

The COMPONENT_TAGS dict maps component types to the vendor-specific
JSON keys used in history_device_data.data_json and
today_device_data.processed_data.

To add/rename/remove a tag for any component type, edit COMPONENT_TAGS
below. Nothing in report_builder.py needs to change.
"""

from app.core.logger import logger


# ──────────────────────────────────────────────────────────────
# Component-type → metric-tag mapping
# Each entry is: metric_name -> list of possible JSON keys
# (tried in order; first non-None/non-zero match wins)
# ──────────────────────────────────────────────────────────────
COMPONENT_TAGS: dict[str, dict[str, list[str]]] = {
    "INV": {
        "generation": [
            "today_generation_kwh",
            "generation_kwh",
            "todayGenerationKWH",
            "daily_generation",
            "eToday",
            "e_today",
        ],
        "power": [
            "power_kw",
            "ac_power_kw",
            "activePower",
            "active_power",
            "pac",
        ],
    },
    "DC": {
        "energy": [
            "energy_kwh",
            "dc_energy_kwh",
            "eToday",
            "e_today",
            "daily_energy",
        ],
        "power": [
            "power_kw",
            "dc_power_kw",
            "power",
            "pdc",
        ],
    },
    "AC": {
        "generation": [
            "today_generation_kwh",
            "generation_kwh",
            "eToday",
        ],
        "power": [
            "power_kw",
            "ac_power_kw",
            "activePower",
        ],
        "energy": [
            "energy_kwh",
            "ac_energy_kwh",
        ],
    },
}


class SolarMetrics:
    """Stateless helper — all methods are static / class-level."""

    COMPONENT_TAGS = COMPONENT_TAGS

    @staticmethod
    def _try_keys(data: dict, keys: list[str]) -> float:
        """
        Walk *keys* and return the first truthy numeric value found.
        Returns 0.0 if nothing matches.
        """
        for key in keys:
            val = data.get(key)
            if val is not None:
                try:
                    fval = float(val)
                    if fval != 0.0:
                        return fval
                except (TypeError, ValueError):
                    continue
        return 0.0

    @classmethod
    def extract_all_metrics(
        cls,
        comp_type: str,
        *,
        history_row: dict | None = None,
        processed_data: dict | None = None,
    ) -> dict[str, float]:
        """
        Extract every metric defined in COMPONENT_TAGS for *comp_type*.

        Lookup order per metric:
        1. processed_data  (today / live)
        2. history_row.data_json  (daily aggregate)
        3. history_row top-level keys (fallback)

        Returns a dict like  {"generation": 123.4, "power": 5.6}
        """
        tag_map = cls.COMPONENT_TAGS.get(comp_type, {})
        if not tag_map:
            logger.warning(
                "SolarMetrics: no tag mapping for comp_type=%s", comp_type
            )
            return {}

        history_row = history_row or {}
        processed_data = processed_data or {}
        data_json = history_row.get("data_json") or {}

        results: dict[str, float] = {}
        for metric_name, candidate_keys in tag_map.items():
            # 1. Try processed_data first (live / today)
            val = cls._try_keys(processed_data, candidate_keys)
            if val != 0.0:
                results[metric_name] = val
                continue

            # 2. Try data_json from history
            val = cls._try_keys(data_json, candidate_keys)
            if val != 0.0:
                results[metric_name] = val
                continue

            # 3. Try top-level history_row keys
            val = cls._try_keys(history_row, candidate_keys)
            results[metric_name] = val

        return results
