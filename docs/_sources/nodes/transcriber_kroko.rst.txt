.. _node-transcriber-kroko:

``TranscriberKroko``
====================

:bdg-primary:`processing` :bdg-secondary-line:`extra: transcriber-kroko`

Transcribe audio packets with a kroko-onnx server, reached over a websocket.

.. warning::

    This node is experimental. Its arguments and its output format may change
    in any release, without a major version bump.

:Node type: ``TranscriberKroko``
:Input: ``AudioPayload``
:Output: ``ObjectPayload``
:Extra: ``transcriber-kroko``

.. code-block:: console

    $ pip install "juturna-nodes[transcriber-kroko]"

Configuration
-------------

Default node arguments, as defined in the node ``config.toml`` file. Any of
them can be overridden in the node ``configuration`` of a pipeline.

.. literalinclude:: ../../../src/juturna/nodes/_transcriber_kroko/config.toml
    :language: toml

Pipeline usage
--------------

.. code-block:: json

    {
      "name": "transcriber_kroko",
      "type": "TranscriberKroko",
      "configuration": {}
    }

Reference
---------

.. autoclass:: juturna.nodes._transcriber_kroko.transcriber_kroko.TranscriberKroko
    :no-index:
