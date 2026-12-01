import errno
import os
import sys

try:
  import xattr as _xattr_mod
except ImportError:
  _xattr_mod = None

_cached_attributes: dict[tuple, bytes | None] = {}


def _getxattr(path: str, attr_name: str) -> bytes:
  if sys.platform != "darwin" and hasattr(os, "getxattr"):
    return os.getxattr(path, attr_name)
  if _xattr_mod is not None:
    return _xattr_mod.getxattr(path, attr_name)
  raise OSError(errno.ENOTSUP, "xattr not supported")


def _setxattr(path: str, attr_name: str, attr_value: bytes) -> None:
  if sys.platform != "darwin" and hasattr(os, "setxattr"):
    os.setxattr(path, attr_name, attr_value)
    return
  if _xattr_mod is not None:
    _xattr_mod.setxattr(path, attr_name, attr_value)
    return
  raise OSError(errno.ENOTSUP, "xattr not supported")


def getxattr(path: str, attr_name: str) -> bytes | None:
  key = (path, attr_name)
  if key not in _cached_attributes:
    try:
      response = _getxattr(path, attr_name)
    except OSError as e:
      # ENODATA (Linux) or ENOATTR (macOS) means attribute hasn't been set
      if e.errno == errno.ENODATA or (hasattr(errno, 'ENOATTR') and e.errno == errno.ENOATTR):
        response = None
      else:
        raise
    _cached_attributes[key] = response
  return _cached_attributes[key]


def setxattr(path: str, attr_name: str, attr_value: bytes) -> None:
  _cached_attributes.pop((path, attr_name), None)
  _setxattr(path, attr_name, attr_value)
