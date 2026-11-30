.. _node-notifier-console:

``NotifierConsole``
===================

:bdg-primary:`sink` :bdg-secondary-line:`extra: notifier-console`

Print every received message on the standard output, one line per message.
A transcript is printed as text, any other ``ObjectPayload`` as compact JSON,
any other payload as its type name.

:Node type: ``NotifierConsole``
:Input: any payload
:Output: --
:Extra: ``notifier-console``

.. code-block:: console

    $ pip install "juturna-nodes[notifier-console]"

Configuration
-------------

The node takes no arguments.

Pipeline usage
--------------

.. code-block:: json

    {
      "name": "console",
      "type": "NotifierConsole",
      "configuration": {}
    }

Reference
---------

.. autoclass:: juturna.nodes._notifier_console.notifier_console.NotifierConsole
    :no-index:
