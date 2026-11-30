"""
FileWatcher

@ Author: Antonio Bevilacqua
@ Email: abevilacqua@meetecho.com
@ Created at: 2025-11-19 15:56:51

Watch a location on the filesystem, and fire desired events.

This is a source node, it however does not set a source function. Internally,
the node creates event handlers for the desired events to watch, and those
handlers write directly on the node inbound queue.
"""

import pathlib
import queue
import typing

from watchdog.events import FileSystemEvent
from watchdog.events import PatternMatchingEventHandler
from watchdog.observers import Observer

from juturna.components import Node
from juturna.components import Message

from juturna.payloads import ObjectPayload


class FileWatcher(Node[ObjectPayload, ObjectPayload]):
    """Node implementation class"""

    def __init__(
        self,
        location: str,
        pattern: str,
        recursive: bool,
        ignore_directories: bool,
        ignore_updates: bool,
        ignore_deletions: bool,
        **kwargs,
    ):
        """
        Parameters
        ----------
        location : str
            Target location on the filesystem.
        pattern : str
            Glob-style pattern to apply when watching the target.
        recursive : bool
            If true, also watch subdirectories.
        ignore_directories : bool
            Do not watch for new directories.
        ignore_updates : bool
            Do not fire for updated files.
        ignore_deletions : bool
            Do not fire for deleted files
        kwargs : dict
            Supernode arguments.

        """
        super().__init__(**kwargs)

        # watchdog drops subfolder events under a relative root
        self._location = str(pathlib.Path(location).resolve())
        self._handler = _Handler(
            self.name,
            self._queue,
            self.logger,
            pattern=pattern,
            ignore_directories=ignore_directories,
            ignore_updates=ignore_updates,
            ignore_deletions=ignore_deletions,
        )

        self._recursive = recursive
        self._observer: Observer | None = None

    def configure(self):
        """Configure the node"""
        ...

    def warmup(self):
        """Warmup the node"""
        ...

    def set_on_config(self, prop: str, value: typing.Any):
        """Hot-swap node properties"""
        ...

    def start(self):
        """Start the node"""
        # after custom start code, invoke base node start
        super().start()

        # a watchdog Observer is a thread: it can only be started once
        self._observer = Observer()
        self._observer.schedule(
            self._handler, self._location, recursive=self._recursive
        )
        self._observer.start()

    def stop(self):
        """Stop the node"""
        # after custom stop code, invoke base node stop
        super().stop()

        if self._observer:
            self._observer.stop()
            self._observer.join()
            self._observer = None

    def destroy(self):
        """Destroy the node"""
        ...

    def update(self, message: Message[ObjectPayload], **kwargs):
        """Receive data from upstream, transmit data downstream"""
        self.transmit(message)


class _Handler(PatternMatchingEventHandler):
    """File watcher for pattern matching"""

    def __init__(  # noqa
        self,
        creator: str,
        q: queue.Queue,
        logger,
        pattern: str,
        ignore_directories: bool,
        ignore_updates: bool,
        ignore_deletions: bool,
    ):
        super().__init__(
            patterns=[pattern], ignore_directories=ignore_directories
        )
        self._creator = creator
        self._q = q
        self._logger = logger

        self._ignore_updates = ignore_updates
        self._ignore_deletions = ignore_deletions

        self._events = 0

    def on_created(self, event: FileSystemEvent):
        """Catch creation events"""
        self._q.put(self._new_message(event))

        self._events += 1

    def on_deleted(self, event: FileSystemEvent):
        """Catch deletion events"""
        if not self._ignore_deletions:
            self._q.put(self._new_message(event))

            self._events += 1

    def on_modified(self, event: FileSystemEvent):
        """Catch update events"""
        if not self._ignore_updates:
            self._q.put(self._new_message(event))

            self._events += 1

    def _new_message(self, event: FileSystemEvent) -> Message[ObjectPayload]:
        evt = dict(event.__dict__)
        evt['src_path'] = str(pathlib.Path(evt['src_path']).resolve())

        return Message(
            creator=self._creator,
            version=self._events,
            payload=ObjectPayload.from_dict(evt),
        )
