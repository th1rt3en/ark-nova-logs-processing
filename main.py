import json

from parser import parse_log
from traceback import format_exc
from datetime import datetime, timezone
from google.cloud import storage
from google.cloud import bigquery

bq_client = bigquery.Client()
gcs_client = storage.Client()
BUCKET_NAME = "temp-common-storage"
LOGS_PREFIX = "all_games_logs"
BATCH_SIZE = 2000
map_info = bq_client.query("""SELECT DISTINCT table_id, player, map FROM `ark_nova.all_games_stat`""").result().to_dataframe()
map_info = map_info.groupby('table_id').apply(lambda g: dict(zip(g['player'], g['map']))).to_dict()


def list_gcs_files():
    bucket = gcs_client.bucket(BUCKET_NAME)
    blobs = bucket.list_blobs(prefix=LOGS_PREFIX)
    return [blob.name for blob in blobs]


def check_process_files(files):
    processed_files = set()
    query = """
        SELECT DISTINCT filename
        FROM `ark_nova.logs_processing_history`
    """
    result = bq_client.query(query).result().to_dataframe()
    if not result.empty:
        processed_files = set(result["filename"].tolist())
    return [f for f in files if f not in processed_files]


def process_file(file_name):
    bucket = gcs_client.bucket(BUCKET_NAME)
    blob = bucket.blob(file_name)
    content = blob.download_as_text()
    log_data = json.loads(content)["data"]

    return parse_log(log_data, map_info)


def upload_processed_data(data):
    if not data:
        return
    bucket = gcs_client.bucket(BUCKET_NAME)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    blob = bucket.blob(f"game_log_stat_v2/processed_logs_{timestamp}.json")
    ndjson_str = "\n".join(json.dumps(item) for item in data)
    blob.upload_from_string(ndjson_str, content_type="application/json")

    bq_client.load_table_from_uri(
        f"gs://{BUCKET_NAME}/{blob.name}",
        "ark_nova.game_log_stat_v2",
        job_config=bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
            write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
            autodetect=True,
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
        "ark_nova.logs_processing_history",
        job_config=bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
            write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
        ),
    ).result()


def main():
    data = []
    processed_files = []

    files_to_process = list_gcs_files()
    print(f"Found {len(files_to_process)} files to process.")
    files_to_process = check_process_files(files_to_process)
    files_to_process = files_to_process[:BATCH_SIZE]
    print(f"Processing {len(files_to_process)} files.")

    for file_name in files_to_process:
        try:
            print(f"Processing file: {file_name}")
            processed_data = process_file(file_name)
            if processed_data and processed_data[0]:
                data.extend(processed_data)
            processed_files.append({"filename": file_name, "processed_at": datetime.now().isoformat()})
        except Exception as e:
            processed_files.append({"filename": file_name, "processed_at": datetime.now().isoformat()})
            print(f"Error processing file {file_name}: {e}")
            print(format_exc())

    upload_processed_data(data)
    update_processing_history(processed_files)


if __name__ == "__main__":
    main()
