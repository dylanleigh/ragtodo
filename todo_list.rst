======================================================
todo.list - Backwards and Forwards compatible todo.txt
======================================================

Document version 0.1.0, documenting todo.list format version 1.

.. contents::

Definitions
===========

"todo.txt" refers to the "original" todo.txt format as `first described
in a 2006 Lifehacker article by Gina Trapani <https://lifehacker.com/software/top/geek-to-live--readerwritten-todotxt-manager-173018.php>`__
, and since recieved an `"official" github repository and definition
<https://github.com/todotxt/todo.txt>`__

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT",
"SHOULD", "SHOULD NOT", "RECOMMENDED",  "MAY", and "OPTIONAL" in this
document are to be interpreted as described in `RFC 2119 <https://datatracker.ietf.org/doc/html/rfc2119>`_.

Quick Overview for todo.txt Users
=================================

todo.list is the same as `todo.txt <https://github.com/todotxt/todo.txt>`__ with two little changes:

1. Lines can be commented out (with a # as first character)
2. Instead of a todo item, a line may set a key=value *option*
   providing some human-readable information about how the file should be
   interpreted.

   - One option provides a simple format version number::

         todo_format_version = 1

   - Many options resolve clashing or ambiguous tag syntax which
     is interpreted differently by various applications::

         d_tag = depends
         t_tag = threshold_mixed
         h_tag = hide_boolean
         p_tag = parent

   - Some options allow extensions to the basic format, such as
     use of more detailed timestamps::

         iso_times = true, time-zones

   - A short list of standard options and their values are defined, but extentions are encouraged.

Note that **any todo.txt file is also a valid todo.list file** - the
format of todo items with only dates (no times) is completely unchanged.

Similarly, there is no requirement for any software to support every
feature or option, so *any todo.txt compatible software should parse a
todo.list file with no extra features*. Options and comments may be
displayed as unprioritized todo items.

The principle of keeping the file unstructured (each line is one
atomic item) remains.

Introduction
============

Like todo.txt, todo.list is a system for using human-readable,
plain-text files for storing a todo list. It is designed so that the
file format is easy to manipulate and view without using any special
software. Any text editor can be used to open the file, to add, update
and remove items.

Furthermore, generic Unix text-manipulation commands such as 'sort',
'grep', 'head', 'tail' etc can be used to perform basic operations on
the file such as priority-sorting todo items, showing items with a due
date and showing the top 10 items.

However, software explicitly written for the format will make things
easier for the user. The generic file format also makes it easy for a
user to switch to different software more suitable by them, or modify
it to better suit their needs.

Each line is independent
------------------------

The first rule of todo.txt:

   A single line in your todo.txt text file represents a single task.

Is qualified by the first rule of todo.list:

   A single line in your todo.list text file represents a single task or option,
   unless it's commented out or empty.

Both todo.txt and todo.list are unstructured plain text files. The
order of the lines does not matter. Each line represents one thing
(one task or one option).

Why Plain Text?
---------------

Plain text is compatible with everything - including humans.

    - You don't need any special software to understand the file contents.
    - You can easily back up, transfer, synchronise, version control (etc)
      plain text.
    - You can switch to a different application for processing, editing,
      synchronizing (etc) without conversion issues.
    - If you don't have access to your usual computer, as long as you have
      the file you can open it anywhere.

Issues with todo.txt
--------------------

The main problem with todo.txt is that despite the base format being a defacto
standard, there is no widely agreed standard for what many tags mean or how to
interpret them. This is amplified by the popular use of single letter tags
which are extremely ambiguous, e.g.:

 - d: is used by some scripts for "due date" and others for "depends on"
 - p: is used as "parent" to set up hierarchies and "priority" by some scripts
   that delete the built-in priority on completed tasks.

In some cases, the tag name may be relatively well standardized but the
behaviour for handling it varies between software:

 - t: is used by many scripts as "threshold date". However, it is sometimes
   used as a literal date (e.g. "2025-10-26") and sometimes as a value
   relative to the due date (e.g. "tomorrow" or "1d" to show the item the day
   before it is due).
 - hide: seems unambiguously named, but some scripts use it as a boolean (i.e.
   hide:false will show the item) and some scripts will not show items with any
   hide tag regardless of the value.

        - Some scripts interpret hide: as a date, similar to the use of the t: tag.

A related problem is that there is no facility in todo.txt to provide a
version number or feature flags within the file, which would make it easier to
extend the format.

A more niche issue is that todo.txt lacks support for times (only dates). The
"due-at" tag can be used by some scripts for due date-times (e.g.
''"due:2025-10-20 due-at:17:00"'') although this is more complex for the user
to manage. The built-in todo.txt creation and completion dates provide no
support for timestamps at all.

Blank Lines
===========

Any blank lines (containing only whitespace) should be ignored by
software; they do not have to be preserved when rewriting the file.

Comment Lines
=============

Any line that begins with a # (pound/hash) character as the first
*non-whitespace* character is considered a comment. Tab (0x09) and
space (0x20) are whitespace characters for this purpose (as a newline
would start a new line)

Only lines where a # is the *first* non-whitespace character are
comments - i.e. a # sign in the middle of a todo item does NOT mark the
rest of the line as a comment.

Comments should generally be ignored by software and not shown unless
explicitly requested by the user.

Comment lines are NOT considered "attached" to other lines such as
specific todo items - the "comment:" or similar tag should be used on
the item instead.

Sorting and other File-level operations
---------------------------------------

If re-sorting the entire file, software may sort comment lines in any
way they wish (including asking the user to choose from a list of
methods). A recommended default is to sort alphanumerically, ignoring
other characters. This will also mean that any commented out todo
items will be placed with the same priority as other lines, and
commented options will be placed where they would otherwise be as well.

Software processing the file MUST retain comment lines (unless told by
a user to delete them). In particular, software should take care to
NOT delete comments as a side effect of rewriting the file during
updates.

Task Lines
==========

Task lines are the same as in todo.txt, readers familiar with it can skip to
`Option Lines`.

TODO @@@@@

Threshold Dates
---------------

TODO see topydo docs have a good description

Recurring Tasks
---------------

TODO see topydo docs have a good description

Recurring tasks with Threshold Dates
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

TODO@@@@

Recurring tasks with times
~~~~~~~~~~~~~~~~~~~~~~~~~~

TODO@@@@

Task Dependencies
-----------------

Option Lines
============

Option lines are of the key=value form::

   key_name = value of the option

Keys contain only *lowercase* letters and underscores. The lowercase
means they will be ASCII-sorted below todo items (which have priority
in uppercase as the first item). Underscores allow key names to be
easily used on a command line (where hyphens would clash with command
options).

The equals ('=') sign may be separated by tab (0x09) and/or space
(0x20) characters from the key and/or value. Any tabs and spaces
between the = and the first non-whitespace character should be
ignored.

Values in general may be anything other than pure whitespace or NUL
(0x00). Specific options may be restrict their values (e.g. to
integers, strings up to a certain size, or a set of strings such as
"true" and "false"). Values must be present; a key with an empty value
should be considered an error by software, and the user shown a
warning.

Sorting and Duplicates
----------------------

Software may do as they (and their users) wish, however it is
recommended that options be sorted to the end of todo.list files.
(This is so that a sorted todo file shows the most important things -
the priority A items, followed by B, C and so on - at the top).

Duplicate options should be considered an error and the user warned in
a UI-appropriate manner. To simplify parsing, the later duplicates
should be ignored.

Why store options in the todo file itself, not a config file?
-------------------------------------------------------------

Shifting from one app to another (or using different software on phone
vs PC etc) @@@@TODO expand on this

Not Recommended Options
~~~~~~~~~~~~~~~~~~~~~~~

The use of options in the todo file itself is not intended to replace
configuration options or "user preferences" in software parsing the file.

Only options which @@@@TODO The todo format @@@@ meaning vs presentation

TODO @@@@ expand on this too

Standard Options
----------------

Including the "todo_format_version" option is *highly recommended*. All other
options are completely optional.

Note that many options are simply resolving ambiguous single-letter
tag usage, such as specifying that a "d" tag represents due dates or
an "h" tag marks items which should be hidden by default.

todo_format_version
   A positive integer, 1 for this version. The original todo.txt should be
   considered version 0.

   Ideally, individual options should be used to indicate extensions
   and the version number should not need to be changed often, or
   ever. However, this is included to allow for maximum compatbility.

name
   A short name for the list - this should be short enough to display
   as part of a window name, status line or in similar UI locations.

iso-times
   Allows any dates to include times as well (e.g. 2025-10-22T08:12).
   See `ISO Times Option`.

d_tag
   Indicates what the "d:" tag should be used for, such as "depends"
   for indicating the task depends on another task to be completed first,
   or "due" for due date (the "due:" tag is also widely used for this).

h_tag
   Indicates what the "h:" tag is used for, such as "hide" if a todo
   item should be hidden. As there are multiple todo.txt applications
   with conflicting "h" tag behaviour, two settings are recommended::

      h_tag = hide_boolean
      h_tag = hide_any

   The first indicates that the h tag is boolean (i.e. an item with
   "hide:false" should be shown by default). The second indicates that
   the presence of the tag should hide the file regardless of the content
   of the tag (i.e. "hide:false" should still hide the entry).

p_tag
   Indicates what rhe "p:" tag should be used for, such as "parent"
   for indicating this is a subtask of another task, or "priority" for
   an alternative method of listing priority on completed tasks.

r_tag
   Indicates what the "r:" tag is used for, usually that a task should
   repeat or recur (the "rec:" tag is also commonly used for this). See
   `Recurring Tasks` for more details::

      r_tag = recurring

t_tag
   Indicates what the "t:" tag is used for, usually that a task should
   Indicates that the "t:" tag refers to a threshold date (the item is
   hidden before that date) or a threshold relative to the due date::

      t_tag = threshold_date
      t_tag = threshold_relative
      t_tag = threshold_mixed

   See `Threshold Dates` for more details.

recurring_update
   If set to "in_place", when a recurring item is completed, software
   should update the dates in-place for that todo line.

   If set to "new_task", the item should be marked as complete and a
   new task should be created for the next iteration of the task. This
   is the default behaviour for most early recurring task extensions.


ISO Times Option
----------------

The "iso-times" option must be present if iso times are used.

The original todo.txt definiton uses ISO 8601 dates (e.g. 2025-10-22).
Todo.list allows them to be extended to ISO 8601 times as well, where
the time is delimited with a capital T (e.g. 2025-10-22T08:12). ISO
times always use a 24 hour clock.

Dates (and times) include the creation date and completion date which
are part of the original format, and any dates in tags (such as
"due:", "t:", etc)

Backwards Compatibility with todo.txt
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If times are used, this may affect backwards compatibility with many todo.txt
parsers. The use of the "todo-format-version" and "iso-times" option is
recommended to allow parsers to warn the user that there are todo.list
features which they do not support.

One alternative used by some scripts is to use seperate tags for times or and
dates, (e.g. "due:2025-10-20 due-at:17:00") although this is more complex for
the user.

Time Zones
~~~~~~~~~~

Times should be assumed to be local time for simplicity.

The iso-times option should specify "time-zones" if the timestamps
include time zones. Time zone qualifiers are as defined in ISO 8601
(e.g. 2025-10-21T18:28-12:00)

Examples with Unix Utilities
============================

@@@@TODO
