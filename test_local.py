import gzip
import json
import pandas as pd

from pathlib import Path
from parser import parse_log
from string import Template
from google.cloud import storage
from google.cloud import bigquery

bq_client = bigquery.Client()
gcs_client = storage.Client()
# map_info = bq_client.query("""SELECT DISTINCT table_id, player_id, map FROM `ark_nova.all_games_stat`""").result().to_dataframe()
# map_info.to_json("map_info.json", orient="records", lines=True)
map_info = pd.read_json("map_info.json", orient="records", lines=True)
map_info = map_info.groupby('table_id').apply(lambda g: dict(zip(g['player_id'], g['map']))).to_dict()

QUERY = Template("""
SELECT file_name
FROM `ark_nova_processing.logs_archive_mapping`
WHERE table_id = "$table_id"
""")

def download_log(table_id):
    file_name = bq_client.query(QUERY.substitute({"table_id": table_id})).result().to_dataframe()["file_name"].iloc[0]

    bucket = gcs_client.bucket("temp-common-storage")
    blob = bucket.blob(file_name)
    data = blob.download_as_bytes()
    content = gzip.decompress(data).decode("utf-8")
    for line in content.splitlines():
        log = json.loads(line)
        if str(log["data"]["logs"][0]["table_id"]) == table_id:
            with open(f"data/{table_id}.json", "w") as f:
                f.write(json.dumps(log, indent=4))
            break

def test_parse_log(table_id):
    file_path = Path(f"data/{table_id}.json")
    if not file_path.is_file():
        download_log(table_id)
    log_data = json.load(open(f"data/{table_id}.json"))["data"]
    result = parse_log(log_data, map_info)
    with open("output.json", "w") as f:
        json.dump(result, f, indent=4, default=str)
    return result


if __name__ == "__main__":
    test_parse_log("795715523")
