query_cache = {}

def get_cached_response(query):

    return query_cache.get(query)

def save_to_cache(query, response):

    query_cache[query] = response