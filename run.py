from app import create_app

# Build the app using the factory in app/__init__.py
app = create_app()

if __name__ == "__main__":
    # debug=True reloads the server when you save a file and shows error details
    # in the browser while developing. Turn it off before deployment.
    app.run(debug=True)