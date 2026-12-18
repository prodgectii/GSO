
import hashlib
import json
import os
import ssl
import sys
from pathlib import Path
from decimal import Decimal
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import certifi
import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb


ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / "backend" / ".env")

BASE_URL = "https://sc.egov66.ru/data/gso/"
DASHBOARD_URL = BASE_URL + "dashboard.json"
CHECKPOINTS_URL = BASE_URL + "checkpoints.json"

MILLION = Decimal("1000000")

FINANCE_FIELDS = {
    "planFb": "plan_fb",
    "planOb": "plan_ob",
    "planMb": "plan_mb",
    "factFb": "fact_fb",
    "factOb": "fact_ob",
    "factMb": "fact_mb",
    "fact2024": "fact_2024",
    "fact2025": "fact_2025",
    "planFb2026": "plan_fb_2026",
    "planOb2026": "plan_ob_2026",
    "planMb2026": "plan_mb_2026",
    "factFb2026": "fact_fb_2026",
    "factOb2026": "fact_ob_2026",
    "factMb2026": "fact_mb_2026",
    "planFb2027": "plan_fb_2027",
    "planOb2027": "plan_ob_2027",
    "planMb2027": "plan_mb_2027",
    "factFb2027": "fact_fb_2027",
    "factOb2027": "fact_ob_2027",
    "factMb2027": "fact_mb_2027",
}


def connect_db():
    return psycopg.connect(
        host=os.environ["GSO_SYNC_DB_HOST"],
        port=int(os.environ["GSO_SYNC_DB_PORT"]),
        dbname=os.environ["GSO_SYNC_DB_NAME"],
        user=os.environ["GSO_SYNC_DB_USER"],
        password=os.environ["GSO_SYNC_DB_PASSWORD"],
        connect_timeout=10,
    )


def download_json(filename):
    context = ssl.create_default_context(cafile=certifi.where())
    request = Request(
        BASE_URL + filename,
        headers={"User-Agent": "GSO-Analytics-Sync/1.0"}
    )

    retryable_http_codes = {500, 502, 503, 504}

    for attempt in range(1, 4):
        try:
            with urlopen(request, context=context, timeout=30) as response:
                raw_data = response.read()
                headers = {
                    "etag": response.headers.get("ETag"),
                    "last_modified": response.headers.get("Last-Modified"),
                }
            break

        except HTTPError as error:
            if error.code not in retryable_http_codes or attempt == 3:
                raise

            print(
                f"Временная HTTP-ошибка {error.code} при загрузке "
                f"{filename}. Повторная попытка {attempt + 1}/3.",
                file=sys.stderr,
            )

        except (URLError, TimeoutError, ConnectionError) as error:
            if attempt == 3:
                raise

            print(
                f"Сетевая ошибка при загрузке {filename}: {error}. "
                f"Повторная попытка {attempt + 1}/3.",
                file=sys.stderr,
            )

        time.sleep(2 ** attempt)

    return json.loads(raw_data.decode("utf-8")), headers


def number(value, field):
    if value is None:
        raise ValueError(f"Отсутствует значение: {field}")

    result = Decimal(str(value))

    if not result.is_finite():
        raise ValueError(f"Некорректное число: {field}")

    return result


def rubles(value):
    if value is None:
        return None

    return number(value, "финансовое значение") * MILLION


def validate_data(dashboard, checkpoints):
    objects = dashboard.get("objects")

    if not isinstance(objects, list) or len(objects) != 21:
        raise ValueError("Ожидалось ровно 21 объект")

    codes = [obj.get("code") for obj in objects]

    if len(set(codes)) != 21 or None in codes:
        raise ValueError("Коды объектов отсутствуют или повторяются")

    if set(codes) != set(checkpoints.keys()):
        raise ValueError("Группы контрольных точек не совпадают с объектами")

    for obj in objects:
        code = obj["code"]

        required = [
            "name", "territory", "gos_sphere", "client",
            "contractor", "status", "techReadiness",
            "planFin", "factFin", "coordinates", "finance"
        ]

        for field in required:
            if obj.get(field) is None:
                raise ValueError(f"{code}: отсутствует {field}")

        if obj.get("unit") != "млн.руб":
            raise ValueError(f"{code}: неизвестная единица измерения")

        readiness = number(obj["techReadiness"], "techReadiness")

        if not 0 <= readiness <= 100:
            raise ValueError(f"{code}: неправильная готовность")

        plan = number(obj["planFin"], "planFin")
        fact = number(obj["factFin"], "factFin")

        finance = obj["finance"]

        for fields, total in (
            (("planFb", "planOb", "planMb"), plan),
            (("factFb", "factOb", "factMb"), fact),
        ):
            parts = sum(
                (
                    Decimal("0")
                    if finance.get(key) is None
                    else number(finance[key], key)
                )
                for key in fields
            )

            if parts != total:
                raise ValueError(
                    f"{code}: финансовая детализация не совпадает с итогом"
                )

        coordinates = obj["coordinates"]
        number(coordinates.get("lat"), "latitude")
        number(coordinates.get("lng"), "longitude")

        points = checkpoints[code]

        if not isinstance(points, list) or len(points) != 20:
            raise ValueError(f"{code}: ожидалось 20 контрольных точек")

        nums = [int(point["num"]) for point in points]

        if len(set(nums)) != 20:
            raise ValueError(f"{code}: повторяются номера контрольных точек")

    return objects


def sync_database(objects, dashboard, checkpoints, headers):
    meta = dashboard.get("meta") or {}
    updated_at = meta.get("updatedAt")

    finance_columns = list(FINANCE_FIELDS.values())

    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO public.gso_sync_log
                    (status, source_url, source_updated_at,
                     dashboard_etag, checkpoints_etag,
                     objects_received, milestones_received, details)
                VALUES ('running', %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    DASHBOARD_URL,
                    updated_at,
                    headers["dashboard"]["etag"],
                    headers["checkpoints"]["etag"],
                    len(objects),
                    sum(len(checkpoints[obj["code"]]) for obj in objects),
                    Jsonb({
                        "meta": meta,
                        "dashboard_last_modified":
                            headers["dashboard"]["last_modified"],
                        "checkpoints_last_modified":
                            headers["checkpoints"]["last_modified"],
                    }),
                ),
            )

            log_id = cur.fetchone()[0]

        conn.commit()

        try:
            inserted = 0
            updated = 0
            milestone_count = 0

            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        LOCK TABLE public.construction_objects
                        IN SHARE ROW EXCLUSIVE MODE
                        """
                    )

                    cur.execute(
                        "SELECT source_code, id FROM public.construction_objects"
                    )
                    existing = dict(cur.fetchall())

                    cur.execute(
                        "SELECT COALESCE(MAX(id), 0) FROM public.construction_objects"
                    )
                    next_id = cur.fetchone()[0] + 1

                    for obj in objects:
                        code = obj["code"]
                        coords = obj["coordinates"]

                        values = (
                            obj["name"],
                            obj["territory"],
                            obj["gos_sphere"],
                            obj["client"],
                            obj["contractor"],
                            obj["status"],
                            number(obj["techReadiness"], "techReadiness"),
                            rubles(obj["planFin"]),
                            rubles(obj["factFin"]),
                            code,
                            obj.get("program"),
                            obj.get("nfProject"),
                            obj.get("unit"),
                            number(coords["lat"], "latitude"),
                            number(coords["lng"], "longitude"),
                            "Официальный JSON ГСО",
                        )

                        if code in existing:
                            object_id = existing[code]
                        else:
                            object_id = next_id
                            next_id += 1

                        cur.execute(
                            """
                            INSERT INTO public.construction_objects
                            (
                                id, object_name, municipality, sector,
                                customer, contractor, status,
                                readiness_percent, financing_plan,
                                financing_fact, source_code, program_name,
                                national_project, financing_unit,
                                latitude, longitude, source_sheet
                            )
                            VALUES (
                                %s, %s, %s, %s, %s, %s, %s, %s, %s,
                                %s, %s, %s, %s, %s, %s, %s, %s
                            )
                            ON CONFLICT (source_code) DO UPDATE SET
                                object_name = EXCLUDED.object_name,
                                municipality = EXCLUDED.municipality,
                                sector = EXCLUDED.sector,
                                customer = EXCLUDED.customer,
                                contractor = EXCLUDED.contractor,
                                status = EXCLUDED.status,
                                readiness_percent = EXCLUDED.readiness_percent,
                                financing_plan = EXCLUDED.financing_plan,
                                financing_fact = EXCLUDED.financing_fact,
                                program_name = EXCLUDED.program_name,
                                national_project = EXCLUDED.national_project,
                                financing_unit = EXCLUDED.financing_unit,
                                latitude = EXCLUDED.latitude,
                                longitude = EXCLUDED.longitude,
                                source_sheet = EXCLUDED.source_sheet
                            WHERE ROW(
                                construction_objects.object_name,
                                construction_objects.municipality,
                                construction_objects.sector,
                                construction_objects.customer,
                                construction_objects.contractor,
                                construction_objects.status,
                                construction_objects.readiness_percent,
                                construction_objects.financing_plan,
                                construction_objects.financing_fact,
                                construction_objects.program_name,
                                construction_objects.national_project,
                                construction_objects.financing_unit,
                                construction_objects.latitude,
                                construction_objects.longitude,
                                construction_objects.source_sheet
                            ) IS DISTINCT FROM ROW(
                                EXCLUDED.object_name,
                                EXCLUDED.municipality,
                                EXCLUDED.sector,
                                EXCLUDED.customer,
                                EXCLUDED.contractor,
                                EXCLUDED.status,
                                EXCLUDED.readiness_percent,
                                EXCLUDED.financing_plan,
                                EXCLUDED.financing_fact,
                                EXCLUDED.program_name,
                                EXCLUDED.national_project,
                                EXCLUDED.financing_unit,
                                EXCLUDED.latitude,
                                EXCLUDED.longitude,
                                EXCLUDED.source_sheet
                            )
                            """,
                            (object_id, *values),
                        )

                        if cur.rowcount:
                            if code in existing:
                                updated += 1
                            else:
                                inserted += 1

                    finance_compare_columns = (
                        ["total_plan", "total_fact"]
                        + finance_columns
                        + ["source_unit"]
                    )
                    finance_target_values = ", ".join(
                        f"construction_finance.{column}"
                        for column in finance_compare_columns
                    )
                    finance_excluded_values = ", ".join(
                        f"EXCLUDED.{column}"
                        for column in finance_compare_columns
                    )

                    finance_sql = f"""
                        INSERT INTO public.construction_finance
                        (source_code, total_plan, total_fact,
                         {", ".join(finance_columns)}, source_unit)
                        VALUES ({", ".join(["%s"] * (len(finance_columns) + 4))})
                        ON CONFLICT (source_code) DO UPDATE SET
                        {", ".join(
                            f"{column} = EXCLUDED.{column}"
                            for column in finance_compare_columns
                        )},
                        updated_at = NOW()
                        WHERE ROW({finance_target_values})
                        IS DISTINCT FROM ROW({finance_excluded_values})
                    """

                    for obj in objects:
                        finance = obj["finance"]

                        values = [
                            obj["code"],
                            rubles(obj["planFin"]),
                            rubles(obj["factFin"]),
                        ]

                        for key in FINANCE_FIELDS:
                            values.append(rubles(finance.get(key)))

                        values.append(obj["unit"])
                        cur.execute(finance_sql, values)

                    for obj in objects:
                        code = obj["code"]

                        for point in checkpoints[code]:
                            cur.execute(
                                """
                                INSERT INTO public.construction_milestones
                                (
                                    source_code, milestone_num, name,
                                    start_raw, plan_raw, fact_raw,
                                    deviation, status, place, raw_payload
                                )
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                                ON CONFLICT (source_code, milestone_num)
                                DO UPDATE SET
                                    name = EXCLUDED.name,
                                    start_raw = EXCLUDED.start_raw,
                                    plan_raw = EXCLUDED.plan_raw,
                                    fact_raw = EXCLUDED.fact_raw,
                                    deviation = EXCLUDED.deviation,
                                    status = EXCLUDED.status,
                                    place = EXCLUDED.place,
                                    raw_payload = EXCLUDED.raw_payload,
                                    updated_at = NOW()
                                WHERE ROW(
                                    construction_milestones.name,
                                    construction_milestones.start_raw,
                                    construction_milestones.plan_raw,
                                    construction_milestones.fact_raw,
                                    construction_milestones.deviation,
                                    construction_milestones.status,
                                    construction_milestones.place,
                                    construction_milestones.raw_payload
                                ) IS DISTINCT FROM ROW(
                                    EXCLUDED.name,
                                    EXCLUDED.start_raw,
                                    EXCLUDED.plan_raw,
                                    EXCLUDED.fact_raw,
                                    EXCLUDED.deviation,
                                    EXCLUDED.status,
                                    EXCLUDED.place,
                                    EXCLUDED.raw_payload
                                )
                                """,
                                (
                                    code,
                                    int(point["num"]),
                                    point.get("name"),
                                    point.get("start"),
                                    point.get("plan"),
                                    point.get("fact"),
                                    point.get("deviation"),
                                    point.get("status"),
                                    point.get("place"),
                                    Jsonb(point),
                                ),
                            )

                            milestone_count += 1

                    for obj in objects:
                        raw = json.dumps(
                            obj,
                            ensure_ascii=False,
                            sort_keys=True,
                            separators=(",", ":"),
                        )

                        digest = hashlib.sha256(
                            raw.encode("utf-8")
                        ).hexdigest()

                        cur.execute(
                            """
                            INSERT INTO public.construction_object_source
                                (source_code, payload, source_meta,
                                 content_hash, fetched_at)
                            VALUES (%s, %s, %s, %s, NOW())
                            ON CONFLICT (source_code) DO UPDATE SET
                                payload = EXCLUDED.payload,
                                source_meta = EXCLUDED.source_meta,
                                content_hash = EXCLUDED.content_hash,
                                fetched_at = NOW()
                            WHERE ROW(
                                construction_object_source.payload,
                                construction_object_source.source_meta,
                                construction_object_source.content_hash
                            ) IS DISTINCT FROM ROW(
                                EXCLUDED.payload,
                                EXCLUDED.source_meta,
                                EXCLUDED.content_hash
                            )
                            """,
                            (
                                obj["code"],
                                Jsonb(obj),
                                Jsonb(meta),
                                digest,
                            ),
                        )

            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE public.gso_sync_log
                    SET status = 'success',
                        completed_at = NOW(),
                        objects_inserted = %s,
                        objects_updated = %s,
                        details = %s
                    WHERE id = %s
                    """,
                    (
                        inserted,
                        updated,
                        Jsonb({
                            "source_meta": meta,
                            "dashboard_summary": dashboard.get("summary"),
                            "milestones_total": milestone_count,
                        }),
                        log_id,
                    ),
                )

            conn.commit()

            print("Синхронизация завершена успешно.")
            print("Новых объектов:", inserted)
            print("Обновлено объектов:", updated)
            print("Контрольных точек:", milestone_count)
            print("ID записи журнала:", log_id)

        except Exception as error:
            conn.rollback()

            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE public.gso_sync_log
                    SET status = 'failed',
                        completed_at = NOW(),
                        error_message = %s
                    WHERE id = %s
                    """,
                    (str(error)[:4000], log_id),
                )

            conn.commit()
            raise



def check_source_freshness(dashboard, headers, max_age_days=30):
    now = datetime.now(timezone.utc)
    dates = []

    updated_at = (dashboard.get("meta") or {}).get("updatedAt")
    if updated_at:
        try:
            value = datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
            if value.tzinfo is None:
                value = value.replace(tzinfo=timezone.utc)
            dates.append(("Дата обновления данных дашборда", value))
        except (ValueError, TypeError):
            print("ПРЕДУПРЕЖДЕНИЕ: не удалось прочитать updatedAt.")

    for key, title in (
        ("dashboard", "Изменение файла dashboard.json"),
        ("checkpoints", "Изменение файла checkpoints.json"),
    ):
        value = headers.get(key, {}).get("last_modified")
        if value:
            try:
                dates.append((title, parsedate_to_datetime(value)))
            except (ValueError, TypeError, OverflowError):
                print(f"ПРЕДУПРЕЖДЕНИЕ: не удалось прочитать Last-Modified ({key}).")

    if not dates:
        print("ПРЕДУПРЕЖДЕНИЕ: источник не предоставил даты обновления.")
        return

    print()
    print("Проверка актуальности источника:")
    stale = []

    for title, date in dates:
        age_days = (now - date.astimezone(timezone.utc)).total_seconds() / 86400
        print(f"- {title}: {date.isoformat()} (возраст: {age_days:.1f} дн.)")
        if age_days > max_age_days:
            stale.append(title)

    if stale:
        print(
            f"ПРЕДУПРЕЖДЕНИЕ: некоторые даты источника старше "
            f"{max_age_days} дней. Синхронизация продолжится, "
            "но данные могут быть устаревшими."
        )
    else:
        print("Даты источника не старше установленного порога.")

def main():
    dashboard, dashboard_headers = download_json("dashboard.json")
    checkpoints, checkpoints_headers = download_json("checkpoints.json")

    objects = validate_data(dashboard, checkpoints)
    check_source_freshness(
        dashboard,
        {
            "dashboard": dashboard_headers,
            "checkpoints": checkpoints_headers,
        },
    )

    print("Проверка официального источника пройдена.")
    print("Объектов:", len(objects))
    print(
        "Контрольных точек:",
        sum(len(checkpoints[obj["code"]]) for obj in objects),
    )
    print("Дата источника:", (dashboard.get("meta") or {}).get("updatedAt"))

    if "--dry-run" in sys.argv:
        with connect_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) FROM public.construction_objects"
                )
                print("Объектов в PostgreSQL:", cur.fetchone()[0])

        print("DRY RUN: база данных не изменялась.")
        return

    sync_database(
        objects,
        dashboard,
        checkpoints,
        {
            "dashboard": dashboard_headers,
            "checkpoints": checkpoints_headers,
        },
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(
            f"ОШИБКА: {type(error).__name__}: {error}",
            file=sys.stderr,
        )
        sys.exit(1)
