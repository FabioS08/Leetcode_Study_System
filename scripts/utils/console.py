import sys


def configure_stdout() -> None:

    '''
    Switch stdout to UTF-8, so titles and emoji print on any Windows console.
    '''
    
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]


def write_utf8(text: str) -> None:
    
    '''
    Write text to stdout as raw UTF-8 bytes, followed by a newline.
    Bypasses the console encoding and newline translation, so the output is the same on every platform.

    Parameters
    ----------
     text:str
      The text to write.
    '''
    
    sys.stdout.buffer.write(text.encode("utf-8") + b"\n")