import asyncio
import re
import time
from dataclasses import replace
from datetime import datetime
from typing import Any

import httpx

from app.connectors.base import BaseConnector, ConnectorDescriptor, ConnectorStatus
from app.connectors.results import CompanyResearchResult
from app.core.config import Settings, get_settings
from app.core.errors import APIProblem
from app.schemas.research import ResearchQuery
from app.services.normalization import normalize_domain


class WikidataConnector(BaseConnector):
    api_url = "https://www.wikidata.org/w/api.php"
    entity_url = "https://www.wikidata.org/wiki/Special:EntityData/{entity_id}.json"

    def __init__(
        self,
        settings: Settings | None = None,
        client: httpx.Client | None = None,
        max_retries: int = 2,
    ) -> None:
        self.settings = settings or get_settings()
        self.max_retries = max_retries
        self.client = client or httpx.Client(
            headers={
                "User-Agent": self.settings.http_user_agent,
                "Api-User-Agent": self.settings.http_user_agent,
                "Accept": "application/json",
            },
            timeout=self.settings.http_timeout_seconds,
            follow_redirects=True,
        )
        self.descriptor = ConnectorDescriptor(
            provider="wikidata",
            display_name="Wikidata",
            category="company_information",
            status=ConnectorStatus.OPERATIONAL,
            access_method="Official Wikidata entity-search and EntityData APIs",
            credential_requirements=(),
            capabilities={
                "company_search": True,
                "company_details": True,
                "public_contacts": True,
                "source_attribution": True,
            },
            documentation_url="https://www.wikidata.org/wiki/Wikidata:Data_access",
            setup_instructions=(
                "No credentials required; identify the client and respect rate limits."
            ),
        )

    async def test_connection(self) -> ConnectorDescriptor:
        try:
            await asyncio.to_thread(
                self._request_json,
                self.api_url,
                {
                    "action": "wbsearchentities",
                    "search": "Wikidata",
                    "language": "en",
                    "format": "json",
                    "limit": 1,
                    "type": "item",
                },
            )
            self.descriptor = replace(
                self.descriptor,
                status=ConnectorStatus.OPERATIONAL,
                last_tested_at=datetime.now().astimezone(),
                error=None,
            )
        except APIProblem as exc:
            self.descriptor = replace(
                self.descriptor,
                status=ConnectorStatus.TEMPORARILY_UNAVAILABLE,
                last_tested_at=datetime.now().astimezone(),
                error=exc.message,
            )
        return self.descriptor

    def research(self, query: ResearchQuery) -> CompanyResearchResult:
        candidates = self._search(query.name or query.domain or "")
        if not candidates:
            raise APIProblem(404, "company_not_found", "Wikidata returned no matching entities")
        requested_domain = normalize_domain(query.domain) if query.domain else None
        entities: dict[str, dict] = {}
        if requested_domain:
            for candidate in candidates:
                entity_id = candidate.get("id")
                if not entity_id:
                    continue
                entity = self._entity(entity_id)
                entities[entity_id] = entity
                website = self._first_claim(entity, "P856")
                if isinstance(website, str) and normalize_domain(website) == requested_domain:
                    return self._result_from_entity(
                        entity,
                        "exact_domain",
                        "Official website domain matched the requested domain",
                    )
            raise self._ambiguous(candidates, entities, "No candidate matched the requested domain")

        exact = [
            candidate
            for candidate in candidates
            if self._candidate_names(candidate).intersection({(query.name or "").casefold()})
        ]
        if len(exact) == 1:
            entity = self._entity(exact[0]["id"])
            return self._result_from_entity(
                entity,
                "exact_name",
                "A single Wikidata label or alias exactly matched the requested name",
            )
        raise self._ambiguous(candidates, entities, "Name-only matching is uncertain")

    def _search(self, search: str) -> list[dict]:
        payload = self._request_json(
            self.api_url,
            {
                "action": "wbsearchentities",
                "search": search,
                "language": "en",
                "format": "json",
                "limit": 10,
                "type": "item",
            },
        )
        results = payload.get("search", [])
        if not isinstance(results, list):
            raise APIProblem(
                502, "invalid_provider_response", "Wikidata search returned invalid data"
            )
        return [item for item in results if isinstance(item, dict)]

    def _entity(self, entity_id: str) -> dict:
        if not re.fullmatch(r"Q\d+", entity_id):
            raise APIProblem(502, "invalid_provider_response", "Invalid Wikidata entity identifier")
        payload = self._request_json(self.entity_url.format(entity_id=entity_id))
        try:
            return payload["entities"][entity_id]
        except (KeyError, TypeError) as exc:
            raise APIProblem(
                502, "invalid_provider_response", "Wikidata entity data is incomplete"
            ) from exc

    def _request_json(self, url: str, params: dict | None = None) -> dict:
        for attempt in range(self.max_retries + 1):
            try:
                response = self.client.get(url, params=params)
            except httpx.HTTPError as exc:
                if attempt < self.max_retries:
                    time.sleep(0.25 * (attempt + 1))
                    continue
                raise APIProblem(502, "provider_unavailable", "Wikidata request failed") from exc
            if response.status_code == 429 or response.status_code >= 500:
                if attempt < self.max_retries:
                    retry_after = response.headers.get("Retry-After")
                    delay = float(retry_after) if retry_after and retry_after.isdigit() else 0.25
                    if delay > 5:
                        raise APIProblem(
                            503,
                            "provider_rate_limited",
                            "Wikidata requested a longer retry delay; retry later",
                        )
                    time.sleep(delay)
                    continue
                raise APIProblem(503, "provider_unavailable", "Wikidata is temporarily unavailable")
            try:
                response.raise_for_status()
                payload = response.json()
            except (httpx.HTTPError, ValueError) as exc:
                raise APIProblem(
                    502, "invalid_provider_response", "Wikidata returned an invalid response"
                ) from exc
            if not isinstance(payload, dict):
                raise APIProblem(
                    502, "invalid_provider_response", "Wikidata returned a non-object response"
                )
            return payload
        raise APIProblem(503, "provider_unavailable", "Wikidata request exhausted retries")

    def _result_from_entity(
        self,
        entity: dict,
        match_status: str,
        match_reason: str,
    ) -> CompanyResearchResult:
        entity_id = entity["id"]
        website = self._first_claim(entity, "P856")
        related_labels = self._resolve_related_labels(entity)
        company_data: dict[str, Any] = {
            "name": self._clean_text(entity.get("labels", {}).get("en", {}).get("value")),
            "website": website,
            "domain": normalize_domain(website) if isinstance(website, str) else None,
            "description": self._clean_text(
                entity.get("descriptions", {}).get("en", {}).get("value")
            ),
            "industry": related_labels.get(self._item_id(entity, "P452")),
            "country": related_labels.get(self._item_id(entity, "P17")),
            "city": related_labels.get(self._item_id(entity, "P159")),
            "founded_year": self._year(self._first_claim(entity, "P571")),
            "employee_count": self._integer(self._first_claim(entity, "P1128")),
            "public_email": self._first_claim(entity, "P968"),
            "public_phone": self._first_claim(entity, "P1329"),
        }
        company_data = {key: value for key, value in company_data.items() if value is not None}
        raw_fields = {
            "wikidata_id": entity_id,
            "website": website,
            "description": entity.get("descriptions", {}).get("en", {}).get("value"),
            "industry": self._first_claim(entity, "P452"),
            "country": self._first_claim(entity, "P17"),
            "city": self._first_claim(entity, "P159"),
            "founded_year": self._first_claim(entity, "P571"),
            "employee_count": self._first_claim(entity, "P1128"),
            "public_email": self._first_claim(entity, "P968"),
            "public_phone": self._first_claim(entity, "P1329"),
        }
        return CompanyResearchResult(
            provider="wikidata",
            source_url=f"https://www.wikidata.org/wiki/{entity_id}",
            company_data=company_data,
            raw_fields=raw_fields,
            match_status=match_status,
            match_reason=match_reason,
        )

    def _resolve_related_labels(self, entity: dict) -> dict[str, str]:
        ids = {
            item_id
            for item_id in (
                self._item_id(entity, "P17"),
                self._item_id(entity, "P159"),
                self._item_id(entity, "P452"),
            )
            if item_id
        }
        if not ids:
            return {}
        payload = self._request_json(
            self.api_url,
            {
                "action": "wbgetentities",
                "ids": "|".join(sorted(ids)),
                "props": "labels",
                "languages": "en",
                "format": "json",
            },
        )
        labels: dict[str, str] = {}
        for entity_id, item in payload.get("entities", {}).items():
            value = item.get("labels", {}).get("en", {}).get("value")
            if value:
                labels[entity_id] = self._clean_text(value, 500)
        return labels

    def _first_claim(self, entity: dict, property_id: str) -> Any:
        claims = entity.get("claims", {}).get(property_id, [])
        if not claims:
            return None
        return claims[0].get("mainsnak", {}).get("datavalue", {}).get("value")

    def _item_id(self, entity: dict, property_id: str) -> str | None:
        value = self._first_claim(entity, property_id)
        return value.get("id") if isinstance(value, dict) else None

    def _candidate_names(self, candidate: dict) -> set[str]:
        names = [candidate.get("label", ""), *candidate.get("aliases", [])]
        return {str(name).casefold() for name in names if name}

    def _ambiguous(
        self,
        candidates: list[dict],
        entities: dict[str, dict],
        message: str,
    ) -> APIProblem:
        matches = []
        for candidate in candidates:
            entity_id = candidate.get("id")
            entity = entities.get(entity_id, {})
            matches.append(
                {
                    "id": entity_id,
                    "label": candidate.get("label"),
                    "description": candidate.get("description"),
                    "url": f"https://www.wikidata.org/wiki/{entity_id}",
                    "official_website": self._first_claim(entity, "P856") if entity else None,
                }
            )
        return APIProblem(
            409,
            "ambiguous_company_match",
            f"{message}; select a candidate or provide the official domain",
            {"candidates": matches},
        )

    @staticmethod
    def _year(value: Any) -> int | None:
        if not isinstance(value, str):
            return None
        match = re.match(r"[+-]?(\d{1,4})-", value)
        return int(match.group(1)) if match else None

    @staticmethod
    def _integer(value: Any) -> int | None:
        try:
            return int(str(value).replace(",", ""))
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _clean_text(value: Any, max_length: int = 5000) -> str | None:
        if not isinstance(value, str):
            return None
        cleaned = "".join(character for character in value if character.isprintable()).strip()
        return cleaned[:max_length] or None
