from samplepyrst._core import hello_from_bin, solve

__all__ = ["hello", "hello_from_bin", "solve"]


def hello() -> str:
    return hello_from_bin()
