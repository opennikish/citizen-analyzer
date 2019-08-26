# citizen-analyzer
Test task for Yandex Backend School

#### Built With
- Python 3.7.0
- Flask (framework)  1.1
- PostgreSQL
- NGINX
- uSWGI


#### Installation

> Assuming that you have Ubuntu server 

Install required tools:
```
sudo apt-get update
sudo apt-get install python-dev python-pip nginx git postgresql postgresql-contrib
```

Create some `projects` directory and clone the repo:
```
mkdir projects
cd projects
git clone git@github.com:nvasiliev/citizen-analyzer.git
```

#### Deploy
> Be sure that you are in project root


```
# Create python virtual environment
virtualenv venv

# Activate virtual environment
. venv/bin/activate

pip install -r requirements.txt
```

TODO: How to configure NGINX, uWSGI and PostgreSQL description

#### Development

> Use below commands from project root directory

Local deploy:
```
cp .env-example .env

# Fill database configuration, etc
vim .env

# Create and activate python virtual environment
python3 -m venv venv
. venv/bin/activate

# To deactivate type
# deactivate

# Install dependencies
pip install -r requirements.txt
```

Start and run tests:
```
# Run with Flask built in server
python run.py
    
# Run tests
python -m pytest tests/functional
python -m unittest discover tests/unit 
```

In the case of adding new dependency don't forget update `requirements.txt`:

```
pip freeze > requirements.txt
```
