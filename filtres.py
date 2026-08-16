import json 
from config import SAVE_PATH
from config import CLEAR_PATH

def load_jsonl():
    with open(SAVE_PATH,"r",encoding="utf-8") as file:
        for line in file:
            yield json.loads(line)

def clean_data(data):
        for item in data:
            try:
                yield {          
                    "id": item["id"],
                    "asset_id": item["asset"]["id"],
                    "name": item["asset"]["names"]["full"],
                    "quality": item["asset"]["quality"],
                    "rarity": item["asset"]["rarity"],
                    "float": item["asset"]["float"],
                    "pattern": item["asset"]["pattern"],
                    "stat_trak": item["asset"]["isStatTrak"],
                    "price": item["pricing"]["computed"],
                    "discount": item["pricing"]["discount"],
                    "collection": item["asset"]["collection"]["name"]
                }
            except KeyError as e:
                item_id = item.get("id", "unknown")
                print(f"ERROR ITEM {item_id}: missing key {e}")
                continue

def save_clear_data(data):
    with open(CLEAR_PATH,"w",encoding="utf-8") as file:
        for item in data:
            file.write(
                json.dumps(item,ensure_ascii=False) + "\n"
            )