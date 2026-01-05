try:
    import mediapipe.tasks as tasks
    print('tasks:', tasks)
    import inspect
    print('tasks attrs:', [a for a in dir(tasks) if 'hand' in a.lower() or 'hand' in a.lower()][:200])
    try:
        from mediapipe.tasks import python
        print('tasks.python:', dir(python)[:50])
    except Exception as e:
        print('could not import tasks.python:', e)
except Exception as e:
    print('no mediapipe.tasks found:', e)
