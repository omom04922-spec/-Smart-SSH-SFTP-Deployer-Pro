import os
import fnmatch

def format_size(size_bytes):
    """Formats bytes into human-readable string (e.g. KB, MB)."""
    if size_bytes < 1024:
        return f"{size_bytes:.2f} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.2f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.2f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"

def format_time(seconds):
    """Formats seconds into MM:SS or HH:MM:SS format."""
    if seconds is None or seconds < 0:
        return "--:--"
    if seconds == float('inf'):
        return "--:--"
    seconds = int(seconds)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"

def sftp_mkdir_p(sftp, remote_directory):
    """Recursively creates remote directories over SFTP (similar to mkdir -p)."""
    path = remote_directory.replace('\\', '/')
    is_absolute = path.startswith('/')
    raw_parts = [p for p in path.split('/') if p]
    current = '/' if is_absolute else ''
    
    for part in raw_parts:
        if current and not current.endswith('/'):
            current += '/'
        current += part
        try:
            sftp.stat(current)
        except IOError:
            sftp.mkdir(current)

def should_exclude(local_file_path, relative_path, exclude_patterns):
    """Checks if a local file path should be excluded based on exclusion glob patterns."""
    rel_path_norm = relative_path.replace('\\', '/')
    parts = rel_path_norm.split('/')
    
    for pattern in exclude_patterns:
        pattern_norm = pattern.replace('\\', '/')
        if fnmatch.fnmatch(rel_path_norm, pattern_norm) or \
           fnmatch.fnmatch(rel_path_norm, f"*/{pattern_norm}") or \
           fnmatch.fnmatch(rel_path_norm, f"{pattern_norm}/*") or \
           any(fnmatch.fnmatch(part, pattern_norm) for part in parts):
            return True
    return False
