import sqlite3
from datetime import datetime

import click
from flask import current_app, g


def get_db():
    if 'db' not in g:
        # g is an object that stores data globally for application
        g.db = sqlite3.connect(
            # path to db from config
            current_app.config['DATABASE'],
            # tell sqlite that we need to convert some types to python types in a specific manner
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        # returned queries will be dicts
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def close_db(e=None):
    db = g.pop('db', None)

    if db is not None:
        db.close()


def init_db():
    db = get_db()
    # open the schema file form the flaskr directory
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode('utf-8'))


# add new CLI command
@click.command('init-db')
def init_db_command():
    init_db()
    # output after db creation
    click.echo("Database successfully initialized")


# some datatypes will be converted to python types in a specific manner
sqlite3.register_converter(
    "timestamp", lambda v: datetime.fromisoformat(v.decode())
)


def init_app(app):
    # function to call before context of an app will be cleaned up
    app.teardown_appcontext(close_db)
    # add new defined command to CLI
    app.cli.add_command(init_db_command)