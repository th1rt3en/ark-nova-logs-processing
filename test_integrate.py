import os
import time
import gzip
import json
import pandas as pd

from parser import parse_log
from traceback import format_exc
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from google.cloud import storage
from google.cloud import bigquery

bq_client = bigquery.Client()
gcs_client = storage.Client()
BUCKET_NAME = "temp-common-storage"
LOGS_PREFIX = "all_games_logs/archive/20260817"
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", 500))
SKIP_FILENAME_CHECK = os.environ.get("SKIP_FILENAME_CHECK", "false").lower() == "true"
SKIP_TABLE_ID_CHECK = os.environ.get("SKIP_TABLE_ID_CHECK", "false").lower() == "true"
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.json")
GAME_LOG_STAT_SCHEMA = bq_client.schema_from_json(SCHEMA_PATH)
# map_info = bq_client.query("""SELECT DISTINCT table_id, player_id, map FROM `ark_nova.all_games_stat`""").result().to_dataframe()
map_info = pd.read_json("map_info.json", orient="records", lines=True)
map_info = map_info.groupby('table_id').apply(lambda g: dict(zip(g['player_id'], g['map']))).to_dict()


def list_gcs_files():
    bucket = gcs_client.bucket(BUCKET_NAME)
    blobs = bucket.list_blobs(prefix=LOGS_PREFIX)
    return [blob.name for blob in blobs]


def check_process_files(files):
    if SKIP_FILENAME_CHECK:
        return files
    processed_files = set()
    query = """
        SELECT DISTINCT filename
        FROM `ark_nova_processing.logs_processing_history`
    """
    result = bq_client.query(query).result().to_dataframe()
    if not result.empty:
        processed_files = set(result["filename"].tolist())
    return [f for f in files if f not in processed_files]


def get_processed_table_ids():
    if SKIP_TABLE_ID_CHECK:
        return set()
    query = """
        SELECT DISTINCT table_id
        FROM `ark_nova_processing.logs_processing_history`, UNNEST(table_ids) AS table_id
    """
    result = bq_client.query(query).result().to_dataframe()
    if result.empty:
        return set()
    return set(result["table_id"].tolist())


def process_file(file_name, processed_table_ids):
    print(f"Processing file: {file_name}")
    out = []
    table_ids = set()
    try:
        bucket = gcs_client.bucket(BUCKET_NAME)
        blob = bucket.blob(file_name)
        data = blob.download_as_bytes()
        content = gzip.decompress(data).decode("utf-8")
        for line in content.splitlines():
            try:
                log_data = json.loads(line)["data"]
                table_id = int(log_data["logs"][0]["table_id"])
                if table_id in processed_table_ids:
                    print(f"Skipping already processed table {table_id}")
                    continue
                print(f"Processing log for table {table_id}")
                table_ids.add(table_id)
                result = parse_log(log_data, map_info)
                if result and result[0]:
                    updated_at = datetime.now(timezone.utc).isoformat()
                    for info in result:
                        info["updated_at"] = updated_at
                    out.extend(result)
            except Exception as e:
                print(f"Error processing table {log_data['logs'][0]['table_id']}: {e}")
                print(format_exc())
    except Exception as e:
        print(f"Error processing file {file_name}: {e}")
        print(format_exc())
    return out, sorted(table_ids)
    

def upload_processed_data(data):
    if not data:
        return
    bucket = gcs_client.bucket(BUCKET_NAME)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    blob = bucket.blob(f"game_log_stat_v3/processed_logs_{timestamp}.json")
    ndjson_str = "\n".join(json.dumps(item, default=str) for item in data)
    blob.upload_from_string(ndjson_str, content_type="application/json", timeout=60*60)

    bq_client.load_table_from_uri(
        f"gs://{BUCKET_NAME}/{blob.name}",
        "ark_nova.game_log_stat_v3",
        job_config=bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
            write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
            schema=GAME_LOG_STAT_SCHEMA,
            autodetect=False,
        ),
    ).result()


def update_processing_history(processed_files):
    if not processed_files:
        return
    bucket = gcs_client.bucket(BUCKET_NAME)
    blob = bucket.blob(f"logs_processing_history/processing_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    ndjson_str = "\n".join(json.dumps(item) for item in processed_files)
    blob.upload_from_string(ndjson_str, content_type="application/json")

    bq_client.load_table_from_uri(
        f"gs://{BUCKET_NAME}/{blob.name}",
        "ark_nova_processing.logs_processing_history",
        job_config=bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
            write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
            autodetect=True,
        ),
    ).result()


def main():
    total_start = time.perf_counter()
    data = []
    processed_files = []

    start = time.perf_counter()
    files_to_process = list_gcs_files()
    print(f"Found {len(files_to_process)} files to process. ({time.perf_counter() - start:.2f}s)")

    start = time.perf_counter()
    files_to_process = check_process_files(files_to_process)
    files_to_process = files_to_process[:BATCH_SIZE]
    print(f"Processing {len(files_to_process)} files. ({time.perf_counter() - start:.2f}s)")

    processed_table_ids = get_processed_table_ids()

    start = time.perf_counter()
    futures = {}
    with ThreadPoolExecutor(max_workers=4) as exec:
        for file_name in files_to_process:
            futures[exec.submit(process_file, file_name, processed_table_ids)] = file_name

    for future, file_name in futures.items():
        processed_data, table_ids = future.result()
        if processed_data and processed_data[0]:
            data.extend(processed_data)
        processed_files.append({
            "filename": file_name,
            "table_ids": table_ids,
            "processed_at": datetime.now().isoformat()
        })
    print(f"Processed {len(files_to_process)} files. ({time.perf_counter() - start:.2f}s)")

    start = time.perf_counter()
    upload_processed_data(data)
    print(f"Uploaded processed data. ({time.perf_counter() - start:.2f}s)")

    start = time.perf_counter()
    update_processing_history(processed_files)
    print(f"Updated processing history. ({time.perf_counter() - start:.2f}s)")

    print(f"Total time: {time.perf_counter() - total_start:.2f}s")


if __name__ == "__main__":
    main()
