from flask import Flask

def create_app():
    app = Flask(__name__)
    app.secret_key = 'super secret key'

    from route import routes_bp
    from download import download_bp
    app.register_blueprint(routes_bp)
    app.register_blueprint(download_bp)
    # print("Registered routes:")
    # for rule in app.url_map.iter_rules():
    # print(rule)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=8080, debug=True)
