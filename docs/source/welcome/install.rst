.. _install:

Install
=======

juturna-nodes requires Python 3.12 or newer, and installs the Juturna core
library as a dependency. We assume you are working in a virtual environment:

.. code-block:: console

    $ python3 -m venv .venv
    $ source .venv/bin/activate
    (.venv) $ pip install juturna-nodes

You can also fetch the source code from the
`GitHub repository <https://github.com/meetecho/juturna_nodes>`_ and install it
manually:

.. code-block:: console

    (.venv) $ git clone https://github.com/meetecho/juturna_nodes
    (.venv) $ pip install ./juturna_nodes

These commands install the node code but none of the node dependencies: add
the extra of each node you use, as described below.

Extras
------

The base installation includes the node code and the Juturna core, but none of
the node dependencies. Every node has its own optional extra, named after the
node folder with dashes, so a node is always installed the same way. The extra
of a node that needs nothing beyond the core installs no package:

.. list-table::
    :header-rows: 1

    * - Extra
      - Dependencies
      - Node
    * - ``audio-file``
      - ``av``
      - :ref:`AudioFile <node-audio-file>`
    * - ``audio-rtp``
      - ``av``
      - :ref:`AudioRtp <node-audio-rtp>`
    * - ``video-rtp``
      - ``av``
      - :ref:`VideoRtp <node-video-rtp>`
    * - ``video-capture``
      - ``av``
      - :ref:`VideoCapture <node-video-capture>`
    * - ``mic-source``
      - ``sounddevice``
      - :ref:`MicSource <node-mic-source>`
    * - ``speaker-sink``
      - ``sounddevice``
      - :ref:`SpeakerSink <node-speaker-sink>`
    * - ``transcriber-sherpa``
      - ``sherpa-onnx``, ``requests``
      - :ref:`TranscriberSherpa <node-transcriber-sherpa>`
    * - ``synthesizer-sherpa``
      - ``sherpa-onnx``, ``requests``
      - :ref:`SynthesizerSherpa <node-synthesizer-sherpa>`
    * - ``transcriber-whisper``
      - ``faster-whisper``
      - :ref:`TranscriberWhisper <node-transcriber-whisper>`
    * - ``vad-silero``
      - ``silero-vad``
      - :ref:`VadSilero <node-vad-silero>`
    * - ``detector-yolo``
      - ``ultralytics``
      - :ref:`DetectorYolo <node-detector-yolo>`
    * - ``detector-yolox``
      - ``onnxruntime``, ``requests``
      - :ref:`DetectorYolox <node-detector-yolox>`
    * - ``warp``
      - ``juturna[warp]``
      - :ref:`Warp <node-warp>`
    * - ``file-watcher``
      - ``watchdog``
      - :ref:`FileWatcher <node-file-watcher>`
    * - ``json-http``
      - --
      - :ref:`JsonHTTP <node-json-http>`
    * - ``json-websocket``
      - ``websockets``
      - :ref:`JsonWebsocket <node-json-websocket>`
    * - ``browser-input``
      - --
      - :ref:`BrowserInput <node-browser-input>`
    * - ``transcriber-kroko``
      - ``websockets``
      - :ref:`TranscriberKroko <node-transcriber-kroko>`
    * - ``prompter-ollama``
      - ``requests``
      - :ref:`PrompterOllama <node-prompter-ollama>`
    * - ``detection-events``
      - --
      - :ref:`DetectionEvents <node-detection-events>`
    * - ``passthrough-identity``
      - --
      - :ref:`PassthroughIdentity <node-passthrough-identity>`
    * - ``notifier-http``
      - ``requests``
      - :ref:`NotifierHTTP <node-notifier-http>`
    * - ``notifier-mongo``
      - ``pymongo``
      - :ref:`NotifierMongo <node-notifier-mongo>`
    * - ``notifier-udp``
      - --
      - :ref:`NotifierUDP <node-notifier-udp>`
    * - ``notifier-console``
      - --
      - :ref:`NotifierConsole <node-notifier-console>`
    * - ``audio-writer``
      - --
      - :ref:`AudioWriter <node-audio-writer>`
    * - ``browser-output``
      - --
      - :ref:`BrowserOutput <node-browser-output>`

Three groups install several extras at once:

- ``audio``: ``audio-file``, ``audio-rtp``, ``mic-source``, ``speaker-sink``,
  ``transcriber-sherpa``, ``synthesizer-sherpa``, ``transcriber-whisper``,
  ``transcriber-kroko``, ``vad-silero`` and ``audio-writer``
- ``video``: ``video-rtp``, ``video-capture``, ``detector-yolo``,
  ``detector-yolox`` and ``detection-events``
- ``all``: ``audio``, ``video``, ``warp`` and the extras of every other node

.. code-block:: console

    (.venv) $ pip install "juturna-nodes[audio-rtp,transcriber-whisper]"
    (.venv) $ pip install "juturna-nodes[all]"

Nodes are imported lazily, so a node with missing dependencies only fails when
it is used, without affecting the others.

The machine learning nodes can use a GPU, when available, through the
``device`` argument.

Development extras
------------------

A number of extra groups are available to manage the development dependencies:

- ``doc``: Sphinx and its extensions, to build this documentation
- ``dev``: pre-commit hooks, bandit and commit message validation
- ``lint``: ruff
- ``test``: pytest and coverage
- ``dev_full``: all of the above

To build the documentation:

.. code-block:: console

    (.venv) $ pip install -e ".[all,doc]"
    (.venv) $ make -C docs html
