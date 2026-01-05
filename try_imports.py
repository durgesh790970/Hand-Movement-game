tests = [
    "import mediapipe as mp; print('has_solutions:', 'solutions' in dir(mp))",
    "import importlib; sol = importlib.import_module('mediapipe.python.solutions'); print('mediapipe.python.solutions ->', sol)",
    "import importlib; sol = importlib.import_module('mediapipe.solutions'); print('mediapipe.solutions ->', sol)",
    "from mediapipe import solutions as s; print('from mediapipe import solutions ->', s)",
    "import mediapipe.modules.hand_landmark as hl; print('hand_landmark ->', hl)",
]

for t in tests:
    try:
        print('\n>>> Running:', t)
        exec(t)
    except Exception as e:
        print('Error:', e)
