"""Narrow reader for the pinned Thermal replay_features Parquet, not general Parquet."""
import ctypes as C
import ctypes.util
import struct
from thrift.Thrift import TType
from thrift.protocol.TCompactProtocol import TCompactProtocol
from thrift.transport.TTransport import TMemoryBuffer


def thrift_struct(data):
    transport=TMemoryBuffer(data)
    p=TCompactProtocol(transport)
    def read(t):
        if t==TType.STRUCT:
            d={};p.readStructBegin()
            while True:
                _,typ,i=p.readFieldBegin()
                if typ==TType.STOP:break
                d[i]=read(typ);p.readFieldEnd()
            p.readStructEnd();return d
        if t==TType.LIST:
            typ,n=p.readListBegin();a=[read(typ) for _ in range(n)];p.readListEnd();return a
        if t==TType.STRING:return p.readBinary()
        return {TType.BOOL:p.readBool,TType.BYTE:p.readByte,TType.I16:p.readI16,TType.I32:p.readI32,TType.I64:p.readI64,TType.DOUBLE:p.readDouble}[t]()
    return read(TType.STRUCT),transport.cstringio_buf.tell()


def decompress(data, size):
    if not 0 <= size <= 10_000_000: raise ValueError('Page size')
    lib=C.CDLL(ctypes.util.find_library('snappy') or 'libsnappy.so.1')
    f=lib.snappy_uncompress
    f.argtypes=[C.c_char_p,C.c_size_t,C.c_void_p,C.POINTER(C.c_size_t)]
    f.restype=C.c_int
    out=C.create_string_buffer(size);n=C.c_size_t(size)
    if f(data,len(data),out,C.byref(n)) or n.value!=size:raise ValueError('Snappy failure')
    return out.raw


def hybrid(data,width,count):
    if not 0<=width<=32 or count<0:raise ValueError('Invalid encoding')
    out=[];p=0
    while len(out)<count:
        h=0;shift=0
        while True:
            v=data[p];p+=1;h|=(v&127)<<shift;shift+=7
            if not v&128:break
            if shift>35:raise ValueError('Varint')
        if h==0:raise ValueError('Empty run')
        if h&1:
            n=(h>>1)*8;length=n*width//8
            if n>count-len(out)+7 or p+length>len(data):raise ValueError('Packed length')
            val=int.from_bytes(data[p:p+length],'little');p+=length
            out.extend((val>>(i*width))&((1<<width)-1) for i in range(n))
        else:
            n=h>>1;length=(width+7)//8
            if n>count-len(out) or p+length>len(data):raise ValueError('RLE length')
            v=int.from_bytes(data[p:p+length],'little');p+=length;out.extend([v]*n)
    if p!=len(data):raise ValueError('Trailing encoded data')
    return out[:count]


def dictionary(raw,typ,n):
    if typ in (2,5):
        if len(raw)!=n*8:raise ValueError('Dictionary size')
        return [a[0] for a in struct.iter_unpack('<q' if typ==2 else '<d',raw)]
    if typ!=6:raise ValueError('Unsupported type')
    p=0;values=[]
    for _ in range(n):
        k=struct.unpack_from('<I',raw,p)[0];p+=4
        if p+k>len(raw):raise ValueError('String size')
        values.append(raw[p:p+k].decode());p+=k
    if p!=len(raw):raise ValueError('Dictionary remainder')
    return values


def read_columns(data,columns):
    if data[:4]!=b'PAR1' or data[-4:]!=b'PAR1':raise ValueError('Parquet magic')
    n=struct.unpack('<I',data[-8:-4])[0];end=len(data)-8-n
    meta,used=thrift_struct(data[end:-8])
    if used!=n or len(meta[4])!=1 or meta[3]!=54394:raise ValueError('Unexpected row groups')
    result={}
    for c in meta[4][0][1]:
        md=c[3];name=md[3][0].decode()
        if name not in columns:continue
        if md[4]!=1 or md[5]!=meta[3]:raise ValueError('Codec/count')
        p=md[11];stop=p+md[7];values=[];d=None
        if not 4<=p<stop<=end:raise ValueError('Chunk bounds')
        while p<stop:
            h,used=thrift_struct(data[p:stop]);p+=used
            size=h[3]
            if size<0 or p+size>stop:raise ValueError('Page bounds')
            raw=decompress(data[p:p+size],h[2]);p+=size
            if h[1]==2 and d is None:
                if h[7][2]!=0:raise ValueError('Dictionary encoding')
                d=dictionary(raw,md[1],h[7][1]);continue
            if h[1]!=0 or d is None or h[5][2]!=8 or h[5][3]!=3:raise ValueError('Unsupported page')
            count=h[5][1];k=struct.unpack_from('<I',raw)[0]
            defs=hybrid(raw[4:4+k],1,count)
            idx=hybrid(raw[5+k:],raw[4+k],sum(defs)) if sum(defs) else []
            it=iter(idx);values.extend(d[next(it)] if v else None for v in defs)
        if p!=stop or len(values)!=meta[3]:raise ValueError('Column count')
        result[name]=values
    if set(result)!=set(columns):raise ValueError('Missing columns')
    return result
