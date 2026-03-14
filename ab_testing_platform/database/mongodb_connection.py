import os
from typing import Optional

import pandas as pd
from pymongo import MongoClient
from pymongo.database import Database


def get_mongo_client(mongo_uri: Optional[str] = None) -> MongoClient:
    uri = mongo_uri or os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    return MongoClient(uri)


def get_database(db_name: Optional[str] = None, mongo_uri: Optional[str] = None) -> Database:
    database_name = db_name or os.getenv("MONGODB_DB", "ab_testing_platform")
    client = get_mongo_client(mongo_uri=mongo_uri)
    return client[database_name]


def load_dataframe_to_mongodb(
    collection_name: str,
    dataframe: pd.DataFrame,
    clear_existing: bool = True,
    db_name: Optional[str] = None,
    mongo_uri: Optional[str] = None,
) -> int:
    db = get_database(db_name=db_name, mongo_uri=mongo_uri)
    collection = db[collection_name]

    if clear_existing:
        collection.delete_many({})

    records = dataframe.to_dict(orient="records")
    if not records:
        return 0

    result = collection.insert_many(records)
    return len(result.inserted_ids)


def load_csv_to_mongodb(
    csv_path: str,
    collection_name: str,
    clear_existing: bool = True,
    db_name: Optional[str] = None,
    mongo_uri: Optional[str] = None,
) -> int:
    dataframe = pd.read_csv(csv_path)
    return load_dataframe_to_mongodb(
        collection_name=collection_name,
        dataframe=dataframe,
        clear_existing=clear_existing,
        db_name=db_name,
        mongo_uri=mongo_uri,
    )
