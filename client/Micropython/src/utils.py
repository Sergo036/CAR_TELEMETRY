import time

def get_time():
    local_time = time.localtime()

    formatted = "{:04d}{:02d}{:02d}{:02d}{:02d}{:02d}".format(
        local_time[0], local_time[1], local_time[2],
        local_time[3], local_time[4], local_time[5]
    )
    return formatted

