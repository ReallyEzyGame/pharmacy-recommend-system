import os
import sys
from elasticsearch import Elasticsearch

es_url = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
es = Elasticsearch(es_url)