PIP := venv/bin/pip
PYTHON3 := venv/bin/python3
TESTS := venv/bin/pytest -v ./test_controllers.py

run:
	python server.py

install:
	pip install -r requirements.txt

clean:
	rm -rf __pycache__
	rm -rf */__pycache__
