import asyncio
from celery.signals import worker_process_init, worker_process_shutdown

_loop: asyncio.AbstractEventLoop | None = None


@worker_process_init.connect
def _start_loop(**kwargs):
    # Runs once in every worker process. The loop is created here and never closed
    # while the worker lives, so a global async client stays valid across tasks.
    global _loop
    _loop = asyncio.new_event_loop()
    asyncio.set_event_loop(_loop)


@worker_process_shutdown.connect
def _stop_loop(**kwargs):
    if _loop is not None and not _loop.is_closed():
        _loop.close()


def run_async(coro):
    """Run a coroutine to completion on this worker's persistent event loop."""
    if _loop is None:
        raise RuntimeError("Event loop not initialised for this worker process")
    return _loop.run_until_complete(coro)