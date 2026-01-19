
default: fixme lint

fixme:
	grep -n FIXME ragtodo.py *.rst

lint:
	pylint ragtodo.py --disable W0311,W0511,W0107,C0410,R0902,R0903,R0911

examples:
	python3 ragtodo.py -t examples/basic-repeats.todo.txt
	python3 ragtodo.py -t examples/daily-repeats.todo.txt

testsorts:
	python3 ragtodo.py --sort Rank
	python3 ragtodo.py --sort Priority
	python3 ragtodo.py --sort Due
	python3 ragtodo.py --sort Priority,Rank,Due

testfilters:
	python3 ragtodo.py -e Context=@PC
	python3 ragtodo.py -i Context=@PC
	python3 ragtodo.py -i 'due>2025-11-27'
	python3 ragtodo.py -i 'due<2025-11-27'
	python3 ragtodo.py -t examples/daily-repeats.todo.txt -i 'Context!@Bed' -e Context=@AM

clean:
	rm -f readme.html todo_list.html

htmls: readmehtml manualhtml

readmehtml: readme.rst
	rst2html ${OPTIONS} readme.rst readme.html

manualhtml: todo_list.rst
	rst2html ${OPTIONS} todo_list.rst todo_list.html

