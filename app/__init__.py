import os

from flask import Flask, render_template


def create_app(test_config=None):
    # create and configure the app
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        # must be much longer and random
        SECRET_KEY='dev',
        # a path to the project database
        DATABASE=os.path.join(app.instance_path, 'app.sqlite'),
    )

    if test_config is None:
        # load the instance config, if it exists, when not testing
        app.config.from_pyfile('config.py', silent=True)
    else:
        # load the test config if passed in
        app.config.from_mapping(test_config)

    # ensure the instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    from . import db
    db.init_app(app)

    from . import books
    app.register_blueprint(books.bp)

    from . import libraries
    app.register_blueprint(libraries.bp)

    from . import readers
    app.register_blueprint(readers.bp)

    from . import reports
    app.register_blueprint(reports.bp)

    from . import subscriptions
    app.register_blueprint(subscriptions.bp)

    from . import themes
    app.register_blueprint(themes.bp)

    @app.route('/')
    def index():
        """Главная страница"""
        return render_template('index.html')

    return app
