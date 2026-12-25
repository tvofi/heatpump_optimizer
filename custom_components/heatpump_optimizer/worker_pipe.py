"""The solve worker's pipe, seen from the parent: a job sent whole and a reply read whole, each under a deadline.

A worker that is alive but not reading, or that stops mid-reply, never raises.
An unbounded pipe call would then hold the solve lock until a restart.
"""
from __future__ import annotations

import os
import pickle
import selectors
import signal
import subprocess
import threading
import time
from os import write as _write_fd  # a pipe descriptor, no actuator: P11 joins an untyped ``.write`` by name
from types import SimpleNamespace
from typing import IO, Any

# How long a job may take to send, and the reply frame to arrive once its
# first byte has. Both sides serialise the whole message before writing it, so
# it then flows at pipe speed (a 50 MB reply round-trips in about half a
# second); this only bounds a side stopped mid-frame (SIGSTOP, a stalled host).
# Module global, read at call time, so a test can shorten it.
REPLY_FRAME_TIMEOUT_S = 60.0
# The most the reply frame may carry, counted on what the unpickler asks for.
# The bytes come from the worker, so a frame's declared lengths are bounded
# before they are allocated. Module global, read at call time, so a test can
# shorten it.
REPLY_FRAME_MAX_BYTES = 256 * 1024 * 1024


class ProcessWorkerUnavailable(RuntimeError):
    """The process route could not carry the job: spawn, transport or unpickle.

    Distinct from an error the job itself raised, which comes back as
    ``("err", ...)`` and belongs to the caller. Only this one may degrade to
    an in-process solve (#511).
    """


class ProcessWorkerTimeout(ProcessWorkerUnavailable):
    """The worker took the job and gave no reply within the deadline.

    Not a transport fault that an in-process solve would route around: the
    same job would occupy an executor thread just as long. The worker has
    been reaped; the caller keeps the last plan and the next cycle spawns a
    fresh worker.
    """


class SolveDeadline(ProcessWorkerTimeout):
    """The worker ran the job for the whole deadline: the job was too much for this machine.

    A stalled send or a stalled reply frame is a :class:`ProcessWorkerTimeout`
    and not this: neither says anything about how long the job takes.
    """


def reap_killed(worker: subprocess.Popen[bytes], wait_s: float) -> None:
    """Kill a worker whose stream is in an unknown state, and reap it, at most ``wait_s`` long.

    Its caller holds the solve lock: a child the kill does not end at once (one stuck in the kernel on I/O)
    must not hold every peer's solve behind an unbounded wait (D1-s3-04). Never raises, so the cause the
    caller raises is not masked.
    """
    try:
        worker.kill()
        worker.wait(timeout=wait_s)
    except Exception:  # noqa: BLE001 - must not mask the caller's cause
        pass


#: How long a worker whose pipe broke may take to end by itself, seconds: it is ending already, and its code says why.
_ENDING_S = 1.0


def broken(
    worker: subprocess.Popen[bytes] | None, error: Exception, cancelled: threading.Event | None, wait_s: float,
) -> ProcessWorkerUnavailable:
    """What ``error`` on the pipe of ``worker`` (None: it never started) means to the job, the worker reaped.

    One the operating system killed (SIGKILL, and no cancel of ours) most likely took too much memory. The same
    solve inside Home Assistant would take as much, so it ends as a timeout does: no rerun, the last plan stays.
    """
    if worker is None:
        return ProcessWorkerUnavailable(f"process worker cannot start: {error}")
    try:
        code: int | None = worker.wait(timeout=0.0 if isinstance(error, ValueError) else _ENDING_S)  # a refused frame: it runs on
    except subprocess.TimeoutExpired:
        code = None
    reap_killed(worker, wait_s)  # a no-op on a child already reaped
    if code == -signal.SIGKILL and not (cancelled is not None and cancelled.is_set()):
        return ProcessWorkerTimeout("the operating system killed the process worker, most likely for its memory")
    return ProcessWorkerUnavailable(f"process worker exited rc={code}: {error}")


def time_left(answer_by: float, most_s: float) -> float:
    """How long a job may take that must have answered at ``answer_by`` on the monotonic clock, at most ``most_s``.
    Asked once the worker is this job's: what it waited for the worker is gone. None left raises, and nothing is sent."""
    left_s = min(answer_by - time.monotonic(), most_s)
    if left_s <= 0.0:
        raise ProcessWorkerTimeout("the job's time was over before the process worker was free")
    return left_s


def reply_ready(stream: Any, timeout_s: float) -> bool:
    """Whether ``stream`` turns readable within ``timeout_s``.

    A selector, never ``select.select``: that refuses any descriptor at or
    above FD_SETSIZE (1024), and Home Assistant raises its own soft fd limit
    past it, so a worker respawned into a full fd table read as a transport
    fault and every solve fell back in process.
    """
    with selectors.DefaultSelector() as selector:
        selector.register(stream, selectors.EVENT_READ)
        return bool(selector.select(timeout_s))


def send_job(stream: IO[bytes], job: bytes) -> None:
    """Write ``job`` whole within :data:`REPLY_FRAME_TIMEOUT_S`: a worker alive but not reading fills the pipe for good.

    A stream with no descriptor (an in-memory one) is written directly.
    """
    try:
        fd = stream.fileno()
    except (AttributeError, OSError, ValueError):
        stream.write(job)
        stream.flush()
        return
    os.set_blocking(fd, False)
    timeout_s = REPLY_FRAME_TIMEOUT_S
    deadline, left = time.monotonic() + timeout_s, memoryview(job)
    with selectors.DefaultSelector() as selector:
        selector.register(fd, selectors.EVENT_WRITE)
        while left:
            left_s = deadline - time.monotonic()
            if left_s <= 0 or not selector.select(left_s):
                raise ProcessWorkerTimeout(f"process worker took no whole job within {timeout_s:g} s")
            try:
                left = left[_write_fd(fd, left):]
            except BlockingIOError:
                continue


def frame_reader(fd: int, timeout_s: float) -> SimpleNamespace:
    """``pickle.load``'s file over the reply pipe, every read under one deadline.

    Reads the raw descriptor, never the buffered stream, whose held bytes a
    selector cannot see. It has no ``peek``, so the unpickler asks for
    exactly the bytes it consumes and nothing past the frame is taken.
    """
    deadline = time.monotonic() + timeout_s
    left_bytes = REPLY_FRAME_MAX_BYTES

    def read(size: int) -> bytes:
        nonlocal left_bytes
        # Refused on the size asked for, before ``os.read`` allocates it: a
        # frame's declared lengths come from the worker and are not trusted.
        # Not a timeout, so the transport route reaps the worker mid-frame.
        if size > left_bytes:
            raise ValueError(
                f"reply frame exceeds {REPLY_FRAME_MAX_BYTES} bytes"
            )
        left_bytes -= size
        chunks: list[bytes] = []
        while size > 0:
            # Checked here, not left to the wait: a descriptor at end of
            # stream always reads as ready, so the wait alone never expires.
            left_s = deadline - time.monotonic()
            if left_s <= 0 or not reply_ready(fd, left_s):
                raise ProcessWorkerTimeout(
                    f"process worker stopped mid-reply: the frame did not "
                    f"arrive within {timeout_s:g} s"
                )
            chunk = os.read(fd, size)
            if not chunk:
                break  # end of stream: the unpickler reports the short frame
            chunks.append(chunk)
            size -= len(chunk)
        return b"".join(chunks)

    def readline() -> bytes:
        # Only text opcodes ask, and the worker's binary protocol sends none.
        line = b""
        while not line.endswith(b"\n") and (byte := read(1)):
            line += byte
        return line

    return SimpleNamespace(read=read, readline=readline)


def read_reply(stdout: IO[bytes], timeout_s: float) -> Any:
    """The worker's ``(status, payload)``, its wait and its frame each bounded.

    The worker serialises its whole reply before writing it
    (``process_worker._dump``), so a readable pipe means the job is done.
    Waiting for that with a deadline instead of blocking in ``pickle.load``
    matters because a worker alive but silent never raises, and holding
    ``_PROCESS_LOCK`` in that read wedged every later solve, every reload and
    the stop path until a restart. The frame then has its own deadline, so a
    writer stopped mid-reply (SIGSTOP, a stalled host) cannot hold it either.
    A stream with no descriptor (an in-memory one) has nothing to wait on
    and is read directly; the worker's pipe always has one.
    """
    try:
        fd = stdout.fileno()
    except (AttributeError, OSError, ValueError):
        return pickle.load(stdout)
    if not reply_ready(stdout, timeout_s):
        raise SolveDeadline(
            f"process worker gave no reply within {timeout_s:g} s"
        )
    return pickle.load(frame_reader(fd, REPLY_FRAME_TIMEOUT_S))
