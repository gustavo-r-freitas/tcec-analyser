import json
import os
import re

ALIAS_FILE = "data/metadata/aliases.json"


def load_aliases():

    if not os.path.exists(ALIAS_FILE):
        return {}

    with open(ALIAS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_query(query):

    query = query.lower()

    query = re.sub(r"\b(vs|v|x)\b", " ", query)

    query = query.replace("/", " ")
    query = query.replace("-", " ")

    query = " ".join(query.split())

    return query


def resolve_query(query):

    aliases = load_aliases()

    normalized = normalize_query(query)

    return aliases.get(normalized, normalized)