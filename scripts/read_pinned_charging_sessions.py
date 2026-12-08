"""Read ONLY the SHA-pinned Charging session feature table, not generic Parquet."""
import ctypes
import hashlib
import pandas as pd
from read_pinned_charging_grid import _thrift, _read_column, TType, TCompactProtocol, TTransport

PIN = 'a1539e118fee07027ac44a1f795f551d0a1d7bac561fceb981038c735a83b86a'
ROWS = 441072
COLUMNS = ('row_id','start','end','technical_code','target30','duration_s','end_cause','is_other_fault','Charging Post ID','Location Information','District Name','log_completed_7d','technical_rate_7d','target30_rate_7d','log_completed_30d','technical_rate_30d','target30_rate_30d','has_history','previous_session_technical','hours_since_previous_end','history_max_end_ns','hour_sin','hour_cos','weekday_sin','weekday_cos','month_sin','month_cos','label_available','role')
TIMES = ('start','end','label_available')


def decode_pinned_sessions(raw):
    if not isinstance(raw,bytes) or len(raw)!=26634453 or hashlib.sha256(raw).hexdigest()!=PIN:
        raise ValueError('unapproved original Charging session-feature SHA-256')
    if raw[:4]!=b'PAR1' or raw[-4:]!=b'PAR1':
        raise ValueError('invalid session table framing')
    size=int.from_bytes(raw[-8:-4],'little')
    if not 0<size<100000:
        raise ValueError('invalid session table footer')
    footer=_thrift(TCompactProtocol.TCompactProtocol(TTransport.TMemoryBuffer(raw[-8-size:-8])),TType.STRUCT)
    if footer[3]!=ROWS or len(footer[4])!=1:
        raise ValueError('session row-group inventory mismatch')
    meta=[c[3] for c in footer[4][0][1]]
    if tuple(c[3][0].decode() for c in meta)!=COLUMNS:
        raise ValueError('session schema mismatch')
    lib=ctypes.CDLL('libsnappy.so.1')
    lib.snappy_uncompressed_length.argtypes=(ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p)
    lib.snappy_uncompress.argtypes=(ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p)
    frame=pd.DataFrame(dict(_read_column(raw,c,lib,ROWS) for c in meta))
    for col in TIMES: frame[col]=pd.to_datetime(frame[col],unit='ns')
    if frame.isna().any().any() or len(frame)!=ROWS or frame.row_id.nunique()!=ROWS or frame['Charging Post ID'].nunique()!=92 or not frame.start.is_monotonic_increasing or (frame.history_max_end_ns>=frame.start.astype('int64')).any() or (frame.role=='test').sum()!=155841:
        raise ValueError('session feature inventory/clock mismatch')
    return frame
