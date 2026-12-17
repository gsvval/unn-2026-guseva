import asyncio
import logging
from typing import Any

from bot.dispatcher import Dispatcher
from bot.messenger import Messenger

RETRY_DELAY = 5

logger = logging.getLogger(__name__)


def get_user_id(update: dict[str, Any]) -> int | None:
    event = update.get("callback_query")

    if not isinstance(event, dict):
        event = update.get("message")

    if not isinstance(event, dict):
        return None

    user = event.get("from")

    if not isinstance(user, dict):
        return None

    user_id = user.get("id")

    if not isinstance(user_id, int):
        return None

    return user_id


class UpdateScheduler:
    def __init__(self, dispatcher: Dispatcher) -> None:
        self._dispatcher = dispatcher
        self._user_tasks: dict[int, asyncio.Task[None]] = {}
        self._tasks: set[asyncio.Task[None]] = set()

    def submit(self, update: dict[str, Any]) -> None:
        user_id = get_user_id(update)

        previous_task = self._user_tasks.get(user_id) if user_id is not None else None

        task = asyncio.create_task(
            self._process_update(update, previous_task),
        )

        self._tasks.add(task)

        if user_id is not None:
            self._user_tasks[user_id] = task

        task.add_done_callback(self._task_done)

    async def _process_update(
        self,
        update: dict[str, Any],
        previous_task: asyncio.Task[None] | None,
    ) -> None:
        if previous_task is not None:
            await previous_task

        try:
            await self._dispatcher.dispatch(update)
        except Exception:
            logger.exception(
                "Failed to process update %s",
                update.get("update_id"),
            )

    def _task_done(self, task: asyncio.Task[None]) -> None:
        self._tasks.discard(task)

        for user_id, user_task in list(self._user_tasks.items()):
            if user_task is task:
                del self._user_tasks[user_id]

    async def wait_all(self) -> None:
        while self._tasks:
            tasks = tuple(self._tasks)

            await asyncio.gather(
                *tasks,
                return_exceptions=True,
            )

            for task in tasks:
                self._task_done(task)


async def poll_once(
    scheduler: UpdateScheduler,
    messenger: Messenger,
    offset: int,
) -> int:
    updates = await messenger.get_updates(
        offset=offset,
        limit=10,
        timeout=30,
        allowed_updates=["message", "callback_query"],
    )

    for update in updates:
        offset = max(offset, update["update_id"] + 1)
        scheduler.submit(update)

    return offset


async def start_long_polling(
    dispatcher: Dispatcher,
    messenger: Messenger,
) -> None:
    offset = 0
    scheduler = UpdateScheduler(dispatcher)

    try:
        while True:
            try:
                offset = await poll_once(
                    scheduler,
                    messenger,
                    offset,
                )
            except Exception:
                logger.exception(
                    "Polling failed, retrying in %s s",
                    RETRY_DELAY,
                )

                await asyncio.sleep(RETRY_DELAY)
    finally:
        await scheduler.wait_all()
