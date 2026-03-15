from insta_permit_crawler.models import NormalizedPermitRecord, PermitRecord, SiteDefinition


def normalize_records(site: SiteDefinition, records: list[PermitRecord]) -> list[NormalizedPermitRecord]:
    return [normalize_record(site, record) for record in records]


def normalize_record(site: SiteDefinition, record: PermitRecord) -> NormalizedPermitRecord:
    field_map = site.normalization.field_map
    defaults = site.normalization.defaults
    metadata = dict(record.metadata)

    raw_status = metadata.get(field_map.get("status", "status"), record.status)
    mapped_status = site.normalization.status_map.get(raw_status, raw_status)

    return NormalizedPermitRecord(
        permit_id=_pick_value(field_map.get("permit_id"), metadata),
        title=_pick_value(field_map.get("title"), metadata, fallback=record.title) or record.title,
        permit_type=_pick_value(field_map.get("permit_type"), metadata),
        status=mapped_status,
        address=_pick_value(field_map.get("address"), metadata),
        jurisdiction=_pick_value(
            field_map.get("jurisdiction"), metadata, fallback=defaults.get("jurisdiction")
        ),
        filed_date=_pick_value(field_map.get("filed_date"), metadata),
        issued_date=_pick_value(field_map.get("issued_date"), metadata),
        updated_date=_pick_value(field_map.get("updated_date"), metadata),
        source_url=record.source_url,
        source_portal=site.slug,
        raw_metadata=metadata,
    )


def _pick_value(key: str | None, metadata: dict, fallback: str | None = None) -> str | None:
    if not key:
        return fallback
    value = metadata.get(key)
    if value is None:
        return fallback
    return str(value)
