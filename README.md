# FitTrack

An academic team project for assigning fitness plans, logging workouts and viewing progress. The Django application includes account registration, separate coach and member workflows, and live search and username checks using JavaScript Fetch.

## Run locally

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/. Use the administrator account to create a plan and assign it to a member. Create the member using the normal signup form. Log in as the member to record workouts and view history.

Run `python manage.py test` to check the application. The public copy starts with an empty database and allows staff accounts to be created through Django's management command.

