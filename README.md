# citizen-analyzer
Test task for Yandex Backend School

#### Built With
- Python 3.7.0 (Programming language)
- Flask 1.1 (Python micro framework)
- PostgreSQL 10.4 (Database)
- NGINX (web server)
- uSWGI (app server, is the piece that translates requests from a conventional web server into a format that the application can process)

#### Development

Verify that you have Python 3.7` and Postgres installed:

```
psql --version
python3 --version
```

Create 2 databases (for development and testing)
```
psql postgres

> CREATE DATABASE citizen_analyzer;
GRANT ALL PRIVILEGES ON DATABASE citizen_analyzer TO ya_user;

> CREATE DATABASE citizen_analyzer_test;
GRANT ALL PRIVILEGES ON DATABASE citizen_analyzer_test TO ya_user;
```

From project root:

```
cp .env-example .env

# Fill database configuration, etc
vim .env

# Create Python virtual environment 
python3 -m venv venv

# Activate it
. venv/bin/activate

# To deactivate run:
deactivate

# Install dependencies
pip install -r requirements.txt

# Initialize database
flask init-db
```

> Make sure that virtual env activated

Run with Flask built in server
```
python run.py
```    
Run tests
```
python -m pytest tests/functional
python -m unittest discover tests/unit 
```

In the case of adding new dependency don't forget update `requirements.txt`:

```
pip freeze > requirements.txt
```

#### Deployment

> Assuming that you have Ubuntu server 

##### Install required tools
```
sudo apt-get update
sudo apt-get install python3-dev python3-pip python3-venv nginx git postgresql postgresql-contrib libpq-dev supervisor
```

> `libpq-dev` - Dependency for `psycopg2` with `libpq` header files. See: [http://initd.org/psycopg/docs/install.html](http://initd.org/psycopg/docs/install.html)

Next, upgrade the pip to last stable version and install Python virtual environment 
```
pip3 install --upgrade pip
pip3 install virtualenv
```

##### Prepare database

> Assuming you will use `citizen-analyzer` as DB name, `ya_user` as user (role) and  password as `ya_pass` 

```
# Open Postgres command line:
sudo -u postgres psql

# Create user (role):
CREATE ROLE ya_user WITH LOGIN PASSWORD 'ya_pass';

# Create database and grant access to user (role)
CREATE DATABASE citizen_analyzer;
GRANT ALL PRIVILEGES ON DATABASE citizen_analyzer TO ya_user;

# Optionally, you can create test database to run the functional tests on the server
CREATE DATABASE citizen_analyzer_test;
GRANT ALL PRIVILEGES ON DATABASE citizen_analyzer_test TO ya_user;
```

Start the postgres service:
```
sudo service postgresql start
```

Create some `projects` directory and clone the repo:
```
mkdir projects
cd projects

git clone git@github.com:nvasiliev/citizen-analyzer.git
# Use `http` if you don't have a ssh key
# git clone https://github.com/nvasiliev/citizen-analyzer.git

cd citizen-analyzer
```

> Be sure that you are in project root

Deploy project:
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

# Initialize database
# !! It will delete all existing data
flask init-db
```

##### Configure NGINX

> Trick: Inside nginx config directories you can make `git init` to save previous config version and do not create backup files

Open main configuration file
```
sudo vim /etc/nginx/nginx.conf
```

Change / update the following values:
```
events {
        ...
        # Determines how much clients will be served per worker
        worker_connections 1024;
        ... 
}

...

http {
    ...
    # allow the server to close connection on non responding client, this will free up memory
    reset_timedout_connection on;

    # request timed out -- default 60
    client_body_timeout 10;

    # server will close connection after this time -- default 75
    keepalive_timeout 30;

    # For security reasons
    server_tokens off;
    ...
}
```


Remove default
```
sudo rm /etc/nginx/sites-enabled/default
```

Create config file for our app
```
sudo vim /etc/nginx/sites-available/citizen-analyzer
```

Add config:
```
server {
    listen 80;
    server_name 0.0.0.0;
    client_max_body_size 50m;

    location / {
        include         uwsgi_params;
        uwsgi_pass      unix:/home/entrant/projects/citizen-analyzer/app.sock;
    }
}
```

```
# Enable the server configuration
sudo ln -s /etc/nginx/sites-available/citizen-analyzer /etc/nginx/sites-enabled

# Check configuration
sudo service nginx configtest

# Restart NGINX
sudo service nginx restart
```

##### Configure Supervisor 

Supervisor it's convenient tool for starting apps automatically after system reboot or backend crash 

```
sudo vim /etc/supervisor/supervisord.conf
```

Update the following values:
```
[unix_http_server]
file=/var/run/supervisor.sock   ; (the path to the socket file)
chmod=0766                       ; sockef file mode (default 0700)
chown=your_user:your_group
```

```
# Make sure Supervisor comes up after a reboot.
sudo systemctl enable supervisor

sudo service supervisor restart
```

```
sudo vim /etc/supervisor/conf.d/citizen-analyzer.conf
```

```
[program:citizen-analyzer]
user = system_user
directory = /path/to/project
command = /path/to/project/env/bin/uwsgi /path/to/project/uwsgi.ini
autostart=true
autorestart=true
stderr_logfile = /home/entrant/projects/citizen-analyzer/logs/uwsgi/err.log
stdout_logfile = /home/entrant/projects/citizen-analyzer/logs/uwsgi/out.log
stopsignal=QUIT
```

From project root
```
mkdir -p logs/uwsgi
```

Tell Supervisor to look for any new or changed program:

```
sudo supervisorctl reread
sudo supervisorctl update
``` 

Example of managing app with supervisor:
```
supervisorctl

> status
> stop citizen-analyzer
> start citizen-analyzer
> restart citizen-analyzer
> quit
```
