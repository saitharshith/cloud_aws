from datetime import datetime

def calculate_latency(request_timestamp_str, completion_timestamp_str):
    """
    Calculates the latency in seconds between two ISO 8601 formatted timestamp strings.

    Args:
        request_timestamp_str (str): The starting timestamp in ISO format.
        completion_timestamp_str (str): The ending timestamp in ISO format.

    Returns:
        float: The total latency in seconds.
    """
    start_time = datetime.fromisoformat(request_timestamp_str)
    end_time = datetime.fromisoformat(completion_timestamp_str)
    time_difference = end_time - start_time
    return time_difference.total_seconds()

# --- Example Usage ---
request_ts = "2025-10-25T08:52:16.688361"
completion_ts = "2025-10-25T08:52:13.417381"
latency = calculate_latency(request_ts, completion_ts)
print(f"The end-to-end workflow latency is: {latency:.4f} seconds")