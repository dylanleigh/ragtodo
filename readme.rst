=======
RAGtodo
=======

The todo.txt compatible sequel to Rastodo.

.. note::

   This software is used by the author as a todo-dashboard, but is still in an
   early stage and incomplete.

   Most configuration preferences are silently ignored (e.g. colour scheme) as
   they haven't been coded yet.

RAGtodo parses a todo.txt or todo.list file and displays a sorted, filtered
and optionally colour-highlighted task list on standard output.

Like the original Rastodo, this is a single file script with no dependencies
outside the Python standard library, so you can save it with your todo file
and run it on anything that has a Python interpreter, even embedded devices
using MicroPython or CircuitPython.

Unlike the original, it now supports configuration in a separate file, and
uses a defacto standard todo file format (todo.txt, extended with my todo.list
format).

RAGtodo is named for the default traffic-light colour scheme it uses to
highlight items by urgency - overdue items are Red, items due soon are
Amber,Yellow, and future items are Green. It's also a bit rough and dirty.

Features (not all implemented yet):

   - Sort rank algorithm that takes priority, start and due dates into account
   - Configurable sort and filtering with any tags/attributes
   - Boolean-combinable filters (e.g. "due<tomorrow or Priority>D")
   - Support for threshold date and hide tags
   - Can change "today" to show todos as of tomorrow or yesterday (etc) (TODO)
   - Print multiple columns with per-column filters (TODO)
   - Customizable Colour Scheme (TODO) defaulting to Red/Yellow/Green

.. contents::

Licence
=======

3-clause BSD style licence (see LICENCE file for details).

Installation and Setup
======================

Python 3.10+ is required (for the Rust-like match statement support).
Improved command argument suggestions are available on Python versions 3.14+.

RAGtodo is single python script file with no dependencies outside the standard
library, so just download it to anywhere you want (e.g.  ``~/bin/``) and run with
python. It has a shebang to run with ``/usr/bin/python3`` so simply executing
it directly should work on most Linux distributions.

There is a Makefile included in the repository but that is not used for any
build or installation tasks (it's just a list of shortcuts for running
examples and making HTML versions of this document or the todo_list.rst
manual).

As only the standard library is used it shouldn't be necessary to set up a
venv either.

Configuration File
==================

By default this is ``~/config/.ragtodorc``. You can save a default config
there so you can edit it as you wish::

   python3 ragtodo.py --writedefaultconfig ~/.config/ragtodorc

.. note::

   This software is used by the author as a todo-dashboard,
   but is still in an early stage and incomplete.

   Most configuration preferences are silently ignored (e.g. colour scheme) as
   they haven't been coded yet.

Todo File
=========

Defaults to ``~/todo.list``, ``~/todo.txt`` or ``~/todo`` but can be set to
another in the configuration or with the ``-t <file>`` option.

The file can be in the `original todo.txt format
<https://github.com/todotxt/todo.txt>`__ or extended with comments and
option-lines. See the `todo_list.rst <./todo_list.rst>`__ file in this
repository for details on the extended format.

Attributes, Sort and Filter
===========================

Many options of RAGtodo (including sort keys, filter expressions, and
output strings) use what are called collectively "Attributes" of todo
items.

Special Attributes
------------------

Most of these enapsulate basic features of the todo.txt format, such
as creation date of a task and wether or not a task is completed.

Special attributes always have a first letter capital, to
differentiate them from tags which are lowercase.

   - Creation (date)
   - Completion (date - if present, creation date must also be present)
   - Done (boolean for the 'x' used to mark tasks as done. Note that
     this is independent of completion date, one of the quirks of todo.txt format)
   - Priority (the A-Z priority, converted to an integer 1-26)
   - Rank (default sort rank - see below)
   - Contexts (list of item contexts) or Context (for matching one)
   - Projects (list of item projects) or Project (for matching one)
   - Line (file line number starting from 1; this is the only attribute which
     will affect option and comment lines too)

Sort Rank
~~~~~~~~~

The default sort rank is based mostly on priority, partly on how far
along it is between the start and due date, with a 5 point bump for
items which are due today and an 8 point bump for overdue items.

An alternative sort key can be given with the ``-s`` or ``--sort options``, e.g.::

   ./ragtodo.py --sort Priority     # Sort by Priority
   ./ragtodo.py --sort due          # Sort by Due date
   ./ragtodo.py --sort Priority,Rank,due

The last one will sort first by the A-Z priority, then use the Rank algorithm,
then due date tag.

Currently Rank algorithm is hardcoded, but all the elements (such as
the (today/overdue bonuses) are intended to be configurable in a
future version.

Filters
~~~~~~~

Filters may be specified on the commandline with "``-i <expression>``" and "``-e
<expression>``" or more explicitly ``--include`` and ``exclude`` for
include-only and exclude filters.

Filter expressions currently only support single conditions (there is stub
support for creating a full boolean tree e.g. 'a and (b or c)' but not yet
implemented). Creative use of both ``-i`` and ``-e`` at once can be used to
combine two conditions for now.

Single condition or "leaf" filter expressions have three parts: an attribute,
operation and value. The operation is one of the following:

    - = for equal to value
    - ! for not equal to value.
    - < for less than
    - > for greater than

Less than or greater than are useful with date tags like ``due:`` and ``t:``.

For example::

    # shows all items with Context of @PC
    ragtodo.py -i 'Context=@PC'

    # excludes all items without Context of @PC - so effectively the same as above
    ragtodo.py -e 'Context=!PC'

    # shows all items with due date before 2025-11-29
    ragtodo.py -i 'due<2025-11-29'

Filters to match a context or project have a couple of special rules:

     - They must use the singular forms of the attribute ('Context' or 'Project')
     - The operation must be = or !
     - The value must include the '@' or '+' at the start of the
       Context/Project name.

Common tags used by RAGtodo
---------------------------

These are all lowercase attributes.

 - ``due:`` due date
 - ``t:`` threshold date (aka ``thr:`` or ``start:``)
 - ``rec:`` recurring pattern (aka ``r:``)
 - ``hide:`` a boolean (aka ``h:``)
 - ``id:`` human-readable id (can used in place of line number to specify an item)
 - ``pri:`` alternative way to specify task priority

Subcommands
===========

Most subcommands have shorter aliases.

List (ls)
---------

Lists todo items (default if no subcommand specified). Arguments::

  --nocolour            Disable ANSI colours (automatic if output is not a tty)
  -a, --all             Include all entries (even hidden and completed)
  -i INCLUDE, --include INCLUDE
                        List of filters to display/modify
  -e EXCLUDE, --exclude EXCLUDE
                        List of filters to exclude from display/modification
  -s SORTKEYS, --sortkeys SORTKEYS
                        Comma-separated list of sorting keys

Write Default Configuration
---------------------------

With the ``--writedefaultconfig`` option, a default configuration file will be
written (use -c to give a name)

.. warning:: This will overwrite any existing config file!


TODO Subcommands
----------------

Not implemented yet:

    - Columns (col)
    - Do
    - Postpone (defer)
    - Add
    - Remove (rm)
    - Modify (mod)
