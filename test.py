import json

from parser import parse_log
from google.cloud import storage
from google.cloud import bigquery

bq_client = bigquery.Client()
gcs_client = storage.Client()
map_info = bq_client.query("""SELECT DISTINCT table_id, map FROM `ark_nova.all_games_stat`""").result().to_dataframe()
map_info = map_info.set_index("table_id")["map"].to_dict()


def test_parse_log():
    with open("test.json", "r") as f:
        log_data = json.load(f)["data"]
    result = parse_log(log_data, map_info)
    with open("test_result.json", "w") as f:
        json.dump(result, f, indent=2)


if __name__ == "__main__":
    test_parse_log()
