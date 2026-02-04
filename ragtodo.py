#!/usr/bin/python3

'''
RAGtodo: The todo.txt and todo.list compatible sequel to rastodo.

RAGtodo parses a todo.txt file and displays a sorted,
colour-highlighted task list on standard output.
'''

# Like the original, this is made to be a single file with no dependencies
# outside the Python standard library, so you can save it with your todo file
# and run it on anything that has a Python interpreter, even embedded devices
# with MicroPython / CircuitPython.

# Unlike the original, it now supports configuration in a separate
# file, and uses a defacto standard format (todo.txt, extended with todo.list).

# The name comes from the Red-Amber-Green task colouring.

import argparse, configparser, codecs, os.path, sys, warnings
from operator import methodcaller
from datetime import date

################################################ Utility functions & constants

ANSI_CODES = {
    'BLACK': "\033[0;30m",
    'RED': "\033[0;31m",
    'GREEN': "\033[0;32m",
    'BROWN': "\033[0;33m",
    'BLUE': "\033[0;34m",
    'PURPLE': "\033[0;35m",
    'CYAN': "\033[0;36m",
    'LIGHT_GRAY': "\033[0;37m",
    'DARK_GRAY': "\033[1;30m",
    'LIGHT_RED': "\033[1;31m",
    'LIGHT_GREEN': "\033[1;32m",
    'YELLOW': "\033[1;33m",
    'LIGHT_BLUE': "\033[1;34m",
    'LIGHT_PURPLE': "\033[1;35m",
    'LIGHT_CYAN': "\033[1;36m",
    'LIGHT_WHITE': "\033[1;37m",
    'BOLD': "\033[1m",
    'FAINT': "\033[2m",
    'ITALIC': "\033[3m",
    'UNDERLINE': "\033[4m",
    'BLINK': "\033[5m",
    'NEGATIVE': "\033[7m",
    'CROSSED': "\033[9m",
    'END': "\033[0m",
}
DATE_TAGS = ['due', 't']    # FIXME use this in processing relatives etc

NO_COLOUR = False # override later if stdout is not a tty or user desire

# Why is pylint happy for this one to be lowercase but complains about other
# globals?
today = date.today()    # TODO: CLIopt to override.

# Priority of unprioritized todos TODO: Config file
BLANK_PRIORITY = 26     # Equivalent to Z

# Filters from commandline and/or config
EXCLUDE = None
INCLUDE = None

# Show all lines (including comments and options)
SHOW_ALL = False    # TODO: Config file
# Show all todos even if marked hidden or before threshold date
SHOW_ALL_TODOS = False  # TODO: Config file

################################################## classes

class TodoFilter():
    '''
    A parsed "filter expression" to specify only items matching
    (or not matching) certain criteria. Keys may be any tag name
    (usually lowercase) or special Titlecase names for generic todo.txt
    features
    '''
    # TODO WIP: Expressions should be combinable with and/or/not

    def __init__(self, string):
        raise ValueError('and/or/not is not ready yet!')
        #self.first = first
        #self.operation = op
        #self.second = second

    def matches(self, todo):
        '''
        Returns True/False if this filter matches the given TodoLine item.
        '''
        pass
        # return self.first.matches(todo) op second
        # TODO WIP: Expressions should be combinable with and/or/not

class LeafTodoFilter():
    '''
    A single operation X=Y, X!Y (not), X<Y or X>Y filter expression
    Note that leaves may not contain whitespace.
    '''
    def __init__(self, string):
        val = None
        if '=' in string:
            self.attribute, val = string.split('=')
            self.operation = '='
        elif '!' in string:
            self.attribute, val = string.split('!')
            self.operation = '!'
        elif '<' in string:
            self.attribute, val = string.split('<')
            self.operation = '<'
        elif '>' in string:
            self.attribute, val = string.split('>')
            self.operation = '>'
        else:
            raise ValueError(f"Invalid filter leaf: {string}")

        # Need to parse value to see if it is a date
        try:
           self.value = date.fromisoformat(val)
        except ValueError:
            # FIXME relative dates like "+3d" and "yesterday, "tomorrow", "today"
            # TODO check if a boolean for some attribs like hide
           self.value = val

    def matches(self, todo):
        '''
        Returns True/False if this filter matches the given TodoLine item.
        '''
        if not isinstance(todo, TodoItem):
            return False

        # special case to find contexts/project matches
        if self.attribute == 'Context':
            match self.operation:
                case '=':
                    return self.value in todo.contexts
                case '!':
                    return self.value not in todo.contexts
                case _:
                    raise ValueError("Context/Project filters can only be = or !")

        elif self.attribute == 'Project':
            match self.operation:
                case '=':
                    return self.value in todo.projects
                case '!':
                    return self.value not in todo.projects
                case _:
                    raise ValueError("Context/Project filters can only be = or !")

        try:
            match self.operation:
                case '=':
                    return todo.attribute(self.attribute) == self.value
                case '!':
                    return todo.attribute(self.attribute) != self.value
                case '<':
                    return todo.attribute(self.attribute) < self.value
                case '>':
                    return todo.attribute(self.attribute) > self.value
        except TypeError:
            return False

class TodoList():
   '''
   This class represents the entire todo file (as an array of line
   objects), and handles reading and writing the file.
   '''
   def __init__(self):
      self.lines = []
      self.options = {}

   def read(self, path):
      '''
      Reads a file in from path and populates the line list. This
      function is also responsible for determining the type of the line
      (blank, comment, option or todo item) and parsing the options.

      Note that because options affect how todo items are processed,
      all lines are read in and at first only options are parsed
      (into a dict by key). Then all todo lines are parsed, referring
      to the option dictionary as required.
      '''
      # TODO parallelize the last bit for lulz
      try:
         # Note expanduser for ~ expansion
         file = codecs.open(os.path.expanduser(path), 'r', encoding="utf-8")
         lnum = 0
         for line in file.readlines():
            lnum += 1
            # If not a blank, comment or option, treat ANY other
            # string as a todo item (todos can be arbitrary strings).
            if (line.isspace() or line.lstrip().startswith('#')):
               self.lines.append(BaseLine(lnum, line)) # is comment or blank
            else:
               key, sep, value = line.partition('=')
               if ((sep == '=') and key.islower()):
                  # TODO FIXME: This doesn't verify keys strictly, need underscores
                  # is option - process now
                  self.lines.append(BaseLine(lnum, line))
                  if key in self.options:
                     warnings.warn(
                        f'Duplicate option "{key}"; ignoring duplicate on line {lnum}'
                     )
                  else:
                     self.options[key] = value
               else:
                  # Treat as todo item; process later
                  self.lines.append(TodoItem(lnum, line))
         file.close()

         # Parse the todo items, using the options we've unpacked
         for line in self.lines:
            line.parse(self.options)
      except IOError as e:
         warnings.warn(f'IO Error reading {path} : {e}')

   def sort(self, key='Rank'):
      '''
      Sorts the todoList lines. Default is to use internal todo_rank.
      NOTE: this may be undesirable before writing the file,
            unless the user asks for it to be resorted.
      '''
      self.lines.sort(key=methodcaller('sort_key', key))
      # attrib method will do the magic to find the appropriate value

class BaseLine():
   '''
   The Base Class for all types of line in the todo file.

   Also contains all the functionality for comment and option lines -
   just storing the line number and 'canonical' form of the line as a
   string. The key and value of options are saved to the TodoFile
   object.
   '''

   def __init__(self, linenum, string):
      self.line_num = linenum
      self.canon_str = string.rstrip('\n')

   def __str__(self):
      return self.canon_str

   def pretty_print(self):
      '''
      Displays the line using ANSI colours or other terminal features.
      For base/comment class, we may want to ignore? TODO
      '''
      return None
      #print(self.canon_str) # TODO this should be a cli and config opt

   def attribute(self, attr):
      '''
      Returns an "attribute" of this line. This can be any todo item tag (due,
      rec, ...) or a Titlecased name referring to a basic todo.txt feature
      (Creation, Priority, ...), or Rank for the internal todo_rank algorithm
      value.
      Lines which are not todo items should return None for anything except
      line number
      '''
      if attr == 'Line':
        return self.line_num
      return None

   def sort_key(self, attr):
      '''
      Returns a numeric sort key based on an "attribute" of this line. This
      can be any todo item tag (due, rec, ...) or a Titlecased name referring
      to a basic todo.txt feature (Creation, Priority, ...), or Rank for the
      internal todo_rank algorithm value.

      Lines which are not todo items should return 0 for anything except line
      number for sorting.
      '''
      if attr == 'Line':
        return self.line_num
      return 0

   def parse(self, options):
      '''
      Parse a todo line - does nothing for other lines.
      '''
      pass  # pun intended

   def todo_rank(self):
      '''
      Base sorting key. This depends on configuration.
      For comments and options, just use line number, and let actual
      todo items override it with calculations using priority, dates etc.
      '''
      return self.line_num

class TodoItem(BaseLine):
   '''
   A line with a todo item, and its parsed data including all
   projects, contexts and tags.
   '''

   def __init__(self, linenum, string):
      super().__init__(linenum, string)

      self.completed = False        # Optional regardless of completion_date
      self.priority = None          # Optional
      self.completion_date = None     # Optional regardless of completed, and
                                    #    only present if creation_date is too

      self.creation_date = None       # Optional
                                    # If only one date present, it's this one

      # NOTE: "full_text" is the rest of line and retains all of the
      # stuff below. full_text does NOT include the above! canon_str
      # is for the canonical string.
      self.full_text = ''
      self.text = ''

      self.projects = []        # Includes the leading '+'
      self.contexts = []        # Includes the leading '@'
      self.tags = {}

   def pretty_print(self):
        '''
        Displays the line using ANSI colours or other terminal features.
        '''
        # FIXME: This filtering should be done elsewhere with an is_active()
        # FIXME: Show as dark gray if --all or equivalent config
        if self.completed or self.completion_date is not None:
           return    # don't show by default
        if 't' in self.tags and self.tags['t'] > today:
           return    # not at threshold date yet
        if 'hide' in self.tags and self.tags['hide']:
           return
        # elif 'h' in self.tags and self.tags['h']:
        # return;    # TODO check option
        if NO_COLOUR:
           start = ''
        elif 'due' not in self.tags: # no due date
           start = ANSI_CODES['CYAN']    # FIXME use the config colours!
        else:
           due = self.tags['due']
           if due > today:   # TODO config for allowing extra days
              start = ANSI_CODES['GREEN']
           elif due < today:
              start = ANSI_CODES['LIGHT_RED']
           else:
              start = ANSI_CODES['YELLOW']

        close = '' if NO_COLOUR else ANSI_CODES['END']
        print(
           start,
           str(self.line_num).ljust(3),  # pad line number to 3 chars
           '(', self.priority, ') ',
           self.text,
           #self.full_text, # TODO: Config/Args %% format string for all
           ' ',
           ' '.join(self.projects),
           ' ',
           ' '.join(self.contexts),
           close,
           #' ', self.todo_rank(),
           sep=''
        )

   def parse(self, options):
      '''
      Parses the already-stored canonical string and populates data.
      Options is a key=value dict of the options in the todo file.

      NOTE: This is done separately to allow lines to be loaded and
      then processed after options, so options may alter parsing.
      '''
      # Since the 4 optional elements are on the left we try to break
      # them off in order.
      chunks = self.canon_str.split() # split on whitespace

      # Completed 'x' in left column
      if chunks[0] == 'x':
         self.completed = True
         chunks = chunks[1:]

      # Priority (A) to (Z)
      if chunks[0][0] == '(' and chunks[0][1].isupper() and chunks[0][2] == ')':
         self.priority = chunks[0][1]
         chunks = chunks[1:]

      # Check for one (creation) or two (completion, then creation) dates
      # TODO: iso-times support with datetime.fromisoformat()
      try:
         first_date = date.fromisoformat(chunks[0])
         try:
            self.creation_date = date.fromisoformat(chunks[1])
            # If that worked, we have two dates.
            self.completion_date = first_date
            chunks = chunks[2:]
         except ValueError:
            # Just one date, must be creation
            self.creation_date = first_date
            chunks = chunks[1:]
      except ValueError:
         pass  # I have no dates, continue

      # Remaining chunks are text, but still must be parsed for tags
      # We may also want to display the non-tag text separately.
      self.full_text = ' '.join(chunks)
      notags = []

      for c in chunks:
         if c[0] == '@':
            self.contexts.append(c)
         elif c[0] == '+':
            self.projects.append(c)
         else:
            tag, sep, value = c.partition(':')
            if sep == ':':
               # It's a tag - try to make it a ISO date, else store as string
               try:
                  self.tags[tag] = date.fromisoformat(value)
               except ValueError:
                  self.tags[tag] = value
            else:
               notags.append(c)
      self.text = ' '.join(notags)

   def num_priority(self):
      '''
      Return priority as a number from 1-26 instead of a letter A-Z.
      If none present, checks for a "pri" tag and uses that.
      Returns BLANK_PRIORITY if there is no priority to be found.
      '''
      if self.priority:
         return 1 + ord(self.priority) - ord('A')
      if 'pri' in self.tags:
         # TODO: option to explcitily state p_tag = pri here
         return 1 + ord(self.tags['pri']) - ord('A')
      return BLANK_PRIORITY

   def attribute(self, attr):
      '''
      Returns an "attribute" of this line. This can be any todo item tag (due,
      rec, ...) or a Titlecased name referring to a basic todo.txt feature
      (Creation, Priority, ...), or Rank for the internal todo_rank algorithm
      value.
      Lines which are not todo items should return None.
      '''
      match attr:
         case 'Contexts':
            return self.contexts
         case 'Projects':
            return self.projects
         case 'Creation':
            return self.creation_date
         case 'Completion':
            return self.completion_date
         case 'Done':
            return self.completed
         case 'Priority':
            return self.num_priority()
         case 'Rank':
            return self.todo_rank()
         case 'Line':
            return self.line_num
         case _:
            # Assume it's a tag and try to find it
            try:
               return self.tags[attr]
            except KeyError:
               return None # No tag found

   def sort_key(self, attr):
      '''
      Returns a numeric key based on an "attribute" of this line. This can be
      any todo item tag (due, rec, ...) or a Titlecased name referring to a basic
      todo.txt feature (Creation, Priority, ...),
      Lines which are not todo items should return zero
      for all todo-related attributes, for sorting.
      '''
      if attr == 'Contexts':
        return len(self.contexts)
      if attr == 'Projects':
        return len(self.projects)
      try:
          return int(self.attribute(attr))
      except TypeError:
          return 0


   def todo_rank(self):
      '''
      Default sorting key/rank. This depends on configuration, but default is
      based mostly on priority and slightly on where we are between
      start and due date, with an extra bump for overdue or due today.

      Todo items start with a minimum score above the line number, to
      rank them higher than other lines.
      '''
      score = 1000 # TODO - need to break this out to a separate
      #            ranking function, use config values, etc etc

      if self.priority:
         # Subtract from score the more the priority is (A-Z = 1-26)
         score -= self.num_priority() * 10   # TODO config scaling
      else:
         score -= 260    # Same as priority (Z) if unranked # TODO config

      if 'due' in self.tags:
         due = self.tags['due']
         if today > due:
            score += 80 # overdue # TODO config bump amount
         elif today == due:
            score += 50 # TODO config

         if self.creation_date is None:  # scale by days left
            score -= (due - today).days / 14  # TODO config default 14 days
         else:
            length = (due-self.creation_date).days + 1
            if length > 0: # prevent /0 if someone puts due before create
               score -= (due - today).days / length

      return score

################################################## main start here

if __name__ == '__main__':

################################################## command line args
    argparser = argparse.ArgumentParser(
        prog='ragtodo.py',
        description='todo.txt/todo.list viewer and updater',
#   epilog='' TODO link to homepage/manual on epilog? Filter format?
    )
    argparser.suggest_on_error = True # NOTE: does nothing on python < 3.14

    subargparsers = argparser.add_subparsers(
        title='Subcommands',
        dest='subcommand',
    )

# Global commandline options
    argparser.add_argument('-t', '--todofile',
        help='Todo list file (defaults ~/todo.list, ~/todo.txt, ~/.todo)')
# NOTE: Don't store a default in this argument, because we want to
# default to the value in config file if this is not specified.

    argparser.add_argument('-c', '--configfile', default='~/.config/.ragtodorc',
        help='Configuration file in .INI format (default ~/.config/.ragtodorc)')
    argparser.add_argument('--writedefaultconfig', action='store_true',
        help='Write defaults to the configuration file (use -c to give name) and exit')

    argparser.add_argument('--nocolour', action='store_true',
        help='Disable ANSI colours (automatic if output is not a tty)')

    argparser.add_argument('-a', '--all', action='store_true',
        help='Include all entries (even hidden and completed)')
    argparser.add_argument('-i', '--include',
        help='List of filters to display/modify')
    argparser.add_argument('-e', '--exclude',
        help='List of filters to exclude from display/modification')

    argparser.add_argument('-s', '--sortkeys', default='Rank',
        help='Comma-separated list of sorting keys')

# Subcommands
    subparser_list = subargparsers.add_parser('list', aliases=['ls'],
        help='List todo items (default action)'
    )
    subparser_list.add_argument('-n', '--number', type=int,
        help='Maximum number of lines to display')   # TODO implement this

    subparser_columns = subargparsers.add_parser('columns', aliases=['col'],
        help='Show todo items in multiple columns')
    subparser_columns.add_argument('-n', '--number', type=int,
        help='Maximum number of items to display in each column') # TODO implement this

#TODO ArgumentParser.add_subparsers for remaining subcommands
# add, modify, edit, do, defer, delete, postpone, revert, sort

    args = argparser.parse_args()


################################################## configs and most defaults

    config = configparser.ConfigParser(empty_lines_in_values=False)

    config['general'] = {
        'todo_file' : '~/todo.list',
    }
    config['archive'] = {      # For archiving done item options
        'archive_recurring' : False,
        'archive_filename' : 'todos_done.txt',
    }
    config['colours'] = {
        'overdue_colour':  'RED',
        'today_colour':  'YELLOW',
        'future_colour':  'GREEN',
    }
    config['filters'] = {
        'exclude' : False,
        'include' : False,
    }
    config['list'] = {         # For subcommands
        'list_format': '%%L %%P %%t'     # NOTE double %% for escaping in INI
    }

    config_filename = os.path.expanduser(args.configfile) # default set in argparser

# If we have writeconfig option we should write config and quit
    if args.writedefaultconfig:
        with open(config_filename, 'w') as configfile:
            config.write(configfile)
        sys.exit(f"Default configuration written to {config_filename}")

# Try to read in config file from disk - silently ignores if missing
    config.read(config_filename)

########################################## misc config and arg processing

    if not sys.stdout.isatty():
        NO_COLOUR = True
    if args.nocolour:
        NO_COLOUR = True

################################################## open file

# If path given on command line, that should override config
    tlist = TodoList()
    if args.todofile is not None:
        tlist.read(args.todofile)
    else:
        tlist.read(config['general']['todo_file'])
        # help='Todo list file (defaults ~/todo.list, ~/todo.txt, ~/.todo)'
        # FIXME other defaults to try if missing


################################################## filtering

# Unless we are given --all flag, filter out all completed,
# hide:yes and threshold:>today

# TODO skip this for subcommands that won't need it
    if not args.all:
        ...  # FIXME

# exclude before include
    if args.exclude:
        exclude = args.exclude
    elif config['filters'] and config['filters']['exclude']:
        exclude = config.getboolean('filters', 'exclude')

    if exclude:
        exclude_filter = None
        try:            # TODO: Use combining TodoFilter when implemented
            exclude_filter = LeafTodoFilter(exclude)
        except ValueError:
            sys.exit(f"Invalid exclude filter: {exclude}")
        tlist.lines = [l for l in tlist.lines if not exclude_filter.matches(l)]

    if args.include:
        include = args.include
    elif config['filters'] and config['filters']['include']:
        include = config.getboolean('filters', 'include')

    if include:
        include_filter = None
        try:            # TODO: Use combining TodoFilter when implemented
            include_filter = LeafTodoFilter(include)
        except ValueError:
            sys.exit(f"Invalid include filter: {include}")
        tlist.lines = [l for l in tlist.lines if include_filter.matches(l)]

################################################## subcommands

# NOTE this needs python 3.10+ (circa 2021) for match-case
# list as default subcommand
    match args.subcommand:
        case None | 'list' | 'ls':

            # custom sorting on commandline and (TODO) config
            sortkeys = args.sortkeys.split(',')
            if sortkeys is not None:
                for key in reversed(sortkeys):   # Sort last on first in list
                    tlist.sort(key)

            # Print the list:
            for task in tlist.lines:
                task.pretty_print()

        case 'repeat' | 'rep':

           # TODO do repeating date stuff
           ...

        case 'columns' | 'col':

           # TODO one filter for each column listing
           ...

        case 'edit' :

           # TODO
           ...

        case 'watch' :

           # TODO keep running and poll file mod time change
           ...
